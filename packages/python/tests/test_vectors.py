import json
import pathlib
import unittest

import latticequest as lq

V = json.loads((pathlib.Path(__file__).parents[3] / "spec/vectors.json").read_text())


class Vectors(unittest.TestCase):
    def test_all(self):
        r = lq.Rng(V["rng"]["seed"])
        self.assertEqual([r.next() for _ in V["rng"]["out"]], V["rng"]["out"])
        for p in V["puzzles"]:
            self.assertEqual(lq.puzzle(p["seed"], p["level"]), p)
            self.assertTrue(lq.walk(p, *p["solution"])["solved"])
        self.assertEqual(lq.daily(V["daily"]["date"]), V["daily"]["puzzle"])
        for s in V["scan"]:
            self.assertEqual([[h["line"], h["rule"]] for h in lq.scan(s["text"])], s["hits"], s["text"])
        g = lq.Rng(V["lwe"]["seed"])
        key = lq.keygen(g)
        self.assertEqual(key, V["lwe"]["key"])
        cts = [lq.encrypt_bit(g, key, b) for b in V["lwe"]["bits"]]
        self.assertEqual([lq.decrypt_bit(key, c)["raw"] for c in cts], V["lwe"]["raw"])
        self.assertEqual([lq.decrypt_bit(key, c)["bit"] for c in cts], V["lwe"]["bits"])


if __name__ == "__main__":
    unittest.main()
