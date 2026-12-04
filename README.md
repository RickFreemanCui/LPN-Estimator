# (Sparse) LPN Estimator

(Sparse) LPN Estimator is an independently maintained Python toolkit for estimating classical attack costs for Learning Parity with Noise (LPN) and regular syndrome decoding (RSD). It supports LPN with a uniformly random public matrix and, optionally, LPN with a sparse public matrix of specified locality. Development takes place in [RickFreemanCui/LPN-Estimator](https://github.com/RickFreemanCui/LPN-Estimator).

## Quick start

From the repository root, create a Python 3 environment and install NumPy and SciPy.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install numpy scipy
```

The following commands use the same binary dimensions and regular noise as `ferret_b12`. The first evaluates XFL and WXL for a uniformly random matrix. The second uses Ferret’s 10-local matrix distribution and adds the two estimates that exploit its sparsity.

```sh
python console.py N=17203200 k=524288 t=4200 regular field=F2 attack=all
python console.py N=17203200 k=524288 t=4200 regular field=F2 locality=10 attack=all
```

| Public matrix | Matrix parameter | Dense XFL | Dense WXL | Restricted ISD | Sparse WXL |
|---|---|---:|---:|---:|---:|
| Uniformly random | Omit `locality` | 168.6 | 168.2 | — | — |
| Ferret, 10-local | `locality=10` | 168.6 | 168.2 | 146.6 | **141.2** |

Each number is the base-2 logarithm of a modeled operation count. For the 10-local matrix, the lowest estimate is sparse WXL at degree 3, with guess parameters `u=16` and `f=546`. The model counts time and leaves memory uncharged. Large-field estimates use the reference model's operation units without a field-to-bit cost conversion.

## Choose the instance and attack

For primal regular LPN, the public matrix has `k` rows (secret coordinates) and `N` columns (samples). The noise has one designated error position per block across `t` equal blocks of size `N/t`. Use the full sample count for one instance. For Ferret, this includes samples reserved to refill the next round.

For a **standard uniformly random matrix**, omit `locality`. For a **sparse matrix**, set `locality=d`, where each column draws `d` secret coordinates **with replacement**. Repeated indices cancel in pairs over F₂. The `regular` argument specifies the noise distribution in both cases.

| Public matrix | CLI arguments after `N=… k=… t=… regular` | Estimates returned |
|---|---|---|
| Uniformly random, binary field | No further arguments | Gauss, SD, SD 2.0, SD-ISD, BJMM, PER, ENU, depth-2 REP, Hybrid and AGB 2.0 on supported near-unique instances |
| Uniformly random | `attack=all` | Dense XFL and WXL. Use `attack=xfl` or `attack=wxl` to select one. |
| Sparse, 10-local example | `locality=10 attack=restricted_isd` or `locality=10 attack=sparse_wxl` | The selected locality-aware estimate. In the binary field, `locality=10` alone selects sparse WXL. |
| Sparse, 10-local example | `locality=10 attack=all` | Restricted ISD and sparse WXL use `locality`. The report also includes dense XFL and WXL as baselines calculated from the same `N, k, t` and field. |

The `attack=` interface accepts `field=F2` (default) and `field=large` (the emp-ot large-field model). Its minimum covers the algorithms selected in that call. The inherited interfaces for exact-weight noise, dual LPN and a specified field size `q` are also available in [console.py](console.py) and [all_estimator.py](all_estimator.py).

## Python API and search semantics

Use the report API to inspect the winning algorithm and its parameters. For the large-field `ferret_b9` instance, restricted ISD gives the lowest of the four estimates.

```python
from all_estimator import analysisforregular_attacks

report = analysisforregular_attacks(1228800, 65536, 2400, field="large", locality=10)
winner = report["lowest_algorithm"]
print(winner, round(report["lowest_bits"], 1))  # restricted_isd 148.8
print(report["algorithms"][winner]["ratio"])    # retained coordinate fraction
```

- **Dense XFL and WXL** use the Furue–Aikawa models with separate degree calculations for F₂ and large fields. They search whole-block guesses up to `g=6` and refine a 48-interval grid for `f`.
- **Sparse WXL** prices matrix–vector products using the sparsity of the Macaulay rows. It uses a 96-interval grid and `g=0`. All three algebraic estimates search through degree 14 and report the best guess found. An unsuccessful grid search has status `no_candidate`.
- **Restricted ISD** uses greedy peeling to estimate the fraction of coordinates that retain enough samples for elimination. The simulation uses dimension 16,384 and seed 1. Both field settings use the reference implementation's binary parity rule when generating simulated supports. The large-field estimate inherits this approximation.

For the binary regular-LPN portfolio, use the finite-domain report API.

```python
from all_estimator import analysisfor2regular_report

report = analysisfor2regular_report(48, 24, 8)
print(report["status"], report["bits"])
```

A `complete` report certifies optimization over the declared finite search domains. The maintained search covers all supported integer collision budgets in BJMM, expands the AGB 2.0 guess search, and includes the ES24 position factor in depth-2 REP. Large instances can be expensive. A resource limit such as `max_seconds` applies per algorithm, and exhaustion raises `SearchIncomplete` with a partial report. [Search policy and supported domain](RELIABLE_SEARCH.md)

## Validation

```sh
python -m unittest discover -v
```

The regression suite checks all 40 published Ferret entries across five parameter sets, two fields and four algorithms. It also compares unrounded costs, algebraic guess parameters, solving degrees and peeling ratios against the fixed emp-ot reference. Separate tests exercise the binary finite-domain search and its budget handling. [Reference values](testdata/emp_ot_ferret.json) · [Ferret parameter tables](https://github.com/emp-toolkit/emp-ot/blob/0f52288dea41b7a912eee3ca978144e8e28a8404/docs/lpn-security.md#the-costs-on-the-shipped-sets)

## Provenance and citation

The [algorithm register](docs/README.md) maps each maintained estimate to its source and Python entry point. The [corrections record](docs/upstream-corrections.md) traces changes from the original estimator and their effect on the binary Ferret sets.

This project builds on the LPN estimator of Yu, Yang, Wang, Wang, Wang, Liu, Hao and Li, starting from commit `969ef60`. When reporting results, cite the software version used and the attack model underlying the reported cost. Record the commit, estimator entry point, field and public matrix distribution (including locality for sparse matrices). [Original estimator repository](https://github.com/1234wangtr/Code_estimators/tree/969ef60c30cb84c25502d6b7c968f43a362bb438)

- **LWYY22** — Cost estimates for information-set decoding (ISD), algebraic attacks (AGB) and statistical decoding (SD) on LPN instances. [Liu et al., ePrint 2022/712](https://eprint.iacr.org/2022/712)
- **Hybrid** — A hybrid ISD and algebraic attack on regular syndrome decoding. [Wang et al., ePrint 2025/1284](https://eprint.iacr.org/2025/1284)
- **ES24** — Permutation, enumeration and representation algorithms for regular ISD. [Esser and Santini, ePrint 2023/1568](https://eprint.iacr.org/2023/1568)
- **AGB 2.0** — A refined algebraic attack on regular syndrome decoding. [Liu et al., ePrint 2025/1476](https://eprint.iacr.org/2025/1476)
- **Dense XFL** — The Furue–Aikawa XFL estimate for a dense public matrix, using emp-ot’s field-specific degree calculation. [Furue and Aikawa, Eq. (8)](https://eprint.iacr.org/2026/2470) · [emp-ot model](https://github.com/emp-toolkit/emp-ot/blob/0f52288dea41b7a912eee3ca978144e8e28a8404/docs/lpn-security.md#evaluating-furueaikawa)
- **Dense WXL** — The Furue–Aikawa WXL estimate with Wiedemann matrix–vector products priced for a dense public matrix. [Furue and Aikawa, Eq. (9)](https://eprint.iacr.org/2026/2470)
- **Sparse WXL** — emp-ot’s adaptation of WXL that uses the row weights induced by a sparse public matrix. [emp-ot sparse-row analysis](https://github.com/emp-toolkit/emp-ot/blob/0f52288dea41b7a912eee3ca978144e8e28a8404/docs/lpn-security.md#wxl-over-sparse-rows)
- **Restricted ISD** — emp-ot uses greedy peeling to select a coordinate subset, then estimates the cost of elimination on samples supported inside it. The filtering step follows Agrawal, Bagchi and Kumar. [Agrawal et al., Algorithm 1](https://eprint.iacr.org/2026/614) · [emp-ot restricted ISD analysis](https://github.com/emp-toolkit/emp-ot/blob/0f52288dea41b7a912eee3ca978144e8e28a8404/docs/lpn-security.md#restricted-isd)

### Maintained (Sparse) LPN Estimator (2026)

```bibtex
@misc{YYW+26,
  author = {Yu Yu and Kang Yang and Xiao Wang and Anyu Wang and Tianrui Wang and Hanlin Liu and Xinpeng Hao and Juanru Li and Hongrui Cui},
  title = {Estimator of {LPN} problems over any finite fields and power-of-two rings for {PCG} and {MPC} applications},
  howpublished = {https://github.com/RickFreemanCui/LPN-Estimator},
  note = {(Sparse) LPN Estimator, independently maintained version},
  year = {2026}
}
```
