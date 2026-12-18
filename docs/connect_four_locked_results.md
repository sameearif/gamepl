# Locked Connect Four results

Run: `connect_four_final`. Completed on CPU with seeds 42, 7, and 123, each trained for 10,000 episodes. The complete training, quality screening, collection, extraction, evaluation, tactical checking, and reporting pipeline finished successfully. No additional commands are needed to obtain the saved results.

Read the [frozen report](../outputs/connect_four/connect_four_final/06_research_report/report.md) and [fixed protocol](connect_four_final_protocol.md). The saved run contains trained models, selected and candidate programs, labeled split data, game results, tactical counterexamples and stage hashes. Earlier unsuccessful experiments remain under `outputs/connect_four`.

## Main findings

| Representation | Nodes across seeds | Held-out teacher agreement |
|---|---:|---:|
| Board-cell tree control | 2,167–2,473 | 43.64–49.02% |
| Shared tactical move tree | 107–115 | 67.12–69.40% |
| Squared-error move ensemble | 60–300 | 69.84–75.71% |
| Ranking move ensemble | 300 | 71.85–77.23% |

Each final teacher passed unchanged validation suitability criteria and the constructed tactical cases. In separate final evaluation, teachers won 200, 199, and 200 of 200 random-opponent games respectively. Passing screening does not guarantee perfect tactical generalization: seed 42 had three avoidable immediate losses on the final sampled diagnostic domain. Extracted policies also retain tactical violations; see the counterexamples rather than treating agreement as correctness.

The final teachers lost 200, 200, and 126 of 200 games against randomized depth-3 search. This is a limited transfer pilot with clear search weaknesses. Repeated deterministic reference games can follow identical trajectories; randomized-opponent results give a more informative robustness check.

## Method and limits

The teacher shares a neural move scorer over nine hand-designed tactical features, with two 64-unit hidden layers and bounded outputs. Double DQN reward loss is augmented with weight-1, margin-0.1 rule-derived tactical ranking supervision. Inference uses the learned scores with legal-column masking; there is no win/block override. Teacher and tactical programs share feature knowledge. This is not evidence that reward-only raw-board learning succeeded, nor an isolated causal comparison of the changed training components.

The 12,266-board benchmark was frozen before final training. Mirror groups stay together across splits; whole trajectories are not isolated. Programs were selected using validation agreement and size before final test evaluation. Three seeds, one benchmark, sampled tactical domains, and a four-ply opening prefix do not establish optimal play, universal superiority, or human interpretability. Node counts exclude feature computation and aggregation.

## Validation and preservation

All 43 tests passed. The tiny training-only fit check passed with zero winning/blocking errors; its weights were not reused for teachers. The graphical game passed drawing, horizontal-win detection, resizing, score reset, and quit smoke checks.

An inherited reward-only sentence in the generated report was corrected editorially after execution. `report_editorial_correction.json` preserves the original stage record and old/new report hashes. No numerical results, model weights, selection decisions, or settings were changed. The original report-generator source remains frozen with the execution source.

The repository provides the saved stage records in `outputs/connect_four/connect_four_final`. The separate archive is local. Training can vary across platforms.
