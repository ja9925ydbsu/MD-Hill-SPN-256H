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

## Open questions

The coordinates make each block matrix an XOR convolution. Its square is a nonzero scalar multiple of the identity because paired off-diagonal terms cancel in characteristic two. This symmetry survives at the linear-layer level. Analysis of the keyed construction must account for its nonlinear layers and round keys.

A matched-cost study should compare the hierarchy with collapsed-tier and full-width alternatives, recording substitution depth, field operations and endpoints. Support-aware analysis, integral behavior, algebraic degree, and related-key behavior remain open. The proof above addresses activity only. Matrix inversion tests and benchmarks provide implementation checks.
