# Review of the regenerated Tic-tac-toe pilot

These conclusions summarize the completed `first_run` outputs inspected before
implementing Connect Four; this is a written interpretation, not a new run.

- The basic shared move tree used 43 nodes for every teacher, achieved
  64.9-68.2% validation agreement, lost seven of 1,000 random-opponent games,
  and drew every game against fixed minimax in each run.
- Squared-error ensembles used 35-140 nodes, achieved 65.4-69.3% agreement,
  lost five or six random-opponent games, and drew against fixed minimax.
- Ranking ensembles used 150-300 nodes, achieved 66.5-69.1% agreement, and
  lost 500 of 1,000 fixed-minimax games for every teacher. Better imitation
  scores did not reliably preserve important gameplay trajectories.
- The ranking ensemble had fewer exhaustive outcome errors than squared
  error for teachers 42 and 123, but more for teacher 7. It did not dominate.
- Unfiltered tactical board classifiers forfeited all games against fixed
  minimax. Legal filtering is a substantive part of the deployed policy.

The transfer protocol therefore prioritizes a shared scoring tree and a
squared-error ensemble, retains a raw-board control, and includes ranking as
a matched comparison. Tic-tac-toe remains a completed exploratory pilot: three
teachers, one exposed board partition, fixed minimax trajectories, and no human
interpretability study. More Tic-tac-toe tuning is not required before transfer.
