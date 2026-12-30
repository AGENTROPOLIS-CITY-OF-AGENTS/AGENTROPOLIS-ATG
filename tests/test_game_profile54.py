import unittest
from copy import deepcopy
from atralith.game_profile54 import compile_game_candidate

def fixture():
    return {"op":"GAME:DESIGN","id":"training","initial":{"score":0},
            "transitions":[{"id":"collect","guard":{"var":"score","eq":0},"effect":{"var":"score","add":1}}],
            "tests":[{"events":["collect"],"expect":{"score":1}}]}

class GameProfileTests(unittest.TestCase):
    def test_valid(self):
        r=compile_game_candidate(fixture())
        self.assertEqual(r["test_results"], [{"score":1}])
        self.assertFalse(r["execution_authorized"])
    def test_guard_failure(self):
        s=fixture(); s["tests"][0]["events"].append("collect")
        with self.assertRaisesRegex(ValueError, "guard failed"): compile_game_candidate(s)
    def test_no_authority(self):
        s=fixture(); s["authority"]=True
        with self.assertRaises(ValueError): compile_game_candidate(s)
    def test_bad_expectation(self):
        s=fixture(); s["tests"][0]["expect"]["score"]=2
        with self.assertRaisesRegex(ValueError,"test vector failed"): compile_game_candidate(s)
    def test_unknown_event(self):
        s=fixture(); s["tests"][0]["events"]=["mint"]
        with self.assertRaisesRegex(ValueError,"unknown event"): compile_game_candidate(s)
    def test_replay(self):
        s=fixture(); self.assertEqual(compile_game_candidate(s),compile_game_candidate(deepcopy(s)))

if __name__ == "__main__": unittest.main()
