# Fixed Sokoban planning follow-up

This protocol is written before running the new benchmark, training or reading
new validation/test results. The original frozen one-step baseline is preserved.

## Diagnosis and scope

The original greedy teachers solved 22–24/120 exposed test cases and frequently
cycled. This follow-up changes both representation and execution: full-board
neural state values guide an explicit graph-search program. It does not claim
that merely adding a larger neural network fixes greedy long-horizon planning.
Original and new greedy policies, and uniform-cost search, are mandatory controls.

The extracted object changes from a one-step action policy to a state-value
heuristic inside a disclosed fixed search program. This is a distinct experimental
condition. Reliable small-domain planning, heuristic fidelity and search efficiency
must be reported separately. A negative result for greedy policies remains negative.

## Fresh data, frozen before training

Generate 380 connected two-box, two-goal, 6×6 layouts with the baseline generator's
solvability filters and 0–3 interior walls. Exclude all 60 old floor/goal layout
groups, including D4 rotations/reflections. New layout groups are also disjoint
across splits. Same walls with different goals count as distinct layouts, which
limits claims about unseen topology. Seeds: generation 873201, split 552811.
Split 300 training, 40 validation and 40 test layouts. The enlarged training set
is 7.5 times the original layout count.

Audit every valid configuration using exact reverse BFS plus shortest-distance
Bellman equations, including unsolvable configurations. Per layout, sample up
to 128 solvable and 128 unsolvable states (seed 237119 + layout index). Inputs
are the full four-channel board; solvable targets are exact walking distance/32.
Unsolvable targets use finite penalty 64/32, not an exact distance. Geometric
state features are recorded independently for extraction.

Freeze ten rollout starts per layout (seed 679011 + index), both boxes off-goal
and exact solution distance ≥4. There are 400 validation starts and 400 test starts
on different layout groups. Starts within a layout are correlated. The test set
is scored only after all model/program selections and the validation gate pass.

## Teacher and planning algorithm

Three independently initialized networks, seeds 42, 7, 123. Architecture:
144 board inputs → 128 ReLU → 128 ReLU → scalar Softplus. CPU, 80 epochs, Adam
learning rate .001, batch 512, gradient norm limit five, Huber value loss.
Select checkpoint by lowest validation target MAE, earliest-epoch tie. Training
must be finite and reduce its loss. This is exact-solver-supervised learning.

Inference performs explicit graph search over primitive legal walking/pushing
actions, queue priority g+h, then g, then insertion order U,R,D,L. Values become
`h = clip(32 * network_or_program_output, 0, 64)`. Use best known g, a parent map,
outdated-entry checks and a closed set; expand each state once. Budget: 2,000
unique expansions. The first goal yields a complete action path. No solution
table, reverse solver, oracle fallback, deadlock filter or policy-history trick
is allowed inside inference. Invalid model outputs fail explicitly.

Learned h is not guaranteed admissible; with no reopening, shortest paths are
not guaranteed. Uniform-cost control (h=0) must match exact shortest distances.
At most 1,680 valid configurations exist in a 4×4-floor two-box level, below the
fixed budget. Thus finite graph search supplies completeness on this bounded
domain independent of learning. Any solve-rate success must be attributed to
search; expansion/scoring costs and path overhead assess heuristic usefulness.
No larger-domain completeness or greedy-neural success follows.

## Extraction

Fit to neural values, not solver labels. Use the same fixed 20,000 training-state
subsample for all candidates (seed 480971). No test labels or inputs are used in
selection. Four representations:

- Raw-board value tree, depths 4/8/12.
- Twelve-feature geometric value tree, depths 4/8/12.
- Squared-error and absolute-error boosted value trees, depths 2/3, counts 10/30,
  learning rate .1. Same examples/features/capacities; objectives differ.

This follow-up's absolute-error ensemble is not the original ranking ensemble.
Select by validation MAE to neural values, then nodes and name. No refitting.
Export all trees, constants, bias leaves, thresholds and scoring rules to portable
JSON plus readable text that includes the search pseudocode. Node counts include
the bias leaf but exclude geometry calculations and the entire search wrapper.
Numerical export agreement with sklearn and checkpoint reload are required.

## Readiness gates and reported measures

Before test access, every neural planner and every selected program planner must
solve ≥95% of validation starts with zero illegal outputs; uniform-cost control
has the same threshold and must return exact shortest solutions. The identical
criteria apply to the fresh test set. Failed gates preserve diagnostics and stop
progression. Thresholds will not be lowered after seeing results.

Report per-seed and per-layout solve rates, failures, unique expansions, heuristic
scores computed, CPU time including scoring, excess walking steps, value MAE,
and first-action agreement of extracted plans with neural plans. Include original
greedy, new value-greedy and uniform-cost controls on the same starts. Replay every
returned plan, enforcing legal actions, no repeated states and solved completion.
Save all case paths, failures, candidate selections and training histories.

The full test suite, oracle-isolation tests, bounded-search correctness tests,
export/reload tests and game smoke checks must pass before freezing. Snapshot
source, tests, models, programs, data, protocol, dependencies and hash manifests.
The previous archive is never overwritten. Readiness means the bounded planning
condition is complete enough to move to the next game, not that Sokoban in general
or a search-free learned policy has been solved.
