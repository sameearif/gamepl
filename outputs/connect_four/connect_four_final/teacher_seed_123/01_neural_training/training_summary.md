# Connect Four teacher 123

10,000 reward-based Double DQN episodes on cpu.

The player receives 42 relative board cells and returns seven column scores. Full columns are masked. Architecture: shared_tactical; two hidden layers of 64 ReLU units. Profile: shared_tactical. Opponents: 30% random, 40% randomized safe tactical, 30% randomized depth-2 search. Tactical ranking loss weight: 1.0. Bounded output values: True. Empty-board episode seats alternate. Varied-profile tactical restarts are already learner-relative decision positions. Rewards: +1 win, -1 loss, 0 otherwise. Training progress includes exploration. The checkpoint saves inference weights, not optimizer state for interrupted-training resume.
