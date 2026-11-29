"""
EVO Genesis - Brain V2, Hafıza ve Sinyal İletişim Entegrasyon Testleri
"""
import unittest
from src.agent import Agent
from src.world import World
from src.signals import SignalTransport
from src.brain import BrainANN
from src.brain_v2 import BrainV2


class BrainV2IntegrationTests(unittest.TestCase):
    def test_v1_and_v2_feature_flags(self):
        a1 = Agent(brain_version="v1")
        a2 = Agent(brain_version="v2")
        self.assertIsInstance(a1.brain, BrainANN)
        self.assertIsInstance(a2.brain, BrainV2)
        self.assertEqual(len(a2.memory), 4)
        self.assertEqual(len(a2.outgoing_signals), 2)
        self.assertEqual(len(a2.incoming_signals), 2)

    def test_signal_transport_range_and_mute_shuffle(self):
        a1 = Agent(x=100, y=100, brain_version="v2")
        a2 = Agent(x=150, y=100, brain_version="v2")  # 50px uzaklık (< 200px)
        a3 = Agent(x=600, y=600, brain_version="v2")  # Menzil dışı

        a1.outgoing_signals = [0.8, -0.6]
        a2.outgoing_signals = [0.0, 0.0]
        a3.outgoing_signals = [0.0, 0.0]

        # Normal mod
        transport = SignalTransport(signal_range=200.0, mode="normal")
        transport.step([a1, a2, a3])
        self.assertGreater(abs(a2.incoming_signals[0]), 0.0)
        self.assertEqual(a3.incoming_signals, [0.0, 0.0])

        # Mute mod
        transport.mode = "mute"
        transport.step([a1, a2, a3])
        self.assertEqual(a2.incoming_signals, [0.0, 0.0])

    def test_world_v2_multi_generation_runs(self):
        world = World(agent_count=10, food_count=10, brain_version="v2", signal_mode="normal")
        for _ in range(150):
            world.update()
        # Hafızanın güncellenmiş olması gerekir
        alive = [a for a in world.agents if a.is_alive]
        self.assertTrue(len(alive) > 0)
        self.assertTrue(any(v != 0.0 for v in alive[0].memory))


if __name__ == "__main__":
    unittest.main()
