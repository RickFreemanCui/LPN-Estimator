from lwyy.hardness_of_lpn import *
from hybrid.hybrid_quick import *
from esser.regular_ISD import *
from agb2.agb2 import *

#####################      Bit security of LPN and dual LPN     ###########################
# We propose a non-asymptotic cost of the information set decoding algorithm, Pooled Gauss attack, and statistical decoding attack
# against the LPN problem over finite fields F_q or a ring Z_{2^\lambda} with parameters

# LPN parameters: N (number of queries),
#                k (length of secret),
#                t (Hamming weight of noise),
#                q (size of field) and
#                lambda (bit size of ring)

# dual LPN parametersï¼šn (corresponding to the number of COT/VOLE correlations),
#                     N (number of queries),
#                     t (Hamming weight of noise),
#                     q (size of field) and
#                     lambda (bit size of ring)

# noise parameters: exact or regular. Noise parameters can be either exact or regular. Default functions apply to exact noise, unless labeled as "regular".


def analysisfor2(N, k, t):
    # LWYY
    T1 = Gauss(N, k, t)
    print(f"Gauss={T1}")
    T2 = SDfor2(N, k, t)
    print(f"SD={T2}")
    T3 = SD2for2(N, k, t)
    print(f"SD2={T3}")
    T4 = SD_ISD(N, k, t)
    print(f"SDISD={T4}")
    T5 = BJMM_ISD(N, k, t)
    print(f"BJMM={T5}")


    return min(T1, T2, T3, T4, T5)


def analysisfor2regular_legacy(N, k, t):
    # LWYY
    # T1 = AGBfor2(N, k, t)
    # print(f"T1={T1}")

    N1 = N - t
    k1 = k - t
    T2 = analysisfor2(N1, k1, t)
    # print(f"T2={T2}")

    # hybrid
    T3 = hybrid_2_quick(N,k,t)

    # esser
    T4 = permutation_based_concrete_cost(N,k,t)
    T5 = enumeration_based_concrete_cost(N,k,t)
    T6 = representation_based_concrete_cost_depth_2(N,k,t)

    # agb2
    T7 = OurAGB2for2(N,k,t)

    # dbg
    print(f"ISD={T2} HYB={T3} PER={T4} ENU={T5} REP={T6} AGB2={T7}")

    return min(T2, T3, T4, T5, T6, T7)


def analysisfordual2(n, N, t):
    k = N - n
    return analysisfor2(N, k, t)


def analysisfordual2regular(n, N, t):
    k = N - n

    return analysisfor2regular(N, k, t)


def analysisforq(N, k, t, q):
    # LWYY
    T1 = SD_ISD_q(N, k, t, q)
    T2 = SDforq(N, k, t)
    T3 = Gauss(N, k, t)
    T4 = SD2forq(N, k, t, q)

    return min(T1, T2, T3, T4)


def analysisforqregular(N, k, t, q):
    # LWYY
    T1 = AGBforq(N, k, t)
    T2 = analysisforq(N, k, t, q)

    # hybrid
    T3 = hybrid_bigq_quick(N,k,t)

    # esser
    T4 = permutation_based_concrete_cost_bigq(N, k, t)

    # agb
    T5 = OurAGB2forq(N,k,t)

    # dbg
    print(f"AGB={T1} ISD={T2} HYB={T3} RISD={T4} AGB2={T5}")

    return min(T1, T2, T3, T4, T5)


def analysisfordualq(n, N, t, q):
    k = N - n

    return analysisforq(N, k, t, q)


def analysisfordualqregular(n, N, t, q):
    k = N - n
    return analysisforqregular(N, k, t, q)


def analysisfor2lambda(N, k, t, lam):
    t = min(t, int(t * pow(2, lam - 1) / (pow(2, lam) - 1) + 1))

    return analysisfor2(N, k, t)


def analysisfor2lambdaregular(N, k, t, lam):
    return analysisfor2lambda(N, k, t, lam)


def analysisfordual2lambda(n, N, t, lam):
    k = N - n

    return analysisfor2lambda(N, k, t, lam)


def analysisfordual2lambdaregular(n, N, t, lam):
    k = N - n

    return analysisfordual2lambda(n, N, t, lam)



def analysisfor2regular_report(N, k, t, **search_limits):
    """Strict, versioned finite-domain binary report; raises if incomplete."""
    from reliable_search.binary import estimate
    return estimate(N, k, t, **search_limits)


def analysisfor2regular(N, k, t, **search_limits):
    """Return a scalar only after the complete supported portfolio finishes."""
    return analysisfor2regular_report(N, k, t, **search_limits)["bits"]


def analysisfor2sparseregular_report(N, k, t, *, locality):
    """Estimate sparse-row WXL on binary primal regular LPN."""
    from wxl.sparse_wxl import estimate
    return estimate(N, k, t, locality=locality)


def analysisforregular_attacks(N, k, t, *, field="F2", algorithm="all", locality=None):
    """Report emp-ot's applicable regular-LPN estimates and lowest evaluated cost."""
    from wxl import furue_aikawa, sparse_wxl
    from wxl.common import NoCandidate, validate_instance, validate_locality
    from restricted_isd import restricted_isd

    validate_instance(N, k, t, field)
    available = ["xfl", "wxl"]
    if locality is not None:
        validate_locality(locality)
        available.extend(["restricted_isd", "sparse_wxl"])
    if algorithm != "all" and algorithm not in available:
        raise ValueError("select an applicable algorithm; sparse_wxl and restricted_isd require locality")

    results = {}
    for name in available if algorithm == "all" else [algorithm]:
        try:
            if name in ("xfl", "wxl"):
                report = furue_aikawa.estimate(N, k, t, field=field, algorithm=name)
            elif name == "restricted_isd":
                report = restricted_isd.estimate(N, k, t, field=field, locality=locality)
            else:
                report = sparse_wxl.estimate(N, k, t, field=field, locality=locality)
        except NoCandidate as exc:
            results[name] = {"status": "no_candidate", "reason": str(exc)}
        else:
            results[name] = {**report, "status": "estimated"}
    evaluated = [name for name in results if results[name]["status"] == "estimated"]
    lowest = min(evaluated, key=lambda name: results[name]["bits"], default=None)
    return dict(N=N, k=k, t=t, field=field, locality=locality, algorithms=results,
                lowest_algorithm=lowest, lowest_bits=results[lowest]["bits"] if lowest else None)
