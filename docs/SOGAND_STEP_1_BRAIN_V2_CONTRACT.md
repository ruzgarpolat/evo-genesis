# EVO Genesis — Step 1: Baseline verification and Brain V2 interface

**Owner:** Sogand Mola  |  **Integration partner:** Rüzgar Polat

## Scope of this delivery

- Existing `src/brain.py`, `src/world.py`, `src/agent.py`, `main.py` and `run_headless.py` are **unchanged**.
- New `src/brain_v2.py` is an **isolated prototype**, not connected to the simulation yet.
- New `tests/test_brain_step1.py` verifies legacy shapes and V2 behavior without Pygame.
- This is **not yet evidence that communication emerges**, and contains no cooperation ablation analysis.

## Baseline verified from source

- `BrainANN`: 10 sensors -> 12 hidden tanh nodes -> 3 actions.
- The three actions are `turn` (-1..1), `throttle` (0..1), `mate_intent` (0..1).
- Legacy network has 171 weight/bias parameters, for its current architecture.
- Evolution selection lives in `src/world.py`, not a separate `evolution.py` in this archive.

## V2 contract (proposal — requires team agreement)

`BrainV2.forward(sensors, memory, incoming_signals)` returns `(actions, outgoing_signals, next_memory)`.

Inputs (16):
- First 10: the existing ordered sensor features provided by `Agent.get_sensors`.
- Next 4: memory state, numeric values in [-1,1].
- Final 2: received communication signal values in [-1,1].

Outputs (9):
- `actions[3]`: turn [-1,1], throttle [0,1], mate_intent [0,1].
- `outgoing_signals[2]`: unconstrained semantics, numeric [-1,1].
- `next_memory[4]`: recurrent state for next time step, numeric [-1,1].

Network: 16->12(tanh)->9, 321 parameters, seeded initialization and optional mutation.
The memory is **state carried between timesteps** by the caller. It is not hard-coded knowledge and not inherited automatically.

### Required integration agreements with Rüzgar

1. `Agent` must initialize `memory=[0.0]*4` at birth and update it each tick with `next_memory`.
2. `World` / signal transport must supply two numeric incoming signals to each agent; initially zeros if none received.
3. World must define signal range, transmission delay, collision/aggregation rule, and energy cost without preassigning meanings.
4. `Agent.update` must interpret only first three outputs as legacy actions; signals must go through a separate transport API.
5. V1 must stay accessible for fair baseline experiments. Define feature flags/version stamps in configs.
6. The explicit beacon prioritization / anchor movement already in `agent.py` must be controlled or ablated before claims of fully emergent cooperation.

## Run tests

From project root (Python 3):

```bash
python -m unittest discover -s tests -v
```

No need for Pygame or NumPy for these tests. Tests confirm network math and interfaces only. They do **not** confirm whole-world functionality, training stability, or scientific novelty.

## Next step (after this delivery)

Agree on the two-channel communication interface with Rüzgar, integrate V2 into `Agent`/`World` behind a `brain_version` feature flag, then implement controlled `Mute`/`Shuffle` experimental tests in the real headless world. Keep random seeds, policies, world conditions, and checkpoints fixed for fair comparisons.
