import unittest
from src.world import World


def run(seed, mode="shuffle", generations=1):
    w = World(signal_mode=mode, seed=seed, enable_logging=False)
    while w.generation <= generations:
        w.update()
    return w.history


class DeterminismTest(unittest.TestCase):
    def test_same_seed_same_history(self):
        self.assertEqual(run(7), run(7))

    def test_different_seed_differs(self):
        self.assertNotEqual(run(7), run(8))


if __name__ == "__main__":
    unittest.main()
