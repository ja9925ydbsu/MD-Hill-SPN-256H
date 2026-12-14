# Unreleased (planned v1.3.0)

- The C implementation no longer needs OpenSSL: HMAC-SHA-256 is built in, so `gcc c/mdhill.c` works anywhere, including online compilers. Building with `-DWITH_OPENSSL -lcrypto` restores the OpenSSL AES-256 comparison. The cipher and its outputs are unchanged.

# v1.2.0

Additions for the manuscript revision.

- Adds `mdhill.orders`, which computes the count-only and support-aware bounds for all 24 orders of the four tiers.
- Adds `mdhill.trail`, which checks a one-round characteristic with 22 active S-boxes, showing that the one-round bound is attained.
- Adds `mdhill.impossible`, which samples both halves of the two-round impossible differential.
- Adds `c/mdhill.c`, a table-based C implementation that checks the Appendix A vector and benchmarks against OpenSSL AES-256.
- Adds `vectors/extended.json` (ciphertexts for 1–12 rounds, round-1 states and round keys) with tests.
- Corrects the analysis notes on round constants, which matter only for a lighter key schedule.
- Adds an optional tier-order argument to `mdhill.milp.solve`; the default is unchanged.


- Adds `figures/make_figures.py` and the generated manuscript Figures 1–3 (vector PDF and SVG, 300 dpi PNG). The script checks the Figure 3 activity profiles against `mdhill.bounds` and `mdhill.milp` before drawing.
- Adds a CI job that regenerates the figures (optional dependency: `requirements-figures.txt`).

# v1.1.0

Additions for the manuscript revision.

- Adds `mdhill.milp`, a support-aware MILP that raises the two-, four- and twelve-round active S-box bounds to 71, 172 and 580 (optional dependency: `requirements-milp.txt`).
- Adds `mdhill.structure`, which checks the scalar-square property of the tier matrices (Proposition 1), the byte-translation symmetry and its weak-key relation (Proposition 2), and optionally the S-box maxima.
- Adds tests for both propositions and a CI job that asserts the MILP values.
- Updates the analysis notes and README.

# v1.0.0

Initial reviewer artifact for MD-Hill-SPN-256H.

- Includes a raw-key Python reference, Appendix A vector, tests, and a benchmark that emits JSON.
- Includes the Cauchy MDS argument and a runnable activity-bound recurrence.
- Includes GitHub Actions validation, citation metadata, and an architecture banner.
- Imports attributed byte and field primitives from the two predecessor repositories. The current round function follows manuscript Appendix A.

Locally verified against the published-in-draft known-answer vector in both directions and against the manuscript’s activity-bound table. The benchmark was smoke-tested. Full-cipher security, the optional password KDF, and the proposed expanded evaluation are outside this version’s validation.
