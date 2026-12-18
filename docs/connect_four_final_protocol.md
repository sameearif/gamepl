# Connect Four final protocol

This protocol is fixed before inspecting the final experiment's validation or
test results. Earlier unsuccessful runs remain available as exploratory
negative controls. The execution/result summary will be recorded separately.

## Neural teacher

The final teacher is a shared action-scoring neural network. It receives the
same nine tactical features used by the extracted move programs, normalized by
fixed scales (1,1,7,7,1,3,5,69,69). Two 64-unit ReLU layers produce a scalar per
candidate move, followed by tanh. Full columns are excluded at action selection;
there is no runtime tactical rule overriding the neural decision.

The training objective combines Double DQN reward fitting with a weight-1
tactical ranking hinge of margin 0.1. If an immediate win exists, the highest
winning score is encouraged to exceed all nonwinning scores. Otherwise, when
both safe and unsafe moves exist, the highest safe score is encouraged to
exceed every unsafe score. States without such a preference add no hinge loss.
This is explicit rule-derived training supervision, not reward-only learning.
The bounded outputs are decision scores influenced by this regularizer; the
bound alone does not establish value calibration.

Teacher seeds are 42, 7, and 123. Each receives a fixed 10,000-episode budget on
CPU, with the existing randomized opponent mixture and reward-based tactical
restarts. This is a smaller budget than the earlier 50,000-episode raw-board
runs. Architecture, input representation, objective, and budget differ; any
improvement cannot be causally attributed to only one of those changes.

## Frozen data and extraction

The benchmark is the unchanged `bounded_v2` snapshot: 12,266 unique decision
boards plus the constructed tactical suite, with prior benchmark mirror groups
excluded during original preparation. Mirror groups stay within one split.
Teacher-quality screening uses validation data and reference games. Final test
agreement is inspected only after validation-based program selection.

All four existing extraction families and their fixed capacity grids remain:
raw-board classifier control, shared tactical scoring tree, squared-error
ensemble, and ranking ensemble. Both ensemble objectives share features and
capacity settings. Tree node counts exclude feature computation, the candidate
enumeration, and aggregation. Using the same hand-designed features for teacher
and program is an explicit advantage and limitation of this experiment.

## Acceptance and evidence

The complete-trajectory tiny training check must pass unchanged criteria before
training. Every teacher must pass the existing quality criteria before labels
are collected or policies extracted. The pipeline then evaluates against fixed
and randomized reference opponents, checks local tactical predicates on sampled
positions and a bounded opening prefix, and writes a report. Neither bounded
search nor local tactical checking establishes optimal Connect Four play.

The final evidence package must include tests, gameplay smoke checks, three
teacher assessments, extraction/evaluation reports, tactical counterexamples,
portable selected policies, model architecture metadata, and artifact hashes.
Do not delete failed experiments or describe teacher quality as proven merely
because a gate passes. No human interpretability study is claimed.
