"""
EVO GENESIS - Simülasyon Dünyası (World / Engine)
Dengeli Besin Döngüsü, Görsel İstatistik Grafiği ve Elitizm Takibi.
"""
import random
from src.config import (
    INITIAL_FOOD_COUNT, INITIAL_AGENT_COUNT, FOOD_SPAWN_INTERVAL,
    WINDOW_WIDTH, WINDOW_HEIGHT, COLOR_BG, COLOR_GRID, GEN_STEP_LIMIT,
    HEAVY_FOOD_COUNT, BRAIN_VERSION, SIGNAL_MODE, SCOUT_FRACTION
)
from src.environment import Food, HeavyFood, Obstacle, FoodParticle
from src.agent import Agent
from src.signals import SignalTransport
from src.logger import ExperimentLogger

class World:
    def __init__(self, agent_count=INITIAL_AGENT_COUNT, food_count=INITIAL_FOOD_COUNT, brain_version=BRAIN_VERSION, signal_mode=SIGNAL_MODE, enable_logging=True, seed=None, info_asymmetry=False, scout_fraction=SCOUT_FRACTION, food_weight=150.0):
        if seed is not None:
            random.seed(seed)
        self.seed = seed
        self.info_asymmetry = info_asymmetry
        self.scout_fraction = scout_fraction
        self.food_weight = food_weight  # fitness'ta yenen besin başına puan
        self.generation = 1
        self.step_count = 0
        self.brain_version = brain_version
        self.foods = [Food() for _ in range(food_count)] + [HeavyFood() for _ in range(HEAVY_FOOD_COUNT)]
        self.obstacles = []
        self.agents = [Agent(generation=self.generation, brain_version=self.brain_version) for _ in range(agent_count)]
        self._assign_scouts()
        self.signal_transport = SignalTransport(mode=signal_mode)
        self.logger = ExperimentLogger(brain_version=self.brain_version, signal_mode=signal_mode, enabled=enable_logging, seed=seed, task=self.task)
        self.particles = []  # Parçalanma ve ışıma parçacıkları
        
        # Nesiller arası evrim ve iş birliği (Cooperation) istatistikleri
        self.history = []
        self.best_ever_food = 0
        self.total_coop_events = 0  # Kümülatif parçalanan HeavyFood sayısı
        self.gen_coop_events = 0    # Mevcut nesildeki HeavyFood sayısı
        self.coop_diag = self._empty_diag()

    def update(self):
        """Simülasyonun bir zaman adımı"""
        self.step_count += 1

        # 1. Besinlerin iç nabzını güncelle
        for f in self.foods:
            f.update()

        # 1.5 İletişim Sinyallerini Canlılar Arasında Taşı (Brain V2)
        if self.brain_version == "v2":
            self.signal_transport.step(self.agents)

        # 2. Canlıları güncelle
        alive_count = 0
        for agent in self.agents:
            if agent.is_alive:
                agent.update(self.foods, self.obstacles, self.agents)
                alive_count += 1

        # 3. Yenilen besinleri kontrol et ve temizle (İş birliği tüketimlerini kaydet)
        for f in self.foods:
            if isinstance(f, HeavyFood) and getattr(f, "escapes", 0):
                self.coop_diag["escapes"] += f.escapes
                f.escapes = 0
            if f.is_eaten and isinstance(f, HeavyFood):
                self.gen_coop_events += 1
                self.total_coop_events += 1
                self._diagnose_coop(f.touching_agents)
                # Patlayarak parçalanma efekti (eflatun ve altın ışıltılar)
                for _ in range(14):
                    self.particles.append(FoodParticle(f.x, f.y, color=(232, 121, 249)))
                for _ in range(6):
                    self.particles.append(FoodParticle(f.x, f.y, color=(251, 191, 36)))

        self.foods = [f for f in self.foods if not f.is_eaten]

        # Parçacık fiziğini güncelle
        for p in self.particles:
            p.update()
        self.particles = [p for p in self.particles if p.life > 0]
        
        # Besin döngüsü: Ekosistemde 35 yeşil + 7 mor besin dengesini koru
        heavy_count = sum(1 for f in self.foods if isinstance(f, HeavyFood))
        normal_count = len(self.foods) - heavy_count

        if heavy_count < HEAVY_FOOD_COUNT:
            self.foods.append(HeavyFood())

        if normal_count < 20 or (self.step_count % FOOD_SPAWN_INTERVAL == 0 and normal_count < INITIAL_FOOD_COUNT):
            self.foods.append(Food())

        # 4. Tüm canlılar öldüyse veya nesil süresi dolduysa yeni nesil üret
        if alive_count == 0 or self.step_count >= GEN_STEP_LIMIT:
            self.evolve_next_generation()

    def evolve_next_generation(self):
        """Evrimsel Seçilim, Elitizm ve Yeni Nesil Üretimi"""
        for a in self.agents:
            # Fitness: Yenen normal besinler + Birlikte tüketilen ağır mor besinler için devasa evrimsel bonus
            coop_eaten = getattr(a, "coop_food_eaten", 0)
            a.fitness = (a.food_eaten * self.food_weight) + (coop_eaten * 1500.0) + (a.age * 0.4) + a.energy

        # En başarılı canlıya göre sırala
        self.agents.sort(key=lambda a: a.fitness, reverse=True)
        best_agent = self.agents[0]
        avg_food = sum(a.food_eaten for a in self.agents) / len(self.agents)
        self.best_ever_food = max(self.best_ever_food, best_agent.food_eaten)

        # İstatistik kaydı (Hafıza ve CSV Dosyası)
        gen_record = {
            "gen": self.generation,
            "generation": self.generation,
            "brain_version": self.brain_version,
            "signal_mode": self.signal_transport.mode,
            "seed": self.seed,
            "task": self.task,
            "max_food": best_agent.food_eaten,
            "best_food_eaten": best_agent.food_eaten,
            "avg_food": round(avg_food, 2),
            "avg_food_eaten": round(avg_food, 2),
            "max_fitness": round(best_agent.fitness, 1),
            "coop_events": self.gen_coop_events,
            "total_coop_events": self.total_coop_events,
            **self.coop_diag,
        }
        self.history.append(gen_record)
        self.logger.log_generation(gen_record)

        # Yeni nesle geçerken nesil ortak besin sayacını sıfırla
        self.gen_coop_events = 0
        self.coop_diag = self._empty_diag()

        # Elit Canlılar (%20 en başarılı grup)
        elite_count = max(2, int(len(self.agents) * 0.20))
        elites = self.agents[:elite_count]

        self.generation += 1
        self.step_count = 0
        new_agents = []

        # 1. En iyi 2 canlıyı aynen koru (Elit canlılar ekranda altın renkli parlar)
        for i in range(min(2, len(elites))):
            new_agents.append(Agent(brain=elites[i].brain, generation=self.generation, is_elite=True, brain_version=self.brain_version))

        # 2. Kalan canlıları ebeveynlerden mutasyonla türet
        while len(new_agents) < INITIAL_AGENT_COUNT:
            parent = random.choice(elites)
            child_brain = parent.brain.copy_with_mutation(mutation_rate=0.09, mutation_power=0.28)
            new_agents.append(Agent(brain=child_brain, generation=self.generation, is_elite=False, brain_version=self.brain_version))

        self.agents = new_agents
        self._assign_scouts()
        self.particles.clear()
        # Yeni nesle taze besin havuzu aç (35 Normal ve 7 Ağır Mor Besin)
        self.foods = [Food() for _ in range(INITIAL_FOOD_COUNT)] + [HeavyFood() for _ in range(HEAVY_FOOD_COUNT)]

    DIAG_WINDOW = 30  # adım: "yakın zamanda duydu/gördü" penceresi

    @staticmethod
    def _empty_diag():
        return {"coop_ss": 0, "coop_sb": 0, "coop_bb": 0, "arrive_heard": 0, "arrive_saw": 0, "escapes": 0}

    def _diagnose_coop(self, touching):
        """Ortak avın bileşimi ve son gelenin bekleyene nasıl yaklaştığı (sinyal mi, görüş mü)."""
        if len(touching) < 2:
            return
        waiting, arriver = touching[0], touching[-1]
        scouts = sum(a.is_scout for a in (waiting, arriver))
        self.coop_diag[("coop_bb", "coop_sb", "coop_ss")[scouts]] += 1
        recent = lambda log: arriver.age - log.get(waiting, -10**9) <= self.DIAG_WINDOW
        self.coop_diag["arrive_heard"] += recent(arriver.last_heard)
        self.coop_diag["arrive_saw"] += recent(arriver.last_seen)

    @property
    def task(self):
        if not self.info_asymmetry:
            return "base"
        w = "" if self.food_weight == 150.0 else f"_w{self.food_weight:g}"
        return f"asym2_f{self.scout_fraction:g}{w}"  # asym2: scout-only açma + kaçış + kısa komşu menzili

    def _assign_scouts(self):
        """Asimetri açıksa her nesilde tam SCOUT_FRACTION oranında rastgele scout seç (rol kalıtsal değil)."""
        if not self.info_asymmetry:
            return  # RNG akışına dokunma: base koşumlar eski seed'lerle aynı kalsın
        scouts = set(random.sample(range(len(self.agents)), max(1, round(len(self.agents) * self.scout_fraction))))
        for i, a in enumerate(self.agents):
            a.info_asymmetry = True
            a.is_scout = i in scouts

    def draw(self, surface, pygame, show_fov=False):
        surface.fill(COLOR_BG)

        # Arka plan ızgara çizgileri
        grid_size = 64
        for x in range(0, WINDOW_WIDTH, grid_size):
            pygame.draw.line(surface, COLOR_GRID, (x, 0), (x, WINDOW_HEIGHT), 1)
        for y in range(0, WINDOW_HEIGHT, grid_size):
            pygame.draw.line(surface, COLOR_GRID, (0, y), (WINDOW_WIDTH, y), 1)

        # Besinleri çiz
        for food in self.foods:
            food.draw(surface, pygame)

        # Parçalanma efektlerini çiz
        for p in self.particles:
            p.draw(surface, pygame)

        # Canlıları çiz
        for agent in self.agents:
            agent.draw(surface, pygame, show_fov=show_fov)
