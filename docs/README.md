# Algorithm sources and implementation entry points

Use this register to trace a reported cost from its public selector to the local implementation and the source of its formula. The tables cover the two maintained primal regular-LPN report APIs. For the baseline commits, changes to the wangtr estimator, and their measured effects, see [Corrections to Code_estimators](upstream-corrections.md).

## Four algorithms added from emp-ot

All four are available through `analysisforregular_attacks(N, k, t, field=..., algorithm=..., locality=...)`. Use the selector in the first column. Each supports `field="F2"` and `field="large"`. Omitting locality selects the dense models when `algorithm="all"`. The last two rows require an explicit locality. [Public dispatcher](../all_estimator.py)

| Algorithm and selector | Source paper | Source of the concrete estimate | Local implementation and single-point entry |
|---|---|---|---|
| Dense XFL · `xfl` | Furue & Aikawa, [*Refined Application of the XL Algorithm within the Algebraic Approach to the Regular Syndrome Decoding Problem*](https://eprint.iacr.org/2026/2470), Theorem 2, Eq. (8) | emp-ot implements the large-field cost and gives the binary Boolean-series convention. [Evaluating Furue–Aikawa][fa-eval] | [`wxl/furue_aikawa.py`](../wxl/furue_aikawa.py) · `estimate` and `dense_point` with `algorithm="xfl"` |
| Dense WXL · `wxl` | Furue & Aikawa, [same paper](https://eprint.iacr.org/2026/2470), Theorem 2, Eq. (9) | emp-ot prices Wiedemann products for a dense code and supplies the field-specific degree calculation. [Evaluating Furue–Aikawa][fa-eval] | [`wxl/furue_aikawa.py`](../wxl/furue_aikawa.py) · `estimate` and `dense_point` with `algorithm="wxl"` |
| Sparse-row WXL · `sparse_wxl` | Builds on [Furue–Aikawa WXL](https://eprint.iacr.org/2026/2470) | **The sparse-row adaptation is documented by emp-ot.** In the secret-coordinate basis a pair-product row has at most `(locality+1)²` terms. The binary model also accounts for the block-sum rows needed at the solving degree. [WXL over sparse rows][sparse-rows] | [`wxl/sparse_wxl.py`](../wxl/sparse_wxl.py) · `estimate` and `sparse_wxl_point` |
| Restricted ISD · `restricted_isd` | Agrawal, Bagchi & Kumar, [*Spectral Method attacks Sparse LWE, Sparse LPN and Beyond*](https://eprint.iacr.org/2026/614), Algorithm 1 supplies the coordinate-subset filtering step | **The greedy peeling and elimination cost used here come from emp-ot.** It estimates the retained fraction, prices one solve on noise-free samples and divides by the modeled success probability. [Restricted ISD][restricted] | [`restricted_isd/restricted_isd.py`](../restricted_isd/restricted_isd.py) · `estimate` for the full run, `peeling_ratio` for the simulation, `cost_at_ratio` for a fixed fraction |

The implementation reference for all four rows is emp-ot commit `0f52288dea41b7a912eee3ca978144e8e28a8404`. Its functions `furue_aikawa`, `sparse_wxl` and `restricted_isd` are the comparison oracles. The reference document describes the sparse-row and restricted-ISD analyses as project work without peer review. Cite the project analysis as well as the underlying paper when reporting either estimate. [Reference code][emp-code] · [Published parameter tables][tables]

## Inherited binary regular-LPN portfolio

The public entry is `analysisfor2regular_report(N, k, t)`. The table identifies the concrete cost models used by this portfolio; several algorithms have earlier historical origins. The LWYY rows receive the reduced exact-weight instance `(N-t, k-t, t)` internally. Supply the original triple to the public API. [Public API](../all_estimator.py) · [Portfolio dispatch](../reliable_search/binary.py)

| Algorithm | Paper used for the cost model | Active implementation |
|---|---|---|
| Pooled Gauss, SD and SD 2.0 | Liu, Wang, Yang & Yu, [*The Hardness of LPN over Any Integer Ring and Field for PCG Applications*][lwyy] | [`lwyy/hardness_of_lpn.py`](../lwyy/hardness_of_lpn.py) · `Gauss`, `SDfor2`, `SD2for2`, respectively |
| SD-ISD and BJMM | [Liu et al.][lwyy], concrete binary ISD costs | [`reliable_search/binary.py`](../reliable_search/binary.py) · `sd_isd`, `bjmm` |
| PER | Esser & Santini, [*Not Just Regular Decoding*][es] | [`reliable_search/binary.py`](../reliable_search/binary.py) · closed formula in `estimate`, report label `PER` |
| ENU and depth-2 REP | [Esser & Santini][es], concrete regular ISD, Appendix A.1 | [`reliable_search/regular.py`](../reliable_search/regular.py) · `balanced_regular` with `depth=1` or `depth=2`, respectively |
| Hybrid ISD/algebraic | Wang et al., [*A Hybrid Algorithm for the Regular Syndrome Decoding Problem*](https://eprint.iacr.org/2025/1284) | [`reliable_search/binary.py`](../reliable_search/binary.py) · `hybrid` |
| AGB 2.0 | Liu et al., [*AGB 2.0: Refined Algebraic Attack against Regular Syndrome Decoding for PCG Applications*](https://eprint.iacr.org/2025/1476) | [`reliable_search/binary.py`](../reliable_search/binary.py) · `agb2` |

## What to preserve when changing an estimator

- For finite-domain results, record the domain, model version and completion status. For XFL/WXL results, record the field, degree, cost parameters and guess found. For restricted ISD, retain the seed, simulation dimension, support rule and measured fraction. The pinned large-field reference reuses the binary parity-cancellation simulation. A field-specific peeling simulation would introduce a new model version.
- The five Ferret sets have 40 reference costs across two fields. The checked-in fixture also records guesses, degrees and peeling fractions. If a paper, reference revision or model changes, record the old and new sources and the reason for any changed fixture before adopting it. [Fixture](../testdata/emp_ot_ferret.json) · [Published-table and interface tests](../test_wxl.py) · [Peeling tests](../test_restricted_isd.py)
- From the repository root, run `python -m unittest discover -v`. A new attack belongs in this register when its public selector and implementation exist. Update the corrections record when a change affects an inherited formula, its search domain or the interpretation of an earlier result.

[fa-eval]: https://github.com/emp-toolkit/emp-ot/blob/0f52288dea41b7a912eee3ca978144e8e28a8404/docs/lpn-security.md#evaluating-furueaikawa
[sparse-rows]: https://github.com/emp-toolkit/emp-ot/blob/0f52288dea41b7a912eee3ca978144e8e28a8404/docs/lpn-security.md#wxl-over-sparse-rows
[restricted]: https://github.com/emp-toolkit/emp-ot/blob/0f52288dea41b7a912eee3ca978144e8e28a8404/docs/lpn-security.md#restricted-isd
[emp-code]: https://github.com/emp-toolkit/emp-ot/blob/0f52288dea41b7a912eee3ca978144e8e28a8404/tools/lpn_security.py
[tables]: https://github.com/emp-toolkit/emp-ot/blob/0f52288dea41b7a912eee3ca978144e8e28a8404/docs/lpn-security.md#the-costs-on-the-shipped-sets
[lwyy]: https://eprint.iacr.org/2022/712
[es]: https://eprint.iacr.org/2023/1568
