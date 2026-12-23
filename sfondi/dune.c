// "Dune": paesaggio di dune calcolato punto per punto. Uso: dune <uscita.ppm> <L> <A> <campioni> <notte|alba> [seme]
#include "nefer.h"
#include <omp.h>

typedef struct {
    v3 sole, colsole, amb1, amb2, sabbia, sabbia2;       // luce e materiale
    v3 c0, c1, c2, c25, c3, alone;                            // cielo: zenit, medio, basso, orizzonte, alone del sole
    float forza_alone, nebbia, espos, stelle;
} Scena;

static float SX = 0, SZ = 0; // spostamento del terreno

// una famiglia di dune: lato al vento dolce, cresta netta, lato in ombra ripido
static inline float onda(float x, float z, float fr, float dir, float warp, float seme) {
    float c = cosf(dir), s = sinf(dir), u = (x * c + z * s) * fr, v = (-x * s + z * c) * fr;
    float w = warp * gn(u * .45f + seme, v * .42f - seme) + warp * .30f * gn(u * 1.1f - seme * 2, v * .95f + seme);
    float p = u + w, i = floorf(p), f = p - i;
    float a = .62f + .55f * gn(i * 3.71f + seme * 5, v * .55f + i * .37f) + .16f * gn(i * 1.9f, v * 1.4f);
    a = clampf(a, .06f, 1.25f);
    const float C = .70f;
    float h;
    if (f < C) { float t = f / C; h = powf(t, 1.35f) * (1.f + .30f * (1 - t)); }
    else { float t = (f - C) / (1 - C); h = powf(1 - t, 1.32f); }
    return a * h;
}

static inline float alt(float x, float z) {
    x += SX; z += SZ;
    float g = 15.f * onda(x, z, 1 / 150.f, .55f, 1.05f, 3.1f);
    float m = 10.f * onda(x, z, 1 / 92.f, .98f, .95f, 7.7f) + 2.0f;
    float h = smaxf(g, m, 2.2f);
    float grande = 9.f * gn(x / 420.f + 5.2f, z / 420.f - 1.7f);
    return h + grande;
}

static inline v3 normale(float x, float z, float e) {
    float hx = alt(x + e, z) - alt(x - e, z), hz = alt(x, z + e) - alt(x, z - e);
    return norm(V(-hx, 2 * e, -hz));
}

static v3 cielo(const Scena *S, v3 d) {
    float y = clampf(d.y, 0, 1);
    // colori sommati con decadimenti morbidi: nessuna fascia visibile nel cielo
    v3 c = S->c0;
    c = add(c, mul(sub(S->c1, S->c0), expf(-powf(y / .30f, 1.35f))));
    c = add(c, mul(sub(S->c2, S->c1), expf(-powf(y / .150f, 1.25f))));
    c = add(c, mul(sub(S->c25, S->c2), expf(-powf(y / .078f, 1.20f))));
    c = add(c, mul(sub(S->c3, S->c25), expf(-powf(y / .034f, 1.15f))));
    v3 sh = norm(V(S->sole.x, 0, S->sole.z)), dh = norm(V(d.x, 0, d.z));
    float az = clampf(dot(sh, dh), -1, 1);
    float g = expf(-y * 9.f) * powf(.5f + .5f * az, 7.f);
    c = add(c, mul(S->alone, g * S->forza_alone));
    if (S->stelle > 0 && d.y > .02f) {
        float sx = atan2f(d.x, d.z) * 420.f, sy = d.y * 460.f;
        int ix = (int)floorf(sx), iy = (int)floorf(sy);
        float r = rnd2(ix, iy);
        if (r > .9925f) {
            float ox = .3f + .4f * rnd2(ix + 77, iy), oy = .3f + .4f * rnd2(ix, iy + 99), fx = sx - ix - ox, fy = sy - iy - oy;
            float m = powf(rnd2(ix + 5, iy + 9), 5.f);
            float b = expf(-(fx * fx + fy * fy) * 85.f) * (.25f + 2.2f * m);
            c = add(c, mul(V(.85f, .92f, 1.f), b * S->stelle * smooth(.05f, .35f, d.y)));
        }
    }
    return c;
}

