# Neural teacher: seed 123

Trained for 50,000 episodes on mps.

The network receives nine board values and predicts nine move values. Occupied cells are masked out. Each step includes the opponent response. Rewards are +1 win, -1 loss, 0 otherwise. Opponents are an equal-probability mixture of random and perfect play.

Training rewards include exploratory moves; they are not evaluation win rates. The saved policy contains inference weights, not optimizer state for resuming an interrupted training run.
