"""Baseline and isolated V2 unit tests. Run: python -m unittest discover -s tests -v"""
import math
import random
import unittest
from src.brain import BrainANN
from src.brain_v2 import BrainV2


class BaselineBrainTests(unittest.TestCase):
    def test_v1_weight_count_and_outputs(self):
        random.seed(123)
        net = BrainANN()
        self.assertEqual((net.input_size, net.hidden_size, net.output_size), (10, 12, 3))
        self.assertEqual(len(net.weights), 171)
        result = net.forward([0.2]*10)
        self.assertEqual(len(result), 3)
        self.assertTrue(-1 <= result[0] <= 1)
        self.assertTrue(all(0 <= v <= 1 for v in result[1:]))

    def test_v1_replay_same_weights(self):
        net = BrainANN(weights=[0.1]*171)
        self.assertEqual(net.forward([0.2]*10), net.forward([0.2]*10))


class BrainV2Tests(unittest.TestCase):
    def setUp(self):
        self.net = BrainV2(seed=42)
        self.sensors = [0.1] * 10

    def test_shapes(self):
        self.assertEqual(self.net.INPUT_SIZE, 16)
        self.assertEqual(self.net.OUTPUT_SIZE, 9)
        self.assertEqual(self.net.total_weights, 321)
        actions, signals, memory = self.net.forward(self.sensors)
        self.assertEqual((len(actions), len(signals), len(memory)), (3, 2, 4))

    def test_ranges_and_finiteness(self):
        a, s, m = self.net.forward(self.sensors, [0.1]*4, [-0.5, 0.5])
        self.assertTrue(all(math.isfinite(x) for x in a+s+m))
        self.assertTrue(-1 <= a[0] <= 1)
        self.assertTrue(all(0 <= x <= 1 for x in a[1:]))
        self.assertTrue(all(-1 <= x <= 1 for x in s+m))

    def test_deterministic_initialization(self):
        self.assertEqual(BrainV2(seed=42).weights, BrainV2(seed=42).weights)

    def test_state_is_explicit_not_mutated(self):
        prev = [0.2]*4
        _, _, next_state = self.net.forward(self.sensors, prev, [0.1, 0.1])
        self.assertEqual(prev, [0.2]*4)
        self.assertEqual(len(next_state), 4)

    def test_sensitivity_to_memory_and_signals(self):
        a = self.net.forward(self.sensors, [0]*4, [0, 0])
        b = self.net.forward(self.sensors, [1]*4, [1, -1])
        self.assertNotEqual(a, b)

    def test_reject_wrong_shapes_and_nan(self):
        with self.assertRaises(ValueError): self.net.forward([0]*9)
        with self.assertRaises(ValueError): self.net.forward([0]*10, [0]*3)
        with self.assertRaises(ValueError): self.net.forward([0]*10, [0]*4, [0])
        with self.assertRaises(ValueError): self.net.forward([float('nan')]*10)
        with self.assertRaises(ValueError): BrainV2(weights=[0.2]*10)

    def test_mutation_copy(self):
        mutated = self.net.copy_with_mutation(mutation_rate=1, seed=72)
        self.assertEqual(len(mutated.weights), 321)
        self.assertNotEqual(self.net.weights, mutated.weights)
        self.assertEqual(self.net.weights, BrainV2(seed=42).weights)


if __name__ == '__main__':
    unittest.main()
