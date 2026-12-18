# Learning sanity: NEEDS ATTENTION

Immediate-win errors: 1/12. Blocking errors: 0/12.

Terminal prediction mean absolute error: 0.00895807191808807. Updates: 10000. Device: cpu.

The 24 boards are training-only curriculum states. Explicit benchmark and constructed-case mirror groups are excluded. Every root move is recorded, and nonterminal results are followed to game termination with a mixture of random/tactical learner moves against the tactical opponent. Batches are half root transitions and half continuations so root decisions are not drowned out. The same bounded network and Double DQN update used for full training are exercised. A pass shows the learner can fit this tiny set, not that a trained teacher generalizes. The sanity network is never used to initialize full teachers.

If this check fails, stop before the 50,000-episode runs and inspect training_case_decisions.csv.
