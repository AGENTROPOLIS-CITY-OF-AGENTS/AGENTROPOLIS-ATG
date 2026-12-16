"""ATG PR #90 local CPU reference. Fixed kernels; no runtime dispatch or authority."""
import hashlib
import json
import re

SPEC = "atg.parallel.reference.v0.1"
MAX_BYTES, MAX_DIM, MAX_CELL, MAX_OPS = 32768, 16, 1_000_000, 4096
VERIFY_ATTEMPTS = 2
SPEC_COMMIT = "1077aeea61cd1abd1114ec1f9dbe2a2cc86ecd26"
NAME = re.compile(r"[a-z][a-z0-9_]{0,47}", re.ASCII)

class Refusal(ValueError):
    pass

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",",":"), allow_nan=False).encode()

def digest_bytes(data):
    return hashlib.sha256(data).hexdigest()

def digest(value):
    return digest_bytes(canonical(value))

def exact_int(n, lo, hi, reason):
    if type(n) is not int or not lo <= n <= hi:
        raise Refusal(reason)
    return n

def pairs(entries):
    d = {}
    for k,v in entries:
        if k in d:
            raise Refusal("DUPLICATE_FIELD")
        d[k] = v
    return d

def parse_int(token):
    if len(token)>8:
        raise Refusal("INTEGER_TOKEN_LIMIT")
    return int(token)

def bad_real(_):
    raise Refusal("INTEGER_MATRIX_ONLY")

def matrix(value):
    if type(value) is not list or not 1<=len(value)<=MAX_DIM:
        raise Refusal("MATRIX_SHAPE")
    if not all(type(row) is list and 1<=len(row)<=MAX_DIM for row in value):
        raise Refusal("MATRIX_SHAPE")
    cols = len(value[0])
    if any(len(r)!=cols for r in value):
        raise Refusal("MATRIX_SHAPE")
    for row in value:
        for x in row:
            exact_int(x, -MAX_CELL, MAX_CELL, "MATRIX_VALUE")
    return len(value), cols

def measure(kernel, a, b):
    ar, ac = matrix(a)
    br, bc = matrix(b)
    if kernel == "matrix_add":
        if (ar,ac)!=(br,bc):
            raise Refusal("INCOMPATIBLE_SHAPES")
        return ar, ac, ar*ac
    if ac != br:
        raise Refusal("INCOMPATIBLE_SHAPES")
    return ar, bc, ar*ac*bc

def execute(kernel, a, b, rows, cols):
    # THREAD is a logical output-cell ID. Traverse deterministically in row-major order.
    out = [[0]*cols for _ in range(rows)]
    for i in range(rows):
        for j in range(cols):
            if kernel == "matrix_add":
                out[i][j] = a[i][j] + b[i][j]
            else:
                for k,v in enumerate(a[i]):
                    out[i][j] += v*b[k][j]
    return out

def reference(kernel, a, b):
    if kernel == "matrix_add":
        return [[x+y for x,y in zip(row,other)] for row,other in zip(a,b)]
    columns = tuple(zip(*b))
    return [[sum(x*y for x,y in zip(row,col)) for col in columns] for row in a]

def diff(result, expected):
    if type(result) is not list or len(result)!=len(expected):
        return None
    values = []
    for row,want in zip(result,expected):
        if type(row) is not list or len(row)!=len(want):
            return None
        for x,y in zip(row,want):
            if type(x) is not int or abs(x)>MAX_DIM*MAX_CELL**2:
                return None
            values.append(abs(x-y))
    return max(values)

def run_json(raw):
    """Accept bounded UTF-8 JSON bytes; result is a draft reference-only evidence receipt."""
    body = {"contract":SPEC,"spec_commit":SPEC_COMMIT,"capability":"compute.kernel",
            "mode":"OFFLINE_REFERENCE_ONLY","requested_target":"cpu","actual_target":None,
            "authority_evaluated":False,"dispatch_performed":False,"assurance":"EXECUTOR_LOCAL_ONLY",
            "accounting":{"additional_execution_usd":0,"inference":"NOT_RUN"},
            "request_sha256":None,"kernel":None,"threads":0,"kernel_units":0,
            "operation_budget_per_pass":None,"total_compute_units":0,"max_abs_diff":None,"tolerance":None,"verification_attempts":0,
            "result":None,"result_sha256":None,"escalation":None}

    def finish(status, reason=None, escalation=False):
        body.update(status=status, reason=reason)
        if escalation:
            body["escalation"]={"target":"HERMES","mode":"RECOMMENDATION_ONLY",
                                "verification":"FAILED","reason":reason}
        return {**body,"receipt_sha256":digest(body)}

    try:
        if type(raw) is not bytes or len(raw)>MAX_BYTES:
            raise Refusal("BYTE_LIMIT_OR_TYPE")
        body["request_sha256"]=digest_bytes(raw)
        try:
            request=json.loads(raw.decode("utf-8"),object_pairs_hook=pairs,
                               parse_int=parse_int,parse_float=bad_real,parse_constant=bad_real)
        except (UnicodeError,ValueError,RecursionError) as exc:
            if type(exc) is Refusal:
                raise
            raise Refusal("INVALID_JSON") from None
        if type(request) is not dict or set(request)!={"kernel","a","b","max_units","tolerance","requires_planning"}:
            raise Refusal("REQUEST_SHAPE")
        k=request["kernel"]
        if type(k) is not str or NAME.fullmatch(k) is None or type(request["requires_planning"]) is not bool:
            raise Refusal("REQUEST_FIELD")
        budget=exact_int(request["max_units"],1,MAX_OPS,"OPERATION_BUDGET")
        tolerance=exact_int(request["tolerance"],0,MAX_CELL,"TOLERANCE")
        body.update(kernel=k,operation_budget_per_pass=budget,tolerance=tolerance)
        a,b=request["a"],request["b"]
        matrix(a)
        matrix(b)
        if request["requires_planning"]:
            return finish("ESCALATE","PLANNING_REQUIRED",True)
        if k not in ("matrix_add","matrix_multiply"):
            return finish("ESCALATE","KERNEL_NOT_REGISTERED",True)
        rows,cols,units=measure(k,a,b)
        if units>budget:
            raise Refusal("OPERATION_BUDGET")
        body.update(actual_target="cpu",threads=rows*cols,kernel_units=units,total_compute_units=units)
        actual=execute(k,a,b,rows,cols)
        for attempt in range(1,VERIFY_ATTEMPTS+1):
            ref=reference(k,a,b)
            error=diff(actual,ref)
            body.update(verification_attempts=attempt,max_abs_diff=error,total_compute_units=units*(1+attempt))
            if error is not None:
                if error>tolerance:
                    return finish("ESCALATE","NUMERICAL_TOLERANCE",True)
                body.update(result=actual,result_sha256=digest(actual))
                return finish("PASS_LOCAL_VERIFY")
        return finish("ESCALATE","VERIFY_FAILED_TWICE",True)
    except Refusal as exc:
        return finish("DENY",str(exc))

if __name__ == "__main__":
    import sys
    print(canonical(run_json(sys.stdin.buffer.read(MAX_BYTES+1))).decode())
