// Host-only test, e.g. cl /EHsc tests\parser.cpp in a VS Developer Prompt.
#include "../Tc1Frame.h"
#include <cassert>
#include <cstdio>

int main() {
  const uint8_t sample[] = {
    0x54,0x43,1,7,11,0,1,3,0, 0xd8,3,0,0,0xf9,21,0,0,0,0xfe,0x21
  };
  static_assert(sizeof sample == Tc1Frame::size, "wrong fixture size");
  assert(Tc1Frame::crc8((const uint8_t*)"123456789", 9) == 0xf4);
  assert(Tc1Frame::crc8(sample, 19) == sample[19]);

  for (int bad = 0; bad < 20; ++bad) {
    Tc1Frame parser;
    for (int i = 0; i < 20; ++i)
      assert(!parser.push(sample[i] ^ (i == bad ? 1 : 0)));
    for (int i = 0; i < bad; ++i) assert(!parser.push(sample[i]));
    for (int n = 0; n < 2; ++n) {
      for (int i = 0; i < 20; ++i) assert(parser.push(sample[i]) == (i == 19));
      assert(!memcmp(sample, parser.data, sizeof sample));
    }
  }
  Tc1Frame parser;
  uint8_t another[20];
  memcpy(another, sample, sizeof sample);
  another[2] = 2;
  another[19] = Tc1Frame::crc8(another, 19);
  for (uint8_t b : another) assert(!parser.push(b)); // CRC valid but unsupported version
  another[2] = 1;
  memcpy(another + 10, sample, 3);  // in-band header
  another[19] = Tc1Frame::crc8(another, 19);
  for (int i = 0; i < 20; ++i) assert(parser.push(another[i]) == (i == 19));
  assert(!memcmp(another, parser.data, sizeof another));
  puts("OK: CRC-8, corruption, partial frames, resync, back-to-back, version, in-band header");
}
