# Source provenance

- [MH_Hill_SPN eaa0ec5](https://github.com/ja9925ydbsu/MH_Hill_SPN/tree/eaa0ec55933d55e251597f2d0114c019b27ba7a5) supplies the GF(2⁸) arithmetic, Gauss–Jordan matrix inverse, matrix operations, and byte substitution tables from `mdhillspn_core.py`.
- [HESPN 2cf8ade](https://github.com/ja9925ydbsu/Hill-Enigma-SPN-HESPN-COGGINS/tree/2cf8adea7415051872f50cc1c0fce9886e76c829) supplies the byte XOR helper from `hespn_reference.py`.
- The MD-Hill-SPN-256H round function, fixed Cauchy construction and raw-key expansion are implemented from the revised manuscript’s Appendix A. The Appendix A.3 ciphertext is preserved verbatim. This is a manuscript-derived implementation.

Both upstream repositories carry the retained MIT notice. The package extracts the common primitives into a standard-library module. The historical cipher variants and manuscript files are outside this artifact.
