"""Audit saved evidence and derive unit-aware cross-game tables. Never retrains."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports/cross_game"
SOURCES = {
    "tic_tac_toe": ("outputs/tic_tac_toe/first_run", "06_research_report/selected_player_comparison.csv"),
    "connect_four": ("artifacts/connect_four/final", "experiment/06_research_report/selected_player_comparison.csv"),
    "sokoban_greedy": ("artifacts/sokoban/final_run", "experiment/05_report/comparison.csv"),
    "sokoban_planning": ("artifacts/sokoban/planning_run", "experiment/05_report/comparison.csv"),
    "chess_krk": ("artifacts/chess/final_run", "experiment/05_report/comparison.csv"),
    "pong": ("artifacts/pong/final_run", "experiment/05_report/comparison.csv"),
    "space_invaders": ("artifacts/space_invaders/final_run", "experiment/05_report/comparison.csv"),
}
# In a source checkout the measured runs are versioned directly. Historical
# snapshots, when available, additionally carry full source manifests.
def run_directory(condition):
    root, _ = SOURCES[condition]
    if root.startswith("outputs/"):
        return ROOT / root
    if (ROOT / root / "manifest.json").exists():
        return ROOT / root / "experiment"
    if condition == "connect_four":
        return ROOT / "outputs/connect_four/connect_four_final"
    return ROOT / "outputs" / Path(root).relative_to("artifacts")


CONDITIONS = {
    "tic_tac_toe": ["Tic-tac-toe", "DQN rewards", "MPS", "action", "static unique boards; exposed symmetry split", "legal masking", "fixed-minimax losses / 1000"],
    "connect_four": ["Connect Four", "Double DQN + tactical ranking supervision", "CPU", "action", "mirror-group state split; sampled checks", "shared tactical features + legal masking", "randomized depth-3 search losses / 200"],
    "sokoban_greedy": ["Sokoban (greedy)", "exact-solver action supervision", "CPU", "action", "40/10/10 layouts; 120 fixed test starts", "greedy; static dead-square features", "solved starts / 120"],
    "sokoban_planning": ["Sokoban (planning)", "exact-distance supervision", "CPU", "value", "300/40/40 fresh layouts; 400 test starts", "graph search; 2000-expansion budget", "solved starts / 400"],
    "chess_krk": ["Chess KRK", "exact-DTM supervision", "CPU", "value", "D4 state groups; 32 stratified test starts", "two-ply/history; optional exact certification", "mated starts / 32"],
    "pong": ["Pong", "analytic-controller supervision", "CPU", "action", "synthetic banks + 600 reference-feasible shots", "analytic intercept features", "returned normal shots / 400"],
    "space_invaders": ["Space Invaders", "analytic-controller supervision", "CPU", "action", "episode seeds; 60 normal + 30 stress waves", "forecast/clearance features; held-fire reference", "cleared normal waves / 60"],
}


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def write(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def csv_rows(path):
    with Path(path).open(newline="") as f:
        return list(csv.DictReader(f))


def table(path, rows):
    with Path(path).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def number(value):
    if value is None or str(value) in ("", "Reference", "Teacher reference", "Not applicable", "neural", "reference"):
        return None
    return float(str(value).rstrip("%")) / (100 if str(value).endswith("%") else 1)


def audit_source(root, legacy=False):
    checks, fingerprints = 0, set()
    if not legacy:
        entries = read(root / "manifest.json")
        for name, expected in entries.items():
            if not (root / name).is_file() or digest(root / name) != expected:
                raise ValueError(f"Archive hash mismatch: {root / name}")
        checks += len(entries)
        exp = root / "experiment"
    else:
        exp = root
    stages = list(exp.rglob("stage_complete.json"))
    for marker in stages:
        record = read(marker)
        fingerprint = record.get("source_sha256") or record.get("inputs", {}).get("source_sha256")
        if fingerprint:
            fingerprints.add(fingerprint)
        for name, expected in record["files"].items():
            if digest(marker.parent / name) != expected:
                raise ValueError(f"Stage hash mismatch: {marker.parent / name}")
            checks += 1
    return {"root": str(root.relative_to(ROOT)), "kind": "historical output evidence" if legacy else "frozen source+experiment archive",
            "verified_file_references": checks, "stage_markers": len(stages),
            "recorded_source_fingerprints": sorted(fingerprints), "hash_errors": 0,
            "source_caveat": "Original full source tree not independently recovered; current code is not relabeled as historical source." if legacy else None}


def pack_source(key, root, legacy=False):
    target = OUT / "sources" / f"{key}.zip"
    hashes = {str(p.relative_to(root)): digest(p) for p in sorted(root.rglob("*"))
              if p.is_file() and not (legacy and p.name == "evidence_snapshot_manifest.json")}
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for relative in hashes:
            z.write(root / relative, relative)
        if legacy:
            info = zipfile.ZipInfo("evidence_snapshot_manifest.json", date_time=(2026, 11, 3, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, json.dumps({"role": "Read-only historical output snapshot; original source not reconstructed.", "files": hashes}, indent=2))
    # Independently verify the copied bytes rather than trusting a successful zip call.
    with zipfile.ZipFile(target) as z:
        for relative, expected in hashes.items():
            if hashlib.sha256(z.read(relative)).hexdigest() != expected:
                raise ValueError("Evidence bundle copy mismatch.")
    return {"bundle": f"sources/{key}.zip", "sha256": digest(target), "files": len(hashes), "bytes": target.stat().st_size}


def normalize(condition, source):
    """Keep outcome units explicit; do not pool success/accuracy/MAE across games."""
    rows = []
    for r in csv_rows(source):
        seed = r.get("seed", r.get("Teacher seed"))
        if seed not in ("42", "7", "123"):
            continue
        mode = r.get("mode", "policy")
        if condition == "chess_krk" and r["opponent"] != "optimal":
            continue
        policy = r.get("policy", r.get("Player"))
        if condition == "sokoban_planning" and policy in ("new_neural_greedy", "original_neural_greedy"):
            continue
        teacher = policy in ("Neural teacher", "neural_teacher", "neural_search")
        val, fidelity, numerator, denominator = None, None, None, None
        kind = "action_agreement"
        if condition == "tic_tac_toe":
            nodes, val, fidelity = number(r["Total program nodes"]), number(r["Validation agreement"]), number(r["Descriptive test agreement"])
            numerator, denominator, metric = int(r["Perfect opponent: losses"]), 1000, "losses_vs_fixed_minimax"
        elif condition == "connect_four":
            nodes, val, fidelity = number(r["Nodes"]), number(r["Validation agreement"]), number(r["Test agreement"])
            numerator, denominator, metric = int(r["Randomized search losses"]), 200, "losses_vs_randomized_depth3"
        elif condition == "sokoban_greedy":
            nodes, val, fidelity = number(r["nodes"]), number(r["validation_agreement"]), number(r["test_agreement"])
            numerator, denominator, metric = int(r["solved"]), int(r["cases"]), "solved_starts"
        elif condition == "sokoban_planning":
            nodes, fidelity = number(r["nodes"]), number(r["teacher_value_mae_steps"])
            kind = "value_mae_to_teacher_steps"
            numerator, denominator, metric = int(r["solved"]), int(r["cases"]), "solved_starts_with_search"
        elif condition == "chess_krk":
            nodes, fidelity = number(r["nodes"]), number(r["teacher_value_mae_plies"])
            kind = "value_mae_to_teacher_plies"
            numerator, denominator, metric = int(r["mates"]), int(r["cases"]), "mates_vs_fixed_exact_DTM_defender"
        elif condition == "pong":
            nodes, fidelity = number(r["nodes"]), number(r["teacher_agreement"])
            numerator, denominator, metric = int(r["normal_returns"]), int(r["normal_cases"]), "returned_reference_feasible_normal_shots"
        elif condition == "space_invaders":
            nodes, fidelity = number(r["nodes"]), number(r["natural_teacher_agreement"])
            numerator, denominator, metric = int(r["normal_cleared"]), int(r["normal_episodes"]), "cleared_normal_waves"
        if teacher:
            fidelity = val = None  # A teacher's agreement/MAE with itself is not an extraction result.
        validation_source = None
        if not teacher and condition in ("sokoban_planning", "chess_krk", "pong", "space_invaders"):
            validation_source = source.parents[1] / f"teacher_seed_{seed}/02_programs/selections.json"
            selection = read(validation_source)[policy]
            field = "validation_teacher_mae_steps" if condition == "sokoban_planning" else "validation_teacher_mae_plies" if condition == "chess_krk" else "validation_teacher_agreement"
            val = float(selection[field])
        if denominator <= 0 or not 0 <= numerator <= denominator:
            raise ValueError("Invalid outcome count.")
        game = "Sokoban" if condition.startswith("sokoban_") else "Chess (KRK)" if condition == "chess_krk" else CONDITIONS[condition][0]
        rows.append({"condition": condition, "game": game, "condition_label": CONDITIONS[condition][0], "seed": int(seed), "policy": policy,
            "role": "teacher" if teacher else "extracted", "execution_mode": mode,
            "program_nodes": int(nodes) if nodes is not None else None, "fidelity_kind": kind,
            "validation_fidelity": val, "test_fidelity": fidelity, "outcome_metric": metric,
            "outcome_numerator": numerator, "outcome_denominator": denominator,
            "source_csv": str(source.relative_to(ROOT)), "source_csv_sha256": digest(source),
            "validation_source_json": str(validation_source.relative_to(ROOT)) if validation_source else None,
            "validation_source_sha256": digest(validation_source) if validation_source else None,
            "fidelity_precision": "rounded source percentages" if condition in ("tic_tac_toe", "connect_four") else "source numeric precision"})
    return rows


def objective_pairs():
    pairs, value_pairs = [], []
    for condition in ("tic_tac_toe", "connect_four"):
        base = run_directory(condition)
        report = "06_research_report"
        for r in csv_rows(base / report / "matched_objective_comparison.csv"):
            delta_key = "Ranking minus squared (percentage points)" if condition == "tic_tac_toe" else "Ranking minus squared validation (percentage points)"
            pairs.append({"condition": condition, "seed": int(r["Teacher seed"]), "capacity": r["Matched setting"],
                          "ranking_minus_squared_validation_pp": float(r[delta_key]), "ranking_nodes": int(r["Ranking nodes"]), "squared_nodes": int(r["Squared-error nodes"])})
    for condition in ("pong", "space_invaders", "sokoban_planning", "chess_krk"):
        base = run_directory(condition)
        is_value = condition in ("sokoban_planning", "chess_krk")
        for seed in (42, 7, 123):
            folder = base / f"teacher_seed_{seed}/02_programs"
            first = "absolute_value_ensemble" if is_value else "ranking_ensemble"
            second = "squared_value_ensemble" if is_value else "squared_ensemble"
            a = {r["candidate"]: r for r in read(folder / first / ("candidates.json"))}
            b = {r["candidate"]: r for r in read(folder / second / ("candidates.json"))}
            if a.keys() != b.keys():
                raise ValueError("Matched capacity grids differ.")
            for key in a:
                if is_value:
                    unit = "steps" if condition == "sokoban_planning" else "plies"
                    field = f"validation_teacher_mae_{unit}"
                    value_pairs.append({"condition": condition, "seed": seed, "capacity": key,
                        "unit": unit, "squared_mae_minus_absolute_mae": b[key][field] - a[key][field],
                        "absolute_nodes": a[key]["nodes"], "squared_nodes": b[key]["nodes"]})
                else:
                    field = "validation_teacher_agreement"
                    pairs.append({"condition": condition, "seed": seed, "capacity": key,
                        "ranking_minus_squared_validation_pp": 100 * (a[key][field] - b[key][field]),
                        "ranking_nodes": a[key]["nodes"], "squared_nodes": b[key]["nodes"]})
    return pairs, value_pairs


def validate_models(rows):
    keys = set()
    for r in rows:
        key = r["condition"], r["seed"], r["policy"], r["execution_mode"]
        if key in keys:
            raise ValueError("Duplicate selected model/mode record.")
        keys.add(key)
        if r["role"] == "teacher" and r["test_fidelity"] is not None:
            raise ValueError("Teacher self-agreement is not extraction fidelity.")
        value = r["test_fidelity"]
        if r["fidelity_kind"] == "action_agreement" and value is not None and not 0 <= value <= 1:
            raise ValueError("Action fidelity must be a fraction, not percent or MAE.")
        if r["fidelity_kind"].startswith("value_mae") and value is not None and value < 0:
            raise ValueError("MAE cannot be negative.")
        if not 0 <= r["outcome_numerator"] <= r["outcome_denominator"] or r["outcome_denominator"] <= 0:
            raise ValueError("Invalid outcome fraction.")


def figures(models, pairs):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    plt.rcParams.update({"font.size": 12, "axes.spines.top": False, "axes.spines.right": False})
    action_conditions = ["tic_tac_toe", "connect_four", "sokoban_greedy", "pong", "space_invaders"]
    ticks = {"tic_tac_toe": [10, 100, 1000], "connect_four": [100, 1000],
             "sokoban_greedy": [100, 300, 1000], "pong": [30, 100, 1000], "space_invaders": [30, 100, 300]}
    fig, grid = plt.subplots(2, 3, figsize=(9.4, 6.4), sharey=True, layout="constrained")
    axes = list(grid.flat)
    for ax, condition in zip(axes, action_conditions):
        for r in models:
            if r["condition"] != condition or r["role"] != "extracted":
                continue
            is_raw = r["policy"] in ("Board tree: cell values", "Board-cell tree (control)", "board_tree", "kinematic_tree")
            ax.scatter(r["program_nodes"], 100 * r["test_fidelity"], s=29, alpha=.75,
                       color="#8a96a3" if is_raw else "#168d77")
        ax.set(title=CONDITIONS[condition][0], xscale="log", xlabel="Tree nodes (log)", ylim=(0, 101))
        from matplotlib.ticker import NullLocator
        ax.set_xticks(ticks[condition], [str(t) for t in ticks[condition]])
        ax.xaxis.set_minor_locator(NullLocator())
        ax.grid(alpha=.15)
    axes[-1].axis("off")
    axes[-1].text(.05, .65, "Gray: raw/kinematic control\n\nGreen: engineered programs\n\nEach dot: one selected model\nThree seeds; no pooled fit", transform=axes[-1].transAxes, fontsize=12)
    fig.supylabel("Held-out teacher agreement (%)", fontsize=12)
    fig.savefig(OUT / "figures/action_fidelity_size.png", dpi=180)
    fig.savefig(OUT / "figures/action_fidelity_size.svg")
    plt.close(fig)
    fig, grid = plt.subplots(2, 2, figsize=(9.4, 6.0), layout="constrained")
    axes = list(grid.flat)
    for ax, condition in zip(axes, ("tic_tac_toe", "connect_four", "pong", "space_invaders")):
        for j, seed in enumerate((42, 7, 123)):
            data = [r["ranking_minus_squared_validation_pp"] for r in pairs if r["condition"] == condition and r["seed"] == seed]
            ax.scatter(np.arange(len(data)), data, s=23, alpha=.75, label=str(seed))
        ax.axhline(0, color="black", lw=.7)
        ax.set(title=CONDITIONS[condition][0], xlabel="Matched capacity index", ylabel="Ranking - squared (pp)")
        ax.grid(alpha=.15)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, title="Teacher seed", loc="outside lower center", ncols=3, frameon=False, fontsize=10)
    fig.savefig(OUT / "figures/objective_pairs.png", dpi=180)
    fig.savefig(OUT / "figures/objective_pairs.svg")
    plt.close(fig)
    # Contrasts are within a condition; there is deliberately no overall game-success bar.
    root = run_directory("sokoban_planning")
    soko = csv_rows(root / "05_report/comparison.csv")
    fig, axes = plt.subplots(1, 3, figsize=(9.4, 3.4), layout="constrained")
    names = ["New greedy", "Learned search", "Zero heuristic"]
    groups = [[100 * int(r["solved"]) / int(r["cases"]) for r in soko if r["policy"] == p]
              for p in ("new_neural_greedy", "neural_search", "uniform_cost")]
    axes[0].bar(names, [np.mean(g) for g in groups], color=["#8a96a3", "#168d77", "#425b8a"])
    axes[0].set(title="Sokoban: same fresh starts", ylabel="Solved (%)", ylim=(0, 105))
    axes[0].tick_params(axis="x", rotation=15)
    mean_nodes = [float(r["median_expanded"]) for r in soko if r["policy"] == "neural_search"]
    zero = next(r for r in soko if r["policy"] == "uniform_cost")
    axes[1].bar(["Learned", "Zero"], [np.mean(mean_nodes), float(zero["median_expanded"])], color=["#168d77", "#425b8a"])
    axes[1].set(title="Expansion counts", ylabel="Mean of per-seed medians")
    latency = [1000 * float(r["mean_seconds"]) for r in soko if r["policy"] == "neural_search"]
    axes[2].bar(["Learned", "Zero"], [np.mean(latency), 1000 * float(zero["mean_seconds"])], color=["#168d77", "#425b8a"])
    axes[2].set(title="CPU time including scoring", ylabel="Mean milliseconds per start")
    for ax in axes:
        ax.grid(axis="y", alpha=.15)
        ax.set_axisbelow(True)
    fig.savefig(OUT / "figures/search_controls.png", dpi=180)
    fig.savefig(OUT / "figures/search_controls.svg")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--without-bundles", action="store_true")
    args = parser.parse_args()
    for folder in (OUT, OUT / "data", OUT / "figures", OUT / "sources"):
        folder.mkdir(parents=True, exist_ok=True)
    audits, models = [], []
    for condition, (root_name, table_name) in SOURCES.items():
        root = ROOT / root_name
        run = run_directory(condition)
        if condition != "tic_tac_toe" and run != root / "experiment":
            audit = audit_source(run, legacy=True)
            audit["source_caveat"] = "Only saved experiment stages checked in this checkout."
            audits.append({"condition": condition, **audit})
            models.extend(normalize(condition, run / Path(table_name).relative_to("experiment")))
            continue
        audit = audit_source(root, legacy=condition == "tic_tac_toe")
        if not args.without_bundles:
            audit.update(pack_source(condition, root, legacy=condition == "tic_tac_toe"))
        elif (OUT / "sources" / f"{condition}.zip").exists():
            bundle = OUT / "sources" / f"{condition}.zip"
            audit.update({"bundle": f"sources/{condition}.zip", "sha256": digest(bundle), "bytes": bundle.stat().st_size})
        audits.append({"condition": condition, **audit})
        models.extend(normalize(condition, root / table_name))
    # Supplemental audit is retained separately and not mistaken for a new experiment.
    supplemental = ROOT / "artifacts/space_invaders/final_run_audit"
    if supplemental.exists():
        entries = read(supplemental / "manifest.json")
        assert all(digest(supplemental / p) == h for p, h in entries.items())
        if not args.without_bundles:
            audits.append({"condition": "space_invaders_postlock_audit", **pack_source("space_invaders_postlock_audit", supplemental)})
    write(OUT / "data/source_audit.json", audits)
    validate_models(models)
    table(OUT / "data/selected_models.csv", models)
    conditions = [{"condition": k, **dict(zip(("name", "teacher_learning", "backend", "fidelity_family", "test_distribution", "execution_contribution", "outcome_unit"), v))}
                  for k, v in CONDITIONS.items()]
    table(OUT / "data/conditions.csv", conditions)
    pairs, value_pairs = objective_pairs()
    table(OUT / "data/action_objective_pairs.csv", pairs)
    table(OUT / "data/value_objective_pairs.csv", value_pairs)
    summaries = []
    for condition in dict.fromkeys(p["condition"] for p in pairs):
        values = [p["ranking_minus_squared_validation_pp"] for p in pairs if p["condition"] == condition]
        summaries.append({"condition": condition, "matched_pairs": len(values), "ranking_higher": sum(v > 1e-7 for v in values),
                          "squared_higher": sum(v < -1e-7 for v in values), "ties": sum(abs(v) <= 1e-7 for v in values),
                          "min_delta_pp": min(values), "max_delta_pp": max(values)})
    table(OUT / "data/action_objective_summary.csv", summaries)
    figures(models, pairs)
    print(f"Audited {len(SOURCES)} conditions; wrote {len(models)} model/mode rows, {len(pairs)} matched action pairs and {len(value_pairs)} value pairs.")


if __name__ == "__main__":
    main()
