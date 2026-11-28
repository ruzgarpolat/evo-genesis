"""
EVO Genesis - Faz 4 Bilimsel Doğrulama ve İleri Düzey İş Birliği Analitiği
Bu test scripti çoklu tohumlarla (multi-seed) 15'er nesillik deneyler koşturur,
popülasyon sürekliliğini (extinction check), iş birliği (Coop Kills) artış trendini
ve sistem kararlılığını analiz eder.
"""
import sys
import os
import random
import time

sys.path.insert(0, os.path.abspath("C:/Users/Rüzgar/Desktop/EVO_Genesis_Prototip_2"))

from src.world import World
from src.config import INITIAL_AGENT_COUNT

def run_analytics_suite(seeds=[42, 123, 777], target_generations=15):
    print("=" * 80)
    print(f"EVO GENESIS - FAZ 4 BİLİMSEL İŞ BİRLİĞİ (COOPERATION) ANALİTİK TESTİ")
    print(f"Test Edilen Tohumlar: {seeds} | Hedef Nesil Sayısı: {target_generations}")
    print("=" * 80)

    all_seed_results = {}
    extinction_detected_global = False

    total_start_time = time.time()

    for seed in seeds:
        print(f"\n--- TOHUM (SEED) {seed} BAŞLATILIYOR ---")
        random.seed(seed)
        world = World(agent_count=INITIAL_AGENT_COUNT)

        seed_history = []
        current_gen = world.generation

        step_limit_per_gen = 1200 # varsayılan adım
        gen_start_time = time.time()

        while world.generation <= target_generations:
            prev_gen = world.generation
            world.update()

            # Nesil tamamlandı mı kontrolü
            if world.generation > prev_gen:
                last_hist = world.history[-1]
                survived_count = sum(1 for a in world.agents) # Yeni nesildeki canlı sayısı
                
                # Yok oluş riski kontrolü: Yeni nesil canlı sayısı 0 mı, ya da önceki nesildeki tüm canlılar açlıktan ölüp evrim tıkandı mı?
                if survived_count == 0:
                    extinction_detected_global = True
                    print(f"  [KRİTİK UYARI] Tohum {seed} Nesil {prev_gen} -> TÜM POPÜLASYON YOK OLDU (EXTINCTION)!")
                
                print(f"  Gen {last_hist['generation']:2d} | "
                      f"En Çok Besin: {last_hist['best_food_eaten']:2d} | "
                      f"Ort Besin: {last_hist['avg_food_eaten']:4.2f} | "
                      f"Coop Kills (Bu Nesil): {last_hist['coop_events']:2d} | "
                      f"Kümülatif Coop: {last_hist['total_coop_events']:3d} | "
                      f"Max Fitness: {last_hist['max_fitness']:7.1f}")
                seed_history.append(last_hist)

        seed_duration = time.time() - gen_start_time
        print(f"--- TOHUM {seed} TAMAMLANDI ({seed_duration:.2f} sn) ---")
        all_seed_results[seed] = seed_history

    total_elapsed = time.time() - total_start_time

    # ANALİZ VE BİLİMSEL RAPORLAMA
    print("\n" + "=" * 80)
    print("EVO GENESIS - BİLİMSEL VERİ ANALİTİĞİ VE TREND ÖZETİ")
    print("=" * 80)

    # Nesil bazında tohum ortalamaları
    gen_stats = []
    for g_idx in range(target_generations):
        gen_num = g_idx + 1
        coop_values = [all_seed_results[s][g_idx]['coop_events'] for s in seeds]
        avg_coop = sum(coop_values) / len(coop_values)
        
        best_foods = [all_seed_results[s][g_idx]['best_food_eaten'] for s in seeds]
        avg_best_food = sum(best_foods) / len(best_foods)

        avg_foods = [all_seed_results[s][g_idx]['avg_food_eaten'] for s in seeds]
        mean_avg_food = sum(avg_foods) / len(avg_foods)

        fitnesses = [all_seed_results[s][g_idx]['max_fitness'] for s in seeds]
        avg_max_fit = sum(fitnesses) / len(fitnesses)

        gen_stats.append({
            "gen": gen_num,
            "avg_coop": avg_coop,
            "avg_best_food": avg_best_food,
            "mean_avg_food": mean_avg_food,
            "avg_max_fit": avg_max_fit
        })

    print(f"{'Nesil':^6} | {'Ort. Coop Kills':^16} | {'Ort. En Çok Besin':^18} | {'Ort. Ortalama Besin':^20} | {'Ort. Max Fitness':^16}")
    print("-" * 84)
    for stat in gen_stats:
        print(f"{stat['gen']:^6d} | {stat['avg_coop']:^16.2f} | {stat['avg_best_food']:^18.2f} | {stat['mean_avg_food']:^20.2f} | {stat['avg_max_fit']:^16.1f}")

    # Trend Kıyaslaması: İlk 5 Nesil vs Son 5 Nesil
    early_coop = sum(s["avg_coop"] for s in gen_stats[:5]) / 5.0
    late_coop = sum(s["avg_coop"] for s in gen_stats[-5:]) / 5.0
    coop_change_pct = ((late_coop - early_coop) / (early_coop if early_coop > 0 else 1.0)) * 100.0

    early_food = sum(s["mean_avg_food"] for s in gen_stats[:5]) / 5.0
    late_food = sum(s["mean_avg_food"] for s in gen_stats[-5:]) / 5.0
    food_change_pct = ((late_food - early_food) / (early_food if early_food > 0 else 1.0)) * 100.0

    print("=" * 80)
    print("EVRİMSEL KARŞILAŞTIRMA (İlk 5 Nesil vs Son 5 Nesil):")
    print(f"  • İlk 5 Nesil Ort. Coop Kills : {early_coop:.2f}")
    print(f"  • Son 5 Nesil Ort. Coop Kills : {late_coop:.2f}")
    print(f"  • İş Birliği (Coop) Değişim Oranı: %{coop_change_pct:+.1f}")
    print(f"  • İlk 5 Nesil Ort. Besin Tüketimi: {early_food:.2f}")
    print(f"  • Son 5 Nesil Ort. Besin Tüketimi: {late_food:.2f}")
    print(f"  • Besin Tüketim Değişim Oranı: %{food_change_pct:+.1f}")
    print(f"  • Küresel Yok Oluş (Extinction) Tespit Edildi mi?: {'EVET (RİSK VAR!)' if extinction_detected_global else 'HAYIR (SÜREKLİLİK KUSURSUZ)'}")
    print(f"  • Toplam Test Koşum Süresi: {total_elapsed:.2f} saniye")
    print("=" * 80)

    return {
        "extinction_detected": extinction_detected_global,
        "early_coop": early_coop,
        "late_coop": late_coop,
        "coop_change_pct": coop_change_pct,
        "gen_stats": gen_stats,
        "total_elapsed": total_elapsed
    }

if __name__ == "__main__":
    run_analytics_suite(seeds=[42, 101, 999], target_generations=15)
