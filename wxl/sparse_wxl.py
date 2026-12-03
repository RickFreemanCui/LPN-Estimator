"""Sparse-row WXL for primal regular LPN, following emp-ot's cost model."""
from math import comb, log2
from typing import NamedTuple

from .common import (MAX_DEGREE, coefficients, guess_bits, search, solving_degree,
                     validate_instance, validate_locality)


class WXLPoint(NamedTuple):
    bits: float
    u: int
    f: int
    degree: int
    guess_bits: float
    row_weight: float


def _point(n, k, t, locality, beta, u, f, field):
    if u * t + f >= k:
        return None
    b = beta - u - 1
    binary = field == "F2"
    constraints = [(1, k-n), (-1, -1)] if binary else [(-1, n-k-t-1)]
    degree = solving_degree([(b-1, f), (b, t-f)] + constraints)
    if degree is None:
        return None
    row_weight = (locality + 1)**2
    if binary:
        # Residual at the solving degree without block-sum rows.
        without = [(b, f), (b+1, t-f)] + constraints
        residual = list(coefficients(without, degree))[-1]
        monomials = sum(comb(k, j) for j in range(degree + 1))
        block_weight = k * (1 - (1 - 2 / k)**(locality * beta)) / 2
        row_weight += max(0, residual) / monomials * (block_weight - row_weight)
    else:
        monomials = comb(k + degree, degree)
    if row_weight <= 0:
        raise ValueError("the estimated row weight is nonpositive for this instance")
    penalty = guess_bits(beta, t, u, f)
    bits = penalty + log2(3 * row_weight) + 2 * log2(monomials)
    return WXLPoint(bits, u, f, degree, penalty, row_weight)


def sparse_wxl_point(n, k, t, *, locality, u, f, field="F2"):
    """Price one guess. None means too many guesses or no degree through 14."""
    beta = validate_instance(n, k, t, field)
    validate_locality(locality)
    if type(u) is not int or type(f) is not int or not (0 <= u <= beta-3 and 0 <= f <= t):
        raise ValueError("require integer guesses 0 <= u <= N/t-3 and 0 <= f <= t")
    return _point(n, k, t, locality, beta, u, f, field)


def estimate(n, k, t, *, locality, field="F2"):
    """Search the reference 96-interval grid and refine the best guesses."""
    beta = validate_instance(n, k, t, field)
    validate_locality(locality)
    best = search(lambda u,f,g: _point(n,k,t,locality,beta,u,f,field),
                  t, min(beta-3, k//t+2), 96)
    return {
        "algorithm": "sparse WXL", "field": field, "noise": "regular",
        "matrix": "local_with_replacement", "locality": locality,
        "N": n, "k": k, "t": t, "search": "heuristic", "max_degree": MAX_DEGREE,
        **best._asdict(),
    }
