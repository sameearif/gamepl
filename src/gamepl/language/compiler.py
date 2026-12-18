"""A typed compiler for Tic-tac-toe JSON trees; no game wrappers are compiled.

Inputs are finite float feature vectors. Generated code keeps branch comparisons,
leaf constants and feature indices exactly; it performs no arithmetic rewriting.
"""

import math


def validate_tree(tree, feature_count, result_type):
    """Check a finite acyclic tree has type Scalar or Preferences[9]."""
    if type(feature_count) is not int or feature_count <= 0:
        raise ValueError("Feature dimension must be a positive integer.")
    if result_type not in ("scalar", "preferences"):
        raise ValueError("Unknown result type.")
    active = set()

    def number(value):
        if type(value) not in (int, float) or not math.isfinite(value):
            raise ValueError("Expected a finite number.")

    def visit(node):
        if not isinstance(node, dict) or id(node) in active:
            raise ValueError("Expected an acyclic tree.")
        active.add(id(node))
        if set(node) == {"feature", "threshold", "left", "right"}:
            index = node["feature"]
            if type(index) is not int or not 0 <= index < feature_count:
                raise ValueError("Feature index is out of bounds.")
            number(node["threshold"])
            visit(node["left"])
            visit(node["right"])
        elif result_type == "scalar" and set(node) == {"score"}:
            number(node["score"])
        elif result_type == "preferences" and set(node) == {"move_preferences"}:
            values = node["move_preferences"]
            if type(values) is not list or len(values) != 9:
                raise ValueError("Expected nine preferences.")
            for value in values:
                number(value)
        else:
            raise ValueError("Ill-typed tree node.")
        active.remove(id(node))

    visit(tree)


def simplify_tree(tree, feature_count, result_type):
    """Remove tests whose recursively simplified children are identical."""
    validate_tree(tree, feature_count, result_type)

    def visit(node):
        if "feature" not in node:
            return {key: list(value) if isinstance(value, list) else value
                    for key, value in node.items()}
        left, right = visit(node["left"]), visit(node["right"])
        # repr preserves signed zero: ordinary equality would merge +0.0/-0.0.
        if repr(left) == repr(right):
            return left
        return dict(feature=node["feature"], threshold=node["threshold"], left=left, right=right)

    return visit(tree)


def compile_tree(tree, feature_count, result_type):
    """Return (callable, inspectable Python source) after type checking.

    Only checked numeric constants and indices enter the source. Builtins are
    absent. Feature computations and ensemble aggregation remain the caller's.
    """
    validate_tree(tree, feature_count, result_type)
    lines = ["def evaluate(features):"]

    def emit(node, indent):
        if "feature" in node:
            lines.append(f"{indent}if features[{node['feature']}] <= {node['threshold']!r}:")
            emit(node["left"], indent + "    ")
            lines.append(indent + "else:")
            emit(node["right"], indent + "    ")
        else:
            value = node["score"] if result_type == "scalar" else node["move_preferences"]
            lines.append(f"{indent}return {value!r}")

    emit(tree, "    ")
    source = "\n".join(lines) + "\n"
    namespace = {"__builtins__": {}}
    exec(compile(source, "<gamepl-tree>", "exec"), namespace)
    return namespace["evaluate"], source
