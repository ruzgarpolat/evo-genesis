"""
EVO GENESIS - Headless (Arayüzsüz) Hızlı Simülasyon ve Ablasyon Koşucusu
Örnek: python run_headless.py --mode normal mute shuffle --seed 1 2 3 --generations 15
Her (mod, seed) çifti results/ altına ayrı bir CSV yazar.
"""
import argparse
from src.world import World


def run_headless_simulation(target_generations=10, signal_mode="normal", seed=None, info_asymmetry=False, scout_fraction=0.5, food_weight=150.0):
    print("=" * 65)
    print(f"EVO GENESIS HEADLESS | mod={signal_mode} seed={seed} asimetri={info_asymmetry} scout={scout_fraction} besin_puanı={food_weight} nesil={target_generations}")
    print("=" * 65)

    world = World(agent_count=25, food_count=60, signal_mode=signal_mode, seed=seed, info_asymmetry=info_asymmetry, scout_fraction=scout_fraction, food_weight=food_weight)

    while world.generation <= target_generations:
        world.update()

    for h in world.history:
        print(f"Gen {h['generation']:2d} -> En Cok Besin: {h['best_food_eaten']:2d} | Ort. Besin: {h['avg_food_eaten']:4.2f} | Coop Events: {h.get('coop_events', 0):2d} | Max Fitness: {h['max_fitness']:7.1f}")
    print(f"Toplam Coop Kills: {world.total_coop_events} | CSV: {world.logger.filepath}")
    return world


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="EVO Genesis headless ablasyon koşucusu")
    p.add_argument("--mode", nargs="+", default=["normal"], choices=["normal", "mute", "shuffle"])
    p.add_argument("--seed", nargs="+", type=int, default=[None])
    p.add_argument("--generations", type=int, default=5)
    p.add_argument("--asymmetric", action="store_true", help="Mor besini sadece scout'lar görür, hazır beacon kapalı")
    p.add_argument("--scout-fraction", type=float, default=0.5, help="Asimetride mor besini görebilen canlı oranı")
    p.add_argument("--food-weight", type=float, default=150.0, help="Fitness'ta yenen besin başına puan (ortak av 1500)")
    args = p.parse_args()
    for seed in args.seed:
        for mode in args.mode:
            run_headless_simulation(args.generations, mode, seed, args.asymmetric, args.scout_fraction, args.food_weight)
