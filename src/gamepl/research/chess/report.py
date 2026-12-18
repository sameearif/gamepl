"""State value fidelity, oracle-free play and certified play reported separately."""

import csv
import json


def build(root, folder, plan):
    summaries = json.loads((root / "04_test/rollout_summary.json").read_text())
    metrics = json.loads((root / "04_test/state_metrics.json").read_text())
    audit = json.loads((root / "00_reference/audit.json").read_text())
    split = json.loads((root / "00_data/split_summary.json").read_text())
    independent = json.loads((root / "00_reference/differential_audit.json").read_text())
    rows = []
    for s in summaries:
        v = next((m for m in metrics if m["seed"] == s["seed"] and m["policy"] == s["policy"]), {})
        selected = {}
        if s["seed"] != "reference" and s["policy"] != "neural_teacher":
            selected = json.loads((root / f"teacher_seed_{s['seed']}/02_programs/selections.json").read_text())[s["policy"]]
        rows.append({"seed": s["seed"], "policy": s["policy"], "mode": s["mode"], "opponent": s["opponent"],
                     "nodes": selected.get("nodes"), "mates": s["checkmates"], "cases": s["cases"],
                     "mean_plies": s["mean_plies"], "first_move_teacher_agreement": s.get("first_move_teacher_agreement"),
                     "teacher_value_mae_plies": v.get("teacher_mae_plies"), "reference_value_mae_plies": v.get("reference_mae_plies"),
                     "mate_in_one_correct": v.get("mate_in_one_correct"), "mate_in_one_cases": v.get("mate_in_one_cases"),
                     "illegal_moves": s["illegal"], "certified_progress_violations": s["progress_violations"]})
        rows[-1]["certificate_singleton_decisions"] = s.get("certificate_singleton_decisions")
        rows[-1]["certificate_tie_decisions"] = s.get("certificate_tie_decisions")
    with (folder / "comparison.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    lines = ["# Chess: king-and-rook versus king", "", "## Scope and guarantees", "",
             "This is a complete bounded KRK endgame pilot on the standard 8×8 board, not a full-game Chess engine. "
             "Only White king/rook and Black king, including rook capture into KK, are supported. "
             "No pawns, other pieces, castling, en passant, opening/middlegame play or tournament clocks are implemented. "
             "The game rules, original vector-art interface and retrograde solver are implemented locally.", "",
             f"The locally generated position-only tablebase covers {audit['legal_states']:,} legal KRK positions: "
             f"{audit['white_winning_states']:,} theoretical White wins and {audit['drawn_states']:,} draws, "
             f"with {audit['checkmates']} terminal checkmates and maximum distance {audit['maximum_dtm_plies']} plies. "
             f"Every legal state's minimax Bellman equation was audited: {audit['minimax_bellman_errors']} errors. "
             f"All eight square symmetries were checked: {audit['d4_errors']} errors. "
             "KK is an analytic draw outside the array. A separately hashed cache can reuse only an identical rules/builder "
             "and verified reference outputs; the generated reference and its provenance are archived.", "",
             f"The independent test-only python-chess audit sampled {independent['positions_sampled']:,} placements, "
             f"checked {independent['legal_positions_checked']:,} legal positions and {independent['successors_checked']:,} successors, "
             f"with {independent['disagreements']} disagreements. This library supplies no runtime moves, values or tablebase.", "",
             "## Learned models and data", "",
             f"{split['canonical_groups']:,} D4 position groups are split 70/15/15 using a fixed seed; one representative "
             "per group supplies training/validation/test values. Each input contains 192 piece-square indicators plus "
             "22 normalized geometric/turn features after symmetry canonicalization. No exact distance is an input feature. "
             "A two-layer 128-unit ReLU network with Softplus scalar output predicts distance/32. "
             "Targets are exact minimax plies for winning states and finite penalty 48 for draws; the penalty is not an exact distance. "
             f"Three seeds {plan['teacher_seeds']} train for {plan['epochs']} CPU epochs with Huber loss and Adam "
             f"{plan['learning_rate']}. Checkpoints minimize validation target MAE, earliest epoch breaks ties. "
             "This is supervised learning from exact labels, not reinforcement learning.", "",
             "The split is by position symmetry group, not entire game trajectory. Rollouts can visit positions from other "
             "state splits, including test groups during validation play. All model and program selections are complete before "
             "these closed-loop checks; no tuning occurs after test scoring. This is not a wholly unseen endgame-family study.", "",
             "Four value-program families imitate neural predictions: raw piece-square-plus-turn trees, geometric trees, "
             "squared-error and absolute-error boosted trees. The ensemble samples/features/capacities/rate match; their losses differ. "
             "This is not the ranking objective used in earlier games. Selection minimizes validation neural-value MAE, "
             "then nodes/name; no refitting. Exported predictions are checked against sklearn. "
             "Programs include all scalar leaves, bias, thresholds and aggregation. Node counts include a boosting bias leaf "
             "but exclude features, terminal rules, caching, two-ply search, history handling and the exact tablebase.", "",
             "## Two distinct execution modes", "",
             "**Unshielded:** legal moves are scored with two-ply minimax over neural/program values, minimizing distance for "
             "White and maximizing it for Black. Exact game-terminal recognition sets checkmate to zero and drawn terminals "
             "to 48. Nonterminal predictions are clipped to [.01,47.99]. A 48-ply cost discourages returning to actual "
             "historical positions. No tablebase is queried by this learned move selector. It is a heuristic policy and can fail.", "",
             "**Certified:** candidates are first restricted by the runtime exact tablebase to minimax-optimal moves. "
             "The same learned two-ply/history ranker chooses among them. On a winning White position the eligible child "
             "has exact distance one smaller; optimal Black defence maximizes distance but also reduces it by one. "
             "Therefore certified conversion and mate length are guaranteed by the exact tablebase constraint, not by "
             "neural learning or distillation. Value MAE, unshielded play and first-move agreement separately describe learning. "
             "Certified moves use runtime oracle access and must never be advertised as oracle-free program success. "
             "The CSV and rollout summaries count single-candidate certified decisions (no ranker needed) separately "
             "from multi-candidate decisions where the learned ranker breaks ties.", "",
             "## Held-out closed-loop results", "",
             "| Seed | Policy | Mode | Defender | Mates | Mean plies | Nodes | First-move agreement |",
             "|---|---|---|---|---:|---:|---:|---:|"]
    for r in rows:
        agreement = "—" if r["first_move_teacher_agreement"] is None else f"{r['first_move_teacher_agreement']:.1%}"
        lines.append(f"| {r['seed']} | {r['policy']} | {r['mode']} | {r['opponent']} | {r['mates']}/{r['cases']} | "
                     f"{r['mean_plies']:.2f} | {r['nodes'] or '—'} | {agreement} |")
    lines += ["", "## Readiness and remaining limits", "",
              f"Each validation/test start set contains {4 * plan['cases_per_distance_band']} winning White-to-move positions, "
              "sampled equally from exact-distance bands 1–8, 9–16, 17–24 and 25–40. Groups stay within their split. "
              "Optimal and seeded random defenders use the same starts and seeds across policies. "
              f"Episode budget: {plan['ply_budget']} plies. Current-position threefold and fifty-move claims are taken by "
              "the defender; fivefold and seventy-five-move automatic draws are recognized if reached. Intended-move claims "
              "are outside this interface. Initial clocks are zero; certified paths at most 32 plies cannot meet clock/repetition limits. "
              "Exact reference play and random legal White play are controls.", "",
              "Readiness requires all certified neural/program players to mate every frozen case against both defenders, "
              "without legality or distance-progress violations. Against optimal defence, length must exactly equal reference DTM. "
              "All held-out mate-in-one positions must also be solved by the unshielded wrapper. The latter is primarily a test "
              "of exact terminal recognition, not learned mating knowledge. Validation gates stop progression before test scoring. "
              "Unshielded long-game success has no required threshold and is reported honestly; the completed condition is "
              "tablebase-certified endgame control, not strong standalone Chess.", "",
              "The exhaustive reference audit establishes position-only consistency within the implemented KRK rule model; "
              "the independent rule audit is sampled. Full Chess and human interpretability are not established. "
              "Three seeds share one split and the test set is now exposed. Future confirmatory changes need fresh evaluation.", "",
              "## Evidence", "", "- [State-value metrics and tactical checks](../04_test/state_metrics.json)",
              "- [Complete rollout summary](../04_test/rollout_summary.json)", "- [All played moves](../04_test/game_traces.json)",
              "- [Unshielded counterexamples](../04_test/counterexamples.json)", "- [Reference audit](../00_reference/audit.json)",
              "- [Independent rule audit](../00_reference/differential_audit.json)", "- [Validation gate](../03_validation/gate.json)",
              "- [Test gate](../04_test/gate.json)", "",
              "Rule reference: [FIDE Laws of Chess](https://handbook.fide.com/chapter/e012023). "
              "Independent validation API: [python-chess core documentation](https://python-chess.readthedocs.io/en/latest/core.html).", ""]
    for seed in plan["teacher_seeds"]:
        lines += [f"### Seed {seed}", "", f"- [Training](../teacher_seed_{seed}/01_teacher/summary.json)"]
        for method in ("board_value_tree", "geometry_value_tree", "squared_value_ensemble", "absolute_value_ensemble"):
            lines.append(f"- [{method}](../teacher_seed_{seed}/02_programs/{method}/selected_program.txt)")
        lines.append("")
    (folder / "report.md").write_text("\n".join(lines))
