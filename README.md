![MD-Hill-SPN-256H, four progressively wider matrix tiers separated by bytewise substitution](assets/hierarchy.svg)

# MD-Hill-SPN-256H

Reproducibility artifact for Porter E. Coggins III’s manuscript *A Hierarchical Hill-Matrix Substitution–Permutation Network with Provable Active S-Box Bounds*. This research construction revisits [the earlier multidimensional Hill SPN](https://doi.org/10.3390/jcp6030104). It supplies an explicit sufficient condition for matrix nonsingularity, separates consecutive mixing tiers with nonlinear layers, and derives activity guarantees from branch numbers.

## Reviewer quick start

Run from the repository root with Python 3.10 or later. The reference, verification suite, and benchmark use only the standard library.

```sh
python -m unittest discover -s tests -v
python -m mdhill.bounds
python -m mdhill.benchmark --blocks 100 --repeats 5 > benchmark.json
python -m mdhill.structure
```

The support-aware bounds need one optional solver package:

```sh
python -m pip install -r requirements-milp.txt
python -m mdhill.milp --check
```

The tests cover Appendix A encryption and decryption, matrix inverses, input validation, and deterministic round trips across depths. The structure command checks Propositions 1 and 2 (scalar matrix squares and byte-translation symmetry); add `--sbox` for the S-box difference, Walsh and boomerang maxima. The MILP command reproduces the support-aware bounds and optimal activity profiles and, with `--check`, asserts the manuscript's values. The bound command emits CSV. The benchmark emits JSON with configuration, platform, median and individual timing samples. It times warm key expansion and block operations separately and excludes corpus generation, fixed matrix initialization and password derivation. Report the CPU and execution conditions with published timings.

| Artifact | Purpose |
|---|---|
| [Analysis](docs/security-analysis.md) | Branch numbers, trail derivation, and scope |
| [Structure checks](mdhill/structure.py) | Propositions 1 and 2, S-box maxima |
| [Support-aware bounds](mdhill/milp.py) | MILP active S-box bounds (optional solver) |
| [Reference](mdhill/reference.py) | 32-byte block and raw-key encryption and decryption |
| [Appendix A vector](vectors/appendix-a.json) | Manuscript known-answer test |
| [Provenance](docs/provenance.md) | Upstream revisions and adaptation details |
| [Release notes](RELEASE_NOTES.md) | v1.0.0 contents and outstanding research |
| [Citation](CITATION.cff) | Software citation metadata |

## Design and scope

Each round has four substitution layers separated by nested contiguous 4-, 8-, and 16-byte mixes, followed by a full-width 32-byte mix and round-key XOR. The terminal round omits the full-width mix. The state field uses polynomial 0x11B, and the byte substitution follows FIPS 197. The raw 32-byte key is expanded by HMAC-SHA-256 over ASCII `MDH256H-RK` followed by the two-byte big-endian round index. Initial whitening uses index zero.

The count-only analysis gives at least 22, 61, 145, and 481 active S-boxes over one, two, four, and twelve rounds. A support-aware MILP that tracks which blocks are active raises these to 22, 71, 172, and 580, each proven optimal for that model. These are lower bounds on individual trail activity. The reference implementation is for research and reproducibility. It uses table lookups, and full-cipher security and side-channel resistance remain open. The manuscript’s optional password derivation is outside this raw-key artifact.

## Citation and archival release

Cite this software with the metadata in [CITATION.cff](CITATION.cff). Version 1.0.0 is archived on Zenodo under [10.5281/zenodo.25026236](https://doi.org/10.5281/zenodo.25026236). The `references` entry in the citation file, [10.3390/jcp6030104](https://doi.org/10.3390/jcp6030104), identifies the prior paper.
