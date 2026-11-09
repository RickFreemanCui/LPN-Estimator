# Maintained binary regular-LPN search policy

This fork starts from upstream `969ef60c30cb84c25502d6b7c968f43a362bb438`.
The default `analysisfor2regular(N,k,w)` now returns a scalar only after the
strict supported portfolio completes. For provenance and diagnostics use:

```python
from all_estimator import analysisfor2regular_report
report = analysisfor2regular_report(N, k, w, max_seconds=60)
```

`analysisfor2regular_legacy` preserves the former aggregate for historical
reproduction. Individual old helper modules also remain available for scalar
cross-checks. Their heuristic return values are not completion certificates.
The strict implementation is in `reliable_search/` and needs NumPy and SciPy,
as does the existing estimator. Policy: `finite-domain-rsd-v2`.

## Completion semantics

`complete` means exhaustion of the explicitly reported finite domain, with safe
cost lower-bound pruning. A timeout, evaluation limit, numerical failure, or
unsupported instance raises `SearchIncomplete`. The exception contains a partial
report and must not be converted into a fake optimum or a finite failure sentinel.
The aggregate does not accept a partial attack portfolio. Cache the complete
report plus source/model fingerprints; legacy bare scalars are incompatible.
Completion is not a cryptographic security proof or a claim to cover all attacks.
The strict portfolio requires `w*log2(N/w) < N-k`; many-solution regimes need a
separate solution-count and applicability analysis and are not silently accepted.

## Search fixes

* Enum and depth-2 Rep enumerate natural p/epsilon bounds and the full ell
  interval. No p=30/40 caps, excluded-endpoint warnings, or heuristic windows.
* Binary Hybrid enumerates every supported u, q, and f, including endpoints;
  it does not assume convexity across infeasible plateaus.
* LWYY SD-ISD searches all feasible even p and ell with explicit parity. LWYY
  BJMM searches the supported balanced depth-3 weights, cancellations, ell,
  and **all** nonnegative integer r1/r2 with r1+r2<=ell. There is no ell/8
  cutoff, +8/+30 early stop, or prescribed r1/r2 optimizer. The SD-ISD fallback
  is explicitly recorded. These full domains can be very expensive.
* AGB2 enumerates all supported degree-2..4 outer guesses and inner guesses,
  without adaptive f steps, patience budgets, or the degree-2 early return.
  Matrix dimensions are evaluated as integer polynomial coefficients; returned
  bit costs are not rounded to two decimals. The model retains f*mu<=k,
  2<=fprime<=f, 1<=muprime<=mu. Higher XL degrees are not implemented.
* Finite 223/999/1000 failure sentinels are not used in the strict algorithms.
  SD2's prescribed reduction with nonpositive remaining secret dimension is
  explicitly reported as not applicable, rather than yielding NaN/infinity.

## Formula changes, separate from search fixes

The default depth-2 Rep model is **ES24**, not the legacy LPN formula. For even
w the balanced representation count is

```
R = binom(p/2,p/4)^2 * binom((w-p)/2,eps_x/2)^2 * v^eps_x
```

The legacy implementation omitted `v^eps_x`, although the list costs retained v.
The factor counts the possible positions in the cancelling blocks; see ES24
Section 4.3, Equation (16), and Appendix A.1:
<https://eprint.iacr.org/2023/1568>.
Direct enumeration in tests verifies this factor for both even and odd block
counts. To isolate search improvements with the old representation expression:

```python
from reliable_search.regular import balanced_regular
legacy_expression = balanced_regular(N,k,w,depth=2,
                                    representation_model="legacy_lpn_depth2")
```

The report records this model choice. The old-expression option does not restore
old search truncations. Odd w uses separate floor/ceil block halves; continuous
v remains the Appendix A.1 approximation. Floors near integer log2 counts are
checked using exact rational arithmetic. None of this removes the underlying
list-distribution, algebraic-regularity, or linear-algebra cost assumptions.

## Validation

```sh
PYTHONPATH=. python -m unittest test_reliable_search -v
```

Tests include direct enumeration of binary representations, original scalar
matrix-cost replay, a full-domain Hybrid regression, the old Rep window
counterexample, a complete small portfolio, and budget-failure propagation.
