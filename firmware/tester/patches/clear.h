/* SPDX-License-Identifier: EUPL-1.2 */
/* LabBoard-TC1 modifications, 2026-12-29 */
/* TC1 v0.2 only: track the painted part of each 16-pixel strip.
   Start/end coordinates include the controller's RAM offsets. */
#if LCD_CHAR_Y != 8 || FONT_SIZE_Y != 16 || LCD_PIXELS_X != 160 || LCD_SHIFT_X != 1 || LCD_SHIFT_Y != 2
#error Check LCD geometry before changing the TC1 driver
#endif
static uint8_t leftUsed[8], rightUsed[8];
uint8_t lbSocket;

static void trackWindow(void) {
  uint8_t y = (Y_Start - LCD_SHIFT_Y) >> 4;
  if (Y_End >= LCD_SHIFT_Y + 64) lbSocket = 0;
  while (y < 8 && LCD_SHIFT_Y + 16 * y <= Y_End) {
    if (X_Start < leftUsed[y]) leftUsed[y] = X_Start;
    if (X_End > rightUsed[y]) rightUsed[y] = X_End;
    ++y;
  }
}

/* Keep the stock display bus routines for this board. */
static void colorRun(uint16_t color, uint16_t pixels) {
  LCD_Cmd(CMD_MEM_WRITE);
  while (pixels--) LCD_Data2(color);
}
