// LabBoard TC1, Arduino-ESP32 2.0.14. GPIO4 connects only to the 3 V
// output of the divider. Never wire a 5 V signal straight to this input.
#include <Arduino.h>
#include <BLEDevice.h>
#include <BLE2902.h>
#include <driver/gpio.h>
#include <atomic>
#include "Tc1Frame.h"

#if !defined(CONFIG_IDF_TARGET_ESP32C3)
#error Select ESP32C3 Dev Module
#endif

static const char kName[] = "LabBoard-TC1";
static const char kService[] = "46c1f400-6e86-4f5c-bf4d-6d3dcd19cd51";
static const char kResult[] = "46c1f401-6e86-4f5c-bf4d-6d3dcd19cd51";
static Tc1Frame frame;
static BLECharacteristic *result;
static BLE2902 *subscription;
static std::atomic<bool> restartAdvertising{false};

class ServerEvents final : public BLEServerCallbacks {
  void onDisconnect(BLEServer *) override {
    restartAdvertising.store(true);
  }
};

void setup() {
  // Start receiving before BLE initializes so that a first result can wait.
  Serial1.setRxBufferSize(1024);
  Serial1.begin(9600, SERIAL_8N1, 4, -1);
  ESP_ERROR_CHECK(gpio_set_pull_mode(GPIO_NUM_4, GPIO_FLOATING));
#if ARDUINO_USB_CDC_ON_BOOT
  Serial.begin(115200);
#endif

  BLEDevice::init(kName);
  BLEServer *server = BLEDevice::createServer();
  server->setCallbacks(new ServerEvents());
  BLEService *service = server->createService(kService);
  result = service->createCharacteristic(
      kResult, BLECharacteristic::PROPERTY_READ | BLECharacteristic::PROPERTY_NOTIFY);
  subscription = new BLE2902();
  result->addDescriptor(subscription);
  // Empty characteristic until the first frame passes all checks.
  service->start();

  // A 128-bit service ID and the full name won't fit one legacy advertisement.
  BLEAdvertisementData adv, response;
  adv.setFlags(0x06);
  adv.setCompleteServices(BLEUUID(kService));
  response.setName(kName);
  BLEAdvertising *radio = BLEDevice::getAdvertising();
  radio->setAdvertisementData(adv);
  radio->setScanResponseData(response);
  radio->start();
}

void loop() {
  if (restartAdvertising.exchange(false)) {
    subscription->setNotifications(false);
    BLEDevice::startAdvertising();
  }
  while (Serial1.available()) {
    int b = Serial1.read();
    if (b < 0 || !frame.push(static_cast<uint8_t>(b))) continue;
    // setValue takes a copy so a bad or partial next frame cannot replace it.
    result->setValue(frame.data, Tc1Frame::size);
    if (subscription->getNotifications()) result->notify();
#if ARDUINO_USB_CDC_ON_BOOT
    if (Serial && Serial.availableForWrite() >= Tc1Frame::size)
      Serial.write(frame.data, Tc1Frame::size);
#endif
  }
  delay(2);
}