static v3 raggio(const Scena *S, v3 o, v3 d) {
    float t = 1.f, tp = t, maxt = 2600.f; int preso = 0;
    if (d.y < .06f)
        for (int i = 0; i < 420 && t < maxt; i++) {
            v3 p = add(o, mul(d, t));
            float dh = p.y - alt(p.x, p.z);
            if (dh < .0006f * t) { preso = 1; break; }
            if (p.y > 40 && d.y > 0) break;
            tp = t; t += clampf(dh * .62f, .02f + .0010f * t, 26.f + t * .02f);
        }
    if (!preso) return cielo(S, d);
    for (int i = 0; i < 9; i++) { float m = .5f * (tp + t); v3 p = add(o, mul(d, m)); if (p.y < alt(p.x, p.z)) t = m; else tp = m; }
    v3 p = add(o, mul(d, t));
    v3 n = normale(p.x, p.z, .05f + .0011f * t);
    // increspature del vento, solo vicino e appena accennate
    float vic = expf(-t / 34.f);
    if (vic > .03f) {
        float rx = p.x + SX, rz = p.z + SZ;
        float ph = (rx * .83f + rz * .55f) * 5.2f + 2.6f * gn(rx * .32f, rz * .32f) + 1.1f * gn(rx * .9f, rz * .9f);
        float k = .016f * vic * smooth(.80f, .97f, n.y);
        n = norm(add(n, V(k * .83f * cosf(ph), 0, k * .55f * cosf(ph))));
    }
    // ombra morbida
    float om = 1, st = .6f;
    v3 q0 = add(p, mul(n, .05f + .0006f * t));
    for (int i = 0; i < 70 && st < 420; i++) {
        v3 q = add(q0, mul(S->sole, st)); float dh = q.y - alt(q.x, q.z);
        if (dh < -.02f) { om = 0; break; }
        float o1 = 11.f * dh / st; if (o1 < om) om = o1;
        st += clampf(dh * .8f, .35f, 14.f);
        if (q.y > 34) break;
    }
    om = clampf(om, 0, 1); om = om * om * (3 - 2 * om);
    float nl = dot(n, S->sole);
    float dif = clampf(nl, 0, 1) * om;
    float avvolto = clampf((nl + .28f) / 1.28f, 0, 1); avvolto *= avvolto;
    float cielo_ = .5f + .5f * n.y;
    v3 v = mul(d, -1);
    float rad = powf(clampf(1 - dot(n, v), 0, 1), 4.f);
    v3 h = norm(add(v, S->sole)); float spec = powf(clampf(dot(n, h), 0, 1), 26.f) * om;
    float tono = .5f + .5f * gn((p.x + SX) / 60.f, (p.z + SZ) / 60.f);
    v3 alb = mix(S->sabbia, S->sabbia2, tono);
    v3 L = mul(S->colsole, dif * 1.0f + avvolto * .10f);
    L = add(L, mul(mix(S->amb2, S->amb1, cielo_), 1.f));
    v3 c = had(alb, L);
    c = add(c, had(S->colsole, mul(alb, spec * .55f)));
    c = add(c, mul(S->c2, rad * .16f));
    // foschia verso l'orizzonte
    float fog = 1 - expf(-powf(t * S->nebbia, 1.25f));
    v3 fc = cielo(S, norm(V(d.x, .012f, d.z)));
    return mix(c, fc, clampf(fog, 0, 1));
}

