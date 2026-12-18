# Fixed Space Invaders pilot protocol

Fixed before training or inspecting learned validation/test performance. Ten
separate development seeds 11000–11009 were used only to debug the original
engine/reference; all ten cleared. They are not benchmark episodes or learned
model evidence. No prebuilt game or pretrained player is used.

## Bounded original game

Single-wave Space Invaders-style arcade variant, 480×640 units at 30 ticks/s.
Two or three rows, four to six columns; aliens spaced 56×38, initial y 65–100,
horizontal origin centered with seeded ±20 offset. The fleet turns at live
bounds, descends 12 per turn, and accelerates from base speed to 1.8×base as
enemies die. Player y=584, half-size 16×10, movement 7.5/tick. Alien half-size
16×11. Player shots move upward 14/tick and can fire every eight ticks; enemy
shots have seeded horizontal drift ±1.3 and configured downward speed.

Original pixel sprites, score, lives, immunity, shots, explosions, wave progression,
manual controls, pause/reset, game over and model/program modes are included.
Bunkers, UFO bonuses and full commercial-game fidelity are outside this variant.
UI waves get harder; research results concern isolated benchmark waves only.

Actions are joint movement/fire: 0 left, 1 left+fire, 2 stay, 3 stay+fire,
4 right, 5 right+fire. Player movement is clamped; relative swept rectangular
projectile/target tests prevent tunneling. Player bullets are processed oldest
first and hit the earliest live target; then enemy bullets are processed.
Spawned enemy shots remain valid if their shooter dies that tick. Hit immunity
counter 36 prevents simultaneous multi-hit loss. Last-life loss precedes last-kill
clear, followed by clear/invasion/timeout. These are explicitly discrete arcade
semantics. Score is ten per alien. Three lives, 1,200-tick episode horizon.

Enemy fire is counter-seeded from scenario seed/tick, choosing a bottommost
surviving column shooter. Actual eligible shooters depend on prior kills, so
paired seeds need not produce identical projectiles under different policies.
The RNG does not use or modify global random state.

## Reference and features

The handcrafted reference predicts a front alien's future horizontal interception
with triangular-wave fleet reflection. It holds current speed/live bounds fixed
during that prediction, and ignores future kill/drop changes, so it is approximate.
It pursues the nearest predicted aim point with a ±4-pixel dead zone, except
when 14-tick clearance forecasts make a movement unsafe. It then chooses a
safe alternative nearest the aim, or maximizes clearance if none is safe.
The reference always holds fire. No optimal-control or exact-solver claim is made.

Eighteen inputs, in fixed order:

1. Player x /480.
2. Fleet origin x /480.
3. Fleet origin y /640.
4. Fleet direction ±1.
5. Configured base fleet speed /3.
6. Surviving fraction.
7. Nearest current alien x /480.
8. Lowest current alien y /640.
9. Predicted target minus player x /480.
10. Left constant-movement threat clearance /100, clipped [-1,1].
11. Stationary threat clearance /100, clipped [-1,1].
12. Right constant-movement threat clearance /100, clipped [-1,1].
13. Nearest approaching threat time, capped at 100, /100.
14. Its projected horizontal error /480.
15. Cooldown /8.
16. Immunity /36.
17. Remaining lives /3.
18. Configured enemy-shot speed /10.

Trajectory and threat-clearance abstractions are hand-designed, not learned.
Config parameters are supplied without perception noise; pixels and future RNG
are not inputs. All six actions remain available at learned inference, without
reference action overrides, masking or fallback. Because reference training
labels are only actions 1/3/5, the pilot does not establish strategic firing.

## Frozen data and training

Scenario banks: 120 train, 30 validation, 60 test, generation seeds 941101,
941113, 941117. Normal configs sample rows 2/3, cols 4/5/6, fleet speed .8–1.6,
enemy interval 45–90 ticks, shot speed 4–6. Initial/world RNG seeds are disjoint
across every bank. The same initial scenarios are used for all controllers.

