#pragma once
#include <string>
namespace radio {
    void start();
    void stop();
    void shutdown();
    void post(std::wstring text);
}
