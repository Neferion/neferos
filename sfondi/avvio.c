// L'eclisse della schermata di accesso (eclisse.c, versione "notte") mentre si accende, tagliata per la schermata di avvio.
// Uso: avvio CARTELLA MODELLO     scrive in CARTELLA le immagini e neferos.script, partendo da MODELLO
//
// All'avvio non c'e' ancora la scheda video: ogni fotogramma lo disegna il processore. Per questo il disegno e' diviso in
// 16 x 9 quadretti e si ridisegnano solo quelli dove passa la luce; e per questo e' gia' pronto nelle tre misure degli schermi
// piu' comuni (1920x1080, 2560x1440 e 3840x2160), perche' ricalcolarlo e' la cosa che costa di piu'.
#include "nefer.h"
#include <omp.h>
#include <sys/stat.h>

enum { PASSI = 12, STATI = PASSI + 2, COL = 16, RIG = 9, MISURE = 3 };   // stato 0: buio. 1: solo il diamante. STATI-1: anello chiuso
static const int LATO[MISURE] = {120, 160, 240}, CAMPIONI[MISURE] = {9, 7, 5};
static const float SI_VEDE = 1.f;                                        // un cambio piu' piccolo di cosi', in 255esimi, si salta

// Quello che in un punto non dipende da quanto e' accesa la luce
typedef struct { v3 fondo, corona, luna; float disco, anello, vicino, d, giro, g, raggi; } punto;

static float filamenti(float th, float d, float seme) {
    float c = cosf(th), s = sinf(th), k = .16f * d;
    float a = gn(c * 3.4f + seme + k, s * 3.4f - seme - k * .6f), b = gn(c * 8.5f + seme * 2 - k, s * 8.5f - seme * 3 + k * .8f);
    float e = gn(c * 21.f + seme * 5 + k * 1.4f, s * 21.f + seme - k), g = gn(c * 52.f - seme * 3 + k * 1.8f, s * 52.f + seme * 7 + k);
    return .50f * a + .34f * b + .22f * e + .10f * g;
}

static punto guarda(float px, float py) {   // le stesse formule di eclisse.c
    const float R = .197f, PH = -50.f * M_PI / 180.f;
    punto p;
    float r = sqrtf(px * px + py * py), th = atan2f(py, px), d = (r - R) / R, dx = px - R * cosf(PH), dy = py - R * sinf(PH), dd = sqrtf(dx * dx + dy * dy);
    float da = th - PH; if (da > M_PI) da -= 2 * M_PI; if (da < -M_PI) da += 2 * M_PI;
    p.d = d; p.vicino = expf(-da * da / .55f); p.giro = da < 0 ? da + 2 * M_PI : da;
    float neb = .5f + .5f * fbm(px * 1.7f + 3.1f, py * 1.9f - 1.3f, 5);
    p.fondo = mix(hex(0x01030A), hex(0x0A1B4C), expf(-powf(r / .80f, 1.6f)) * (.55f + .75f * neb));
    p.fondo = add(p.fondo, mul(hex(0x1A1A52), .20f * smooth(.42f, .85f, neb) * expf(-r * 1.1f)));
    float sx = (px + 5) * 330.f, sy = (py + 5) * 330.f; int ix = (int)sx, iy = (int)sy;
    if (rnd2(ix, iy) > .9945f && d > .10f) {
        float ox = .3f + .4f * rnd2(ix + 7, iy), oy = .3f + .4f * rnd2(ix, iy + 9), fx = sx - ix - ox, fy = sy - iy - oy, m = powf(rnd2(ix + 3, iy + 5), 6.f);
        p.fondo = add(p.fondo, mul(mix(V(.75f, .86f, 1.f), V(1.f, .88f, .7f), rnd2(ix + 1, iy + 2)), expf(-(fx * fx + fy * fy) * 60.f) * (.10f + 1.6f * m) * smooth(.1f, .8f, d)));
    }
    p.corona = V(0, 0, 0);
    if (d > -.02f) {
        float dp = d < 0 ? 0 : d, forma = 1 + .42f * cosf(2 * (th - .42f)) + .20f * cosf(3 * th + 1.1f) + .10f * cosf(5 * th - .6f);
        float rag = clampf(1 + 1.9f * filamenti(th, dp, 4.3f) * smooth(0, .16f, dp), .10f, 2.4f), dn = dp / forma;
        float i1 = 1.55f * expf(-dn * 24.f), i2 = .40f * expf(-dn * 6.2f) * rag, i3 = .115f * expf(-dn * 2.15f) * rag * rag, i4 = .034f * expf(-dn * .80f) * (.6f + .4f * rag);
        p.corona = add(add(add(mul(hex(0xFFF0D8), i1), mul(hex(0xFFE0B0), i2)), mul(hex(0xB9C4EE), i3)), mul(hex(0x3F66E6), i3 * .75f + i4));
        p.corona = mul(p.corona, smooth(-.004f, .004f, d));
    }
    p.disco = 1 - smooth(-.0045f, .0025f, d);
    p.luna = mix(hex(0x02040B), hex(0x081330), .55f * smooth(.2f, 1.f, r / R) + .12f * gn(px * 14, py * 14));
    p.anello = expf(-d * d / (2 * .0052f * .0052f));
    float l1 = fabsf(dx) + fabsf(dy);
    p.g = 60.f * expf(-powf(l1 / .0098f, 1.7f)) + 2.4f * expf(-l1 / .0165f) + .15f * expf(-l1 / .050f) + .022f * expf(-dd / .20f);
    p.raggi = expf(-fabsf(dy) / .00125f) * expf(-fabsf(dx) / .044f) + expf(-fabsf(dx) / .00125f) * expf(-fabsf(dy) / .040f);
    return p;
}

