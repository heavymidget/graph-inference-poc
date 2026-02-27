import pytest

from substrate.attention import cosine_similarity, recency_weight, score_node


def test_cosine_similarity_identical():
    vec = [1.0, 0.0, 0.0]
    assert cosine_similarity(vec, vec) == pytest.approx(1.0)


def test_cosine_similarity_orthogonal():
    a = [1.0, 0.0]
    b = [0.0, 1.0]
    assert cosine_similarity(a, b) == pytest.approx(0.0)


def test_cosine_similarity_opposite():
    a = [1.0, 0.0]
    b = [-1.0, 0.0]
    assert cosine_similarity(a, b) == pytest.approx(-1.0)


def test_cosine_similarity_zero_vector():
    a = [0.0, 0.0]
    b = [1.0, 0.0]
    assert cosine_similarity(a, b) == 0.0


def test_recency_weight_depth_zero():
    assert recency_weight(0) == 1.0


def test_recency_weight_depth_one():
    assert recency_weight(1) == pytest.approx(0.5)


def test_recency_weight_decreases():
    for d in range(10):
        assert recency_weight(d) >= recency_weight(d + 1)


def test_score_node_all_max():
    score = score_node(similarity=1.0, depth=0, pinned=True)
    assert score == pytest.approx(0.6 + 0.3 + 0.1)


def test_score_node_all_min():
    score = score_node(similarity=0.0, depth=100, pinned=False)
    expected = 0.0 + 0.3 * (1.0 / 101.0) + 0.0
    assert score == pytest.approx(expected)


def test_score_node_pinned_boost():
    unpinned = score_node(similarity=0.5, depth=2, pinned=False)
    pinned = score_node(similarity=0.5, depth=2, pinned=True)
    assert pinned - unpinned == pytest.approx(0.1)


def test_score_node_custom_weights():
    score = score_node(
        similarity=1.0,
        depth=0,
        pinned=True,
        alpha=0.5,
        beta=0.4,
        gamma=0.1,
    )
    assert score == pytest.approx(0.5 + 0.4 + 0.1)
