# Structural security analysis

## Model

A nonzero differential trail has a nonzero byte difference before and after every invertible layer. A contributing nonzero linear trail has nonzero masks at both ends of each active byte substitution because the substitution is a permutation. Fixed round-key XOR preserves differential activity and contributes only a phase to each linear trail. This analysis uses the raw-key Appendix A round function with four S-layers per round. It applies to each prefix with its endpoint at the final S-layer.

## Branch number

For tier size n, let x_i=i and y_j=n+j, with 0 ≤ i,j<n. Both sets are internally distinct and disjoint in GF(2⁸). The Cauchy determinant identity applies to every square minor with the selected row and column coordinates. Its numerator is a product of within-set pair differences and the denominator is a product of cross-set differences. Each factor is nonzero, so every square minor is nonsingular.

If a nonzero input has support J of size w and the output has at least w zero coordinates, choose w of those output rows. The corresponding w-by-w minor maps the input restricted to J to zero, a contradiction. Thus the combined input and output weight is at least n+1. A weight-one input attains n+1 because each matrix entry is nonzero. This proves branch numbers 5, 9, 17 and 33 for the individual blocks. The transpose is also MDS. For inverse propagation, changing variables in the branch-number minimum preserves its value, so the same bound applies to inverse transposes.

## Active S-box derivation

Write a_k for the number of active S-boxes in layer k. At a tier of size n, each active block contributes at least n+1 across the two adjacent layers. At least one block is active, yielding a_k+a_(k+1) ≥ n+1. The thresholds repeat in the order 5, 9, 17, 33 and end at 17 for a complete round prefix. All weights are integers between 1 and 32.

Initialize D₁(v)=v for each allowed weight. For the threshold b_k between layers k and k+1, compute

```text
D_(k+1)(v) = v + min{D_k(u) | 1 ≤ u ≤ 32 and u + v ≥ b_k}.
A(R) = min{D_(4R)(v) | 1 ≤ v ≤ 32}.
```

Inductively, D_k(v) is the least total weight of any feasible prefix ending at v, since every extension is determined by its preceding weight and the adjacent threshold. Every real trail projects to a feasible prefix, so A(R) lower-bounds actual trail activity. This relaxation discards block placement and feasible substitution transitions.

| Rounds | Activity lower bound | Differential weight lower bound | Linear weight lower bound |
|---:|---:|---:|---:|
| 1 | 22 | 132 | 66 |
| 2 | 61 | 366 | 183 |
| 3 | 103 | 618 | 309 |
| 4 | 145 | 870 | 435 |
| 6 | 229 | 1374 | 687 |
| 8 | 313 | 1878 | 939 |
| 12 | 481 | 2886 | 1443 |

The maximum S-box differential table probability is 2⁻⁶. With A active S-boxes the product of local probabilities is bounded by 2^(-6A). Interpreting the product as a characteristic probability requires an appropriate probability model. Independence of hypothetical round keys alone does not randomize each internal substitution layer. The maximum absolute S-box correlation is 2⁻³, yielding 2^(-3A) for a single linear trail contribution. Differential probabilities and linear hull correlations can collect many trail contributions. The table gives neither a full-cipher security level nor a minimum secure round count.

## Support-aware bound

The recurrence above constrains only layer totals. The 4-, 8- and 16-byte tiers act on separate blocks, so a pattern that touches several blocks must satisfy the branch-number constraint in each block it touches. `python -m mdhill.milp` models byte positions directly: binary x[k][p] marks byte p active at S-layer k, and for each block of a tier a binary d marks the block active, with x ≤ d on both sides and the sum of input and output activity at least (n+1)d. Each M_n is MDS, so any block pattern meeting this constraint is realizable by the matrix on its own; the model still ignores value consistency across layers and S-box transitions, so its optimum remains a lower bound. HiGHS 1.16.1 proves each value optimal (zero gap).

| Rounds | Count-only | Support-aware | Differential weight | Linear weight |
|---:|---:|---:|---:|---:|
| 1 | 22 | 22 | 132 | 66 |
| 2 | 61 | 71 | 426 | 213 |
| 3 | 103 | 121 | 726 | 363 |
| 4 | 145 | 172 | 1032 | 516 |
| 6 | 229 | 274 | 1644 | 822 |
| 8 | 313 | 376 | 2256 | 1128 |
| 12 | 481 | 580 | 3480 | 1740 |

## Matrix structure and translation symmetry

Because n is a power of two and j < n, n + j = n ⊕ j, so M_n[i][j] = (n ⊕ i ⊕ j)⁻¹: each tier is a Hadamard–Cauchy (XOR-convolution) matrix. Its square is c_n² I, where c_n is the XOR of the first row (c = 0x33, 0x3D, 0x19, 0xA9; c² = 0x72, 0x26, 0x5A, 0xB7), so M_n⁻¹ = c_n⁻² M_n. The same structure makes every layer commute with the byte translations π_t(s)[p] = s[p ⊕ t]. Key addition commutes with π_t only for keys fixed by π_t, so round keys all fixed by some π_t (t ≠ 0) give E(K, π_t(P)) = π_t(E(K, P)). For HMAC-derived round keys this weak-key class has probability at most 31 · 2⁻¹⁶⁶⁴, but the design has no round constants, so the key schedule is the only mechanism that breaks the symmetry. `python -m mdhill.structure` checks both propositions.

## Open questions

Round constants outside every subspace fixed by a translation would remove the cipher's reliance on the key schedule to break the symmetry above.

A matched-cost study should compare the hierarchy with collapsed-tier and full-width alternatives, recording substitution depth, field operations and endpoints. Integral behavior, algebraic degree, and related-key behavior remain open. The proof above addresses activity only. Matrix inversion tests and benchmarks provide implementation checks.
