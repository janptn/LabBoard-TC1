#pragma once

#include <stdint.h>
#include <string.h>

// The header may also occur inside a valid payload. Only shift on error.
struct Tc1Frame {
  static constexpr uint8_t size = 20;
  uint8_t data[size] = {};
  uint8_t count = 0;

  static uint8_t crc8(const uint8_t *p, uint8_t n) {
    uint8_t crc = 0;
    while (n--) {
      crc ^= *p++;
      for (uint8_t i = 0; i < 8; ++i)
        crc = (crc & 0x80) ? (crc << 1) ^ 0x07 : crc << 1;
    }
    return crc;
  }

  bool push(uint8_t byte) {
    data[count++] = byte;
    if (count < size) return false;
    if (data[0] == 0x54 && data[1] == 0x43 && data[2] == 1 &&
        crc8(data, size - 1) == data[size - 1]) {
      count = 0;
      return true;
    }
    memmove(data, data + 1, --count);
    return false;
  }
};
