/* MD-Hill-SPN-256H: table-based C implementation and benchmark.
 *
 * Each S-layer is merged with the following mixing tier into lookup tables
 * T_n[j][x] = S(x) * column j of M_n (n bytes), so a tier costs one lookup per
 * byte plus XORs of n-byte rows. Round 12 ends with a plain S-layer. Round keys
 * are K_r = HMAC-SHA-256(K, "MDH256H-RK" || r) with r as a 16-bit big-endian
 * integer. Table lookups depend on secret data: this code is NOT constant time
 * and is intended only for correctness checks and throughput measurement.
 *
 * Build:  gcc -O3 -march=native -o mdhill-c c/mdhill.c -lcrypto
  * Run:    ./mdhill-c          (checks the Appendix A vector, then benchmarks)
 */
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
#include <openssl/evp.h>
#include <openssl/hmac.h>

static uint8_t S[256];
static uint8_t T4[4][256][4], T8[8][256][8], T16[16][256][16], T32[32][256][32];

static uint8_t gmul(uint8_t a, uint8_t b) {
    uint8_t r = 0;
    while (b) { if (b & 1) r ^= a; a = (uint8_t)((a << 1) ^ ((a & 0x80) ? 0x1B : 0)); b >>= 1; }
    return r;
}
static uint8_t ginv(uint8_t a) {            /* a^254; ginv(0) = 0 */
    uint8_t r = 1;
    for (int i = 0; i < 254; i++) r = gmul(r, a);
    return a ? r : 0;
}
static void init_tables(void) {
    for (int x = 0; x < 256; x++) {
        uint8_t b = ginv((uint8_t)x), s = b;
        for (int i = 1; i < 5; i++) s ^= (uint8_t)((b << i) | (b >> (8 - i)));
        S[x] = s ^ 0x63;
    }
    for (int n = 4; n <= 32; n *= 2)
        for (int j = 0; j < n; j++)
            for (int x = 0; x < 256; x++)
                for (int i = 0; i < n; i++) {
                    uint8_t v = gmul(ginv((uint8_t)(i ^ (n + j))), S[x]);   /* M_n[i][j] = (i xor (n+j))^-1 */
                    if (n == 4) T4[j][x][i] = v; else if (n == 8) T8[j][x][i] = v;
                    else if (n == 16) T16[j][x][i] = v; else T32[j][x][i] = v;
                }
}
static void expand(const uint8_t key[32], uint8_t rk[13][32]) {
    for (int r = 0; r <= 12; r++) {
        uint8_t msg[12] = {'M','D','H','2','5','6','H','-','R','K', (uint8_t)(r >> 8), (uint8_t)r};
        unsigned int len = 32;
        HMAC(EVP_sha256(), key, 32, msg, sizeof msg, rk[r], &len);
    }
}
#define TIER(n, T)                                                        \
    for (int b = 0; b < 32; b += n) {                                     \
        uint64_t acc[(n + 7) / 8] = {0};                                  \
        for (int j = 0; j < n; j++) {                                     \
            uint64_t row[(n + 7) / 8] = {0};                              \
            memcpy(row, T[j][s[b + j]], n);                               \
            for (int w = 0; w < (n + 7) / 8; w++) acc[w] ^= row[w];       \
        }                                                                 \
        memcpy(t + b, acc, n);                                            \
    }                                                                     \
    memcpy(s, t, 32);

static void encrypt(const uint8_t rk[13][32], const uint8_t in[32], uint8_t out[32]) {
    uint8_t s[32], t[32];
    for (int i = 0; i < 32; i++) s[i] = in[i] ^ rk[0][i];
    for (int r = 1; r <= 12; r++) {
        TIER(4, T4) TIER(8, T8) TIER(16, T16)
        if (r < 12) { TIER(32, T32) } else { for (int i = 0; i < 32; i++) s[i] = S[s[i]]; }
        for (int i = 0; i < 32; i++) s[i] ^= rk[r][i];
    }
    memcpy(out, s, 32);
}
static double now(void) { struct timespec ts; clock_gettime(CLOCK_MONOTONIC, &ts); return ts.tv_sec + ts.tv_nsec * 1e-9; }

int main(void) {
    init_tables();
    uint8_t key[32], pt[32], ct[32], rk[13][32];
    for (int i = 0; i < 32; i++) key[i] = pt[i] = (uint8_t)i;
    expand(key, rk); encrypt(rk, pt, ct);
    static const uint8_t expect[32] = {0x12,0xa7,0x84,0x00,0x06,0x20,0xde,0x2e,0x8c,0x84,0xac,0x87,0x63,0xbe,0x4f,0x2e,
                                       0xc7,0xa1,0x2e,0x84,0xbc,0x2b,0x7f,0xaf,0xfd,0x70,0x02,0x2b,0xc7,0xd7,0x6a,0x39};
    if (memcmp(ct, expect, 32)) { puts("Appendix A vector: FAIL"); return 1; }
    puts("Appendix A vector: OK");

    enum { BLOCKS = 1 << 15, REPS = 7 };
    static uint8_t buf[BLOCKS * 32], obuf[BLOCKS * 32 + 32];
    for (size_t i = 0; i < sizeof buf; i++) buf[i] = (uint8_t)(i * 131 + 7);
    double best_md = 1e9, best_aes = 1e9;
    for (int rep = 0; rep < REPS; rep++) {
        double t0 = now();
        for (int k = 0; k < BLOCKS; k++) encrypt(rk, buf + 32 * k, obuf + 32 * k);
        double dt = now() - t0; if (dt < best_md) best_md = dt;
    }
    EVP_CIPHER_CTX *ctx = EVP_CIPHER_CTX_new(); int outl;
    EVP_EncryptInit_ex(ctx, EVP_aes_256_ecb(), NULL, key, NULL); EVP_CIPHER_CTX_set_padding(ctx, 0);
    for (int rep = 0; rep < REPS; rep++) {
        double t0 = now();
        EVP_EncryptUpdate(ctx, obuf, &outl, buf, sizeof buf);
        double dt = now() - t0; if (dt < best_aes) best_aes = dt;
    }
    EVP_CIPHER_CTX_free(ctx);
    double mb = sizeof buf / 1e6;
    printf("MD-Hill-SPN-256H: %.1f MB/s  (%.0f ns per 32-byte block)\n", mb / best_md, best_md / BLOCKS * 1e9);
    printf("AES-256-ECB (OpenSSL EVP): %.1f MB/s\n", mb / best_aes);
    printf("ratio AES/MD-Hill: %.0fx\n", best_md / best_aes);
    return 0;
}
