"""Finite-domain searches for the binary models used by analysisfor2regular.

No ternary search, patience cutoff, finite failure sentinel, or rounded output
is used here. Resource exhaustion raises SearchIncomplete with a witness.
"""
from functools import lru_cache
from math import comb, log2, sqrt, inf, isfinite
import numpy as np
from .contract import SearchBudget, SearchIncomplete, POLICY_VERSION
from .regular import balanced_regular, logcomb


def logsum(values):
    m=max(values)
    return m+log2(sum(2**(x-m) for x in values))


def hybrid(n,k,w,**limits):
    b=n//w
    budget=SearchBudget("Hybrid",dict(u=[0,b-2],q=[0,w],f="0..w-q",model="binary quadratic hybrid"),**limits)
    if n%w:raise SearchIncomplete("Nonuniform blocks",budget.report("unsupported_model"))
    for u in range(b-1):
        for q in range(w+1):
            for f in range(w-q+1):
                budget.tick()
                if n-w-f-(w-q)*u<=0:continue
                pr=f*log2(1-(u+1)/b)+(w-q-f)*log2(1-u/b)
                l=(n-k)//(b-1)
                n0=k-w-(u+1)*f-(w-f-q)*u
                G1=max(1,(n-k-l*(b-u-2))*(n-k)*(n-k-l*(b-u-2)+n0))
                if n0<=0:
                    cost=log2(G1)-pr
                else:
                    m0=(w-f-q)*(b-u-2)*(b-u-1)/2+f*(b-u-2)*(b-u-3)/2
                    guessed=(b-1)*q;v0=n0-guessed
                    if v0<0:continue
                    if v0==0:
                        G2=G3=1
                    elif v0<=sqrt(2*m0)-2:
                        G2=max(1,v0**4*n0**2/8/log2(max(v0*v0/2,2)))
                        G3=max(1,1.25*(2*v0*v0*guessed+v0*guessed*guessed)+(2.5*v0)**3/log2(max(2.5*v0,2)))
                    else:continue
                    cost=logsum([log2(G1),log2(G2),log2(G3)+q*log2(b)])-pr
                budget.consider(cost,dict(u=u,q=q,f=f))
    return budget.finish()


