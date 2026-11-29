"""
EVO GENESIS - İletişim Sinyali Taşıma (Signal Transport) API'si
Canlıların ürettiği 2 kanallı sürekli sinyalleri menzil, mesafe sönümlemesi ve
ablasyon modları (normal, mute, shuffle) kurallarıyla diğer canlılara aktarır.
Anlam (semantik) ataması yapılmaz; yalnızca fiziksel iletim sağlanır.
"""
import math
import random
from src.config import SIGNAL_RANGE, SIGNAL_ENERGY_COST


class SignalTransport:
    """
    Her simülasyon adımında canlıların yaydığı outgoing_signals[2] değerlerini
    menzil içindeki komşulara incoming_signals[2] olarak iletir.
    """
    def __init__(self, signal_range=SIGNAL_RANGE, energy_cost=SIGNAL_ENERGY_COST, mode="normal", seed=None):
        self.signal_range = float(signal_range)
        self.energy_cost = float(energy_cost)
        self.mode = mode  # "normal", "mute", "shuffle"
        self._rng = random.Random(seed)

    def step(self, agents):
        """
        Tüm canlılar için bu adımdaki incoming_signals değerlerini hesaplar.
        Toplama kuralı: Menzil içindeki en güçlü (mesafeye göre ağırlıklı) komşu sinyali.
        """
        alive_agents = [a for a in agents if a.is_alive]

        if self.mode == "mute":
            for a in alive_agents:
                a.incoming_signals = [0.0, 0.0]
            return

        # Sinyal yayınlayan canlıların anlık verilerini topla
        emitters = []
        for a in alive_agents:
            sig = getattr(a, "outgoing_signals", [0.0, 0.0])
            emitters.append((a, sig[0], sig[1]))

        if self.mode == "shuffle" and len(emitters) > 1:
            # Sinyal içeriklerini canlılar arasında rastgele karıştır (nedensellik testi için)
            payloads = [(s0, s1) for _, s0, s1 in emitters]
            self._rng.shuffle(payloads)
            emitters = [(emitters[i][0], payloads[i][0], payloads[i][1]) for i in range(len(emitters))]

        # Her canlı için menzildeki en yakın/etkili komşunun zayıflamış sinyalini hesapla
        for receiver in alive_agents:
            best_strength = 0.0
            received = [0.0, 0.0]

            for sender, s0, s1 in emitters:
                if sender is receiver:
                    continue
                dist = math.hypot(sender.x - receiver.x, sender.y - receiver.y)
                if dist <= self.signal_range:
                    attenuation = 1.0 - (dist / self.signal_range)
                    mag = math.hypot(s0, s1) * attenuation
                    if mag > best_strength:
                        best_strength = mag
                        received = [
                            max(-1.0, min(1.0, s0 * attenuation)),
                            max(-1.0, min(1.0, s1 * attenuation)),
                        ]

            receiver.incoming_signals = received
            receiver.last_received_signal_strength = best_strength

    def compute_emission_cost(self, outgoing_signals):
        """Sinyal yaymanın enerji maliyeti (boşuna bağırmayı engelleyen evrimsel baskı)."""
        if self.mode == "mute":
            return 0.0
        magnitude = abs(outgoing_signals[0]) + abs(outgoing_signals[1])
        return magnitude * self.energy_cost * 0.5