static v3 illumina(const punto *p, float quanto, float dia) {
    // il giro di luce parte dal diamante e va in senso orario. La punta e' sfumata per due passi: cosi' la dissolvenza fra un
    // passo e l'altro sembra un movimento. La corona segue, piu' morbida
    float punta = quanto * (2 * M_PI + 1.05f), larga = quanto * (2 * M_PI + 1.5f);
    float dietro = (1 - smooth(0, .42f, 2 * M_PI - p->giro)) * clampf(quanto * 7, 0, 1);
    float acceso = fmaxf(1 - smooth(punta - 1.05f, punta, p->giro), dietro), largo = fmaxf(1 - smooth(larga - 1.5f, larga, p->giro), dietro);
    v3 c = add(p->fondo, mul(p->corona, .012f + .988f * largo));
    c = mix(c, p->luna, p->disco);
    c = add(c, mul(hex(0xFFC27A), p->anello * ((.75f + 3.6f * p->vicino * dia) * acceso + .015f * (1 - acceso))));
    c = add(c, mul(hex(0xFFD9A0), .20f * p->vicino * dia * expf(-fabsf(p->d) * 22.f)));
    c = add(c, mul(hex(0xFFEFD2), dia * p->g + 2.4f * dia * dia * p->raggi));
    float m = fmaxf(c.x, fmaxf(c.y, c.z));
    return m > 8 ? mul(c, 8 / m) : c;
}
static float quanto(int s) { return s < 2 ? 0 : (s - 1) / (float)PASSI; }

// Un quadretto in tutti gli stati: out[s] e' lato x lato x 3, da 0 a 255 con la virgola
static void disegna(int col, int rig, int lato, int campioni, float **out) {
    int H = lato * RIG, W = lato * COL;
    for (int j = 0; j < lato; j++)
        for (int i = 0; i < lato; i++) {
            v3 tot[STATI] = {{0}};
            for (int k = 0; k < campioni; k++) {
                float jx = fmodf(.5f + k * .7548777f, 1.f), jy = fmodf(.5f + k * .5698403f, 1.f);
                punto p = guarda((col * lato + i + jx - .5f * W) / H, (rig * lato + j + jy - .512f * H) / H);
                for (int s = 0; s < STATI; s++) tot[s] = add(tot[s], illumina(&p, quanto(s), s > 0));
            }
            for (int s = 0; s < STATI; s++) {
                v3 t = mul(tot[s], .95f / campioni); float *q = out[s] + (j * lato + i) * 3;
                q[0] = 255 * l2s(film(t.x)); q[1] = 255 * l2s(film(t.y)); q[2] = 255 * l2s(film(t.z));
            }
        }
}

