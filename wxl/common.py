"""Shared Hilbert-series and guess-search operations for regular LPN estimates."""
from functools import lru_cache
from math import log2

MAX_DEGREE = 14


class NoCandidate(ValueError):
    """No applicable algebraic candidate was found on the reference search grid."""


def validate_instance(n, k, t, field):
    if any(type(x) is not int for x in (n, k, t)):
        raise ValueError("N, k and t must be integers")
    if not (0 < k < n and t > 0 and n % t == 0):
        raise ValueError("require 0 < k < N and positive t dividing N")
    if field not in ("F2", "large"):
        raise ValueError("field must be F2 or large")
    return n // t


def validate_locality(locality):
    if type(locality) is not int or locality < 1:
        raise ValueError("locality must be a positive integer")


def coefficients(factors, limit):
    """Yield coefficients 0..limit of the product of (1 + a*z)^e factors."""
    values = [1]
    yield 1
    derivative = []
    for j in range(1, limit + 1):
        # Equating coefficients in F' = F * (F'/F) gives an exact recurrence.
        power_sum = sum(e * a**j for a, e in factors)
        derivative.append(power_sum if j % 2 else -power_sum)
        value = sum(x*y for x, y in zip(values, reversed(derivative))) // j
        values.append(value)
        yield value


def solving_degree(factors):
    return next((j for j, c in enumerate(coefficients(factors, MAX_DEGREE))
                 if j >= 2 and c <= 0), None)


def guess_bits(beta, t, u, f, g=0):
    return -f * log2(1 - (u+1)/beta) - (t-g-f) * log2(1 - u/beta)


def search(point, t, max_u, grid_size, max_g=0):
    """Match emp-ot's coarse f grid, local refinement and tuple tie-breaking."""
    grid = {0, 1, 2, 3, 5, 8, 10, 12, 20, 50, 100}
    grid.update(t * j // grid_size for j in range(grid_size + 1))
    coarse = sorted(f for f in grid if f <= t)
    best = None
    for g in range(min(t, max_g) + 1):
        for u in range(max_u + 1):
            @lru_cache(maxsize=None)
            def cost(f):
                return point(u, f, g)

            current = min((p for f in coarse if (p := cost(f)) is not None), default=None)
            if current is None:
                continue
            step = max(1, t // grid_size)
            while True:
                start, stop = max(0, current.f-step), min(t, current.f+step)
                for f in range(start, stop+1, max(1, step//4)):
                    candidate = cost(f)
                    if candidate is not None and candidate < current:
                        current = candidate
                if step == 1:
                    break
                step = max(1, step//4)
            if best is None or current < best:
                best = current
    if best is None:
        raise NoCandidate("no feasible candidate found on the guess grid through degree 14")
    return best
