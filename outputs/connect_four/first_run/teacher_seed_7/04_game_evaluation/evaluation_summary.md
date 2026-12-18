# Connect Four evaluation

200 games per opponent, alternating seats. Search depth: 2 plies. This is a bounded heuristic opponent, NOT a perfect solver. Deterministic opponents repeat trajectories and game counts are not independent evidence of perfect play. The final test split is evaluated only after validation selection; do not tune using it. Any later tuning makes that test result exploratory. See game_results.csv for seat-specific losses.
