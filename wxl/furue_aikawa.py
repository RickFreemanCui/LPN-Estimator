"""Dense XFL and WXL. Cost conventions follow emp-ot's Furue–Aikawa estimates."""
from math import log2
from typing import NamedTuple

from .common import (MAX_DEGREE, coefficients, guess_bits, search, solving_degree,
                     validate_instance)

OMEGA = 2.8
MAX_WHOLE_BLOCKS = 6


class DensePoint(NamedTuple):
    bits: float
    u: int
    f: int
    g: int
    degree: int


def _log_sum(terms):
    largest = max(terms)
    return largest + log2(sum(2**(x-largest) for x in terms))


def _remaining_blocks(checks, a, b, f, count):
    """Eliminate variables from size-a blocks first. Return full blocks and remainder."""
    if checks < f*a:
        eliminated, offset = divmod(checks, a)
        return f-eliminated-1, count-f, a-offset
    eliminated, offset = divmod(checks-f*a, b)
    return 0, count-f-eliminated-1, b-offset


def _point(n, k, t, beta, field, algorithm, u, f, g):
    binary = field == "F2"
    whole_size = beta-1 if binary else beta
    dimension = k-t if binary else k
    guessed = u*(t-g) + f
    if f+g > t or guessed + whole_size*g >= dimension:
        return None
    a = whole_size-u-1
    b = a+1
    checks = n-k
    # Rank series with every guess; XFL also needs the series of its core block.
    factors = [(beta-u-2, f), (beta-u-1, t-g-f)]
    if binary:
        core = factors + [(1, -checks), (-1, -1)]
        full = core + ([(1, g)] if algorithm == "xfl" else [])
    else:
        full = factors + [(-1, checks-t-1)]
        core = factors + [(-1, checks-t+g-1)]
    degree = solving_degree(full)
    if degree is None:
        return None

    ca, cb, remainder = _remaining_blocks(checks, a, b, f, t-g)
    if cb < 0:
        return None
    shift = 0 if binary else 1
    base = [(remainder-shift, 1), (a-shift, ca), (b-shift, cb)]
    affine_power = -1 if binary else -(ca+cb+2)
    matrix = base + [(-1, affine_power)]
    if binary:
        reduced = matrix if algorithm == "wxl" else matrix + [(1, g)]
    else:
        reduced = base + [(-1, affine_power-g)]
    reduced_cols = list(coefficients(reduced, degree))

    eliminated = (checks // whole_size) * a
    variables = n - (t if binary else 0) - guessed
    if binary:
        elimination = checks * max(checks-eliminated, 1) * max(variables-eliminated, 1)
    else:
        elimination = checks * (checks-eliminated) * (variables-eliminated)
    terms = [log2(elimination)] if elimination > 0 else []
    whole_guess = g * log2(beta)
    if algorithm == "wxl":
        terms.append(log2(3 * reduced_cols[2]) + 2*log2(reduced_cols[degree]) + whole_guess)
    else:
        corank_term = list(coefficients(core, degree))[-1]
        if corank_term > 0:
            return None
        cols = list(coefficients(matrix, degree))
        augmented = base + [(beta-1, g), (-1, affine_power if binary else affine_power-g)]
        aug_cols = list(coefficients(augmented, degree))
        size = cols[degree]
        terms.append(OMEGA * log2(size))
        if aug_cols[2] > cols[2]:
            terms.append(2*log2(size) + log2(aug_cols[2]-cols[2]))
        if corank_term < 0 and aug_cols[degree] > size:
            terms.append(log2(size) + log2(-corank_term) + log2(aug_cols[degree]-size))
        if reduced_cols[degree] > size:
            terms.append(OMEGA * log2(reduced_cols[degree]-size) + whole_guess)
    bits = guess_bits(beta,t,u,f,g) + _log_sum(terms)
    return DensePoint(bits, u, f, g, degree)


def _validate(n, k, t, field, algorithm):
    beta = validate_instance(n, k, t, field)
    if algorithm not in ("xfl", "wxl"):
        raise ValueError("dense algorithm must be xfl or wxl")
    return beta


def dense_point(n, k, t, *, field, algorithm, u, f, g):
    """Evaluate one admissible guess; return None for an infeasible candidate."""
    beta = _validate(n, k, t, field, algorithm)
    if (any(type(x) is not int for x in (u, f, g))
            or not (0 <= u <= beta-(3 if field == "F2" else 2) and 0 <= f <= t and 0 <= g <= t)):
        raise ValueError("invalid dense XFL/WXL guess")
    return _point(n,k,t,beta,field,algorithm,u,f,g)


def estimate(n, k, t, *, field, algorithm):
    beta = _validate(n, k, t, field, algorithm)
    max_u = min(beta-(3 if field == "F2" else 2), k//t+2)
    best = search(lambda u,f,g: _point(n,k,t,beta,field,algorithm,u,f,g),
                  t, max_u, 48, MAX_WHOLE_BLOCKS)
    return dict(algorithm=algorithm.upper(), field=field, noise="regular", matrix="dense",
                N=n, k=k, t=t, search="heuristic", max_degree=MAX_DEGREE,
                max_whole_blocks=MAX_WHOLE_BLOCKS, **best._asdict())
