"""Restricted ISD with the scaled peeling simulation used in emp-ot."""
from array import array
from collections import Counter
from functools import lru_cache
from heapq import heapify, heappop, heappush
from math import log2
from random import Random

from wxl.common import validate_instance, validate_locality


@lru_cache(maxsize=32)
def peeling_ratio(samples_per_variable, locality, sim_k=1 << 14, seed=1):
    """Measure the smallest surviving fraction with enough samples for elimination."""
    validate_locality(locality)
    if samples_per_variable <= 1 or type(sim_k) is not int or sim_k < 1:
        raise ValueError("peeling requires N/k > 1 and a positive simulation dimension")
    rng = Random(seed)
    count = round(samples_per_variable * sim_k)
    # Flat arrays store the two incidence directions without per-entry Python objects.
    supports = array("I")
    offsets = array("L", [0])
    incident = [array("L") for _ in range(sim_k)]
    for j in range(count):
        draws = Counter(rng.randrange(sim_k) for _ in range(locality))
        for v, occurrences in draws.items():
            if occurrences % 2:
                supports.append(v)
                incident[v].append(j)
        offsets.append(len(supports))

    degree = [len(cols) for cols in incident]
    heap = [(dv, v) for v, dv in enumerate(degree)]
    heapify(heap)
    alive = bytearray([1]) * count
    remaining = count
    best = sim_k
    for size in range(sim_k, 0, -1):
        if remaining >= size:
            best = size
        dv, vertex = heappop(heap)
        while dv != degree[vertex]:
            dv, vertex = heappop(heap)
        degree[vertex] = -1
        changed = set()
        for j in incident[vertex]:
            if alive[j]:
                alive[j] = 0
                remaining -= 1
                for v in supports[offsets[j]:offsets[j+1]]:
                    if v != vertex:
                        degree[v] -= 1
                        changed.add(v)
        # Degree then vertex ID determines ties, including after a heap rebuild.
        if len(heap) > 3 * size:
            heap = [(dv, v) for v, dv in enumerate(degree) if dv >= 0]
            heapify(heap)
        else:
            for v in changed:
                heappush(heap, (degree[v], v))
    return best / sim_k


def cost_at_ratio(n, k, t, *, locality, ratio):
    validate_instance(n, k, t, "F2")
    validate_locality(locality)
    if not 0 < ratio <= 1 or t == n:
        raise ValueError("restricted ISD requires 0 < ratio <= 1 and t < N")
    size = ratio*k
    return -size*log2(1-t/n) + log2(3*locality*size**2)


def estimate(n, k, t, *, field, locality, sim_k=1 << 14, seed=1):
    validate_instance(n, k, t, field)
    if t == n:
        raise ValueError("restricted ISD requires t < N")
    ratio = peeling_ratio(n/k, locality, sim_k, seed)
    return dict(algorithm="restricted ISD", field=field, noise="regular",
                matrix="local_with_replacement", N=n, k=k, t=t, locality=locality,
                search="peeling_simulation", support_model="binary_parity", sim_k=sim_k,
                seed=seed, ratio=ratio, bits=cost_at_ratio(n,k,t,locality=locality,ratio=ratio))
