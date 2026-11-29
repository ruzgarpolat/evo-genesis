"""
EVO GENESIS - Deney ve Telemetri Kayıt Sistemi (CSV Logger)
Her simülasyon koşumu için results/ klasörüne nesil bazlı metrikleri kaydeder.
"""
import csv
import os
from datetime import datetime


class ExperimentLogger:
    FIELDNAMES = [
        "generation",
        "brain_version",
        "signal_mode",
        "max_food",
        "avg_food",
        "max_fitness",
        "coop_events",
        "total_coop_events",
    ]

    def __init__(self, output_dir="results", brain_version="v2", signal_mode="normal", enabled=True):
        self.enabled = enabled
        self.filepath = None
        if not self.enabled:
            return

        os.makedirs(output_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"run_{timestamp}_{brain_version}_{signal_mode}.csv"
        self.filepath = os.path.join(output_dir, filename)

        with open(self.filepath, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=self.FIELDNAMES)
            writer.writeheader()

    def log_generation(self, row_dict):
        if not self.enabled or self.filepath is None:
            return
        filtered = {k: row_dict.get(k, "") for k in self.FIELDNAMES}
        with open(self.filepath, mode="a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=self.FIELDNAMES)
            writer.writerow(filtered)
