"""EVO Genesis: isolated, backward-compatible Brain V2 research prototype.

Not wired into Agent or World yet. No pygame dependency.
Input order: 10 existing sensors, 4 memory values, 2 incoming communication signals.
Output order: turn, throttle, mate_intent, 2 outgoing signals, 4 next-memory values.
"""
import math
import random


class BrainV2:
    SENSOR_SIZE = 10
    MEMORY_SIZE = 4
    SIGNAL_SIZE = 2
    INPUT_SIZE = SENSOR_SIZE + MEMORY_SIZE + SIGNAL_SIZE  # 16
    ACTION_SIZE = 3
    OUTPUT_SIZE = ACTION_SIZE + SIGNAL_SIZE + MEMORY_SIZE  # 9

    def __init__(self, hidden_size=12, weights=None, seed=None):
        if not isinstance(hidden_size, int) or hidden_size <= 0:
            raise ValueError('hidden_size must be a positive integer')
        self.hidden_size = hidden_size
        self.total_weights = (self.INPUT_SIZE + 1)*hidden_size + (hidden_size + 1)*self.OUTPUT_SIZE
        if weights is None:
            rng = random.Random(seed) if seed is not None else random  # global RNG so random.seed() reproduces runs
            self.weights = [rng.uniform(-1.0, 1.0) for _ in range(self.total_weights)]
        else:
            if len(weights) != self.total_weights:
                raise ValueError(f'Expected {self.total_weights} weights; got {len(weights)}')
            self.weights = [float(x) for x in weights]
            if not all(math.isfinite(x) for x in self.weights):
                raise ValueError('Weights must be finite')

    @staticmethod
    def _values(values, required, label):
        if len(values) != required:
            raise ValueError(f'{label}: expected {required} values, got {len(values)}')
        floats = [float(v) for v in values]
        if not all(math.isfinite(v) for v in floats):
            raise ValueError(f'{label} must contain finite numbers')
        return floats

    @staticmethod
    def _sigmoid(x):
        return 1.0 / (1.0 + math.exp(-max(-40.0, min(40.0, x))))

    def forward(self, sensors, memory=None, incoming_signals=None):
        """Return (actions[3], outgoing_signals[2], next_memory[4]).

        Pure function: caller owns memory state; no mutation occurs during forward.
        Incoming signals are intentionally value-agnostic: no message semantics.
        """
        s = self._values(sensors, self.SENSOR_SIZE, 'sensors')
        m = self._values(memory if memory is not None else [0.0]*4, self.MEMORY_SIZE, 'memory')
        c = self._values(incoming_signals if incoming_signals is not None else [0.0]*2, self.SIGNAL_SIZE, 'incoming_signals')
        x = s+m+c
        idx = 0
        hidden = []
        for _ in range(self.hidden_size):
            dot = sum(x[i]*self.weights[idx+i] for i in range(self.INPUT_SIZE))
            idx += self.INPUT_SIZE
            dot += self.weights[idx]
            idx += 1
            hidden.append(math.tanh(dot))
        raw = []
        for _ in range(self.OUTPUT_SIZE):
            dot = sum(hidden[i]*self.weights[idx+i] for i in range(self.hidden_size))
            idx += self.hidden_size
            dot += self.weights[idx]
            idx += 1
            raw.append(dot)
        assert idx == self.total_weights
        actions = [math.tanh(raw[0]), self._sigmoid(raw[1]), self._sigmoid(raw[2])]
        outgoing = [math.tanh(v) for v in raw[3:5]]
        next_memory = [math.tanh(v) for v in raw[5:9]]
        return actions, outgoing, next_memory

    def copy_with_mutation(self, mutation_rate=0.09, mutation_power=0.28, seed=None):
        if not 0.0 <= mutation_rate <= 1.0 or mutation_power < 0:
            raise ValueError('Invalid mutation parameters')
        rng = random.Random(seed) if seed is not None else random
        result = []
        for weight in self.weights:
            if rng.random() < mutation_rate:
                weight = max(-2.0, min(2.0, weight + rng.gauss(0.0, mutation_power)))
            result.append(weight)
        return BrainV2(hidden_size=self.hidden_size, weights=result)
