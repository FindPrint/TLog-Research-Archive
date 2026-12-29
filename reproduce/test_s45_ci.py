"""Fail-closed classification contracts; independent of scientific benchmarks."""
import unittest
import copy
import verify_s45_ci as v
import qualify_s45_profiles as q

class GateTests(unittest.TestCase):
    def setUp(self):
        self.early={path:digest for _,path,digest in q.EARLY}
        self.avx2={"helpers.json":q.AVX2["helpers.json"],"ranks.json":q.AVX2["ranks.json"]}
        self.runtime={"python":"3.12.16","numpy":"2.3.5","scipy":"1.17.0","pools":[{"internal_api":"openblas","architecture":"Haswell","num_threads":1} for _ in range(2)],"cpu_features":{"AVX":True,"AVX2":True,"FMA3":True,"F16C":True,"AVX512F":False},"cpu_dispatch":["AVX2","AVX512F"]}
        self.log="Other tests succeed\nFAIL: Synthetic bank differs: helpers.json\n"
    def state(self,rc=1,**kw):
        return v.classify_native(rc,kw.get("runtime",self.runtime),kw.get("early",self.early),kw.get("observed",self.avx2),kw.get("log",self.log))
    def test_original(self):self.assertEqual(self.state(0,observed=q.HIST),"HISTORICAL_BYTE_EXACT")
    def test_avx2_distinct(self):self.assertEqual(self.state(),"HISTORICAL_NOT_BYTE_EXACT_KNOWN_AVX2")
    def test_wrong_output(self):self.assertEqual(self.state(observed={**self.avx2,"helpers.json":"0"*64}),"FAIL_UNQUALIFIED_NATIVE_RESULT")
    def test_unknown_profile(self):
        r=copy.deepcopy(self.runtime);r["pools"][1]["architecture"]="Zen"
        self.assertEqual(self.state(runtime=r),"FAIL_UNQUALIFIED_NATIVE_RESULT")
    def test_unexpected_native_white(self):self.assertEqual(self.state(observed={**self.avx2,"white_00.json":q.AVX2["white_00.json"]}),"FAIL_UNQUALIFIED_NATIVE_RESULT")
    def test_earlier_corruption(self):self.assertEqual(self.state(early={}),"FAIL_EARLY_HISTORY")
    def test_false_success(self):self.assertEqual(self.state(0),"FAIL_UNQUALIFIED_NATIVE_RESULT")
    def test_wrong_exit(self):self.assertEqual(self.state(2),"FAIL_UNQUALIFIED_NATIVE_RESULT")
    def test_additional_failure(self):self.assertEqual(self.state(log="FAIL: something else\n"+self.log),"FAIL_UNQUALIFIED_NATIVE_RESULT")
    def test_wrong_final_line(self):self.assertEqual(self.state(log=self.log+"Unexpected output"),"FAIL_UNQUALIFIED_NATIVE_RESULT")
    def test_avx512_enabled(self):
        r=copy.deepcopy(self.runtime);r["cpu_features"]["AVX512F"]=True
        self.assertEqual(self.state(runtime=r),"FAIL_UNQUALIFIED_NATIVE_RESULT")
    def test_multithread(self):
        r=copy.deepcopy(self.runtime);r["pools"][0]["num_threads"]=2
        self.assertEqual(self.state(runtime=r),"FAIL_UNQUALIFIED_NATIVE_RESULT")
    def test_actual_avx2_is_not_historical(self):self.assertNotEqual(q.HIST,q.AVX2)
if __name__=="__main__":unittest.main()
