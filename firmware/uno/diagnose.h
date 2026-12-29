// LabBoard TC1. Included after the ISP UART helpers. No Serial ISR.
#pragma once
#include <string.h>
#if !defined(__AVR_ATmega328P__) || F_CPU != 16000000UL
#error Requires Uno ATmega328P at 16 MHz
#endif

static const uint8_t targetMask = _BV(PB2) | _BV(PB3) | _BV(PB4);
static_assert(SWDIF_CLK == _BV(PB3) && SWDIF_DAT == _BV(PB4) && RESET == 10, "P1 wiring mismatch");
static bool ispSelected = false;

static void releaseTarget() {
  DDRB &= ~targetMask;
  PORTB &= ~targetMask;  // no internal pullups, no 5 V feed
}

static void resetLow() {
  PORTB &= ~_BV(PB2);
  DDRB |= _BV(PB2);      // only low or floating
}

static void probeSetup() {
  releaseTarget();
  pinMode(2, INPUT_PULLUP);
  delay(5);
  // A real jumper at boot is necessary for STK500. No serial command enables it.
  ispSelected = (digitalRead(2) == LOW);
}

static bool idleHigh() {
  for (uint8_t i = 0; i != 48; ++i) {
    if ((PINB & targetMask) != targetMask) return false;
    delayMicroseconds(20);
  }
  return true; // plausibility only, not a power measurement
}

static void hexByte(uint8_t b) {
  const char alphabet[] = "0123456789ABCDEF";
  uart_putc(alphabet[b >> 4]);
  uart_putc(alphabet[b & 15]);
}

static void hexTime(uint32_t us) {
  for (int8_t shift=24; shift>=0; shift-=8) hexByte(us >> shift);
}

// Timed entirely on the Uno. No serial I/O or host interaction while
// holding reset. With no valid idle levels, do not clock an unpowered chip.
static void timedHold(bool longTest) {
  static const uint32_t at[] = {100UL, 100000UL, 1000000UL, 2500000UL, 4000000UL, 4999000UL};
  const uint8_t count = longTest ? 31 : sizeof(at) / sizeof(at[0]);
  const uint32_t durationUs = longTest ? 30000000UL : 5000000UL;
  uint32_t next = 100UL;
  const uint8_t bus = SWDIF_CLK | SWDIF_DAT;
  uint32_t times[31], dip = 0, elapsed = 0;
  uint8_t badPins = 0, n = 0;
  char ids[31][4];
  if (!idleHigh()) { uart_puts("NOT IDLE\n"); return; }
  resetLow();
  const uint32_t start = micros();
  delayMicroseconds(60);
  while ((elapsed = micros() - start) < durationUs) {
    uint8_t state = PINB & targetMask;
    if (state != bus && !dip) { dip = elapsed; badPins = state; }
    if (dip || n >= count || elapsed < next) continue;
    times[n] = elapsed;
    uint8_t saved = SREG;
    noInterrupts();
    SWD_init();
    SWD_Idle(10);
    SWD_ReadSWDID(ids[n]);
    // Float only D11 and D12. D10 remains an output at zero.
    DDRB &= ~bus;
    PORTB &= ~bus;
    SREG = saved;
    ++n;
    if (n < count) {
      next = longTest ? (n == 30 ? 29999000UL : n * 1000000UL) : at[n];
    }
    delayMicroseconds(12);
  }
  releaseTarget();
  const uint32_t duration = micros()-start;
  for (uint8_t i=0; i<n; ++i) {
    uart_puts("AT "); hexTime(times[i]); uart_puts(" SWDID ");
    for (uint8_t j=0; j<4; ++j) hexByte((uint8_t)ids[i][j]);
    uart_putc('\n');
  }
  if (dip) {
    uart_puts("CHANGE "); hexTime(dip); uart_puts(" INPUT="); hexByte(badPins);
    uart_putc('\n');
  }
  uart_puts("RELEASED "); hexTime(duration); uart_putc('\n');
}

static void probeCommand(const char *cmd) {
  if (!strcmp(cmd, "TC1-HOLD5")) { timedHold(false); return; }
  if (!strcmp(cmd, "TC1-HOLD30")) { timedHold(true); return; }
  if (!strcmp(cmd, "STATUS")) {
    uart_puts("TC1UNO/1 DIAG CLK11 DAT12 RST10 DDR=");
    hexByte(DDRB & targetMask);
    uart_puts(" PULL=");
    hexByte(PORTB & targetMask);
    uart_puts(" INPUT=");
    hexByte(PINB & targetMask);
    uart_putc('\n');
    return;
  }
  bool id = !strcmp(cmd, "TC1-ID");
  bool idReset = !strcmp(cmd, "TC1-ID-RESET");
  bool pulse = !strcmp(cmd, "TC1-RESET");
  if (!(id || idReset || pulse)) {
    uart_puts("NO COMMAND\n");
    return;
  }
  if (pulse) {
    if (!(PINB & _BV(PB2))) {
      uart_puts("RESET LOW\n");
      return;
    }
    resetLow();
    delay(5);
    releaseTarget();
    uart_puts("RESET RELEASED\n");
    return;
  }
  if (!idleHigh()) {
    uart_puts("NOT IDLE\n");
    return;
  }
  if (idReset) {
    resetLow();
    delayMicroseconds(60);
    if ((PINB & targetMask) != (SWDIF_CLK | SWDIF_DAT)) {
      releaseTarget();
      uart_puts("RESET CHECK FAILED\n");
      return;
    }
  }
  char reply[4];
  uint8_t saved = SREG;
  noInterrupts();
  SWD_init();
  SWD_Idle(10);
  SWD_ReadSWDID(reply);  // the only command transmitted in DIAG, no SWD_exit()
  releaseTarget();
  SREG = saved;
  uart_puts("SWDID ");
  for (uint8_t i = 0; i < 4; ++i) hexByte((uint8_t)reply[i]);
  uart_putc('\n');
}

static void probeLoop() {
  static char buf[22];
  static uint8_t used = 0;
  static bool drop = false;
  if (!uart_available()) return;
  uint8_t c = rx_buf[rx_tail++];
  if (c == '\r' || c == '\n') {
    if (!drop && used) {
      buf[used] = 0;
      probeCommand(buf);
    }
    drop = false;
    used = 0;
  } else if (c < 32 || c > 126 || used >= sizeof(buf)-1) {
    drop = true;
  } else if (!drop) {
    buf[used++] = c;
  }
}
