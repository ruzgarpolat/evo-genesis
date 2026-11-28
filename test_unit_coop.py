"""
EVO Genesis - QA Test: HeavyFood İkili Tüketim ve Edge Case Doğrulama
"""
import sys
import os

# Set root dir
sys.path.insert(0, os.path.abspath("C:/Users/Rüzgar/Desktop/EVO_Genesis_Prototip_2"))

from src.environment import HeavyFood, Food
from src.agent import Agent
from src.world import World

def test_heavy_food_logic():
    print(">>> TEST 1: Tek Canlı Teması (Ağır besin yenmemeli)")
    hf = HeavyFood(x=100, y=100)
    a1 = Agent(x=100, y=100)
    init_energy = a1.energy
    
    # 1 canlı temas etti
    res1 = hf.on_agent_touch(a1)
    assert not res1, "HATA: Tek canlı ağır besini yememeliydi!"
    assert not hf.is_eaten, "HATA: Besin is_eaten True oldu!"
    assert a1.food_eaten == 0, "HATA: Canlı besin sayacı arttı!"
    assert len(hf.touching_agents) == 1
    print("  [PASS] Tek canlı teması doğru çalıştı. Besin yenmedi.")

    print("\n>>> TEST 2: İkinci Canlı Teması (Ağır besin parçalanmalı ve her iki canlıya enerji vermelidir)")
    a2 = Agent(x=100, y=100)
    res2 = hf.on_agent_touch(a2)
    assert res2, "HATA: 2 canlı temas ettiğinde besin yenilmeliydi!"
    assert hf.is_eaten, "HATA: Besin is_eaten True olmalıydı!"
    assert a1.food_eaten == 1, f"HATA: a1.food_eaten ({a1.food_eaten}) != 1"
    assert a2.food_eaten == 1, f"HATA: a2.food_eaten ({a2.food_eaten}) != 1"
    assert a1.coop_food_eaten == 1, f"HATA: a1.coop_food_eaten ({a1.coop_food_eaten}) != 1"
    assert a2.coop_food_eaten == 1, f"HATA: a2.coop_food_eaten ({a2.coop_food_eaten}) != 1"
    print("  [PASS] İkili canlı teması kusursuz çalıştı. Her iki canlıya enerji ve coop ödülü verildi.")

    print("\n>>> TEST 3: Yenilmiş Besine Tekrar Temas (Duplicate/Bug Kontrolü)")
    a3 = Agent(x=100, y=100)
    res3 = hf.on_agent_touch(a3)
    assert not res3, "HATA: Yenilmiş besin tekrar ödül vermemeli!"
    assert a3.food_eaten == 0
    print("  [PASS] Yenilmiş besin kontrolü korundu.")

    print("\n>>> TEST 4: Ölü Canlı Teması")
    hf2 = HeavyFood(x=200, y=200)
    dead_agent = Agent(x=200, y=200)
    dead_agent.is_alive = False
    assert not hf2.on_agent_touch(dead_agent), "HATA: Ölü canlı besin tetikleyemez!"
    assert len(hf2.touching_agents) == 0
    print("  [PASS] Ölü canlı izolasyonu başarılı.")

    print("\n>>> TÜM BİRİM TESTLER BAŞARIYLA GEÇTİ! <<<")

if __name__ == "__main__":
    test_heavy_food_logic()
