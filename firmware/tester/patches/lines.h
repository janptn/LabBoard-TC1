/* SPDX-License-Identifier: EUPL-1.2 */
/* LabBoard-TC1 modifications, 2026-12-29 */
void LCD_ClearLine(uint8_t line) {
  uint8_t col = 1;
  wdt_reset();
  if (!line) { line = UI.CharPos_Y; col = UI.CharPos_X; }
  if (!line || line > LCD_CHAR_Y || col > LCD_CHAR_X) return;
  uint8_t i = line-1;
  if (!rightUsed[i]) return;
  LCD_CharPos(col,line);
  if (X_Start < leftUsed[i]) X_Start = leftUsed[i];
  if (X_Start > rightUsed[i]) return;
  X_End = rightUsed[i];
  Y_End = Y_Start + FONT_SIZE_Y - 1;
  LCD_AddressWindow();
  colorRun(line == 1 ? COLOR_YELLOW : COLOR_BACKGROUND, (X_End-X_Start+1)*16);
  if (X_Start == leftUsed[i]) {
    leftUsed[i] = 255;
    rightUsed[i] = 0;
  } else {
    rightUsed[i] = X_Start - 1;
  }
}

void LCD_Char(unsigned char Char);
static void clearRows(uint8_t limit) {
  uint8_t title = rightUsed[0];
  for (uint8_t line = 1; line <= limit; ++line) LCD_ClearLine(line);
  if (title) {
    uint16_t saved = UI.PenColor;
    UI.PenColor = COLOR_BLACK;
    LCD_CharPos(((LCD_CHAR_X-8)/2)+1,1);
    LCD_Char('M'); LCD_Char('-'); LCD_Char('T'); LCD_Char('e');
    LCD_Char('s'); LCD_Char('t'); LCD_Char('e'); LCD_Char('r');
    UI.PenColor = saved;
    leftUsed[0]=255;
    rightUsed[0]=0;
  }
  LCD_CharPos(1,2);
}
void LCD_Clear(void) { clearRows(8); }
void lbKeepSocket(void) { clearRows(lbSocket ? 4 : 8); }
