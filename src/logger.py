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
        "seed",
        "task",
        "max_food",
        "avg_food",
        "max_fitness",
        "coop_events",
        "total_coop_events",
        "coop_ss",
        "coop_sb",
        "coop_bb",
        "arrive_heard",
        "arrive_saw",
        "escapes",
    ]

    def __init__(self, output_dir="results", brain_version="v2", signal_mode="normal", enabled=True, seed=None, task="base"):
        self.enabled = enabled
        self.filepath = None
        if not self.enabled:
            return

        os.makedirs(output_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        suffix = f"_s{seed}" if seed is not None else ""
        task_tag = "" if task == "base" else f"_{task}"
        filename = f"run_{timestamp}_{brain_version}{task_tag}_{signal_mode}{suffix}.csv"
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
