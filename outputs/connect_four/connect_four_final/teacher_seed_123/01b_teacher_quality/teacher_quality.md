# Teacher 123: PASS

Gate uses validation boards and fresh games, not final test boards. Thresholds are screening criteria, not statistical proof of strong play.

- Take Immediate Win violation rate: 0.0%
- Avoid Immediate Loss violation rate: 0.0%
- Random-opponent wins: 200/200

Constructed cases exercise both immediate wins and blocks; their results are recorded separately.


The original teacher, when available, is evaluated on the same new validation boards and games in baseline_teacher_comparison.csv. This is a paired fresh-benchmark comparison, not a comparison between rates from different state distributions.

If the gate fails, stop before collecting labels or extracting policies. Keep these results; design a separately named experiment instead of tuning the held-out test or hiding the failure.
