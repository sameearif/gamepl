# Connect Four teacher 123

50,000 reward-based DQN episodes on mps.

Inputs: 42 relative board cells. Outputs: seven column values. Full columns are masked. Two hidden layers of 128 ReLU units. Profile: varied. Opponents: 30% random, 40% randomized safe tactical, 30% randomized depth-2 search. Empty-board episode seats alternate. Varied-profile tactical restarts are already learner-relative decision positions. Rewards: +1 win, -1 loss, 0 otherwise. Training progress includes exploration. The checkpoint saves inference weights, not optimizer state for interrupted-training resume.
