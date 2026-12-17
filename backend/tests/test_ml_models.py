import pytest
import joblib
import numpy as np

from unittest.mock import Mock

from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

import ml.predict_category as classifier
import ml.semantic_search as semantic


@pytest.fixture
def small_classifier():

    texts = [
        "network connection failed",
        "office network unavailable",
        "network internet disconnected",
        "laptop battery damaged",
        "hardware keyboard broken",
        "laptop screen damaged"
    ]

    labels = [
        "Network",
        "Network",
        "Network",
        "Hardware",
        "Hardware",
        "Hardware"
    ]

    model = Pipeline([
        ("tfidf", TfidfVectorizer()),
        ("classifier", LogisticRegression())
    ])

    model.fit(texts, labels)

    return model


# CATEGORY CLASSIFICATION TESTS


def test_category_prediction(small_classifier):

    result = classifier.predict_category(
        "network connection failed",
        small_classifier
    )

    assert result["category"] == "Network"
    assert 0 <= result["model_score"] <= 1


@pytest.mark.parametrize(
    "text",
    ["", "   "]
)
def test_empty_prediction_text(small_classifier, text):

    with pytest.raises(
        ValueError,
        match="Incident text cannot be empty"
    ):

        classifier.predict_category(
            text,
            small_classifier
        )


def test_load_classifier_model(
    small_classifier,
    tmp_path,
    monkeypatch
):

    model_path = tmp_path / "classifier.joblib"

    joblib.dump(
        small_classifier,
        model_path
    )

    monkeypatch.setattr(
        classifier,
        "MODEL_PATH",
        model_path
    )

    loaded_model = classifier.load_model()

    result = classifier.predict_category(
        "network connection failed",
        loaded_model
    )

    assert result["category"] == "Network"


def test_missing_classifier_model(
    tmp_path,
    monkeypatch
):

    monkeypatch.setattr(
        classifier,
        "MODEL_PATH",
        tmp_path / "missing.joblib"
    )

    with pytest.raises(FileNotFoundError):

        classifier.load_model()


# SEMANTIC SEARCH TESTS


def test_empty_incident_collection():

    result = semantic.rank_similar_incidents(
        "Network issue",
        []
    )

    assert result == []


def test_similarity_ranking(monkeypatch):

    model = Mock()

    model.encode.return_value = np.array([
        [1.0, 0.0],
        [0.8, 0.6],
        [1.0, 0.0],
        [0.0, 1.0]
    ])

    monkeypatch.setattr(
        semantic,
        "get_embedding_model",
        lambda: model
    )

    results = semantic.rank_similar_incidents(
        "Network connection failed",
        [
            "Internet problem",
            "Network connection failed",
            "Laptop battery damaged"
        ]
    )

    assert len(results) == 2
    assert results[0]["index"] == 1
    assert results[0]["similarity"] == 1.0
    assert results[1]["index"] == 0
    assert results[1]["similarity"] == 0.8


def test_similarity_top_k(monkeypatch):

    model = Mock()

    model.encode.return_value = np.array([
        [1.0, 0.0],
        [1.0, 0.0],
        [0.8, 0.6],
        [0.6, 0.8]
    ])

    monkeypatch.setattr(
        semantic,
        "get_embedding_model",
        lambda: model
    )

    results = semantic.rank_similar_incidents(
        "Network issue",
        ["Incident A", "Incident B", "Incident C"],
        top_k=1
    )

    assert len(results) == 1
    assert results[0]["index"] == 0


def test_no_similar_incidents(monkeypatch):

    model = Mock()

    model.encode.return_value = np.array([
        [1.0, 0.0],
        [0.0, 1.0]
    ])

    monkeypatch.setattr(
        semantic,
        "get_embedding_model",
        lambda: model
    )

    results = semantic.rank_similar_incidents(
        "Network failure",
        ["Laptop battery damaged"]
    )

    assert results == []


def test_embedding_model_cache(monkeypatch):

    constructor = Mock()

    semantic.get_embedding_model.cache_clear()

    monkeypatch.setattr(
        semantic,
        "SentenceTransformer",
        constructor
    )

    try:

        first = semantic.get_embedding_model()
        second = semantic.get_embedding_model()

        assert first is second

        constructor.assert_called_once_with(
            semantic.MODEL_NAME,
            device="cpu",
            trust_remote_code=False
        )

    finally:

        semantic.get_embedding_model.cache_clear()