def sd_isd(n,k,w,**limits):
    budget=SearchBudget("LWYY_SD_ISD",dict(p="all even 0..w",ell="all k+ell even, 0<=ell<n-k-1"),**limits)
    for p in range(0,w+1,2):
        for ell in range(k%2,n-k-1,2):
            budget.tick()
            if p>k+ell or w-p>n-k-ell:continue
            L=logcomb((k+ell)//2,p//2);S=2*L-ell
            pr=logcomb(n-k-ell,w-p)-logcomb(n,w)+2*L
            if pr>1e-9:continue
            pr=min(pr,0)
            gauss=log2((n-k-ell)*n/log2(n-k-ell))
            cost=log2(n)+logsum([gauss,1+L,1+S])-pr
            budget.consider(cost,dict(p=p,ell=ell))
    return budget.finish()


def bjmm(n,k,w,**limits):
    """All integer collision budgets r1/r2; no heuristic formula for them.

    Complete domain of this balanced depth-3 model can be expensive. A finite
    budget explicitly produces SearchIncomplete, never a fake optimized scalar.
    """
    domain=dict(p2="even 0..k+ell",ell="k+ell even, 0<=ell<n-k-1",
                e2="0..p2 with 0<=p1=2(p2-e2)<=k+ell",
                e1="0..p1 with 0<=p=2(p1-e1)<=min(w,k+ell)",
                r1_r2="nonnegative integers, r1+r2<=ell",fallback="complete SD_ISD search")
    budget=SearchBudget("LWYY_BJMM_depth3",domain,**limits)
    # Valid finite incumbent, not a sentinel; included p2=p1=p=0 branch.
    base=sd_isd(n,k,w,**limits)
    budget.consider(base['best']['bits'],dict(fallback="LWYY_SD_ISD",**base['best']['parameters']))
    total=logcomb(n,w)
    for ell in range(k%2,n-k-1,2):
        kl=k+ell
        gauss=log2((n-k-ell)*n/log2(n-k-ell))
        r1,r2=np.indices((ell+1,ell+1))
        valid_r=r1+r2<=ell
        for p2 in range(0,kl+1,2):
            budget.tick()
            S3=logcomb(kl//2,p2//2)
            if log2(n)+logsum([gauss,3+S3])>budget.best['bits']+1e-9:continue
            for e2 in range(max(0,p2-kl//2),p2+1):
                p1=2*(p2-e2)
                mu2=logcomb(p2,e2)+logcomb(kl-p2,p2-e2)-logcomb(kl,p2)
                if not isfinite(mu2):continue
                C3=2*S3-r2;C2=2*C3-r1
                S1=np.minimum(mu2+C2,logcomb(kl,p1)-r1-r2)
                C1=2*S1-ell+r1+r2
                logT=np.logaddexp2(np.logaddexp2(np.logaddexp2(np.logaddexp2(gauss,3+S3),2+C3),1+C2),1+C1)+log2(n)
                for e1 in range(max(0,p1-min(w,kl)//2),p1+1):
                    budget.tick(int(valid_r.sum()))
                    p=2*(p1-e1)
                    if w-p>n-k-ell:continue
                    term3=logcomb(p1,e1)+logcomb(kl-p1,p1-e1)
                    if not isfinite(term3):continue
                    S0=np.minimum(term3-logcomb(kl,p1)+C1,logcomb(kl,p)-ell)
                    pr=logcomb(n-k-ell,w-p)+ell+S0-total
                    cost=logT-pr
                    cost=np.where(valid_r&(pr<=1e-9),cost,np.inf)
                    if np.isnan(cost).any():raise SearchIncomplete("NaN",budget.report("numerical_failure"))
                    idx=np.unravel_index(np.argmin(cost),cost.shape)
                    if isfinite(cost[idx]):
                        budget.consider(float(cost[idx]),dict(p2=p2,ell=ell,e1=e1,e2=e2,r1=int(r1[idx]),r2=int(r2[idx])))
    return budget.finish()


def polynomial_product(a,b):
    return [sum(a[j]*b[i-j] for j in range(i+1)) for i in range(5)]


def agb2(n,k,w,**limits):
    """All supported degree-2..4 outer/inner guesses; exact matrix dimensions.

    Degree coverage is a model boundary, explicitly recorded, not a claimed
    optimization over arbitrary XL degrees. Includes the original unguessed
    algebraic branch and removes patience/degree-2 early-return heuristics.
    """
    b=n//w
    budget=SearchBudget("AGB2",dict(degree=[2,3,4],f=[0,w],mu=[0,b-1],
                  outer="f*mu<=k",inner="2<=fprime<=f, 1<=muprime<=mu",
                  rounding="exact integer matrix sizes; unrounded log cost"),**limits)
    inverse=[1]+[(-1)**j*comb(n-k+j-2,j) for j in range(1,5)]
    @lru_cache(None)
    def sizes(f,mu):
        a=[comb(f,j)*(b-mu-1)**j if j<=f else 0 for j in range(5)]
        c=[comb(w-f,j)*(b-1)**j if j<=w-f else 0 for j in range(5)]
        cols=polynomial_product(a,c); residual=polynomial_product(cols,inverse)
        return ([sum(cols[1:d+1]) for d in (2,3,4)],
                [sum(residual[1:d+1]) for d in (2,3,4)])
    @lru_cache(None)
    def inner_cost(fp,mp,d):
        cols,res=sizes(fp,mp);M=cols[d-2];R=max(res[d-2],1)
        if M<=0:return None
        delta=max(M-R,1)
        A=log2(5.64)+2.8*log2(M)
        if delta>1:A=min(A,log2(M)+2*log2(delta)-log2(log2(delta)))
        B=log2(5.64)+2.8*log2(delta if R>delta else R)
        return max(0,A)-fp*log2(1-mp/b),max(0,B)
    cols,res=sizes(0,0)
    for d in (2,3,4):
        if res[d-2]<1 and cols[d-2]>0:
            budget.consider(log2(3*(k+1))+2*log2(cols[d-2]),dict(f=0,mu=0,degree=d))
    for f in range(2,w+1):
        for mu in range(1,min(b-1,k//f)+1):
            _,res=sizes(f,mu)
            for d in (2,3,4):
                if res[d-2]>=1:continue
                penalty=-f*log2(1-mu/b)
                for fp in range(2,f+1):
                    for mp in range(1,mu+1):
                        budget.tick()
                        parts=inner_cost(fp,mp,d)
                        if parts is None:continue
                        budget.consider(logsum([parts[0],parts[1]+penalty]),dict(f=f,mu=mu,degree=d,fprime=fp,muprime=mp))
    return budget.finish()


def estimate(n,k,w,max_evaluations=None,max_seconds=None,include_bjmm=True):
    from lwyy.hardness_of_lpn import Gauss, SDfor2, SD2for2
    limits=dict(max_evaluations=max_evaluations,max_seconds=max_seconds)
    if not (0<w<k<n and n%w==0 and w*log2(n/w)<n-k):
        raise SearchIncomplete("Unsupported binary balanced instance",dict(status="unsupported_model",n=n,k=k,w=w))
    reports=[]
    for fn in (Gauss,SDfor2,SD2for2):
        budget=SearchBudget(fn.__name__,dict(instance=[n-w,k-w,w],optimization="prescribed formula"))
        if fn is SD2for2 and k-w-int(Gauss(n-w,k-w,w))<=0:
            reports.append(dict(algorithm="SD2for2",status="not_applicable",
                                reason="prescribed reduced secret dimension is nonpositive"))
            continue
        budget.consider(float(fn(n-w,k-w,w)),{})
        reports.append(budget.finish())
    perm=SearchBudget("PER",dict(optimization="closed formula"))
    perm.consider(log2(n)+2*log2(n-k+w)-w*log2(1-(k-w)/n),{})
    reports.append(perm.finish())
    reports.extend([balanced_regular(n,k,w,1,**limits),balanced_regular(n,k,w,2,**limits),
                    hybrid(n,k,w,**limits),agb2(n,k,w,**limits),sd_isd(n-w,k-w,w,**limits)])
    if include_bjmm:reports.append(bjmm(n-w,k-w,w,**limits))
    best=min((r for r in reports if r['status']=='complete'),key=lambda x:x['best']['bits'])
    return dict(bits=best['best']['bits'],status="complete",policy_version=POLICY_VERSION,
                algorithms=reports,best_algorithm=best['algorithm'],
                coverage="binary regular portfolio"+("" if include_bjmm else "; BJMM explicitly excluded"))
