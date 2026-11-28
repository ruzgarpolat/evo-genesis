"""
EVO GENESIS - Canlı Beyni (Yapay Sinir Ağı / Feed-Forward ANN)
Harici kütüphane bağımlılığı olmadan saf matris/vektör matematiğiyle de çalışabilen esnek yapı.
"""
import random
import math

class BrainANN:
    """
    Canlının çevre algılarını aksiyonlara dönüştüren sinir ağı.
    Girdi Katmanı (10 nöron):
      [normal_food_dist, normal_food_angle,
       heavy_food_dist, heavy_food_angle,
       neighbor_agent_dist, neighbor_agent_angle,
       my_energy_ratio, wall_dist,
       neighbor_near_heavy_food_flag, speed_ratio]
    Gizli Katman (12 nöron)
    Çıktı Katmanı (3 nöron):
      [açısal_dönüş (-1..1), hız_gazı (0..1), üreme_isteği (0..1)]
    """
    def __init__(self, input_size=10, hidden_size=12, output_size=3, weights=None):
        self.input_size = input_size
        self.hidden_size = hidden_size
        self.output_size = output_size
        
        # Ağırlık boyutları:
        # W1: input_size * hidden_size, B1: hidden_size
        # W2: hidden_size * output_size, B2: output_size
        self.total_weights = (input_size * hidden_size) + hidden_size + (hidden_size * output_size) + output_size

        if weights is not None:
            self.weights = list(weights)
        else:
            # -1 ile 1 arasında rastgele başlangıç ağırlıkları
            self.weights = [random.uniform(-1.0, 1.0) for _ in range(self.total_weights)]

    @staticmethod
    def _tanh(x):
        try:
            return math.tanh(x)
        except OverflowError:
            return 1.0 if x > 0 else -1.0

    @staticmethod
    def _sigmoid(x):
        try:
            return 1.0 / (1.0 + math.exp(-max(min(x, 20.0), -20.0)))
        except OverflowError:
            return 1.0 if x > 0 else 0.0

    def forward(self, inputs):
        """İleri yayılım: 8 girdi -> 8 gizli -> 3 çıktı"""
        idx = 0
        
        # Gizli katman hesaplaması
        hidden = []
        for h in range(self.hidden_size):
            dot = 0.0
            for i in range(self.input_size):
                dot += inputs[i] * self.weights[idx]
                idx += 1
            # Bias
            dot += self.weights[idx]
            idx += 1
            hidden.append(self._tanh(dot))

        # Çıktı katmanı hesaplaması
        outputs = []
        # Çıktı 0: Dönüş açısı (-1..1) -> Tanh
        dot0 = sum(hidden[h] * self.weights[idx + h] for h in range(self.hidden_size)) + self.weights[idx + self.hidden_size]
        outputs.append(self._tanh(dot0))
        idx += self.hidden_size + 1

        # Çıktı 1: Hız gazı (0..1) -> Sigmoid
        dot1 = sum(hidden[h] * self.weights[idx + h] for h in range(self.hidden_size)) + self.weights[idx + self.hidden_size]
        outputs.append(self._sigmoid(dot1))
        idx += self.hidden_size + 1

        # Çıktı 2: Üreme isteği (0..1) -> Sigmoid
        dot2 = sum(hidden[h] * self.weights[idx + h] for h in range(self.hidden_size)) + self.weights[idx + self.hidden_size]
        outputs.append(self._sigmoid(dot2))

        return outputs

    def copy_with_mutation(self, mutation_rate=0.08, mutation_power=0.3):
        """Genetik mutasyon: Yeni nesil için ağırlıkları hafifçe değiştirerek kopyalar."""
        new_weights = []
        for w in self.weights:
            if random.random() < mutation_rate:
                w += random.gauss(0, mutation_power)
                w = max(min(w, 2.0), -2.0)  # Değer patlamalarını sınırla
            new_weights.append(w)
        return BrainANN(self.input_size, self.hidden_size, self.output_size, new_weights)
