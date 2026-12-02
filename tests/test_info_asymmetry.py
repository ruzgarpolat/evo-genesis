import math
import unittest

from src.agent import Agent
from src.environment import HeavyFood
from src.signals import SignalTransport
from src.world import World


def agent_at(x, y, scout):
    a = Agent(x=x, y=y, brain_version="v2")
    a.angle = 0.0
    a.info_asymmetry, a.is_scout = True, scout
    return a


class InfoAsymmetryTest(unittest.TestCase):
    def test_only_scout_sees_heavy_food(self):
        food = HeavyFood(x=150, y=100)
        self.assertLess(agent_at(100, 100, scout=True).get_sensors([food], [], [])[2], 1.0)
        self.assertEqual(agent_at(100, 100, scout=False).get_sensors([food], [], [])[2], 1.0)

    def test_no_free_beacon_for_non_scout(self):
        food = HeavyFood(x=150, y=100)
        food.is_beacon_active = True
        blind = agent_at(100, 100, scout=False)
        s = blind.get_sensors([food], [], [])
        self.assertEqual((s[2], s[3]), (1.0, 0.0))

    def test_slot9_is_signal_direction(self):
        rx, tx = agent_at(100, 100, scout=False), agent_at(100, 200, scout=True)  # gönderici tam sağda (+90°)
        tx.outgoing_signals = [1.0, 0.0]
        SignalTransport(mode="normal").step([rx, tx])
        self.assertAlmostEqual(rx.signal_source_angle, 0.5)
        self.assertAlmostEqual(rx.get_sensors([], [], [rx, tx])[8], 0.5)
        SignalTransport(mode="mute").step([rx, tx])
        self.assertEqual(rx.get_sensors([], [], [rx, tx])[8], 0.0)

    def test_shuffle_permutes_whole_packets(self):
        agents = [agent_at(100 + 40 * i, 100 + 15 * i, scout=False) for i in range(6)]
        for i, a in enumerate(agents):
            a.outgoing_signals = [0.1 * (i + 1), -0.05 * i]
        snap = lambda: [(tuple(a.incoming_signals), a.signal_source_angle) for a in agents]
        SignalTransport(mode="normal").step(agents)
        normal = snap()
        SignalTransport(mode="shuffle", seed=0).step(agents)
        shuffled = snap()
        self.assertEqual(sorted(normal), sorted(shuffled))  # aynı paketler, içerik+yön birlikte
        self.assertNotEqual(normal, shuffled)  # ama farklı alıcılara

    def test_coop_diagnostics(self):
        w = World(agent_count=4, food_count=1, seed=1, enable_logging=False, info_asymmetry=True)
        waiting, arriver = agent_at(100, 100, scout=True), agent_at(300, 100, scout=False)
        arriver.age = 100
        arriver.last_heard[waiting] = 90   # 10 adım önce duydu
        arriver.last_seen[waiting] = 10    # 90 adım önce gördü (pencere dışı)
        w._diagnose_coop([waiting, arriver])
        self.assertEqual(w.coop_diag, {"coop_ss": 0, "coop_sb": 1, "coop_bb": 0, "arrive_heard": 1, "arrive_saw": 0, "escapes": 0})

    def test_heard_only_counts_beyond_neighbor_range(self):
        rx, far, near = agent_at(100, 100, scout=False), agent_at(200, 100, scout=True), agent_at(140, 100, scout=False)
        far.outgoing_signals = [1.0, 0.0]
        SignalTransport(mode="normal").step([rx, far])
        self.assertIs(rx.signal_sender, far)
        rx.get_sensors([], [], [rx, far, near])
        self.assertIn(far, rx.last_heard)      # 100 px: görülemez, yalnız duyulur
        self.assertNotIn(far, rx.last_seen)
        self.assertIn(near, rx.last_seen)      # 40 px: komşu menzilinde

    def test_blind_cannot_open_heavy_food_alone(self):
        food = HeavyFood(x=100, y=100)
        b1, b2 = agent_at(100, 100, scout=False), agent_at(100, 100, scout=False)
        food.on_agent_touch(b1)
        food.on_agent_touch(b2)
        self.assertFalse(food.is_eaten)
        self.assertEqual(food.touching_agents, [])
        scout = agent_at(100, 100, scout=True)
        food.on_agent_touch(scout)
        self.assertTrue(food.on_agent_touch(b1))  # scout tutarken kör tamamlar

    def test_unpartnered_heavy_food_escapes(self):
        from src.config import ASYM_ANCHOR_TIMEOUT
        food = HeavyFood(x=100, y=100)
        scout = agent_at(100, 100, scout=True)
        food.on_agent_touch(scout)
        for _ in range(ASYM_ANCHOR_TIMEOUT + 1):
            food.update()
        self.assertEqual(food.escapes, 1)
        self.assertFalse(scout.is_anchored)
        self.assertNotEqual((food.x, food.y), (100, 100))

    def test_world_assigns_half_scouts_each_generation(self):
        w = World(agent_count=24, food_count=5, seed=3, enable_logging=False, info_asymmetry=True)
        self.assertEqual(sum(a.is_scout for a in w.agents), 12)
        w.evolve_next_generation()
        self.assertEqual(sum(a.is_scout for a in w.agents), 12)
        self.assertTrue(all(a.info_asymmetry for a in w.agents))


if __name__ == "__main__":
    unittest.main()
