// "Eclisse": l'anello con il diamante del logo NeferOS visto come un'eclissi totale.
// Uso: eclisse <uscita.ppm> <L> <A> <campioni> <notte|perla> [cx cy raggio]
// Centro e raggio sono scelti per la schermata di accesso: data e ora stanno sopra il disco,
// foto, nome e password dentro.
#include "nefer.h"
#include <omp.h>

static float filamenti(float th, float d, float seme) {
    // raggi lunghi e continui: la direzione comanda, la distanza li piega appena
    float c = cosf(th), s = sinf(th), k = .16f * d;
    float a = gn(c * 3.4f + seme + k, s * 3.4f - seme - k * .6f);
    float b = gn(c * 8.5f + seme * 2 - k, s * 8.5f - seme * 3 + k * .8f);
    float e = gn(c * 21.f + seme * 5 + k * 1.4f, s * 21.f + seme - k);
    float g = gn(c * 52.f - seme * 3 + k * 1.8f, s * 52.f + seme * 7 + k);
    return .50f * a + .34f * b + .22f * e + .10f * g;
}

int main(int n, char **a) {
    const char *out = a[1]; int W = atoi(a[2]), H = atoi(a[3]), N = atoi(a[4]); int perla = !strcmp(a[5], "perla");
    float cx = n > 6 ? atof(a[6]) : .5f, cy = n > 7 ? atof(a[7]) : .512f, R = n > 8 ? atof(a[8]) : .197f;
    float *img = malloc(sizeof(float) * W * H * 3);
    const float PH = -50.f * M_PI / 180.f; // dove brilla il diamante
#pragma omp parallel for schedule(dynamic, 8)
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) {
            v3 tot = V(0, 0, 0);
            for (int k = 0; k < N; k++) {
                float jx = N == 1 ? .5f : fmodf(.5f + k * .7548777f, 1.f), jy = N == 1 ? .5f : fmodf(.5f + k * .5698403f, 1.f);
                float px = (x + jx - cx * W) / H, py = (y + jy - cy * H) / H;
                float r = sqrtf(px * px + py * py), th = atan2f(py, px), d = (r - R) / R;
                float dx = px - R * cosf(PH), dy = py - R * sinf(PH), dd = sqrtf(dx * dx + dy * dy);
                float da = th - PH; if (da > M_PI) da -= 2 * M_PI; if (da < -M_PI) da += 2 * M_PI;
                float vicino = expf(-da * da / .55f);
                v3 c;
                if (!perla) {
                    // spazio: lapislazzuli profondo con polvere appena visibile
                    float neb = .5f + .5f * fbm(px * 1.7f + 3.1f, py * 1.9f - 1.3f, 5);
                    v3 bg = mix(hex(0x01030A), hex(0x0A1B4C), expf(-powf(r / .80f, 1.6f)) * (.55f + .75f * neb));
                    bg = add(bg, mul(hex(0x1A1A52), .20f * smooth(.42f, .85f, neb) * expf(-r * 1.1f)));
                    c = bg;
                    float sx = (px + 5) * 330.f, sy = (py + 5) * 330.f; int ix = (int)sx, iy = (int)sy; float q = rnd2(ix, iy);
                    if (q > .9945f && d > .10f) {
                        float ox = .3f + .4f * rnd2(ix + 7, iy), oy = .3f + .4f * rnd2(ix, iy + 9), fx = sx - ix - ox, fy = sy - iy - oy, m = powf(rnd2(ix + 3, iy + 5), 6.f);
                        c = add(c, mul(mix(V(.75f, .86f, 1.f), V(1.f, .88f, .7f), rnd2(ix + 1, iy + 2)), expf(-(fx * fx + fy * fy) * 60.f) * (.10f + 1.6f * m) * smooth(.1f, .8f, d)));
                    }
                    if (d > -.02f) {
                        float dp = d < 0 ? 0 : d;
                        float forma = 1 + .42f * cosf(2 * (th - .42f)) + .20f * cosf(3 * th + 1.1f) + .10f * cosf(5 * th - .6f);
                        float f = filamenti(th, dp, 4.3f), rag = clampf(1 + 1.9f * f * smooth(0, .16f, dp), .10f, 2.4f);
                        float dn = dp / forma;
                        float i1 = 1.55f * expf(-dn * 24.f), i2 = .40f * expf(-dn * 6.2f) * rag, i3 = .115f * expf(-dn * 2.15f) * rag * rag, i4 = .034f * expf(-dn * .80f) * (.6f + .4f * rag);
                        float bordo = smooth(-.004f, .004f, d);
                        v3 cor = mul(hex(0xFFF0D8), i1);
                        cor = add(cor, mul(hex(0xFFE0B0), i2));
                        cor = add(cor, mul(hex(0xB9C4EE), i3));
                        cor = add(cor, mul(hex(0x3F66E6), i3 * .75f + i4));
                        c = add(c, mul(cor, bordo));
                    }
                    // disco: quasi nero, con un filo di luce cinerea
                    float disco = 1 - smooth(-.0045f, .0025f, d);
                    v3 luna = mix(hex(0x02040B), hex(0x081330), .55f * smooth(.2f, 1.f, r / R) + .12f * gn(px * 14, py * 14));
                    c = mix(c, luna, disco);
                    // cromosfera e luce che filtra vicino al diamante
                    float anello = expf(-d * d / (2 * .0052f * .0052f));
                    c = add(c, mul(hex(0xFFC27A), anello * (.75f + 3.6f * vicino)));
                    c = add(c, mul(hex(0xFFD9A0), .20f * vicino * expf(-fabsf(d) * 22.f)));
                    // il diamante: isofote a rombo (norma L1), come il simbolo
                    float l1 = fabsf(dx) + fabsf(dy);
                    float g = 60.f * expf(-powf(l1 / .0098f, 1.7f)) + 2.4f * expf(-l1 / .0165f) + .15f * expf(-l1 / .050f) + .022f * expf(-dd / .20f);
                    float rx = expf(-fabsf(dy) / .00125f) * expf(-fabsf(dx) / .044f), ry = expf(-fabsf(dx) / .00125f) * expf(-fabsf(dy) / .040f);
                    c = add(c, mul(hex(0xFFEFD2), g + 2.4f * (rx + ry)));
                } else {
                    // versione chiara: porcellana, oro e un'ombra leggera
                    float neb = .5f + .5f * fbm(px * 1.1f - 2.f, py * 1.3f + 4.f, 4);
                    v3 bg = mix(hex(0xEFF3F7), hex(0xF8F1E6), smooth(-.55f, .55f, px * .55f + py + .22f * (neb - .5f)));
                    bg = mix(bg, hex(0xD6E3F1), .55f * smooth(.1f, 1.05f, -px * .6f - py * .9f + .2f * neb));
                    c = bg;
                    float dp = d < 0 ? 0 : d;
                    float forma = 1 + .42f * cosf(2 * (th - .42f)) + .20f * cosf(3 * th + 1.1f), f = filamenti(th, dp, 4.3f);
                    float al = clampf((.62f * expf(-dp / forma * 5.2f) + .26f * expf(-dp / forma * 1.7f)) * clampf(1 + .9f * f * smooth(0, .3f, dp), .3f, 1.9f), 0, 1);
                    if (d > -.01f) c = mix(c, hex(0xF3CB8C), al * .82f);
                    float sx = px - .010f, sy = py - .020f, rs = sqrtf(sx * sx + sy * sy);
                    float om = expf(-powf(fmaxf(rs - R, 0) / .055f, 1.f)) * .20f;
                    if (d > 0) c = mix(c, hex(0x8D7B78), om);
                    float disco = 1 - smooth(-.0045f, .0025f, d);
                    float lx = -px * .55f - py * .83f; // luce dall'alto a sinistra
                    v3 porc = mix(hex(0xE3E8F0), hex(0xFFFFFF), smooth(-.8f, .9f, lx / R));
                    porc = mix(porc, hex(0xC6D2E4), .50f * powf(clampf(r / R, 0, 1), 9.f));
                    c = mix(c, porc, disco);
                    float t = clampf(1 - fabsf(d) / .030f, 0, 1), an = smooth(0, .22f, t);
                    float met = .5f + .5f * cosf(2 * (th + 2.2f)) * .75f + .25f * sinf((d / .030f) * 2.2f);
                    v3 oro = mix(hex(0xA8741F), hex(0xFFE6A8), clampf(met, 0, 1));
                    c = mix(c, oro, an);
                    float l1 = fabsf(dx) + fabsf(dy);
                    float g = 14.f * expf(-powf(l1 / .013f, 1.8f)) + 1.1f * expf(-l1 / .022f) + .16f * expf(-l1 / .07f);
                    float rx = expf(-fabsf(dy) / .0014f) * expf(-fabsf(dx) / .05f), ry = expf(-fabsf(dx) / .0014f) * expf(-fabsf(dy) / .05f);
                    c = add(c, mul(hex(0xFFF6E2), g + 1.1f * (rx + ry)));
                    c = mul(c, .80f);
                }
                float m = fmaxf(c.x, fmaxf(c.y, c.z)); if (m > 8) c = mul(c, 8 / m);
                tot = add(tot, c);
            }
            tot = mul(tot, 1.f / N);
            float *q = img + (y * W + x) * 3;
            if (perla) { q[0] = 1 - expf(-tot.x * 2.35f); q[1] = 1 - expf(-tot.y * 2.35f); q[2] = 1 - expf(-tot.z * 2.35f); }
            else { q[0] = film(tot.x * .95f); q[1] = film(tot.y * .95f); q[2] = film(tot.z * .95f); }
        }
    salva(out, img, W, H);
    return 0;
}
