"""
EVO GENESIS - Ana Uygulama Giriş Noktası (GUI / Pygame)
Görsel HUD, FOV Aç/Kapa (V tuşu), Canlı Teftiş ve Nesiller Arası Evrim Grafiği.
"""
import sys
import math
import pygame
from src.config import WINDOW_WIDTH, WINDOW_HEIGHT, FPS, GEN_STEP_LIMIT
from src.world import World

def main():
    pygame.init()
    pygame.font.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("EVO Genesis - Yapay Yaşam ve Evrim Simülasyonu")
    clock = pygame.time.Clock()
    
    font_bold = pygame.font.SysFont("Segoe UI", 16, bold=True)
    font_small = pygame.font.SysFont("Segoe UI", 13)

    world = World()
    running = True
    speed_multiplier = 1
    show_fov = True # Başlangıçta görüş çizgileri açık
    selected_agent = None  # Mouse ile seçilen canlı (Inspector HUD)

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos
                closest = None
                min_d = 24.0
                for a in world.agents:
                    if a.is_alive:
                        d = math.hypot(a.x - mx, a.y - my)
                        if d < min_d:
                            min_d = d
                            closest = a
                selected_agent = closest
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    speed_multiplier = 0 if speed_multiplier > 0 else 1 # Duraklat
                elif event.key == pygame.K_1:
                    speed_multiplier = 1
                elif event.key == pygame.K_2:
                    speed_multiplier = 2
                elif event.key == pygame.K_5:
                    speed_multiplier = 5
                elif event.key == pygame.K_v:
                    show_fov = not show_fov # Görüş konilerini ve kılavuz çizgileri aç/kapat
                elif event.key == pygame.K_m:
                    # Sinyal modunu değiştir: normal -> mute -> shuffle
                    modes = ["normal", "mute", "shuffle"]
                    idx = modes.index(world.signal_transport.mode)
                    world.signal_transport.mode = modes[(idx + 1) % len(modes)]

        # Simülasyon hızına göre adım işlet
        for _ in range(speed_multiplier):
            world.update()

        # Çizim
        world.draw(screen, pygame, show_fov=show_fov)

        # ------------------- ÜST KONTROL PANELİ (HUD) -------------------
        alive_agents = sum(1 for a in world.agents if a.is_alive)
        elites_alive = sum(1 for a in world.agents if a.is_alive and a.is_elite)
        top_food = max((a.food_eaten for a in world.agents), default=0)
        heavy_count = sum(1 for f in world.foods if getattr(f, "required_agents", 1) > 1)

        # Sol Üst Panel (Ana Metrikler)
        hud_box = pygame.Rect(12, 12, 360, 178)
        pygame.draw.rect(screen, (30, 41, 59, 220), hud_box, border_radius=8)
        pygame.draw.rect(screen, (71, 85, 105), hud_box, width=1, border_radius=8)

        texts = [
            (f"EVO GENESIS • NESİL {world.generation} ({world.brain_version.upper()})", (56, 189, 248), True),
            (f"Adım İlerlemesi: {world.step_count} / {GEN_STEP_LIMIT}", (226, 232, 240), False),
            (f"Canlı / Popülasyon: {alive_agents} / {len(world.agents)}  (Elit: {elites_alive})", (226, 232, 240), False),
            (f"Bu Neslin Rekoru: {top_food} Besin  (Tüm Zamanlar: {world.best_ever_food})", (52, 211, 153), False),
            (f"Ortak Avlanma / Coop Kills: {world.total_coop_events}  (Bu Nesil: {world.gen_coop_events})", (192, 132, 252), True),
            (f"Sinyal Modu: {world.signal_transport.mode.upper()} | Besin: {len(world.foods)} (Mor: {heavy_count})", (226, 232, 240), False),
            (f"Hız: {speed_multiplier}x  | [V]: Algı ({'Açık' if show_fov else 'Kapalı'}) | [M]: Sinyal Modu", (251, 191, 36), False)
        ]

        for i, (txt, color, is_b) in enumerate(texts):
            f = font_bold if is_b else font_small
            surf = f.render(txt, True, color)
            screen.blit(surf, (24, 20 + i * 21))

        # ------------------- SAĞ ÜST PANEL (EVRİM GEÇMİŞİ GRAFİĞİ) -------------------
        chart_box = pygame.Rect(WINDOW_WIDTH - 380, 12, 368, 178)
        pygame.draw.rect(screen, (30, 41, 59, 220), chart_box, border_radius=8)
        pygame.draw.rect(screen, (71, 85, 105), chart_box, width=1, border_radius=8)

        title = font_bold.render("NESİLLER ARASI EVRİM GELİŞİMİ", True, (248, 250, 252))
        screen.blit(title, (WINDOW_WIDTH - 365, 20))
        coop_sub = font_small.render(f"Ortak Avlanma / İş Birliği Sayısı: {world.total_coop_events}", True, (192, 132, 252))
        screen.blit(coop_sub, (WINDOW_WIDTH - 365, 40))

        if world.history:
            # Son 5 neslin istatistik dökümü
            recent_gens = world.history[-5:]
            for idx, h in enumerate(recent_gens):
                hist_line = f"Gen {h['gen']:2d} -> En Çok: {h['max_food']:2d} | Ort: {h['avg_food']:4.1f} | Coop: {h.get('coop_events', 0)}"
                color = (192, 132, 252) if h.get('coop_events', 0) > 0 else ((52, 211, 153) if h['max_food'] >= 10 else (203, 213, 225))
                surf = font_small.render(hist_line, True, color)
                screen.blit(surf, (WINDOW_WIDTH - 365, 62 + idx * 21))
        else:
            empty_msg = font_small.render("İlk nesil simülasyonu devam ediyor...", True, (148, 163, 184))
            screen.blit(empty_msg, (WINDOW_WIDTH - 365, 75))

        # ------------------- SOL ALT PANEL (CANLI INSPECTOR HUD) -------------------
        if selected_agent is not None and selected_agent.is_alive:
            # Seçili canlı etrafında vurgu halkası çiz
            pygame.draw.circle(screen, (56, 189, 248), (int(selected_agent.x), int(selected_agent.y)), int(selected_agent.radius + 8), 2)
            insp_box = pygame.Rect(12, WINDOW_HEIGHT - 165, 390, 125)
            pygame.draw.rect(screen, (15, 23, 42, 230), insp_box, border_radius=8)
            pygame.draw.rect(screen, (56, 189, 248), insp_box, width=1, border_radius=8)

            mem_str = ", ".join(f"{m:+.2f}" for m in getattr(selected_agent, "memory", []))
            out_sig = getattr(selected_agent, "outgoing_signals", [0.0, 0.0])
            in_sig = getattr(selected_agent, "incoming_signals", [0.0, 0.0])
            insp_lines = [
                (f"SEÇİLİ CANLI INSPECTOR (Gen {selected_agent.generation} | {'Elit' if selected_agent.is_elite else 'Normal'})", (56, 189, 248), True),
                (f"Enerji: {selected_agent.energy:.1f}  | Yaş: {selected_agent.age} | Besin: {selected_agent.food_eaten} (Coop: {selected_agent.coop_food_eaten})", (226, 232, 240), False),
                (f"Hafıza [4]: [{mem_str}]", (52, 211, 153), False),
                (f"Giden Sinyal: [{out_sig[0]:+.2f}, {out_sig[1]:+.2f}]  | Gelen: [{in_sig[0]:+.2f}, {in_sig[1]:+.2f}]", (251, 191, 36), False),
            ]
            for idx, (txt, col, is_b) in enumerate(insp_lines):
                f = font_bold if is_b else font_small
                screen.blit(f.render(txt, True, col), (22, WINDOW_HEIGHT - 155 + idx * 24))

        # Alt Bilgilendirme Çubuğu
        footer_text = font_small.render("[SPACE]: Duraklat • [1/2/5]: Hız • [V]: Algı • [M]: Sinyal (Normal/Mute/Shuffle) • [Tık]: Canlı İncele", True, (148, 163, 184))
        screen.blit(footer_text, (WINDOW_WIDTH // 2 - footer_text.get_width() // 2, WINDOW_HEIGHT - 28))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()

if __name__ == "__main__":
    main()
