import math
import unittest
import numpy as np
from decimal import Decimal
from reliable_search.contract import SearchIncomplete
from reliable_search.regular import balanced_regular
from reliable_search.binary import hybrid, agb2, bjmm, estimate


class ReliableSearchTests(unittest.TestCase):
    def test_position_factor_by_enumerating_actual_binary_representations(self):
        from itertools import combinations,product
        from reliable_search.regular import representation_count_log
        for w in (8,9):
            half=w//2;v=2;p=4;eps=2
            target={0,2,half*2,(half+1)*2}
            count=0
            for left in combinations(range(half),2):
                for right in combinations(range(half,w),2):
                    for positions in product(range(v),repeat=4):
                        x={block*v+pos for block,pos in zip(left+right,positions)}
                        y=x^target
                        blocks=[coord//v for coord in y]
                        if len(y)==4 and len(set(blocks))==4 and sum(b<half for b in blocks)==2:
                            count+=1
            self.assertEqual(count,64 if w==8 else 96)
            self.assertAlmostEqual(representation_count_log(w,p,eps,v),math.log2(count),places=12)

    def test_hybrid_complete_domain_matches_known_fixed_instance(self):
        r=hybrid(3504,2452,292)
        self.assertAlmostEqual(r['best']['bits'],412.38812832195293,places=9)
        self.assertEqual(r['best']['parameters'],dict(u=7,q=3,f=50))

    def test_regular_window_counterexample_with_legacy_formula(self):
        r=balanced_regular(3504,2452,292,2,representation_model='legacy_lpn_depth2')
        self.assertAlmostEqual(r['best']['bits'],390.1410021721307,places=9)
        self.assertEqual(r['best']['parameters']['p'],80)
        revised=balanced_regular(3504,2452,292,2)
        self.assertLessEqual(revised['best']['bits'],r['best']['bits'])
        self.assertNotEqual(revised['domain']['representation_model'],r['domain']['representation_model'])

    def test_agb_witness_matches_original_matrix_cost_formulas(self):
        from agb2.agb2 import M1for2,M2for2
        n,k,w=96,48,16;b=n//w
        r=agb2(n,k,w);p=r['best']['parameters']
        arrays=[np.zeros((w+1,b+1,3)) for _ in range(2)]
        M=Decimal(M1for2(n,k,w,p['fprime'],p['muprime'],p['degree'],arrays[0]))
        R=Decimal(M2for2(n,k,w,p['fprime'],p['muprime'],p['degree'],arrays[1]))
        delta=max(M-R,Decimal(1))
        A=Decimal(5.64)*M**Decimal(2.8)
        if delta>1:A=min(A,M*delta**2/delta.log10()*Decimal(2).log10())
        B=Decimal(5.64)*(delta if R>delta else R)**Decimal(2.8)
        value=max(A,1)/(1-Decimal(p['muprime'])/b)**p['fprime']+max(B,1)/(1-Decimal(p['mu'])/b)**p['f']
        self.assertAlmostEqual(float(value.log10()/Decimal(2).log10()),r['best']['bits'],places=9)

    def test_budget_failure_retains_witness_but_never_returns_scalar(self):
        with self.assertRaises(SearchIncomplete) as caught:bjmm(80,32,16,max_evaluations=100)
        self.assertEqual(caught.exception.report['status'],'budget_exhausted')
        with self.assertRaises(SearchIncomplete):estimate(96,48,16,max_evaluations=1)
        with self.assertRaises(SearchIncomplete):estimate(96,80,16)

    def test_small_portfolio_including_bjmm_completes(self):
        r=estimate(48,24,8,max_evaluations=5000000)
        self.assertEqual(r['status'],'complete')
        self.assertEqual(len(r['algorithms']),10)
        self.assertIn('LWYY_BJMM_depth3',{a['algorithm'] for a in r['algorithms']})


if __name__=='__main__':unittest.main()
