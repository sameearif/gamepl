import math

import pytest

from gamepl.language.compiler import compile_tree, simplify_tree, validate_tree


def branch(left, right):
    return dict(feature=0, threshold=0.5, left=left, right=right)


def test_threshold_neighbors_and_signed_zero():
    tree = branch({"score": -0.0}, {"score": 0.0})
    run, _ = compile_tree(tree, 1, "scalar")
    assert math.copysign(1, run([0.5])) == -1
    assert math.copysign(1, run([math.nextafter(0.5, math.inf)])) == 1
    assert simplify_tree(tree, 1, "scalar") == tree


def test_nested_redundant_branches_and_vector_type():
    leaf = {"move_preferences": [0.0] * 9}
    tree = branch(branch(leaf, leaf), leaf)
    assert simplify_tree(tree, 1, "preferences") == leaf
    run, _ = compile_tree(tree, 1, "preferences")
    assert run([0]) == run([1]) == leaf["move_preferences"]


@pytest.mark.parametrize("tree", [
    {"score": float("nan")}, {"score": "__import__('os')"},
    branch({"score": 1}, {"move_preferences": [0] * 9}),
    dict(feature=-1, threshold=0, left={"score": 1}, right={"score": 0}),
    {"score": 1, "extra": 2},
])
def test_reject_invalid_programs(tree):
    with pytest.raises(ValueError):
        validate_tree(tree, 1, "scalar")


def test_cycles_are_rejected():
    tree = branch({"score": 0}, {"score": 1})
    tree["left"] = tree
    with pytest.raises(ValueError):
        validate_tree(tree, 1, "scalar")
