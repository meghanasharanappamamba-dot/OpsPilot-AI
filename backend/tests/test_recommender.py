import pytest

from ml.engineer_recommender import (
    calculate_engineer_score
)


def test_experience_increases_score():

    experienced = calculate_engineer_score(
        5, 2
    )

    beginner = calculate_engineer_score(
        1, 2
    )

    assert experienced > beginner


def test_workload_decreases_score():

    available = calculate_engineer_score(
        5, 0
    )

    busy = calculate_engineer_score(
        5, 4
    )

    assert available > busy


def test_workload_only_ranking():

    score = calculate_engineer_score(
        0,
        1,
        use_experience=False
    )

    assert score == pytest.approx(50.0)


def test_weighted_score():

    score = calculate_engineer_score(
        3,
        2
    )

    assert score == pytest.approx(52.0)


def test_score_range():

    score = calculate_engineer_score(
        100,
        0
    )

    assert 0 <= score <= 100