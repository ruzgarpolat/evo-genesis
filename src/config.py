"""
EVO GENESIS - Temel Konfigürasyon ve Sabitler
"""

# Ekran ve Görselleştirme Ayarları
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 760
FPS = 60

# Renk Paleti (RGB)
COLOR_BG = (15, 23, 42)          # Slate 900
COLOR_GRID = (30, 41, 59)        # Slate 800
COLOR_FOOD = (52, 211, 153)       # Zümrüt Yeşili (Emerald)
COLOR_HEAVY_FOOD = (168, 85, 247) # Mor renk (Purple 500)
COLOR_OBSTACLE = (71, 85, 105)    # Slate 600
COLOR_AGENT_BODY = (56, 189, 248) # Canlı gövdesi (Enerjiye göre değişir)
COLOR_AGENT_EYE = (255, 255, 255) # Göz/Yön Noktası

# Ekosistem ve Fizik Parametreleri (Evrimsel Baskı Dengesi)
# Yeşil besinler kıt ve düşük kalorili (canlıları mor besinlere yönelmeye zorlar)
INITIAL_FOOD_COUNT = 18           # 35'ten 18'e düşürüldü (kıtlık)
FOOD_ENERGY_VALUE = 20.0          # 45'ten 20'ye düşürüldü (tek başına doymayı zorlaştırır)
FOOD_SPAWN_INTERVAL = 80          # Besin yenilenme süresi uzatıldı

# Ağır / İş Birliği Besini (Cooperation / Heavy Food)
# Mor besinler bol ve devasa kalorili (iş birliğini ezici bir avantaja dönüştürür)
HEAVY_FOOD_COUNT = 8              # 8 adet büyük mor besin
HEAVY_FOOD_ENERGY = 180.0         # 130'dan 180'e çıkarıldı (büyük ziyafet)
HEAVY_FOOD_RADIUS = 9.5           # Normal besinden büyük yarıçap
HEAVY_FOOD_REQUIRED_AGENTS = 2    # Tüketim için aynı anda gereken canlı sayısı
HEAVY_FOOD_BEACON_RADIUS = 280.0  # Çağrı algı alanı yarıçapı

INITIAL_AGENT_COUNT = 24
AGENT_RADIUS = 9.0
AGENT_BASE_SPEED = 2.0
AGENT_MAX_SPEED = 4.2
AGENT_FOV_RADIUS = 160.0          # Görüş alanı yarıçapı hafif artırıldı (150 -> 160)
AGENT_FOV_ANGLE = 2.1             # Görüş açısı (~120 derece)

# Enerji ve Yaşam Döngüsü
AGENT_INITIAL_ENERGY = 120.0
AGENT_MAX_ENERGY = 240.0
ENERGY_BASE_DECAY = 0.08          # Her karede tüketilen bazal metabolizma enerjisi
ENERGY_SPEED_COST_FACTOR = 0.03   # Hıza bağlı enerji maliyeti katsayısı
GEN_STEP_LIMIT = 2400             # Nesil süresi 1500'den 2400'e çıkarıldı (canlılara öğrenme zamanı tanır)

# Faz 5: Brain V2, Hafıza ve İletişim Sinyali Ayarları
BRAIN_VERSION = "v2"              # "v1" (legacy 10->12->3) veya "v2" (16->12->9 memory + signals)
SIGNAL_RANGE = 200.0              # Canlılar arası iletişim sinyali yayılım yarıçapı (piksel)
SIGNAL_ENERGY_COST = 0.015        # Sinyal şiddetine bağlı adım başı enerji maliyeti
SIGNAL_ACTIVE_THRESHOLD = 0.35    # Görsel halka çizimi için asgari sinyal büyüklüğü
ASYM_ANCHOR_TIMEOUT = 150         # Asimetri: scout bu kadar adım partnersiz beklerse av kaçar (yer değiştirir)
ASYM_NEIGHBOR_RANGE = 60.0        # Asimetri: komşu sensör menzili (sinyal menzili 200 px kalır)
SCOUT_FRACTION = 0.5              # Bilgi asimetrisi: mor besini görebilen canlı oranı
SIGNAL_MODE = "normal"            # "normal", "mute" (susturulmuş), "shuffle" (karıştırılmış)

