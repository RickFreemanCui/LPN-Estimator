# Maintaining Sparse LPN Estimator

Start with the [algorithm register](docs/README.md) to find the paper, concrete model and active code path. Consult the [wangtr baseline and corrections](docs/upstream-corrections.md) before reusing a historical result. Keep those records current when changing a formula, search domain, public selector or reference fixture. The [finite-domain policy](RELIABLE_SEARCH.md) defines completion for the binary regular-LPN portfolio.

Run `python -m unittest discover -v` from the repository root after estimator changes. Keep model revisions and search-only improvements distinguishable in comparisons.
