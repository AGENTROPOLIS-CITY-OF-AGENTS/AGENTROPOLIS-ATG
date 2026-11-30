import hashlib
import json
from random import Random
from unittest import TestCase
from unittest.mock import patch

try:
    from . import parallel_reference as p
except ImportError:
    import parallel_reference as p

BASE={"kernel":"matrix_multiply","a":[[1,2,3],[-1,0,2]],"b":[[4,-2],[0,5],[7,1]],"max_units":4096,"tolerance":0,"requires_planning":False}

def job(**over):
    return p.run_json(p.canonical({**BASE,**over}))

class Reference(TestCase):
    def check_deny(self,r,why):
        self.assertEqual((r["status"],r["reason"]),("DENY",why))
        self.assertIsNone(r["result"])
        self.assertIsNone(r["actual_target"])
        self.assertFalse(r["dispatch_performed"])
    def check_escalate(self,r,why,attempts):
        self.assertEqual((r["status"],r["reason"],r["verification_attempts"]),("ESCALATE",why,attempts))
        self.assertEqual(r["escalation"]["target"],"HERMES")
        self.assertEqual(r["escalation"]["mode"],"RECOMMENDATION_ONLY")
        self.assertFalse(r["dispatch_performed"])
        self.assertIsNone(r["result"])
    def test_multiply(self):
        r=job()
        self.assertEqual((r["status"],r["result"],r["threads"],r["kernel_units"]),("PASS_LOCAL_VERIFY",[[25,11],[10,4]],4,12))
    def test_int_add(self):
        self.assertEqual(job(kernel="matrix_add",a=[[-1,3]],b=[[2,-7]],max_units=2)["result"],[[1,-4]])
    def test_incompatible(self):
        for k in ("matrix_add","matrix_multiply"):
            self.check_deny(job(kernel=k,b=[[2]]),"INCOMPATIBLE_SHAPES")
    def test_shapes(self):
        for x in ([],[[1],[]],[[1,2],[1]],[[1]*17],[[1]]*17):
            self.check_deny(job(a=x),"MATRIX_SHAPE")
    def test_int_only(self):
        for x in (True,"1",None,1_000_001):
            self.check_deny(job(a=[[x]]),"MATRIX_VALUE")
        self.check_deny(job(a=[[1.0]]),"INTEGER_MATRIX_ONLY")
    def test_bounds(self):
        a=[[1_000_000]*16]*16
        self.assertEqual(job(a=a,b=a,max_units=4096)["result"][0][0],16_000_000_000_000)
        self.check_deny(job(a=a,b=a,max_units=4095),"OPERATION_BUDGET")
    def test_parse_denials(self):
        for raw,reason in [(b"x","INVALID_JSON"),(b"\xff","INVALID_JSON"),(b"{}", "REQUEST_SHAPE"),
                           (b'{"a":1,"a":2}',"DUPLICATE_FIELD"),(b" "*32769,"BYTE_LIMIT_OR_TYPE")]:
            self.check_deny(p.run_json(raw),reason)
    def test_contract_denials(self):
        for kwargs,why in [({"max_units":True},"OPERATION_BUDGET"),({"tolerance":-1},"TOLERANCE"),
                           ({"requires_planning":0},"REQUEST_FIELD"),({"kernel":"not valid"},"REQUEST_FIELD")]:
            self.check_deny(job(**kwargs),why)
    def test_router_miss_and_planning(self):
        self.check_escalate(job(kernel="not_registered"),"KERNEL_NOT_REGISTERED",0)
        self.check_escalate(job(requires_planning=True),"PLANNING_REQUIRED",0)
    def test_numeric_diff_escalation(self):
        with patch.object(p,"execute",return_value=[[26,11],[10,4]]):
            self.check_escalate(job(),"NUMERICAL_TOLERANCE",1)
            self.assertEqual(job(tolerance=1)["status"],"PASS_LOCAL_VERIFY")
    def test_two_verifies_then_escalation(self):
        with patch.object(p,"execute",return_value=[]), patch.object(p,"reference",wraps=p.reference) as check:
            self.check_escalate(job(),"VERIFY_FAILED_TWICE",2)
            self.assertEqual(check.call_count,2)
    def test_receipt_recompute_and_tamper(self):
        r=job();self.assertEqual(r,job())
        d=r.pop("receipt_sha256")
        self.assertEqual(d,hashlib.sha256(json.dumps(r,sort_keys=True,separators=(",",":")).encode()).hexdigest())
        r["result"][0][0]+=1
        self.assertNotEqual(d,p.digest(r))
    def test_seeded_reference(self):
        rng=Random(54)
        for _ in range(64):
            n,m,q=[rng.randint(1,5) for _ in range(3)]
            a=[[rng.randint(-100,100) for __ in range(m)] for __ in range(n)]
            b=[[rng.randint(-100,100) for __ in range(q)] for __ in range(m)]
            # Outer-product accumulation, independent of per-cell construction.
            expected=[[0]*q for _ in range(n)]
            for k in range(m):
                for i in range(n):
                    for j in range(q):
                        expected[i][j]+=a[i][k]*b[k][j]
            self.assertEqual(job(a=a,b=b)["result"],expected)
