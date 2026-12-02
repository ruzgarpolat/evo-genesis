"""
EVO GENESIS - Çevre Bileşenleri (Besin, Ağır Besin, Engeller ve Vektörel Konum)
"""
import random
import math
from src.config import (
    WINDOW_WIDTH, WINDOW_HEIGHT, COLOR_FOOD, COLOR_OBSTACLE,
    COLOR_HEAVY_FOOD, HEAVY_FOOD_ENERGY, HEAVY_FOOD_RADIUS,
    HEAVY_FOOD_REQUIRED_AGENTS, FOOD_ENERGY_VALUE, AGENT_MAX_ENERGY,
    HEAVY_FOOD_BEACON_RADIUS, ASYM_ANCHOR_TIMEOUT
)

class FoodParticle:
    """Ağır mor besin patlayarak parçalandığında çevreye saçılan görsel ışıma parçacığı."""
    def __init__(self, x, y, color=(232, 121, 249)):
        self.x = float(x)
        self.y = float(y)
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(2.0, 5.5)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.life = random.randint(16, 26)
        self.max_life = self.life
        self.color = color

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vx *= 0.92
        self.vy *= 0.92
        self.life -= 1

    def draw(self, surface, pygame):
        if self.life > 0:
            r = max(1, int(3.5 * (self.life / self.max_life)))
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), r)

class Food:
    """Ekosistemdeki enerji sağlayan temel besin kaynağı."""
    def __init__(self, x=None, y=None, energy=FOOD_ENERGY_VALUE):
        self.x = random.uniform(30, WINDOW_WIDTH - 30) if x is None else float(x)
        self.y = random.uniform(30, WINDOW_HEIGHT - 30) if y is None else float(y)
        self.radius = 4.5
        self.energy = float(energy)
        self.is_eaten = False
        self.pulse = random.uniform(0, math.pi * 2)

    def update(self):
        self.pulse += 0.05

    def on_agent_touch(self, agent):
        """Canlı besine dokunduğunda doğrudan tüketilir."""
        if not self.is_eaten and agent.is_alive:
            self.is_eaten = True
            agent.energy = min(agent.energy + self.energy, AGENT_MAX_ENERGY)
            agent.food_eaten += 1
            return True
        return False

    def draw(self, surface, pygame):
        if not self.is_eaten:
            # Hafif parlama efekti
            r = int(self.radius + math.sin(self.pulse) * 0.8)
            pygame.draw.circle(surface, COLOR_FOOD, (int(self.x), int(self.y)), max(3, r))
            # Merkez parlak nokta
            pygame.draw.circle(surface, (255, 255, 255), (int(self.x), int(self.y)), 1)


