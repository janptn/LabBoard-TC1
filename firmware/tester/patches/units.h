/* SPDX-License-Identifier: EUPL-1.2 */
/* LabBoard-TC1 modifications, 2026-12-29 */
/* Top row has two independent selectors. 0..3 = C, 4..7 = R.
   Only their presentation changes. Never touch the calibration pages. */
#include <stdlib.h>
#include <string.h>
#include <avr/wdt.h>
static uint8_t showHeld;
static void unitName(uint8_t unit) {
  static const uint8_t prefix[] PROGMEM = {0,'n',LCD_CHAR_MICRO,'p',0,0,'k','M'};
  if (!(unit&3)) {
    LCD_Char('A'); LCD_Char('u'); LCD_Char('t'); LCD_Char('o');
  } else {
    uint8_t p=pgm_read_byte(prefix+unit);
    if (p) LCD_Char(p);
    LCD_Char(unit<4 ? 'F' : LCD_CHAR_OMEGA);
  }
}

static void formatValue(uint32_t value, int8_t exponent, uint8_t unit) {
  static const int8_t shift[] PROGMEM = {0,9,6,12,0,0,-3,-6};
  uint8_t symbol=unit<4 ? 'F' : LCD_CHAR_OMEGA;
  if (!(unit&3)) {
    /* Keep TC1_ValueR's regular auto scaling for resistors. */
    if (unit==4 && value>=1000 && ((exponent+15)%3)==0) {
      value = value / 10 + (value % 10 >= 5);
      ++exponent;
    }
    Display_Value(value,exponent,symbol);
    return;
  }
  char digits[6];
  uint8_t round = 0;
  while (value >= 10000UL) {
    round = (value % 10 >= 5);
    value /= 10;
    ++exponent;
  }
  utoa((uint16_t)value+round,digits,10);
  uint8_t len = strlen(digits);
  int8_t point = len + exponent + (int8_t)pgm_read_byte(shift+unit);
  if (!value) point = 1;
  if (point > 15 || point < -9) { Display_Value(value,exponent,symbol); return; }
  while (len > 1 && digits[len-1] == '0') --len;
  if (point <= 0) LCD_Char('0');
  for (int8_t i = point < 0 ? point : 0; i < (int8_t)len || i < point; ++i) {
    if (i == point) LCD_Char('.');
    LCD_Char(i < 0 || i >= (int8_t)len ? '0' : digits[i]);
  }
  unitName(unit);
}
void lbCapacity(uint32_t value,int8_t exponent) {
  formatValue(value,exponent,lbUnit[0]);
}

uint8_t lbResume(void) {
  if (!showHeld) return 0;
  showHeld=0;
  if (lbLastCap) TC1_ShowCapacitor(lbLastCap,lbLastESR);
  else TC1_ShowResistor(lastR1,lastR2,lastPin,lastIsL);
  TC1_PutsP(16,2,(const unsigned char *)PSTR("HOLD"));
  return 1;
}

static void pointer(uint8_t menu, uint8_t index, uint8_t c) {
  if (menu) LCD_CharPos(index==1 ? 11 : 1, index ? 1+index : 2);
  else LCD_CharPos(1,2+index);
  LCD_Char(c);
}

static uint8_t pick(uint8_t mode) {
  uint8_t menu = mode==2;
  uint8_t index=0;
  LCD_Clear();
  if (menu) {
    const unsigned char *items[] = {TxtMenu1, TxtMenu2, TxtMenu3, TxtMenu4, TxtMenu5, TxtMenu6};
    UI.PenColor=COLOR_CYAN;
    for (uint8_t i=0; i<2; ++i) {
      LCD_CharPos(i ? 12 : 2,2);
      LCD_Char(i ? 'R' : 'C'); LCD_Char(':'); LCD_Char(' ');
      unitName(lbUnit[i]);
    }
    UI.PenColor=COLOR_WHITE;
    for (uint8_t i=0; i<6; ++i) TC1_PutsP(2,i+3,items[i]);
  } else {
    index=lbUnit[mode]&3;
    UI.PenColor=COLOR_WHITE;
    for (uint8_t i=0;i<4;++i) {
      uint8_t unit=4*mode+i;
      LCD_CharPos(3,2+i);
      if (i && !mode && lbLastCap) formatValue(lbLastCap->Value,lbLastCap->Scale,unit);
      else if (i && mode && lastR1) formatValue(lastR1->Value,lastR1->Scale,unit);
      else unitName(unit);
    }
    TC1_PutsP(4,7,TxtHint1);
  }
  UI.PenColor=COLOR_YELLOW;
  for (;;) {
    pointer(menu,index,'>');
    uint8_t key;
    do { key=TestKey(0, CHECK_BAT); } while (key!=KEY_SHORT && key!=KEY_LONG);
    if (key==KEY_LONG) {
      while (!(BUTTON_PIN & (1 << TEST_BUTTON))) { wdt_reset(); MilliSleep(10); }
      return index;
    }
    pointer(menu,index,' ');
    if (++index==(menu ? 8 : 4)) index=0;
  }
}
uint8_t TC1_MainMenu(void) {
  uint16_t pen=UI.PenColor;
  uint8_t item=pick(2);
  if (item<2) {
    lbUnit[item]=4*item+pick(item);
    showHeld=(lbLastCap || lastR1);
    item=7;
  }
  UI.PenColor=pen;
  LCD_Clear();
  return item-2;
}
