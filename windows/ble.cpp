// Native Windows BLE transport. The GUI owns presentation, decoding and export.
#include "ble.h"

#include <winrt/Windows.Foundation.h>
#include <winrt/Windows.Foundation.Collections.h>
#include <winrt/Windows.Devices.Bluetooth.h>
#include <winrt/Windows.Devices.Bluetooth.Advertisement.h>
#include <winrt/Windows.Devices.Bluetooth.GenericAttributeProfile.h>
#include <winrt/Windows.Storage.Streams.h>
#include <array>
#include <atomic>
#include <chrono>
#include <condition_variable>
#include <cstdint>
#include <memory>
#include <mutex>
#include <thread>

#pragma comment(lib, "windowsapp.lib")

namespace radio {
namespace {
using namespace std::chrono_literals;
using namespace winrt::Windows::Devices::Bluetooth;
using namespace winrt::Windows::Devices::Bluetooth::Advertisement;
using namespace winrt::Windows::Devices::Bluetooth::GenericAttributeProfile;
using namespace winrt::Windows::Storage::Streams;
using winrt::Windows::Foundation::AsyncStatus;

constexpr winrt::guid serviceId{"46c1f400-6e86-4f5c-bf4d-6d3dcd19cd51"};
constexpr winrt::guid resultId {"46c1f401-6e86-4f5c-bf4d-6d3dcd19cd51"};
struct Cancelled {};
struct Unavailable {};
struct Retry {};

// One worker serializes all scans and connections. No WinRT call is made
// under this lock. post() only queues a message for the UI thread.
struct Control {
    std::mutex mutex;
    std::condition_variable changed;
    bool enabled = false, exiting = false, running = false;
    uint64_t generation = 0;
    std::wstring lastState;
    std::wstring lastFrame;

    void announce(const wchar_t* state) {
        if (lastState != state) {
            lastState = state;
            post(lastState);
        }
    }
};

const auto control = std::make_shared<Control>();

struct Session {
    std::shared_ptr<Control> owner;
    uint64_t generation;

    bool current() const { // caller holds owner->mutex
        return owner->enabled && owner->generation == generation;
    }

    bool wait(std::chrono::milliseconds delay) const {
        std::unique_lock lock(owner->mutex);
        return !owner->changed.wait_for(lock, delay, [&]{ return !current(); });
    }

    void announce(const wchar_t* state) const {
        std::lock_guard lock(owner->mutex);
        if (current()) owner->announce(state);
    }

    template<class Operation>
    auto complete(const Operation& operation, std::chrono::milliseconds limit = 14s) const {
        const auto deadline = std::chrono::steady_clock::now() + limit;
        while (operation.Status() == AsyncStatus::Started) {
            if (!wait(80ms)) {
                try { operation.Cancel(); } catch (...) {}
                throw Cancelled{};
            }
            if (std::chrono::steady_clock::now() >= deadline) {
                try { operation.Cancel(); } catch (...) {}
                throw Retry{};
            }
        }
        if (!wait(0ms)) throw Cancelled{};
        return operation.GetResults();
    }
};

// The name may be in a separate scan response. Match the complete service
// UUID in either packet, then verify both UUIDs again on the GATT connection.
uint64_t scan(const Session& session) {
    const auto adapter = session.complete(BluetoothAdapter::GetDefaultAsync(), 6s);
    if (!adapter || !adapter.IsLowEnergySupported()) throw Unavailable{};
    BluetoothLEAdvertisementWatcher watcher;
    watcher.ScanningMode(BluetoothLEScanningMode::Active);
    auto found = std::make_shared<std::atomic<uint64_t>>(0);
    auto receiving = watcher.Received(winrt::auto_revoke,
        [found](auto const&, BluetoothLEAdvertisementReceivedEventArgs const& args) noexcept {
            try {
                for (auto id : args.Advertisement().ServiceUuids()) {
                    if (id == serviceId) {
                        uint64_t empty = 0;
                        found->compare_exchange_strong(empty, args.BluetoothAddress());
                        return;
                    }
                }
            } catch (...) {} // Ignore an invalid advertisement.
        });
    watcher.Start();
    try {
        session.announce(L"state search");
        while (!found->load()) {
            auto status = watcher.Status();
            if (status == BluetoothLEAdvertisementWatcherStatus::Aborted ||
                status == BluetoothLEAdvertisementWatcherStatus::Stopped)
                throw Unavailable{};
            if (!session.wait(120ms)) throw Cancelled{};
        }
    } catch (...) {
        try { watcher.Stop(); } catch (...) {}
        throw;
    }
    watcher.Stop();
    return found->load();
}

std::wstring packet(const IBuffer& data) {
    if (!data || data.Length() != 20) return {};
    std::array<uint8_t, 20> bytes{};
    DataReader::FromBuffer(data).ReadBytes(bytes);
    constexpr wchar_t hex[] = L"0123456789abcdef";
    std::wstring text;
    text.reserve(40);
    for (auto byte : bytes) {
        text += hex[byte >> 4];
        text += hex[byte & 15];
    }
    return text;
}

struct Reception {
    Session session;
    bool open = true, liveSeen = false;

