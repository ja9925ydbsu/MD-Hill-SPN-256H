# v1.0.0

Initial reviewer artifact for MD-Hill-SPN-256H.

- Includes a raw-key Python reference, Appendix A vector, tests, and a benchmark that emits JSON.
- Includes the Cauchy MDS argument and a runnable activity-bound recurrence.
- Includes GitHub Actions validation, citation metadata, and an architecture banner.
- Imports attributed byte and field primitives from the two predecessor repositories. The current round function follows manuscript Appendix A.

Locally verified against the published-in-draft known-answer vector in both directions and against the manuscript’s activity-bound table. The benchmark was smoke-tested. Full-cipher security, the optional password KDF, and the proposed expanded evaluation are outside this version’s validation.
