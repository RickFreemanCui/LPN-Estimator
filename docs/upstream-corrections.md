# Corrections to the wangtr estimator

The comparison baseline is `1234wangtr/Code_estimators` at `969ef60c30cb84c25502d6b7c968f43a362bb438`. The maintained binary regular-LPN search was introduced in `a99d500`; commit `5ac0797` added the near-uniqueness applicability check. The four emp-ot estimators were added separately. Their models and entry points are in the [algorithm register](README.md). [Original tree](https://github.com/1234wangtr/Code_estimators/tree/969ef60c30cb84c25502d6b7c968f43a362bb438) · [Search revision](https://github.com/RickFreemanCui/Code_estimators/commit/a99d5005fc1057272564ff62f4e7b1dd219e0162) · [Domain revision](https://github.com/RickFreemanCui/Code_estimators/commit/5ac079780b58e063af9671f345d3e40615d9a500)

## What changed

| Area | Baseline behavior | Maintained behavior |
|---|---|---|
| ENU and REP search | Fixed weight caps and estimated windows for the matching parameter `ell` | Enumerate the declared balanced weights and full `ell` range, with cost lower bounds for pruning. Odd block counts use floor/ceiling halves. |
| REP cost formula | The representation count omitted the positions available in cancelling blocks | Depth-2 REP includes the ES24 factor `v**eps_x`. The `legacy_lpn_depth2` option isolates the old formula under the maintained search. |
| Hybrid search | The quick search narrowed guess ranges heuristically | Enumerate all supported `u,q,f`, including endpoints. |
| LWYY SD-ISD and BJMM search | Heuristic windows and stopping rules; BJMM prescribed integer collision budgets | SD-ISD searches feasible even weights and matching lengths. BJMM searches the supported balanced depth-3 model and all legal integer `r1,r2`, including the SD-ISD fallback. |
| AGB 2.0 search | Adaptive outer guesses, inner stopping rules and early returns could miss candidates | Search the declared outer and inner guess ranges for degrees 2–4. Matrix dimensions use integer coefficients and the report retains the unrounded cost. |
| Numerical evaluation | Large intermediate powers could overflow in Hybrid, and LWYY repeatedly evaluated large combinatorial terms | Hybrid uses log-domain sums; LWYY reuses combination calculations and evaluates large list costs in the log domain. |
| Applicability and returned values | Some upstream helpers used finite failure sentinels; the legacy aggregate exposed limited information about coverage | The strict API returns a report for the declared domain. A search budget or unsupported instance raises `SearchIncomplete`. A prescribed SD 2.0 reduction with nonpositive remaining dimension has status `not_applicable`. |

The strict binary entry requires `0 < t < k < N`, `N % t == 0`, and `t·log₂(N/t) < N-k`. A report marked `complete` certifies optimization of its declared finite model. It retains the concrete model's assumptions, including continuous `v` in regular ISD. For historical comparisons use `analysisfor2regular_legacy`; for a bit-for-bit baseline use the original commit, since some legacy helpers also received numerical fixes. [Search policy, grid definitions and REP equation](../RELIABLE_SEARCH.md) · [Regression tests](../test_reliable_search.py)

## Measured effect on binary Ferret

The 2026-12-03 comparison used maintained revision `5ac0797` and the five binary rows of emp-ot's published table. That table used the wangtr baseline with a log-domain Hybrid overflow fix. Across nine common columns, 30 of 45 entries agree at the published one-decimal precision. Gauss, SD 2.0, SD-ISD, Hybrid, PER and ENU agree on every set. Ordinary SD has no published column. [Published comparison values](https://github.com/emp-toolkit/emp-ot/blob/0f52288dea41b7a912eee3ca978144e8e28a8404/docs/lpn-security.md#the-costs-on-the-shipped-sets)

Each cell below gives the published estimate followed by the maintained estimate, in log₂ modeled time at identical binary parameters.

| Algorithm | ferret_b9 | ferret_b10 | ferret_b11 | ferret_b12 | ferret_b13 |
|---|---:|---:|---:|---:|---:|
| BJMM | 211.8 → 211.4 | 217.9 → 217.5 | 222.4 → 222.0 | 227.4 → 226.9 | 232.0 → 231.5 |
| REP | 217.8 → 214.6 | 225.2 → 222.0 | 230.9 → 227.7 | 235.9 → 233.8 | 239.7 → 239.4 |
| AGB 2.0 | 186.2 → 183.9 | 196.4 → 185.3 | 193.5 → 187.5 | 203.7 → 192.2 | 213.5 → 195.2 |

- **BJMM.** At the same outer weights and matching length, moving one bit from `r1` to `r2` gives the improved value on every set. On b12, the prescribed `(23,0)` costs 227.413 bits and `(22,1)` costs 226.948 bits.
- **REP.** Keeping the maintained search and switching only the representation formula back recovers all five published entries. The old formula selects `eps_x=0`; the ES24 formula selects `eps_x=2` in all five cases. This comparison changes the modeled representation count.
- **AGB 2.0.** Evaluating the old cost formula at each new witness reproduces its cost within 1e-7 bit. At those same outer guesses the old inner search skipped the winning inner guess on every set. The comparison isolates an inner-search omission; the separate effect of the outer stopping rules was not measured.

The comparison runner and raw witnesses are maintained in the companion `ReSolved-Artifacts` repository under `research/ferret_lpn_comparison_20261203/` (`verify.py` and `comparison.json`). The runner used equivalent accelerated searches and replayed winning points in the Python estimator. The local Ferret fixture in this estimator covers the **four added algorithms**; use the companion evidence to revisit the nine-column historical comparison.
