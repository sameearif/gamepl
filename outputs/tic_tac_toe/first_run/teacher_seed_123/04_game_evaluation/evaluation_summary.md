# Game evaluation: teacher seed 123

Each player plays 1,000 games against each opponent, alternating first and second seats. Random opponents use the same initial seed for each comparison. Perfect play uses fixed lowest-cell tie breaking.

See game_results.csv for the comparison. Extracted policies use legal-action filtering. For board classifiers, evaluation_details.json also records unfiltered game results; an illegal move forfeits the game and counts as a loss.

Test agreement is descriptive: the original exploratory study exposed these board states. No test value is used to select the policies. Perfect-opponent draws do not prove perfect play.