class HeavyFood(Food):
    """
    İş Birliği (Cooperation) Ağır / Büyük Mor Besin.
    - Normal yeşil besinlerden daha büyüktür (radius=9.0).
    - Rengi mordur (COLOR_HEAVY_FOOD = (168, 85, 247)).
    - Tek bir canlı dokunduğunda yenmez (required_agents = 2).
    - İlk canlı temas ettiğinde "Kenetlenme / Tutunma (Anchor)" gerçekleşir:
      Canlının hızı %75 yavaşlar (speed *= 0.25), besini kemirirken metabolizma koruması alır (enerjisi tükenmez).
    - Mor besin temas aldığında 280 piksel çapında genişleyen mor halkalarla görsel bir çağrı sinyali (Beacon Sinyali) yayar (beacon_timer, beacon_radius = 280.0).
    - En az 2 canlı aynı anda temas ettiği an patlayarak parçalanır, her iki canlıya da +130.0 enerji ve yüksek coop ödülü verilir.
    """
    def __init__(self, x=None, y=None, energy=HEAVY_FOOD_ENERGY, radius=HEAVY_FOOD_RADIUS, required_agents=HEAVY_FOOD_REQUIRED_AGENTS, beacon_radius=HEAVY_FOOD_BEACON_RADIUS):
        super().__init__(x=x, y=y, energy=energy)
        self.radius = float(radius)
        self.required_agents = int(required_agents)
        self.touching_agents = []
        self.color = COLOR_HEAVY_FOOD
        self.beacon_radius = float(beacon_radius)
        self.beacon_timer = 0
        self.is_beacon_active = False

    def update(self):
        """Her simülasyon adımında nabız ritmini ve aktif beacon/kenetlenme durumunu güncelle."""
        super().update()
        if self.is_eaten:
            self.touching_agents.clear()
            self.is_beacon_active = False
            self.beacon_timer = 0
            return

        # Temasta olan ve hayatta kalan canlıları filtrele
        valid_agents = []
        for ag in self.touching_agents:
            if ag.is_alive:
                dist = math.hypot(ag.x - self.x, ag.y - self.y)
                # Besin kenetlenme menzilinde mi?
                if dist <= (self.radius + ag.radius + 8.0):
                    valid_agents.append(ag)
                    ag.is_anchored = True
                else:
                    ag.is_anchored = False
            else:
                ag.is_anchored = False
        self.touching_agents = valid_agents

        # Asimetri: partnersiz uzun bekleyişte av kaçar; tesadüfen gelen partneri beklemek işe yaramaz
        if self.touching_agents and self.touching_agents[0].info_asymmetry and self.beacon_timer >= ASYM_ANCHOR_TIMEOUT:
            for ag in self.touching_agents:
                ag.is_anchored = False
            self.touching_agents = []
            self.x = random.uniform(30, WINDOW_WIDTH - 30)
            self.y = random.uniform(30, WINDOW_HEIGHT - 30)
            self.escapes = getattr(self, "escapes", 0) + 1

        # Eğer en az 1 canlı temas ediyorsa beacon çağrısını aktif et
        if len(self.touching_agents) > 0:
            self.is_beacon_active = True
            self.beacon_timer += 1
        else:
            self.is_beacon_active = False
            self.beacon_timer = 0

    def on_agent_touch(self, agent):
        """
        Canlı bu besine dokunduğunda tetiklenir:
        1. İlk canlı temas ettiğinde kenetlenir (hızı %75 yavaşlar, metabolizma koruması alır).
        2. Besin 280px beacon sinyali yaymaya başlar.
        3. En az required_agents (2) canlı aynı anda temas ettiğinde parçalanır ve her ikisine +130 enerji verilir.
        """
        if self.is_eaten or not agent.is_alive:
            return False

        # Asimetri: kör canlı avı ancak bir scout onu tutuyorsa açabilir (kör+kör tesadüfi av yok)
        if getattr(agent, "info_asymmetry", False) and not agent.is_scout and not any(a.is_scout for a in self.touching_agents):
            return False

        if agent not in self.touching_agents:
            self.touching_agents.append(agent)

        # Kenetlenme / Tutunma (Anchor): Canlının hızı %75 kesilir (speed *= 0.25)
        agent.is_anchored = True
        agent.speed *= 0.25
        self.is_beacon_active = True

        # En az required_agents (2) canlı temas ettiğinde parçalan ve tüket
        if len(self.touching_agents) >= self.required_agents:
            self.is_eaten = True
            self.is_beacon_active = False
            for ag in self.touching_agents:
                ag.is_anchored = False
                ag.energy = min(ag.energy + self.energy, AGENT_MAX_ENERGY)
                ag.food_eaten += 1
                if hasattr(ag, "coop_food_eaten"):
                    ag.coop_food_eaten += 1
            return True

        return False

    def draw(self, surface, pygame):
        if self.is_eaten:
            return

        pos = (int(self.x), int(self.y))
        touch_count = len(self.touching_agents)

        # 0. ÇAĞRI ALANI: Göz yormayan, sabit ve zarif kesikli/şeffaf algı dairesi
        if self.is_beacon_active:
            # Sabit ve sade sınır çemberi (göz yormaz)
            pygame.draw.circle(surface, (147, 51, 234), pos, int(self.beacon_radius), 1)
            # Merkezde hafif iç ışıltı halkası
            pygame.draw.circle(surface, (192, 132, 252), pos, int(self.radius + 14), 1)

        # 1. Dokunan canlılarla kenetlenme bağı (tether/beam)
        for ag in self.touching_agents:
            if ag.is_alive:
                pygame.draw.line(surface, (232, 121, 249), pos, (int(ag.x), int(ag.y)), 2)

        # 2. Canlı temas halindeyken dış enerji aurası
        if touch_count > 0:
            aura_radius = int(self.radius + 4 + math.sin(self.pulse * 4.0) * 2.5)
            pygame.draw.circle(surface, (245, 208, 254), pos, max(int(self.radius + 2), aura_radius), 2)

        # 3. Ana mor gövde ve hafif nabız
        r = int(self.radius + math.sin(self.pulse) * 1.0)
        pygame.draw.circle(surface, self.color, pos, max(6, r))

        # 4. İç çekirdek parlaklığı
        pygame.draw.circle(surface, (216, 180, 254), pos, max(3, int(self.radius * 0.5)))
        pygame.draw.circle(surface, (255, 255, 255), pos, 2)

        # 5. Kaç canlının dokunduğunu belirten minik yuvalar (Pips / Noktalar)
        pip_spacing = 7
        start_x = self.x - ((self.required_agents - 1) * pip_spacing) / 2.0
        pip_y = self.y - self.radius - 6

        for i in range(self.required_agents):
            px = int(start_x + i * pip_spacing)
            py = int(pip_y)
            if i < touch_count:
                # Kenetlenmiş canlı için parlayan altın sarısı nokta
                pygame.draw.circle(surface, (251, 191, 36), (px, py), 3)
            else:
                # Bekleyen yuva için sönük çember
                pygame.draw.circle(surface, (100, 116, 139), (px, py), 2, 1)


class Obstacle:
    """Canlıların yön değiştirmesini gerektiren statik engel."""
    def __init__(self, x, y, width, height):
        self.x = float(x)
        self.y = float(y)
        self.width = float(width)
        self.height = float(height)

    def draw(self, surface, pygame):
        rect = pygame.Rect(int(self.x), int(self.y), int(self.width), int(self.height))
        pygame.draw.rect(surface, COLOR_OBSTACLE, rect, border_radius=4)
