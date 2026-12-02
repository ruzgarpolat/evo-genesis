"""
EVO GENESIS - Canlı (Agent) Sınıfı
Algı (Sensörler), Görsel FOV Işığı, Enerji Renk Skalası ve Dinamik Karar Mekanizması.
"""
import random
import math
from src.config import (
    WINDOW_WIDTH, WINDOW_HEIGHT, AGENT_RADIUS, AGENT_BASE_SPEED, 
    AGENT_MAX_SPEED, AGENT_FOV_RADIUS, AGENT_FOV_ANGLE,
    AGENT_INITIAL_ENERGY, AGENT_MAX_ENERGY, ENERGY_BASE_DECAY,
    ENERGY_SPEED_COST_FACTOR, COLOR_AGENT_EYE,
    BRAIN_VERSION, SIGNAL_ENERGY_COST, SIGNAL_ACTIVE_THRESHOLD, ASYM_NEIGHBOR_RANGE
)
from src.brain import BrainANN
from src.brain_v2 import BrainV2
from src.environment import HeavyFood

class Agent:
    def __init__(self, x=None, y=None, brain=None, generation=1, is_elite=False, brain_version=None):
        self.x = random.uniform(80, WINDOW_WIDTH - 80) if x is None else float(x)
        self.y = random.uniform(80, WINDOW_HEIGHT - 80) if y is None else float(y)
        self.angle = random.uniform(0, 2 * math.pi)
        self.speed = AGENT_BASE_SPEED
        self.radius = AGENT_RADIUS
        
        self.energy = AGENT_INITIAL_ENERGY
        self.age = 0
        self.generation = generation
        self.food_eaten = 0
        self.coop_food_eaten = 0  # Birlikte tüketilen ağır mor besin sayısı
        self.is_alive = True
        self.is_elite = is_elite
        self.is_anchored = False  # Mor besine kenetlenme / tutunma durumu
        
        # Hedeflenen besin koordinatları ve türü ('normal', 'heavy', 'beacon')
        self.target_food_pos = None
        self.target_food_type = None

        # Faz 5: Hafıza ve İletişim Sinyali Durumları
        self.brain_version = brain_version if brain_version is not None else BRAIN_VERSION
        self.memory = [0.0] * BrainV2.MEMORY_SIZE
        self.outgoing_signals = [0.0] * BrainV2.SIGNAL_SIZE
        self.incoming_signals = [0.0] * BrainV2.SIGNAL_SIZE
        self.last_received_signal_strength = 0.0
        self.signal_source_angle = 0.0  # En güçlü sinyalin geldiği bağıl yön (-1..1)
        self.signal_sender = None       # Teşhis: en güçlü sinyali gönderen canlı
        self.last_heard = {}            # Teşhis: {gönderen: yaş} en güçlü sinyal olarak duyulduğu son an
        self.last_seen = {}             # Teşhis: {komşu: yaş} en yakın FOV komşusu olduğu son an

        # Bilgi asimetrisi (World atar): kapalıyken herkes her şeyi görür
        self.info_asymmetry = False
        self.is_scout = True

        # Beyin (V1 veya V2 Feature Flag)
        if brain is not None:
            self.brain = brain
        elif self.brain_version == "v2":
            self.brain = BrainV2()
        else:
            self.brain = BrainANN()

    def get_sensors(self, foods, obstacles, other_agents):
        """
        Gelişmiş Faz 4 İş Birliği (Cooperation) Sensör Vektörü (10 Girdi):
        1. normal_food_dist (0..1): En yakın normal yeşil besin mesafesi
        2. normal_food_angle (-1..1): En yakın normal yeşil besine bağıl açı
        3. heavy_food_dist (0..1): En yakın ağır mor besin / beacon mesafesi
        4. heavy_food_angle (-1..1): En yakın ağır mor besin / beacon bağıl açı
        5. neighbor_agent_dist (0..1): En yakın komşu canlı mesafesi
        6. neighbor_agent_angle (-1..1): En yakın komşu canlıya bağıl açı
        7. my_energy_ratio (0..1): Kalan enerji oranı
        8. wall_dist (0..1): Duvara yakınlık derecesi
        9. neighbor_near_heavy_food_flag (0..1): En yakın komşunun ağır besine yakınlık durumu
        10. speed_ratio (0..1): Mevcut hız oranı
        """
        closest_normal_dist = 1.0
        normal_rel_angle = 0.0
        closest_normal_pos = None

        closest_heavy_dist = 1.0
        heavy_rel_angle = 0.0
        closest_heavy_pos = None

        active_heavy_foods = []
        closest_beacon_dist = 1.0
        beacon_rel_angle = 0.0
        closest_beacon_pos = None
        has_active_beacon = False

        # 1. Besin algılama: Normal yeşil ve Ağır mor besinleri ayrıştır + Beacon sinyali
        for f in foods:
            if f.is_eaten:
                continue

            is_heavy = isinstance(f, HeavyFood)
            if is_heavy:
                active_heavy_foods.append(f)

            dx = f.x - self.x
            dy = f.y - self.y
            dist = math.hypot(dx, dy)
            angle_to = math.atan2(dy, dx)
            diff_angle = (angle_to - self.angle + math.pi) % (2 * math.pi) - math.pi

            # Asimetri: mor besini sadece scout görür, hazır beacon kanalı kapalı (iletişim evrimleşen sinyale kalır)
            if is_heavy and self.info_asymmetry and not self.is_scout:
                continue

            # BEACON SİNYALİ KONTROLÜ (280 piksel çağrı menzili)
            # Eğer başka bir canlı mor besine dokunup çağrı yayıyorsa (kendimiz henüz dokunmadıysak)
            if is_heavy and not self.info_asymmetry and getattr(f, "is_beacon_active", False) and self not in f.touching_agents:
                beacon_range = getattr(f, "beacon_radius", 280.0)
                if dist <= beacon_range:
                    norm_b_dist = dist / beacon_range
                    norm_b_angle = max(-1.0, min(1.0, diff_angle / math.pi))
                    if norm_b_dist < closest_beacon_dist:
                        closest_beacon_dist = norm_b_dist
                        beacon_rel_angle = norm_b_angle
                        closest_beacon_pos = (f.x, f.y)
                        has_active_beacon = True

            # Standart Görüş Alanı (FOV) İçindeki Besinler
            if dist <= AGENT_FOV_RADIUS:
                if abs(diff_angle) <= (AGENT_FOV_ANGLE / 2.0):
                    norm_dist = dist / AGENT_FOV_RADIUS
                    norm_angle = diff_angle / (AGENT_FOV_ANGLE / 2.0)
                    if is_heavy:
                        if norm_dist < closest_heavy_dist:
                            closest_heavy_dist = norm_dist
                            heavy_rel_angle = norm_angle
                            closest_heavy_pos = (f.x, f.y)
                    else:
                        if norm_dist < closest_normal_dist:
                            closest_normal_dist = norm_dist
                            normal_rel_angle = norm_angle
                            closest_normal_pos = (f.x, f.y)

        # Hedeflenen besini ve türünü belirle:
        # Aktif çağrı (beacon) varsa EN YÜKSEK ÖNCELİKLE kilitlen!
        if has_active_beacon and closest_beacon_pos is not None:
            closest_heavy_dist = closest_beacon_dist
            heavy_rel_angle = beacon_rel_angle
            self.target_food_pos = closest_beacon_pos
            self.target_food_type = "beacon"
        elif closest_heavy_pos is not None and (closest_normal_pos is None or closest_heavy_dist <= closest_normal_dist * 1.25):
            self.target_food_pos = closest_heavy_pos
            self.target_food_type = "heavy"
        elif closest_normal_pos is not None:
            self.target_food_pos = closest_normal_pos
            self.target_food_type = "normal"
        else:
            self.target_food_pos = None
            self.target_food_type = None

        # 2. En yakın komşu canlı
        closest_agent = None
        closest_agent_dist = 1.0
        agent_rel_angle = 0.0
        neighbor_range = ASYM_NEIGHBOR_RANGE if self.info_asymmetry else AGENT_FOV_RADIUS
        for other in other_agents:
            if other is self or not other.is_alive:
                continue
            dx = other.x - self.x
            dy = other.y - self.y
            dist = math.hypot(dx, dy)
            if dist <= neighbor_range:
                norm_dist = dist / neighbor_range
                if norm_dist < closest_agent_dist:
                    closest_agent = other
                    closest_agent_dist = norm_dist
                    angle_to = math.atan2(dy, dx)
                    diff_angle = (angle_to - self.angle + math.pi) % (2 * math.pi) - math.pi
                    agent_rel_angle = diff_angle / (AGENT_FOV_ANGLE / 2.0) if abs(diff_angle) <= (AGENT_FOV_ANGLE / 2.0) else (diff_angle / math.pi)

        if closest_agent is not None:
            self.last_seen[closest_agent] = self.age
        # Teşhis: yalnız komşu menzili dışından duyulan sinyal sayılır (yakındaki partner zaten görülür)
        s = self.signal_sender
        if s is not None and math.hypot(s.x - self.x, s.y - self.y) > neighbor_range:
            self.last_heard[s] = self.age

        # 3. Komşunun Ağır Besine Yakınlık Durumu (Co-foraging / İş Birliği Sinyali)
        neighbor_near_heavy_food_flag = 0.0
        if self.info_asymmetry:
            # Slot 9 asimetride sinyal yönü olur (komşu bayrağı mor besin bilgisini sızdırırdı)
            neighbor_near_heavy_food_flag = self.signal_source_angle
        elif has_active_beacon:
            neighbor_near_heavy_food_flag = 1.0
        elif closest_agent is not None and active_heavy_foods:
            min_hf_dist = 9999.0
            for hf in active_heavy_foods:
                h_dist = math.hypot(hf.x - closest_agent.x, hf.y - closest_agent.y)
                if h_dist < min_hf_dist:
                    min_hf_dist = h_dist
            
            # Komşu ağır besine 75 piksel içindeyse oransal sinyal gönder (temasta 1.0)
            if min_hf_dist < 75.0:
                neighbor_near_heavy_food_flag = max(0.0, 1.0 - (min_hf_dist / 75.0))

        # 4. Duvar mesafesi (Tehlike algısı)
        dist_to_wall = min(self.x, WINDOW_WIDTH - self.x, self.y, WINDOW_HEIGHT - self.y)
        norm_wall_dist = max(0.0, 1.0 - (dist_to_wall / 100.0))

        # 5. Kalan enerji ve Hız oranı
        norm_energy = min(self.energy / AGENT_MAX_ENERGY, 1.0)
        norm_speed = self.speed / AGENT_MAX_SPEED

        return [
            closest_normal_dist,
            normal_rel_angle,
            closest_heavy_dist,
            heavy_rel_angle,
            closest_agent_dist,
            agent_rel_angle,
            norm_energy,
            norm_wall_dist,
            neighbor_near_heavy_food_flag,
            norm_speed
        ]

    def update(self, foods, obstacles, other_agents):
        """Her simülasyon adımı"""
        if not self.is_alive:
            return

        self.age += 1
        
        # 1. Algıla ve Düşün (V1 veya V2)
        sensors = self.get_sensors(foods, obstacles, other_agents)
        if isinstance(self.brain, BrainV2):
            outputs, outgoing, next_memory = self.brain.forward(
                sensors, self.memory, self.incoming_signals
            )
            self.outgoing_signals = outgoing
            self.memory = next_memory
        else:
            outputs = self.brain.forward(sensors)
            self.outgoing_signals = [0.0, 0.0]
        
        # Kararlar: [turn_angle (-1..1), throttle (0..1), mate_intent (0..1)]
        turn = outputs[0] * 0.22 # Adım başı dönüş kabiliyeti
        throttle = outputs[1]
        
        self.angle += turn
        self.speed = AGENT_BASE_SPEED + throttle * (AGENT_MAX_SPEED - AGENT_BASE_SPEED)

        # KENETLENME / TUTUNMA (ANCHOR) ETKİSİ:
        # Besine kenetlenen canlının hızı %75 kesilir (hız = speed * 0.25)
        if self.is_anchored:
            self.speed *= 0.25

        # 2. Fiziksel Yer Değiştirme
        self.x += math.cos(self.angle) * self.speed
        self.y += math.sin(self.angle) * self.speed

        # Kenetlenen canlının besin etrafında tutunması (Anchor sınırlandırması)
        if self.is_anchored:
            for f in foods:
                if isinstance(f, HeavyFood) and not f.is_eaten and self in f.touching_agents:
                    dx = self.x - f.x
                    dy = self.y - f.y
                    d = math.hypot(dx, dy)
                    max_d = f.radius + self.radius + 1.0
                    if d > max_d and d > 0:
                        self.x = f.x + (dx / d) * max_d
                        self.y = f.y + (dy / d) * max_d
                    break

        # Sınır Kontrolleri ve Yumuşak Dönüş
        margin = 25
        if self.x < margin:
            self.x = margin
            self.angle = 0.0 + random.uniform(-0.5, 0.5)
        elif self.x > WINDOW_WIDTH - margin:
            self.x = WINDOW_WIDTH - margin
            self.angle = math.pi + random.uniform(-0.5, 0.5)

        if self.y < margin:
            self.y = margin
            self.angle = (math.pi / 2) + random.uniform(-0.5, 0.5)
        elif self.y > WINDOW_HEIGHT - margin:
            self.y = WINDOW_HEIGHT - margin
            self.angle = -(math.pi / 2) + random.uniform(-0.5, 0.5)

        # 3. Enerji Tüketimi (Metabolizma + Sinyal Yayılım Maliyeti)
        # Kenetlenen canlı besini kemirirken metabolizma koruması alır (enerjisi tükenmez)
        if self.is_anchored:
            energy_spent = 0.0
        else:
            signal_cost = 0.0
            if isinstance(self.brain, BrainV2):
                sig_mag = abs(self.outgoing_signals[0]) + abs(self.outgoing_signals[1])
                signal_cost = sig_mag * SIGNAL_ENERGY_COST * 0.5
            energy_spent = ENERGY_BASE_DECAY + (self.speed * ENERGY_SPEED_COST_FACTOR) + signal_cost
        self.energy -= energy_spent
        if self.energy <= 0:
            self.energy = 0
            self.is_alive = False
            self.is_anchored = False

        # 4. Besin Yeme / Temas Kontrolü
        for food in foods:
            if not food.is_eaten:
                dist = math.hypot(food.x - self.x, food.y - self.y)
                if dist < (self.radius + food.radius):
                    if hasattr(food, "on_agent_touch"):
                        food.on_agent_touch(self)
                    else:
                        food.is_eaten = True
                        self.energy = min(self.energy + food.energy, AGENT_MAX_ENERGY)
                        self.food_eaten += 1

    def get_color(self):
        """Enerji seviyesine göre canlı rengi: Yüksek enerji = Parlak Turkuaz, Düşük enerji = Soluk Kırmızı/Gri"""
        ratio = max(0.0, min(self.energy / AGENT_INITIAL_ENERGY, 1.0))
        if self.is_elite:
            # Elit canlılar altın sarısı bir tona bürünür
            return (251, 191, 36)
        # Turkuazdan (56, 189, 248) kırmızıya (239, 68, 68) geçiş
        r = int(239 * (1.0 - ratio) + 56 * ratio)
        g = int(68 * (1.0 - ratio) + 189 * ratio)
        b = int(68 * (1.0 - ratio) + 248 * ratio)
        return (r, g, b)

    def draw(self, surface, pygame, show_fov=False):
        if not self.is_alive:
            return

        body_color = self.get_color()
        center = (int(self.x), int(self.y))

        # 1. Görüş Konisi ve Hedef Çizgisi (FOV)
        if show_fov:
            # Görülen besine doğrudan kılavuz çizgi çek
            if self.target_food_pos is not None:
                if self.target_food_type == "beacon":
                    # Çağrı yapan mor besine yöneldiğinde ekranda kalın eflatun/mor hedef çizgisi
                    pygame.draw.line(surface, (232, 121, 249), center, 
                                     (int(self.target_food_pos[0]), int(self.target_food_pos[1])), 4)
                elif self.target_food_type == "heavy":
                    # Ağır mor besine kilitlendiğinde parlak mor/eflatun kılavuz çizgi
                    pygame.draw.line(surface, (216, 180, 254), center, 
                                     (int(self.target_food_pos[0]), int(self.target_food_pos[1])), 2)
                else:
                    # Normal yeşil besine kilitlendiğinde sarımsı kılavuz çizgi
                    pygame.draw.line(surface, (255, 230, 100, 160), center, 
                                     (int(self.target_food_pos[0]), int(self.target_food_pos[1])), 1)

            # Görüş konisi yay sınırları
            left_angle = self.angle - (AGENT_FOV_ANGLE / 2.0)
            right_angle = self.angle + (AGENT_FOV_ANGLE / 2.0)
            p_left = (int(self.x + math.cos(left_angle) * AGENT_FOV_RADIUS),
                      int(self.y + math.sin(left_angle) * AGENT_FOV_RADIUS))
            p_right = (int(self.x + math.cos(right_angle) * AGENT_FOV_RADIUS),
                       int(self.y + math.sin(right_angle) * AGENT_FOV_RADIUS))
            pygame.draw.line(surface, (56, 189, 248, 60), center, p_left, 1)
            pygame.draw.line(surface, (56, 189, 248, 60), center, p_right, 1)

        # 1.5 İletişim Sinyali Görsel Halkası (BrainV2 outgoing_signals)
        if isinstance(self.brain, BrainV2):
            sig_mag = math.hypot(self.outgoing_signals[0], self.outgoing_signals[1])
            if sig_mag >= SIGNAL_ACTIVE_THRESHOLD:
                # Sinyal frekansına (s0, s1) göre dinamik renk (Mavi-Camgöbeği / Turuncu-Altın spektrumu)
                s0_norm = (self.outgoing_signals[0] + 1.0) * 0.5
                s1_norm = (self.outgoing_signals[1] + 1.0) * 0.5
                sig_color = (
                    int(56 + 195 * s0_norm),
                    int(180 - 40 * s0_norm + 60 * s1_norm),
                    int(248 - 180 * s0_norm),
                )
                ring_r = int(self.radius + 4 + sig_mag * 5)
                pygame.draw.circle(surface, sig_color, center, ring_r, 1)

        # 2. Canlı Gövdesi
        pygame.draw.circle(surface, body_color, center, int(self.radius))
        
        # Elit canlının etrafına taç/halka çiz
        if self.is_elite:
            pygame.draw.circle(surface, (255, 255, 255), center, int(self.radius + 2), 1)

        # 3. Yön Noktası (Göz)
        eye_x = self.x + math.cos(self.angle) * (self.radius * 0.7)
        eye_y = self.y + math.sin(self.angle) * (self.radius * 0.7)
        pygame.draw.circle(surface, COLOR_AGENT_EYE, (int(eye_x), int(eye_y)), 2)
