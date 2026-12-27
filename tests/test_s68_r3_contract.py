"""Small, self-contained R3 regressions; synthetic count tables only."""
from fractions import Fraction
import hashlib
import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import TLog_V3_2_5_Universel_Candidate as engine

EXPECTED = "e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc"
SIGN = tuple(1 if i.bit_count()%2 == 0 else -1 for i in range(16))


def rational_tail(counts):
    """Independent enumeration of reciprocal factorial masses, deliberately small fiber."""
    lo=-min(c for c,s in zip(counts,SIGN) if s>0)
    hi=min(c for c,s in zip(counts,SIGN) if s<0)
    obs=math.prod(math.factorial(c) for c in counts)
    total=Fraction(0);selected=Fraction(0)
    for t in range(lo,hi+1):
        denominator=math.prod(math.factorial(c+t*s) for c,s in zip(counts,SIGN))
        w=Fraction(1,denominator)
        total+=w
        if denominator>=obs:selected+=w
    return selected/total


class R3Contract(unittest.TestCase):
    def test_pinned_source(self):
        self.assertEqual(hashlib.sha256(Path(engine.__file__).read_bytes()).hexdigest(),EXPECTED)

    def test_exact_boundary_decision(self):
        c=[5,1,14,2,10,10,17,22,3,12,15,8,11,12,5,21]
        p=rational_tail(c)
        self.assertEqual(p,Fraction(167953,462478))
        alpha=float(p)
        self.assertGreater(p,Fraction.from_float(alpha))
        r=engine.s18_exact4(c,alpha=alpha)
        self.assertEqual(r["p"],alpha)
        self.assertFalse(r["reject"])
        self.assertTrue(r["decision_boundary_sensitive"])
        self.assertEqual(r["decision_numeric_status"],"EXACT_RATIONAL_MASS_VS_BINARY64_ALPHA")

    def test_tail_symmetry_and_underflow(self):
        a=[726,662,670,635,514,544,644,661,761,626,590,679,479,579,625,627]
        b=[761,627,635,670,479,579,679,626,726,661,625,644,514,544,590,662]
        pa=engine.s18_exact4(a);pb=engine.s18_exact4(b)
        self.assertEqual(pa["p"],pb["p"])
        self.assertEqual(pa["reject"],pb["reject"])
        self.assertAlmostEqual(pa["p"],0.006209848353583479,places=13)
        c=[256 if s>0 else 0 for s in SIGN]
        extreme=engine.s18_exact4(c)
        self.assertTrue(extreme["p_underflow"])
        self.assertEqual(extreme["p"],0.)
        self.assertTrue(math.isfinite(extreme["log_p"]))
        self.assertTrue(extreme["reject"])
        self.assertAlmostEqual(extreme["log_p"],-1396.8379150422506,places=8)

    def test_invalid_alpha(self):
        for alpha in (True,False,0.,-.01,1.,float("inf"),float("nan")):
            with self.subTest(alpha=alpha),self.assertRaises(ValueError):
                engine.s18_exact4([4]*16,alpha=alpha)


if __name__=="__main__":
    unittest.main()
