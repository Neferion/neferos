// Strumenti comuni per gli sfondi NeferOS: vettori, rumore, colore, salvataggio a 16 bit
#pragma once
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct { float x, y, z; } v3;
typedef struct { float x, y; } v2;

static inline v3 V(float x, float y, float z) { v3 r = {x, y, z}; return r; }
static inline v3 add(v3 a, v3 b) { return V(a.x + b.x, a.y + b.y, a.z + b.z); }
static inline v3 sub(v3 a, v3 b) { return V(a.x - b.x, a.y - b.y, a.z - b.z); }
static inline v3 mul(v3 a, float s) { return V(a.x * s, a.y * s, a.z * s); }
static inline v3 had(v3 a, v3 b) { return V(a.x * b.x, a.y * b.y, a.z * b.z); }
static inline float dot(v3 a, v3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline v3 cross(v3 a, v3 b) { return V(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x); }
static inline v3 norm(v3 a) { return mul(a, 1.f / sqrtf(dot(a, a) + 1e-20f)); }
static inline float clampf(float x, float a, float b) { return x < a ? a : x > b ? b : x; }
static inline float mixf(float a, float b, float t) { return a + (b - a) * t; }
static inline v3 mix(v3 a, v3 b, float t) { return add(a, mul(sub(b, a), t)); }
static inline float smooth(float a, float b, float x) { float t = clampf((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }
static inline float smaxf(float a, float b, float k) { float h = clampf(0.5f + 0.5f * (a - b) / k, 0, 1); return mixf(b, a, h) + k * h * (1 - h); }

// da esadecimale sRGB a luce lineare
static inline float s2l(float c) { return c <= 0.04045f ? c / 12.92f : powf((c + 0.055f) / 1.055f, 2.4f); }
static inline float l2s(float c) { return c <= 0.0031308f ? c * 12.92f : 1.055f * powf(c, 1 / 2.4f) - 0.055f; }
static inline v3 hex(unsigned h) { return V(s2l(((h >> 16) & 255) / 255.f), s2l(((h >> 8) & 255) / 255.f), s2l((h & 255) / 255.f)); }

static inline uint32_t hash2(int32_t x, int32_t y) {
    uint32_t h = (uint32_t)x * 0x9E3779B1u ^ (uint32_t)y * 0x85EBCA77u;
    h ^= h >> 15; h *= 0x2C1B3C6Du; h ^= h >> 12; h *= 0x297A2D39u; h ^= h >> 15;
    return h;
}
static inline float rnd2(int32_t x, int32_t y) { return (hash2(x, y) >> 8) * (1.f / 16777216.f); }

// rumore a gradiente, circa [-1,1]
static inline float gn(float x, float y) {
    float fx = floorf(x), fy = floorf(y);
    int ix = (int)fx, iy = (int)fy;
    float u = x - fx, v = y - fy;
    float a = u * u * u * (u * (u * 6 - 15) + 10), b = v * v * v * (v * (v * 6 - 15) + 10);
    static const float G[16][2] = {{1, 0}, {.92388f, .38268f}, {.70711f, .70711f}, {.38268f, .92388f}, {0, 1}, {-.38268f, .92388f}, {-.70711f, .70711f}, {-.92388f, .38268f}, {-1, 0}, {-.92388f, -.38268f}, {-.70711f, -.70711f}, {-.38268f, -.92388f}, {0, -1}, {.38268f, -.92388f}, {.70711f, -.70711f}, {.92388f, -.38268f}};
    const float *g0 = G[hash2(ix, iy) >> 28], *g1 = G[hash2(ix + 1, iy) >> 28], *g2 = G[hash2(ix, iy + 1) >> 28], *g3 = G[hash2(ix + 1, iy + 1) >> 28];
    float n0 = g0[0] * u + g0[1] * v, n1 = g1[0] * (u - 1) + g1[1] * v, n2 = g2[0] * u + g2[1] * (v - 1), n3 = g3[0] * (u - 1) + g3[1] * (v - 1);
    return 1.5f * mixf(mixf(n0, n1, a), mixf(n2, n3, a), b);
}
static inline float fbm(float x, float y, int o) {
    float s = 0, a = .5f;
    for (int i = 0; i < o; i++) { s += a * gn(x, y); float t = x * 1.6f + y * 1.2f; y = -x * 1.2f + y * 1.6f; x = t + 17.3f; a *= .5f; }
    return s;
}

// curva filmica morbida (Hable modificata per canale, bianco a 1)
static inline float film(float x) {
    x = x < 0 ? 0 : x;
    return clampf((x * (2.51f * x + 0.03f)) / (x * (2.43f * x + 0.59f) + 0.14f), 0, 1);
}

// salva PPM a 16 bit con dithering triangolare a livello di 8 bit (niente bande nei cieli)
static inline void salva(const char *nome, const float *img, int W, int H) {
    FILE *f = fopen(nome, "wb");
    fprintf(f, "P6\n%d %d\n65535\n", W, H);
    unsigned char *riga = malloc(W * 6);
    uint32_t s = 2463534242u;
    for (int y = 0; y < H; y++) {
        for (int x = 0; x < W; x++)
            for (int c = 0; c < 3; c++) {
                s ^= s << 13; s ^= s >> 17; s ^= s << 5;
                float r1 = (s >> 8) * (1.f / 16777216.f);
                s ^= s << 13; s ^= s >> 17; s ^= s << 5;
                float r2 = (s >> 8) * (1.f / 16777216.f);
                float v = l2s(clampf(img[(y * W + x) * 3 + c], 0, 1)) + (r1 - r2) / 255.f * 0.9f;
                int q = (int)(clampf(v, 0, 1) * 65535.f + .5f);
                riga[x * 6 + c * 2] = q >> 8; riga[x * 6 + c * 2 + 1] = q & 255;
            }
        fwrite(riga, 1, W * 6, f);
    }
    free(riga); fclose(f);
}