// BMP a 24 bit: e' il solo formato che Plymouth riconosce come pieno, e allora lo copia e basta. Il retino evita le fasce nelle
// sfumature: e' uguale in ogni stato, e regolare perche' cosi' il file di avvio si comprime meglio
static int otto(float v, int x, int y) {
    static const unsigned char R[4][4] = {{0, 8, 2, 10}, {12, 4, 14, 6}, {3, 11, 1, 9}, {15, 7, 13, 5}};
    return clampf(v + (R[y & 3][x & 3] + .5f) / 16.f, 0, 255);
}
static void metti(unsigned char *p, uint32_t v, int n) { for (int i = 0; i < n; i++) p[i] = v >> (8 * i); }
static void bmp(const char *cartella, const char *nome, const unsigned char *bgr, int W, int H) {
    char f[600]; snprintf(f, sizeof f, "%s/%s.bmp", cartella, nome); FILE *o = fopen(f, "wb"); if (!o) { perror(f); exit(1); }
    int riga = (W * 3 + 3) & ~3; unsigned char t[54] = "BM", zero[4] = {0};
    metti(t + 2, 54 + riga * H, 4); metti(t + 10, 54, 4); metti(t + 14, 40, 4); metti(t + 18, W, 4); metti(t + 22, H, 4);
    metti(t + 26, 1, 2); metti(t + 28, 24, 2); metti(t + 34, riga * H, 4);
    fwrite(t, 1, 54, o);
    for (int y = H - 1; y >= 0; y--) { fwrite(bgr + y * W * 3, 1, W * 3, o); fwrite(zero, 1, riga - W * 3, o); }
    if (fclose(o)) { perror(f); exit(1); }
}

static float scarto(const float *a, const float *b, int n) { float m = 0; for (int i = 0; i < n; i++) m = fmaxf(m, fabsf(a[i] - b[i])); return m; }

int main(int n, char **a) {
    if (n < 3) { fprintf(stderr, "Uso: avvio CARTELLA MODELLO\n"); return 1; }
    static float cambia[STATI][RIG * COL];   // di quanto cambia ogni quadretto arrivando a quello stato, 0 se non cambia
    unsigned char *buio[MISURE];
    for (int m = 0; m < MISURE; m++) {
        char d[600]; snprintf(d, sizeof d, "%s/%d", a[1], LATO[m] * RIG); mkdir(d, 0755); buio[m] = malloc((size_t)COL * RIG * LATO[m] * LATO[m] * 3);
    }
#pragma omp parallel for schedule(dynamic, 1)
    for (int q = 0; q < RIG * COL; q++) {
        int r = q / COL, c = q % COL; float *out[STATI]; for (int s = 0; s < STATI; s++) out[s] = malloc(sizeof(float) * 240 * 240 * 3);
        unsigned char *b = malloc(240 * 240 * 3);
        for (int m = 0; m < MISURE; m++) {
            int L = LATO[m]; disegna(c, r, L, CAMPIONI[m], out);
            // i momenti sono gli stessi per tutti, cosi' due quadretti vicini sfumano insieme e non si vede dove finiscono.
            // Li decide la prima misura, e valgono per tutte: il programma e' uno solo
            if (m == 0) for (int s = 1, ora = 0; s < STATI; s++) { float d = scarto(out[s], out[ora], L * L * 3); if (d > SI_VEDE) { cambia[s][q] = d; ora = s; } }
            for (int s = 0; s < STATI; s++) if (s == 0 || cambia[s][q] > 0) {
                for (int y = 0; y < L; y++) for (int x = 0; x < L; x++) for (int k = 0; k < 3; k++)
                    b[(y * L + x) * 3 + 2 - k] = otto(out[s][(y * L + x) * 3 + k], c * L + x, r * L + y);
                char nome[40]; snprintf(nome, sizeof nome, "%d/%d-%d", L * RIG, q, s);
                if (s) bmp(a[1], nome, b, L, L);
                else for (int y = 0; y < L; y++) memcpy(buio[m] + ((size_t)(r * L + y) * COL * L + c * L) * 3, b + y * L * 3, L * 3);
            }
        }
        for (int s = 0; s < STATI; s++) free(out[s]);
        free(b);
    }
    for (int m = 0; m < MISURE; m++) { char nome[40]; snprintf(nome, sizeof nome, "%d/buio", LATO[m] * RIG); bmp(a[1], nome, buio[m], COL * LATO[m], RIG * LATO[m]); }

    FILE *m = fopen(a[2], "r"); char f[600]; snprintf(f, sizeof f, "%s/neferos.script", a[1]); FILE *o = fopen(f, "w"); if (!m || !o) { perror(a[2]); return 1; }
    int tanti = 0; char riga[2000]; while (fgets(riga, sizeof riga, m)) {
        if (strncmp(riga, "@CAMBI@", 7)) { fputs(riga, o); continue; }
        for (int s = 1; s < STATI; s++) for (int q = 0; q < RIG * COL; q++) if (cambia[s][q] > 0) { fprintf(o, "q(%d, %d, %.0f);%s", q, s, ceilf(cambia[s][q]), ++tanti % 8 ? " " : "\n"); }
        fputs("\n", o);
    }
    fclose(m); if (fclose(o)) { perror(f); return 1; }
    printf("%d quadretti per ognuna delle %d misure\n", tanti, MISURE);
    return 0;
}
