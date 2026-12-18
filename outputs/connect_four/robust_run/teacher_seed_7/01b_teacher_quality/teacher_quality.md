# Teacher 7: NEEDS ATTENTION

Gate uses validation boards and fresh games, not final test boards. Thresholds are screening criteria, not statistical proof of strong play.

- Take Immediate Win violation rate: 71.9%
- Avoid Immediate Loss violation rate: 46.9%
- Random-opponent wins: 150/200

Constructed cases exercise both immediate wins and blocks; their results are recorded separately.

- Validation take immediate win violation rate exceeds 15% or has no eligible states.
- Validation avoid immediate loss violation rate exceeds 15% or has no eligible states.
- Random-opponent win rate is below the predeclared minimum.
- Constructed-case take immediate win check failed.
- Constructed-case avoid immediate loss check failed.

The original teacher, when available, is evaluated on the same new validation boards and games in baseline_teacher_comparison.csv. This is a paired fresh-benchmark comparison, not a comparison between rates from different state distributions.

If the gate fails, stop before collecting labels or extracting policies. Keep these results; design a separately named experiment instead of tuning the held-out test or hiding the failure.
