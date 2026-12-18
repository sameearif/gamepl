# Fixed Pong pilot protocol

This protocol is fixed before training or inspecting validation/test performance.
The task is real-time vector-state control and extraction into readable programs.
This is an original Pong implementation, not a pretrained or prebuilt game.

## Game and reference

Arena width 1, height .625. Ball radius .01, paddle centers x=.05/.95, paddle
width .014, half-height .07, speed .85 units/s. A fixed 1/60-second control step
moves/clamps paddles first, then integrates ball events with paddles stationary
for that interval. Event-based wall, paddle-plane and scoring times avoid ball
tunneling. Collision uses a ball-radius-expanded vertical paddle interval, an
explicit arcade approximation. Paddle hit angle is impact-offset ×1.05 radians;
speed increases by 3.5% to cap 1.25. Normal serves start at speed .75.

Actions: -1 up, 0 stay, +1 down. Right-player observations mirror horizontally
into a left-player view; vertical action signs are unchanged. The reference
controller predicts the next left-paddle interception using triangular-wave
wall reflection, clamps the target to paddle bounds, and moves toward it with
a ±.009 dead zone. It recenters for balls traveling away. Reactive control
follows current ball y. Random control holds a random action for eight ticks.

## Data and learning

Separate seeded decision banks contain 40,000 training, 8,000 validation and
8,000 test states. Seeds: 190301, 290303, 390307. Classes up/stay/down are
approximately balanced through target-error stratification; these are synthetic
states, not rollout-frequency samples. Ball speeds span .55–1.25 and angles
±1.05 radians. Canonical keys include six physical coordinates rounded to 12
decimals and their vertical reflections; duplicate groups cannot cross splits.
All banks and closed-loop scenarios are frozen before training.

Teachers use ten normalized features: ball x, ball y/.625, vx/1.5, vy/1.5,
own paddle y/.625, rival paddle y/.625, reflected intercept y/.625, target error
/.625, approaching flag, and min(time to intercept,3)/3. Trajectory abstractions
are hand-designed. Training is reference-supervised imitation, not reinforcement
learning, and pixels are not model inputs. There is no reference-action override,
runtime search or fallback in the learned controller.

Three teacher seeds: 42, 7, 123. Network: 10→64 ReLU→64 ReLU→3 logits. CPU,
80 epochs, batch 512, Adam .002, cross-entropy, gradient norm limit five.
Select highest validation reference agreement, earliest-epoch tie. Loss must be
finite and decrease; checkpoint reload must preserve logits.

## Extraction

Training and validation states are labeled with each selected neural teacher.
Fit only training labels. The following fixed families/capacities are used:

- Kinematic control tree on the first six features: depths 4, 8, 12.
- Trajectory-feature classifier tree: depths 2, 4, 6, 8.
- Squared-error and softmax-ranking residual ensembles: depths 2, 3; counts 5,
  15; rate .5. Same state examples, features, capacities and vector-leaf tree
  representation; only the residual objective differs.

Select using validation teacher agreement, then total nodes, then candidate name.
No refitting or test-based selection. Export complete JSON/text including all
trees and vector leaf preferences for up/stay/down, which is also the tie order.
Node count excludes feature calculations, summation and physics. Exported fitted
actions must match sklearn. After selections, verify portable scalar execution
against batch execution on the saved states when applicable.

## Closed-loop banks and gates

Validation incoming seed 490309; test 590311. Each split contains 400 normal
incoming shots (speed .6–1.2) and 200 faster shots (speed 1.25–1.5, seed+1).
Initial ball positions, velocities and paddle positions are random; retain only
shots actually returned by the analytic reference in the engine. Thus accuracy
is explicitly conditional on reference feasibility. These filters run before
model training. Shots terminate on first paddle return, miss, invalid action or
360-tick horizon. Fast shots exceed training's initial speed range but use the
normal speed cap after a paddle hit.

Matches are first to three, capped at 1,800 ticks (30 simulated seconds), 20 per
opponent, alternating left/right seats. Opponents: random movement, reactive
tracking and predictive reference. Validation base seed 690313; test 790321;
match i uses base+104729×i, paired across policies. Serve streams and random
opponent streams are seeded. Unfinished matches are timeouts even if a player
leads. They do not count as wins. The human window uses first to seven.

All teacher and program selections precede validation closed-loop checks. Every
teacher, trajectory tree, squared ensemble and ranking ensemble must achieve:

- ≥98% teacher/reference decision agreement for the neural teachers;
- ≥95% program/teacher decision agreement for required programs;
- ≥95% normal return rate and ≥90% faster-shot return rate;
- ≥80% wins against random movement in complete matches;
- zero illegal actions.

The kinematic tree is a control and is not required to meet trajectory-model
thresholds. Reactive/predictive matches are harder descriptive comparisons;
there is no required win rate against them. Validation must pass before test
access; the same gates apply to test. Failed gates preserve evidence and stop
progression. No thresholds are lowered after observing results.

## Evidence and readiness

Run physics invariants, event collision, symmetry, seeded scenario, inference
isolation, export/reload, test-use prevention and output-integrity tests. Graphical
smoke checks cover trained AI, motion, scoring, match end, pause, reset, resize,
and quit. Record all incoming outcomes and complete match outcomes, seats, scores,
ticks, return counts, sampled traces and failure examples. Retain all candidate
programs and histories. Build CSV/Markdown/figures; freeze source, dependencies,
data, models, programs, protocol, tests and a verified SHA-256 manifest.

Readiness means this bounded, feature-informed supervised control pilot is complete
and meets its fixed gates. It does not establish pixel perception, pure RL success,
optimal competitive Pong, human interpretability, statistically significant
superiority or robustness to arbitrary physics changes. Defensive predictive
controllers may sustain rallies until timeout; return accuracy does not imply
good offensive shot selection. Future confirmatory tuning needs a fresh bank.
