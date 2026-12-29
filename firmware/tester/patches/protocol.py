# SPDX-License-Identifier: EUPL-1.2
# LabBoard-TC1 modifications, 2026-12-29
"""Only applied to the verified temporary v0.2 source copy."""
from pathlib import Path

def once(source,old,new):
    if source.count(old)!=1:
        raise ValueError(f"Unklarer Einstieg {old!r}")
    return source.replace(old,new)

def adapt(rel,s,out):
    if rel=='config_328.h':
        s=once(s,b'#define FONT_10X16_HF                 /* 10x16 font */',b'#define FONT_8x16_ALT_HF')
        s=once(s,b'#define TC1_FONT_W     10',b'#define TC1_FONT_W     8')
    if rel!='main.c':
        return s
    (out/'tc1_frame.h').write_bytes(Path(__file__).with_name('tc1_frame.h').read_bytes())
    s=once(s,b'#include "colors.h"',b'#include "colors.h"\n#include "tc1_frame.h"\n')
    s=once(s,b'/* call output function based on component type */',b'lbBegin();')
    # Stay outside UI_SERIAL_COPY. Emit only one record per completed probe.
    pos=s.index(b'#ifdef UI_SERIAL_COPY',s.index(b'lbBegin();'))
    s=s[:pos]+b'lbSend();\n  '+s[pos:]
    for expr,fields in [
        ('TC1_ShowResistor(R1, R2, Pin, IsL);','lbResistor(R1,R2,Pin,IsL);'),
        ('TC1_ShowCapacitor(MaxCap, TC1_ESR);','lbCap(MaxCap,TC1_ESR);'),
        ('Display_Value2(Semi.F_1);','lb.x = Semi.F_1; lb.sx = 0;'),
        ("Display_Value(V_BE, -3, 'V');",'lb.y = V_BE; lb.sy = -3;'),
        ("Display_SignedValue(Semi.U_2, -3, 'V');",'lb.x = Semi.U_2; lb.sx = -3;'),
        ("Display_SignedValue(Semi.U_3, -3, 'V');",'lb.x = Semi.U_3; lb.sx = -3;'),
        ('Display_Value(Semi.U_1, -2, LCD_CHAR_OMEGA);','lb.y = Semi.U_1; lb.sy = -2;')]:
        s=once(s,expr.encode(),('{ '+fields+' '+expr+' }').encode())
    needle=b"Display_Value(Semi.U_1, -3, 'V');"
    if s.count(needle)!=2:
        raise ValueError("Vgt/Vz")
    return s.replace(needle,b'{ lb.x = Semi.U_1; lb.sx = -3; '+needle+b' }')