Collect reference trajectories before model training, sampling every two ticks.
For half of samples (seed 941137 + scenario seed), also add a synthetic bullet
near the player: x within ±90 clipped 10–470, y 430–565, vx ±1.3, vy 4–8.5.
These threat probes have valid coordinates but are not claimed to be naturally
observed game states. Probes inherit their parent episode's split. Natural and
probe fidelity are measured separately. Closed-loop evaluation starts from
original scenarios without injected probes. Stored reference collection outcomes
do not expose learned test performance.

Three teachers: seeds 42, 7, 123; 18→64 ReLU→64 ReLU→6 action logits; CPU,
100 epochs, Adam .002, batch 512, cross-entropy, gradient norm limit five.
Checkpoint maximizes aggregate validation reference agreement, earliest-epoch
tie. Loss must be finite and decrease; saved/reloaded inference must agree.
This is reference-supervised action imitation, not reinforcement learning.

## Extraction

Fit to selected neural actions on training states only. Families/capacities:

- Kinematic control trees, first eight summaries, depths 4/8/12.
- Trajectory trees, all features, depths 2/4/6/8/12.
- Squared-error and softmax-ranking residual ensembles, all features, depths 2/3,
  tree counts 5/15, rate .5. Identical states, vector-leaf representation,
  capacities and rate; residual objectives differ.

Select by aggregate validation teacher agreement, then total nodes/name. No
refitting or test-based selection. Export every threshold, six-value leaf and
aggregation rule to portable JSON/text. Lowest action index breaks ties.
Fitted versus exported actions must agree. Node counts exclude geometry,
summation, physics and vector-leaf dimensionality. No human study is claimed.

## Gates and stress

All three models and program selections must be final before closed-loop
validation. Required neural/trajectory-tree/squared/ranking players must clear
≥90% normal waves, with zero illegal actions. Reference normal clearance must
also be ≥90%. Neural reference agreement must be ≥98% on natural decisions and
≥95% on threat probes. Required programs must match their teacher on ≥95%
natural decisions and ≥90% probes. Kinematic trees are descriptive controls.
Validation must pass before test access, and identical gates apply to test.
Failed gates preserve diagnostics and stop; thresholds are not lowered.

Each validation/test stress bank has 30 episodes, generation seeds 941123/941129.
Stress uses 3×6 aliens, speed 1.8–2.3, interval 24–36, enemy-shot speed 7–8.5.
Stress is descriptive, without a pass threshold. This is one harder regime,
not evidence for arbitrary-physics robustness or multi-wave competence.

Reference, reactive current-target tracking and seeded random movement with
held fire are controls. The random baseline changes action every eight ticks
(seed scenario+941141). Report every clear/destroyed/invaded/timeout/illegal
outcome, score, ticks and hits. Means include failures. Retain sampled traces
and full traces of failure examples. All evaluation initial states/parameters
are frozen before training; state imitation and wave completion are separate.

## Validation and lock

Run complete project tests plus swept collisions, cooldown, score/life precedence,
RNG independence, symmetry when no new random fire occurs, trajectory safety,
checkpoint/export, absence of reference overrides, held-out feature-use prevention,
and artifact-integrity checks. Game smoke must use the trained pilot and clear a
real wave, then verify score, lives/game over, next wave, pause/reset, pilot mode,
rendering, resizing and quit. Archive source, dependencies, scenarios, state data,
models, all candidate/selected programs, results, failures, figures, protocol,
test evidence and verified SHA-256 manifest. Previous game archives remain intact.

Readiness concerns this bounded, vector-state, supervised single-wave control
pilot, not pixel perception, RL success, strategic fire timing, human
interpretability, universal difficulty coverage or statistical superiority.
All seeds share a single scenario bank split. Test scenarios become exposed
after reporting; future confirmatory tuning needs fresh evaluation.
