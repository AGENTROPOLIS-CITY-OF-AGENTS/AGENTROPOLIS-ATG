"""ATG:GAME P0 candidate-only deterministic integer-state interpreter."""
MAX_ITEMS = 256
MAX_EVENTS = 256
MAX_ABS = 2**31 - 1

def _require(ok, message):
    if not ok:
        raise ValueError(message)

def _keys(obj, keys):
    _require(type(obj) is dict and set(obj) == set(keys), "unexpected fields")

def _integer(value):
    return type(value) is int and abs(value) <= MAX_ABS

def _name(value):
    return type(value) is str and 0 < len(value) <= 128

def _array(value):
    return type(value) is list and 0 < len(value) <= MAX_ITEMS

def compile_game_candidate(spec):
    _keys(spec, ("op", "id", "initial", "transitions", "tests"))
    _require(spec["op"] == "GAME:DESIGN" and _name(spec["id"]), "invalid design")
    initial = spec["initial"]
    _require(type(initial) is dict and 0 < len(initial) <= MAX_ITEMS and
             all(_name(k) and _integer(v) for k, v in initial.items()), "invalid state")
    _require(_array(spec["transitions"]) and _array(spec["tests"]), "missing transitions/tests")
    transitions = {}
    for t in spec["transitions"]:
        _keys(t, ("id", "guard", "effect"))
        _require(_name(t["id"]) and t["id"] not in transitions, "duplicate/invalid transition")
        g, e = t["guard"], t["effect"]
        _keys(g, ("var", "eq"))
        _keys(e, ("var", "add"))
        _require(_name(g["var"]) and _name(e["var"]) and g["var"] in initial and e["var"] in initial, "unknown variable")
        _require(_integer(g["eq"]) and _integer(e["add"]), "invalid integer")
        transitions[t["id"]] = t
    results = []
    for test in spec["tests"]:
        _keys(test, ("events", "expect"))
        events, expect = test["events"], test["expect"]
        _require(type(events) is list and len(events) <= MAX_EVENTS, "event budget")
        _require(type(expect) is dict and set(expect) == set(initial) and all(_integer(v) for v in expect.values()), "invalid expectation")
        state = dict(initial)
        for event in events:
            _require(_name(event) and event in transitions, "unknown event")
            t = transitions[event]
            g, e = t["guard"], t["effect"]
            _require(state[g["var"]] == g["eq"], "guard failed")
            value = state[e["var"]] + e["add"]
            _require(_integer(value), "state overflow")
            state[e["var"]] = value
        _require(state == expect, "test vector failed")
        results.append(state)
    return {"profile": "ATG:GAME", "version": "0.1", "status": "CANDIDATE_TESTS_PASS",
            "design_id": spec["id"], "test_results": results, "execution_authorized": False}
