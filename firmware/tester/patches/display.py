# SPDX-License-Identifier: EUPL-1.2
# LabBoard-TC1 modifications, 2026-12-29
"""Display and menu changes applied after the measurement protocol patch."""
from pathlib import Path
from .protocol import once

def include(name):
    return Path(__file__).with_name(name).read_text(encoding="ascii")

def optimize(rel,raw):
    if rel not in {'ST7735.c','tc1_ui.c','main.c','user.c','tools_misc.c','IR_RX.c','config.h'}:
        return raw
    s=raw.decode('latin1').replace('\r','')
    def edit(a,b):
        nonlocal s
        s=once(s,a,b)
    def section(a,b,body):
        nonlocal s
        i=s.index(a)
        j=s.index(b,i)
        s=s[:i]+body+'\n'+s[j:]

    if rel=='config.h':
        edit('//#define UI_TEST_PAGEMODE','#define UI_TEST_PAGEMODE')
    elif rel=='ST7735.c':
        section('void LCD_ClearLine(uint8_t Line)','void LCD_Init(void)',include('lines.h'))
        section('  /* mark text line as used */','  /* horizontal position (column) */','')
        window='void LCD_AddressWindow(void)\n{'
        edit(window,include('clear.h')+'\n'+window+'\n  trackWindow();')
        for d in 'XY':
            edit(d+'_Start = 0;',f'{d}_Start = LCD_SHIFT_{d};')
            edit(f'{d}_End = LCD_PIXELS_{d} - 1;',f'{d}_End = LCD_PIXELS_{d} + LCD_SHIFT_{d} - 1;')
            edit(f'{d}_Start = {d.lower()} + (',f'{d}_Start = LCD_SHIFT_{d} + {d.lower()} + (')
        edit('LineFlags = 0xffff;', '''for(uint8_t row=0; row<8; ++row) {
    leftUsed[row]=LCD_SHIFT_X; rightUsed[row]=LCD_SHIFT_X+LCD_PIXELS_X-1;
  }''')
        section('void LCD_Box(uint16_t Color)\n{','\n}', '''void LCD_Box(uint16_t Color)
{
  LCD_AddressWindow();
  colorRun(Color,(X_End-X_Start+1)*(Y_End-Y_Start+1));''')
        edit('if (UI.CharPos_X > LCD_CHAR_X) return;\n\n  /* get font index number from lookup table */', '''if (!UI.CharPos_X || UI.CharPos_X > LCD_CHAR_X ||
      !UI.CharPos_Y || UI.CharPos_Y > LCD_CHAR_Y) return;
  if (lbLive && lbRow[UI.CharPos_X-1] == Char) { ++UI.CharPos_X; return; }
  if (lbLive) lbRow[UI.CharPos_X-1] = Char;''')
        edit('void LCD_Char(unsigned char Char)\n{','''uint8_t lbLive, lbRow[LCD_CHAR_X];
void LCD_Char(unsigned char Char)
{''')
    elif rel=='tc1_ui.c':
        edit('X_Start = x0; X_End = x1; Y_Start = y0; Y_End = y1;',
             'X_Start = x0+LCD_OFFSET_Y; X_End = x1+LCD_OFFSET_Y; Y_Start = y0+LCD_OFFSET_X; Y_End = y1+LCD_OFFSET_X;')
        edit('void TC1_DrawZIF(void)\n{','extern uint8_t lbSocket;\nvoid TC1_DrawZIF(void)\n{\n  if (lbSocket) return;')
        edit('TC1_Rect(27, 92, 134, 98, COLOR_BLACK);','TC1_Rect(27, 92, 134, 98, COLOR_BLACK);\n  lbSocket = 1;')
        for a,b in [('4, 2, TxtTesting','6, 2, TxtTesting'),('3, 2, TxtNo1','6, 2, TxtNo1'),
                    ('1, 3, TxtNo2','5, 3, TxtNo2'),('LCD_CharPos(8, 4);','LCD_CharPos(10, 4);')]:
            edit(a,b)
        section('/*\n *  large main menu:', '/* IR activity lamp',include('units.h'))
        edit('void TC1_ShowCapacitor(Capacitor_Type *Cap, uint16_t ESR)\n{',
             '''void lbCapacity(uint32_t, int8_t);
Capacitor_Type *lbLastCap;
static uint16_t lbLastESR;
void TC1_ShowCapacitor(Capacitor_Type *Cap, uint16_t ESR)
{
  lbLastCap=Cap; lbLastESR=ESR;
  LCD_Clear();''')
        edit('TC1_BigStrP(TxtIR,','lbLastCap = NULL;\n  TC1_BigStrP(TxtIR,')
        edit('uint8_t Pin, uint8_t IsL)\n{','uint8_t Pin, uint8_t IsL)\n{\n  LCD_Clear();')
        edit("Display_Value(Cap->Value, Cap->Scale, 'F');","lbCapacity(Cap->Value, Cap->Scale);")
        edit('TC1_PutsP(1, 8, TxtZenerHint);','TC1_PutsP(8, 2, TxtZenerHint);')
        edit('TC1_PutsP(1, 2, TxtESRTitle);','TC1_PutsP(1, 2, (const unsigned char *)PSTR("ESR"));')
    elif rel=='tools_misc.c':
        edit('TC1_ShowZenerHead();','''TC1_ShowZenerHead();
  extern uint8_t lbLive, lbRow[20];
  for (uint8_t i=0; i<20; ++i) lbRow[i]=' ';''')
        section('/* display voltage */\n    #ifdef LCD_ST7735\n    LCD_ClearLine(4);', 'if (Test == KEY_TWICE)', '''lbLive = 1;
    LCD_CharPos(2, 4);
    LCD_Char('U'); LCD_Char('z'); LCD_Char('=');
    #ifndef ZENER_DIVIDER_CUSTOM
    Display_Value(U1, -2, 'V');
    #else
    Display_Value(U1, -3, 'V');
    #endif
    while (UI.CharPos_X <= 20 && lbRow[UI.CharPos_X-1] != ' ') LCD_Char(' ');
    lbLive = 0;
    Test = TestKey(1000, CHECK_KEY_TWICE | CHECK_BAT);''')
        edit('#define ESR_RESULT_LINE()  { LCD_ClearLine(7); LCD_CharPos(1, 7); }',
             '#define ESR_RESULT_LINE()  { LCD_ClearLine(7); LCD_ClearLine(8); LCD_CharPos(1, 7); }')
        edit("Display_Value(Cap->Value, Cap->Scale, 'F');\n\n        /* show ESR */\n        Display_Space();",
             """extern void lbCapacity(uint32_t, int8_t);
        lbCapacity(Cap->Value, Cap->Scale);
        LCD_CharPos(1,8);
        LCD_Char('E'); LCD_Char('S'); LCD_Char('R'); LCD_Char('=');""")
        start=s.index('void ESR_Tool(void)')
        s=s[:start]+s[start:].replace('TestKey(0, CURSOR_BLINK | CHECK_KEY_TWICE | CHECK_BAT)','TestKey(0, CHECK_KEY_TWICE | CHECK_BAT)',1)
    elif rel=='IR_RX.c':
        edit('uint16_t lamp = 0;', 'uint8_t prevProto=0; uint16_t prevUser=0, prevData=0;\n  uint16_t lamp = 0;')
        edit('TC1_ShowIR(proto, user, data);','''if (prevProto != proto || prevUser != user || prevData != data) {
            TC1_ShowIR(proto, user, data);
            prevProto=proto; prevUser=user; prevData=data;
            TC1_ShowIRActivity(1);
          }''')
    elif rel=='user.c':
        edit('if (SelfAdjustment()) ManageAdjustmentStorage(STORAGE_SAVE, 1);','''Adjust_Type previous = NV;
    if (SelfAdjustment()) ManageAdjustmentStorage(STORAGE_SAVE, 1);
    else NV = previous;''')
    elif rel=='main.c':
        edit('int main(void)','extern void lbKeepSocket(void);\nextern uint8_t lbResume(void);\nextern Capacitor_Type *lbLastCap;\nint main(void)')
        edit('LCD_Clear();                          /* clear LCD */','lbLastCap=NULL;\n  lbKeepSocket();')
        edit('goto cycle_start;              /* TC1: start a new test right away */','if (lbResume()) goto cycle_control;\n    goto cycle_start;')
        edit('LCD_Clear();                     /* clear LCD */','''if (Check.Found == COMP_NONE) lbKeepSocket();
  else if (Check.Found != COMP_CAPACITOR && Check.Found != COMP_RESISTOR) LCD_Clear();''')
        edit('TestKey(10000, CURSOR_NONE);','TestKey(1500, CURSOR_NONE);')
        edit('MilliSleep(10000);                       /* keep it visible for 10s */','MilliSleep(600);')
    if rel=='tc1_ui.c':
        section('static void TC1_ValueR(uint32_t Value, int8_t Scale)', '/* one 24x24 pin block', '''static uint8_t lbUnit[2] = {0,4};
static Resistor_Type *lastR1, *lastR2;
static uint8_t lastPin, lastIsL;
static void formatValue(uint32_t, int8_t, uint8_t);
static void TC1_ValueR(uint32_t v,int8_t s) { formatValue(v,s,lbUnit[1]); }
void lbForgetR(void) { lastR1 = NULL; }
''')
        edit('uint8_t Pin, uint8_t IsL)\n{\n  LCD_Clear();','''uint8_t Pin, uint8_t IsL)
{
  lastR1=R1; lastR2=R2; lastPin=Pin; lastIsL=IsL;
  LCD_Clear();''')
        edit('lbLastCap = NULL;', 'lbLastCap = NULL; lbForgetR();')
    if rel=='main.c':
        edit('TC1_BigText(Bye_str, COLOR_TITLE, 0);','TC1_TextCentered(Bye_str, NULL, 40, 4, COLOR_TITLE);')
        edit('lbLastCap=NULL;', 'extern void lbForgetR(void);\n  lbLastCap=NULL; lbForgetR();')
    if rel=='ST7735.c':
        # Margin for cold and warm starts on the LGT core. Only the LCD
        # reset/recovery waits change, never ADC, service or UART timing.
        if s.count('LCD_STARTUP_DELAY(150);') != 2:
            raise ValueError("Unbekannte ST7735-Startsequenz")
        s=s.replace('LCD_STARTUP_DELAY(150);','LCD_STARTUP_DELAY(220);')
        edit('LCD_STARTUP_DELAY(120);','LCD_STARTUP_DELAY(220);')
    return s.encode('latin1')