    void deliver(bool cached, const IBuffer& value) {
        auto text = packet(value);
        if (text.empty()) return; // A freshly powered C3 has no cached reading.
        auto& owner = *session.owner;
        std::lock_guard lock(owner.mutex);
        if (!open || !session.current()) return;
        // A notification arriving during the initial read supersedes it.
        // Never deduplicate real tests, even when their bytes are identical.
        if (cached && (liveSeen || text == owner.lastFrame)) return;
        if (!cached) liveSeen = true;
        owner.lastFrame = text;
        post((cached ? L"read " : L"notify ") + text);
    }
};

struct Connection {
    std::shared_ptr<Reception> rx;
    BluetoothLEDevice device{nullptr};
    GattDeviceService service{nullptr};
    GattCharacteristic characteristic{nullptr};
    winrt::event_token token{};

    ~Connection() noexcept {
        {
            std::lock_guard lock(rx->session.owner->mutex);
            rx->open = false;
        }
        if (characteristic && token.value) characteristic.ValueChanged(token);
        characteristic = nullptr;
        try { if (service) service.Close(); } catch (...) {}
        try { if (device) device.Close(); } catch (...) {}
    }
};

void listen(const Session& session, uint64_t address) {
    session.announce(L"state connecting");
    Connection connection{std::make_shared<Reception>(Reception{session})};
    auto& device = connection.device;
    device = session.complete(BluetoothLEDevice::FromBluetoothAddressAsync(address));
    if (!device) throw Retry{};
    const auto services = session.complete(device.GetGattServicesForUuidAsync(
        serviceId, BluetoothCacheMode::Uncached));
    if (services.Status() != GattCommunicationStatus::Success || !services.Services().Size())
        throw Retry{};
    connection.service = services.Services().GetAt(0);
    const auto chars = session.complete(connection.service.GetCharacteristicsForUuidAsync(
        resultId, BluetoothCacheMode::Uncached));
    if (chars.Status() != GattCommunicationStatus::Success || !chars.Characteristics().Size())
        throw Retry{};
    auto& value = connection.characteristic;
    value = chars.Characteristics().GetAt(0);
    constexpr auto required = GattCharacteristicProperties::Read | GattCharacteristicProperties::Notify;
    if ((value.CharacteristicProperties() & required) != required) throw Retry{};

    connection.token = value.ValueChanged(
        [rx = connection.rx](auto const&, GattValueChangedEventArgs const& args) noexcept {
            try { rx->deliver(false, args.CharacteristicValue()); } catch (...) {}
        });
    // The subscription descriptor is the only write. No pairing or commands.
    const auto status = session.complete(value.WriteClientCharacteristicConfigurationDescriptorAsync(
        GattClientCharacteristicConfigurationDescriptorValue::Notify));
    if (status != GattCommunicationStatus::Success) throw Retry{};
    session.announce(L"state live");
    try {
        const auto cached = session.complete(value.ReadValueAsync(BluetoothCacheMode::Uncached), 5s);
        if (cached.Status() == GattCommunicationStatus::Success)
            connection.rx->deliver(true, cached.Value());
    } catch (Cancelled const&) { throw; }
    catch (...) {} // Failure to read the cache does not invalidate notifications.

    // ConnectionStatus is local. Do not query the characteristic on a timer.
    while (session.wait(500ms)) {
        if (device.ConnectionStatus() != BluetoothConnectionStatus::Connected) throw Retry{};
    }
}

void worker(std::shared_ptr<Control> owner) noexcept {
    try {
        winrt::init_apartment(winrt::apartment_type::multi_threaded);
        for (;;) {
            std::unique_lock lock(owner->mutex);
            owner->changed.wait(lock, [&]{ return owner->enabled || owner->exiting; });
            if (owner->exiting) break;
            Session session{owner, owner->generation};
            lock.unlock();
            bool scanning = true;
            try {
                auto address = scan(session);
                scanning = false;
                listen(session, address);
            } catch (Cancelled const&) {
                continue;
            } catch (...) {
                session.announce(scanning ? L"state unavailable" : L"state retry");
                session.wait(scanning ? 5s : 2s);
            }
        }
        winrt::uninit_apartment();
    } catch (...) {
        std::lock_guard lock(owner->mutex);
        if (owner->enabled) owner->announce(L"state unavailable");
        owner->enabled = false;
    }
    std::lock_guard lock(owner->mutex);
    owner->running = false;
    owner->changed.notify_all();
}
} // namespace

void start() {
    std::lock_guard lock(control->mutex);
    if (control->exiting || control->enabled) return;
    if (!control->running) {
        try {
            std::thread(worker, control).detach();
            control->running = true;
        } catch (...) {
            control->announce(L"state unavailable");
            return;
        }
    }
    ++control->generation;
    control->lastFrame.clear();
    control->enabled = true;
    control->announce(L"state search");
    control->changed.notify_all();
}

void stop() {
    std::lock_guard lock(control->mutex);
    if (control->exiting) return;
    ++control->generation;
    control->enabled = false;
    control->announce(L"state paused");
    control->changed.notify_all();
}

void shutdown() {
    std::unique_lock lock(control->mutex);
    control->enabled = false;
    control->exiting = true;
    control->changed.notify_all();
    // A Windows driver can outlive cancellation. The worker holds its own
    // control reference and is unable to post after the exit flag is set.
    control->changed.wait_for(lock, 1700ms, []{ return !control->running; });
}
} // namespace radio
