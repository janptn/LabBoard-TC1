/* SPDX-License-Identifier: EUPL-1.2 */
/* LabBoard-TC1 modifications, 2026-12-29 */
/* Local extension for CompuKit v0.2, included in main.c.
   All pin numbers are converted from zero based probe indices.
   A missing exponent (127) is different from a measurement of zero. */
#include <stdint.h>
#include <string.h>
#pragma pack(push,1)
typedef struct {
    uint8_t t, c, version, seq, kind, flags, a, b, cpin;
    int32_t x;
    int8_t sx;
    int32_t y;
    int8_t sy;
    uint8_t crc;
} TC1Frame;
#pragma pack(pop)
#ifdef __cplusplus
static_assert(sizeof(TC1Frame) == 20, "Frame format");
#else
_Static_assert(sizeof(TC1Frame) == 20, "Frame format");
#endif
static TC1Frame lb;
static uint8_t lbSeq;

static void lbBegin(void) {
    memset(&lb, 0, sizeof lb);
    lb.t = 0x54; lb.c = 0x43; lb.version = 1; lb.seq = ++lbSeq;
    lb.kind = Check.Found;
    lb.sx = lb.sy = 127;
    if (lb.kind >= COMP_BJT && lb.kind <= COMP_THYRISTOR) {
        lb.a = 1 + Semi.A; lb.b = 1 + Semi.B; lb.cpin = 1 + Semi.C;
        lb.flags = Check.Type;
    } else if (lb.kind == COMP_DIODE) {
        lb.flags = Check.Diodes;
        lb.a = 1 + Diodes[0].A; lb.b = 1 + Diodes[0].C;
        lb.x = Diodes[0].V_f; lb.sx = -3;
    } else if (lb.kind == COMP_ERROR) {
        lb.flags = Check.Type;
    }
}

static void lbResistor(const Resistor_Type *r, const Resistor_Type *second, uint8_t common, uint8_t coil) {
    lb.x = r->Value; lb.sx = r->Scale;
    if (second) {
        lb.a = 1 + (r->A == common ? r->B : r->A);
        lb.b = 1 + common;
        lb.cpin = 1 + (second->A == common ? second->B : second->A);
        lb.y = second->Value; lb.sy = second->Scale;
    } else {
        lb.a = 1 + (r->A < r->B ? r->A : r->B);
        lb.b = 1 + (r->A < r->B ? r->B : r->A);
        if (coil) {
            lb.kind = COMP_INDUCTOR;
            lb.y = Inductor.Value; lb.sy = Inductor.Scale;
        }
    }
}

static void lbCap(const Capacitor_Type *cap, uint16_t esr) {
    lb.a = 1 + cap->A; lb.b = 1 + cap->B;
    lb.x = cap->Value; lb.sx = cap->Scale;
    if (esr != UINT16_MAX) { lb.y = esr; lb.sy = -2; }
}

static void lbSend(void) {
    uint8_t *p = (uint8_t *)&lb;
    uint8_t crc = 0;
    for (uint8_t i = 0; i < 19; ++i) {
        crc ^= p[i];
        for (uint8_t j = 0; j < 8; ++j) {
            crc = (crc << 1) ^ ((crc & 0x80) ? 7 : 0);
        }
    }
    lb.crc = crc;
    for (uint8_t i = 0; i < sizeof lb; ++i) {
        /* Bound the time with interrupts disabled to one UART character. */
        #ifdef __AVR__
        uint8_t saved = SREG;
        __asm__ __volatile__("cli" ::: "memory");
        #endif
        Serial_WriteByte(p[i]);
        #ifdef __AVR__
        SREG = saved;
        #endif
    }
}