int main(int n, char **a) {
    const char *out = a[1]; int W = atoi(a[2]), H = atoi(a[3]), N = atoi(a[4]);
    float seme = n > 6 ? atof(a[6]) : 0; SX = 1370.f + seme * 517.f; SZ = -820.f + seme * 311.f;
    float altezza = n > 7 ? atof(a[7]) : 13.f, az = n > 8 ? atof(a[8]) : 62.f, el = n > 9 ? atof(a[9]) : 11.f, giu = n > 10 ? atof(a[10]) : -.10f;
    float A = az * M_PI / 180, E = el * M_PI / 180;
    Scena S; memset(&S, 0, sizeof S);
    S.sole = norm(V(sinf(A) * cosf(E), sinf(E), cosf(A) * cosf(E)));
    if (!strcmp(a[5], "notte")) { // luna fredda di lato, ultimo oro sull'orizzonte
        S.colsole = mul(hex(0x9DB8FF), 1.25f); S.amb1 = mul(hex(0x1B3A9E), .40f); S.amb2 = mul(hex(0x101C58), .30f);
        S.sabbia = hex(0xA8A09C); S.sabbia2 = hex(0x9A9AA6);
        S.c0 = hex(0x02050F); S.c1 = hex(0x06112F); S.c2 = hex(0x12265C); S.c25 = hex(0x3B4478); S.c3 = hex(0xB4826A); S.alone = hex(0xFFB470);
        S.forza_alone = .42f; S.nebbia = 1 / 1000.f; S.espos = 1.05f; S.stelle = .75f;
    } else if (!strcmp(a[5], "tramonto")) {
        S.colsole = mul(hex(0xFFAE52), 3.4f); S.amb1 = mul(hex(0x2450C8), .52f); S.amb2 = mul(hex(0x182878), .36f);
        S.sabbia = hex(0xB8A084); S.sabbia2 = hex(0xAC9C8E);
        S.c0 = hex(0x040A1C); S.c1 = hex(0x0E2358); S.c2 = hex(0x3A4A92); S.c25 = hex(0x9C7898); S.c3 = hex(0xF0AC78); S.alone = hex(0xFFB468);
        S.forza_alone = .60f; S.nebbia = 1 / 900.f; S.espos = .84f; S.stelle = .30f;
    } else { // alba
        S.colsole = mul(hex(0xFFD091), 3.4f); S.amb1 = mul(hex(0x86ACF5), .80f); S.amb2 = mul(hex(0xA99ACB), .46f);
        S.sabbia = hex(0xE8C294); S.sabbia2 = hex(0xEACCAC);
        S.c0 = hex(0x3F8FD0); S.c1 = hex(0x6FB4E0); S.c2 = hex(0xA9D2E6); S.c25 = hex(0xF3D9C2); S.c3 = hex(0xFFDDB0); S.alone = hex(0xFFE6B4);
        S.forza_alone = .45f; S.nebbia = 1 / 900.f; S.espos = .78f; S.stelle = 0;
    }
    float *img = malloc(sizeof(float) * W * H * 3);
    v3 o = V(0, 0, 0); o.y = alt(0, 0) + altezza;
    v3 fw = norm(V(0, giu, 1)), rt = norm(cross(V(0, 1, 0), fw)), up = cross(fw, rt);
    float foc = n > 11 ? atof(a[11]) : 1.75f;
    // Primo passaggio: un raggio per punto. Secondo: N raggi solo dove il contrasto e' netto
    // (creste, orizzonte, stelle), cosi' i bordi sono puliti senza sprecare calcolo altrove.
    float *raw = malloc(sizeof(float) * W * H * 3);
    unsigned char *netto = calloc(W * H, 1);
#define COL(jx, jy, dst) do { \
        float u_ = (x + (jx) - W * .5f) / (H * .5f), v_ = -(y + (jy) - H * .5f) / (H * .5f); \
        v3 d_ = norm(add(add(mul(fw, foc), mul(rt, u_)), mul(up, v_))); \
        v3 c_ = raggio(&S, o, d_); float m_ = fmaxf(c_.x, fmaxf(c_.y, c_.z)); if (m_ > 4) c_ = mul(c_, 4 / m_); dst = c_; } while (0)
#pragma omp parallel for schedule(dynamic, 4)
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) { v3 c; COL(.5f, .5f, c); float *q = raw + (y * W + x) * 3; q[0] = c.x; q[1] = c.y; q[2] = c.z; }
#pragma omp parallel for
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) {
            float mn[3] = {9, 9, 9}, mx[3] = {0, 0, 0};
            for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
                int X = x + i < 0 ? 0 : x + i >= W ? W - 1 : x + i, Y = y + j < 0 ? 0 : y + j >= H ? H - 1 : y + j;
                for (int k = 0; k < 3; k++) { float t = l2s(film(raw[(Y * W + X) * 3 + k] * S.espos)); if (t < mn[k]) mn[k] = t; if (t > mx[k]) mx[k] = t; }
            }
            netto[y * W + x] = fmaxf(mx[0] - mn[0], fmaxf(mx[1] - mn[1], mx[2] - mn[2])) > .018f;
        }
    long quanti = 0;
#pragma omp parallel for schedule(dynamic, 4) reduction(+ : quanti)
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) if (netto[y * W + x]) {
            quanti++; float *q = raw + (y * W + x) * 3; v3 s = V(q[0], q[1], q[2]);
            for (int k = 1; k < N; k++) { v3 c; COL(fmodf(.5f + k * .7548777f, 1.f), fmodf(.5f + k * .5698403f, 1.f), c); s = add(s, c); }
            q[0] = s.x / N; q[1] = s.y / N; q[2] = s.z / N;
        }
    fprintf(stderr, "punti rifiniti: %.1f%%\n", 100. * quanti / ((double)W * H));
#pragma omp parallel for
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) {
            float u = (x + .5f) / W - .5f, v = (y + .5f) / H - .5f, vg = S.espos * (1 - .28f * smooth(.30f, .95f, sqrtf(u * u * 1.35f + v * v * 1.1f) * 1.35f));
            float *q = img + (y * W + x) * 3, *r = raw + (y * W + x) * 3; for (int k = 0; k < 3; k++) q[k] = film(r[k] * vg);
        }
    salva(out, img, W, H);
    return 0;
}
