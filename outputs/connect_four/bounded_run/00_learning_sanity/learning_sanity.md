# Learning sanity: NEEDS ATTENTION

Immediate-win errors: 0/12. Blocking errors: 3/12.

Terminal prediction mean absolute error: 0.002300357191186202. Updates: 2000. Device: mps.

The 24 boards are training-only curriculum states. Explicit benchmark and constructed-case mirror groups are excluded. One-step transitions come from the real environment against the tactical opponent. The same bounded network and Double DQN update used for full training are exercised. A pass shows the learner can fit this tiny set, not that a trained teacher generalizes. The sanity network is never used to initialize full teachers.

If this check fails, stop before the 50,000-episode runs and inspect training_case_decisions.csv.
