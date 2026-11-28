"""
EVO GENESIS - Headless (Arayüzsüz) Hızlı Simülasyon ve Test Script'i
Pygame olmadan arka planda saniyeler içinde nesiller boyu evrimi test eder.
"""
from src.world import World

def run_headless_simulation(target_generations=10):
    print("=" * 65)
    print(f"EVO GENESIS - HEADLESS EVRİM VE DOĞRULAMA MOTORU BAŞLATILDI")
    print(f"Hedeflenen Nesil: {target_generations}")
    print("=" * 65)

    world = World(agent_count=25, food_count=60)
    current_gen = world.generation

    while world.generation <= target_generations:
        world.update()
        if world.generation > current_gen:
            current_gen = world.generation

    print("=" * 75)
    print("DENEY TAMAMLANDI! ÖZET METRİKLER:")
    for h in world.history:
        print(f"Gen {h['generation']:2d} -> En Cok Besin: {h['best_food_eaten']:2d} | Ort. Besin: {h['avg_food_eaten']:4.2f} | Coop Events: {h.get('coop_events', 0):2d} | Max Fitness: {h['max_fitness']:7.1f}")
    print(f"Toplam Gerçekleşen İş Birliği / Ortak Avlanma (Coop Kills): {world.total_coop_events}")
    print("=" * 75)

if __name__ == "__main__":
    run_headless_simulation(5)
