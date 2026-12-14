/* MD-Hill-SPN-256H: table-based C implementation and benchmark.
 *
 * Each S-layer is merged with the following mixing tier into lookup tables
 * T_n[j][x] = S(x) * column j of M_n (n bytes), so a tier costs one lookup per
 * byte plus XORs of n-byte rows. Round 12 ends with a plain S-layer. Round keys
 * are K_r = HMAC-SHA-256(K, "MDH256H-RK" || r) with r as a 16-bit big-endian
 * integer. Table lookups depend on secret data: this code is NOT constant time
 * and is intended only for correctness checks and throughput measurement.
 *
 * The file needs no outside library: HMAC-SHA-256 is built in, so it also
 * compiles in online compilers. Defining WITH_OPENSSL uses OpenSSL's HMAC
 * instead and adds the OpenSSL AES-256 comparison.
 *
 * Build:  gcc -O3 -march=native -o mdhill-c c/mdhill.c
 *         gcc -O3 -march=native -DWITH_OPENSSL -o mdhill-c c/mdhill.c -lcrypto
 * Run:    ./mdhill-c          (checks the Appendix A vector, then benchmarks)
 */
#define _POSIX_C_SOURCE 199309L
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
#ifdef WITH_OPENSSL
#include <openssl/evp.h>
#include <openssl/hmac.h>
#endif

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
#ifndef WITH_OPENSSL
/* SHA-256 (FIPS 180-4) and HMAC (RFC 2104), enough for the key schedule. */
static const uint32_t K256[64] = {
    0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
    0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
    0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
    0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
    0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
    0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
    0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
    0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2};
#define ROR(x, n) (((x) >> (n)) | ((x) << (32 - (n))))
static void sha256_block(uint32_t h[8], const uint8_t p[64]) {
    uint32_t w[64], a = h[0], b = h[1], c = h[2], d = h[3], e = h[4], f = h[5], g = h[6], k = h[7];
    for (int i = 0; i < 16; i++)
        w[i] = (uint32_t)p[4*i] << 24 | (uint32_t)p[4*i+1] << 16 | (uint32_t)p[4*i+2] << 8 | p[4*i+3];
    for (int i = 16; i < 64; i++)
        w[i] = w[i-16] + (ROR(w[i-15], 7) ^ ROR(w[i-15], 18) ^ (w[i-15] >> 3)) + w[i-7]
             + (ROR(w[i-2], 17) ^ ROR(w[i-2], 19) ^ (w[i-2] >> 10));
    for (int i = 0; i < 64; i++) {
        uint32_t t1 = k + (ROR(e, 6) ^ ROR(e, 11) ^ ROR(e, 25)) + ((e & f) ^ (~e & g)) + K256[i] + w[i];
        uint32_t t2 = (ROR(a, 2) ^ ROR(a, 13) ^ ROR(a, 22)) + ((a & b) ^ (a & c) ^ (b & c));
        k = g; g = f; f = e; e = d + t1; d = c; c = b; b = a; a = t1 + t2;
    }
    h[0] += a; h[1] += b; h[2] += c; h[3] += d; h[4] += e; h[5] += f; h[6] += g; h[7] += k;
}
/* SHA-256 of a 64-byte block followed by m (mlen < 56 bytes). */
static void sha256_64(const uint8_t first[64], const uint8_t *m, size_t mlen, uint8_t out[32]) {
    uint32_t h[8] = {0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19};
    uint8_t blk[64] = {0};
    uint64_t bits = (64 + (uint64_t)mlen) * 8;
    sha256_block(h, first);
    memcpy(blk, m, mlen); blk[mlen] = 0x80;
    for (int i = 0; i < 8; i++) blk[63 - i] = (uint8_t)(bits >> (8 * i));
    sha256_block(h, blk);
    for (int i = 0; i < 8; i++) { out[4*i] = h[i] >> 24; out[4*i+1] = h[i] >> 16; out[4*i+2] = h[i] >> 8; out[4*i+3] = h[i]; }
}
static void hmac_sha256(const uint8_t key[32], const uint8_t *m, size_t mlen, uint8_t out[32]) {
    uint8_t ipad[64] = {0}, opad[64] = {0}, inner[32];
    for (int i = 0; i < 32; i++) { ipad[i] = key[i]; opad[i] = key[i]; }
    for (int i = 0; i < 64; i++) { ipad[i] ^= 0x36; opad[i] ^= 0x5c; }
    sha256_64(ipad, m, mlen, inner);
    sha256_64(opad, inner, 32, out);
}
#endif
static void expand(const uint8_t key[32], uint8_t rk[13][32]) {
    for (int r = 0; r <= 12; r++) {
        uint8_t msg[12] = {'M','D','H','2','5','6','H','-','R','K', (uint8_t)(r >> 8), (uint8_t)r};
#ifdef WITH_OPENSSL
        unsigned int len = 32;
        HMAC(EVP_sha256(), key, 32, msg, sizeof msg, rk[r], &len);
#else
        hmac_sha256(key, msg, sizeof msg, rk[r]);
#endif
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
    double best_md = 1e9;
    for (int rep = 0; rep < REPS; rep++) {
        double t0 = now();
        for (int k = 0; k < BLOCKS; k++) encrypt(rk, buf + 32 * k, obuf + 32 * k);
        double dt = now() - t0; if (dt < best_md) best_md = dt;
    }
    double mb = sizeof buf / 1e6;
    printf("MD-Hill-SPN-256H: %.1f MB/s  (%.0f ns per 32-byte block)\n", mb / best_md, best_md / BLOCKS * 1e9);
#ifdef WITH_OPENSSL
    double best_aes = 1e9;
    EVP_CIPHER_CTX *ctx = EVP_CIPHER_CTX_new(); int outl;
    EVP_EncryptInit_ex(ctx, EVP_aes_256_ecb(), NULL, key, NULL); EVP_CIPHER_CTX_set_padding(ctx, 0);
    for (int rep = 0; rep < REPS; rep++) {
        double t0 = now();
        EVP_EncryptUpdate(ctx, obuf, &outl, buf, sizeof buf);
        double dt = now() - t0; if (dt < best_aes) best_aes = dt;
    }
    EVP_CIPHER_CTX_free(ctx);
    printf("AES-256-ECB (OpenSSL EVP): %.1f MB/s\n", mb / best_aes);
    printf("ratio AES/MD-Hill: %.0fx\n", best_md / best_aes);
#else
    puts("(AES-256 comparison skipped: build with -DWITH_OPENSSL -lcrypto to include it)");
#endif
    return 0;
}
