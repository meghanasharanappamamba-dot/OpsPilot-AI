import csv
from pathlib import Path
from collections import Counter

import joblib

from sklearn.pipeline import Pipeline

from sklearn.feature_extraction.text import (
    TfidfVectorizer
)

from sklearn.linear_model import LogisticRegression

from sklearn.metrics import (
    accuracy_score,
    f1_score,
    classification_report,
    confusion_matrix
)


BASE_DIR = Path(__file__).resolve().parent

TRAIN_PATH = BASE_DIR / "data" / "train.csv"

TEST_PATH = BASE_DIR / "data" / "test.csv"

MODEL_PATH = (
    BASE_DIR
    / "artifacts"
    / "category_classifier.joblib"
)


def load_dataset(path):

    texts = []
    labels = []

    with open(
        path,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:

            text = row["text"].strip()
            category = row["category"].strip()

            if text and category:

                texts.append(text)
                labels.append(category)

    return texts, labels


def train_model():

    X_train, y_train = load_dataset(TRAIN_PATH)

    X_test, y_test = load_dataset(TEST_PATH)

    train_texts = {
        text.lower() for text in X_train
    }

    test_texts = {
        text.lower() for text in X_test
    }

    if train_texts.intersection(test_texts):

        raise ValueError(
            "Duplicate text found between "
            "training and test datasets"
        )

    print("Training samples:", len(X_train))

    print("Testing samples:", len(X_test))

    print(
        "Class distribution:",
        Counter(y_train)
    )


    model = Pipeline([

        (
            "tfidf",
            TfidfVectorizer(
                lowercase=True,
                ngram_range=(1, 2),
                sublinear_tf=True
            )
        ),

        (
            "classifier",
            LogisticRegression(
                max_iter=1000,
                random_state=42
            )
        )

    ])


    model.fit(X_train, y_train)

    predictions = model.predict(X_test)


    accuracy = accuracy_score(
        y_test,
        predictions
    )

    macro_f1 = f1_score(
        y_test,
        predictions,
        average="macro"
    )


    majority_class = Counter(
        y_train
    ).most_common(1)[0][0]

    baseline_predictions = [
        majority_class
    ] * len(y_test)

    baseline_accuracy = accuracy_score(
        y_test,
        baseline_predictions
    )


    print("\n----- MODEL EVALUATION -----")

    print(
        f"Baseline accuracy: "
        f"{baseline_accuracy:.2%}"
    )

    print(f"Model accuracy: {accuracy:.2%}")

    print(f"Macro F1-score: {macro_f1:.4f}")


    labels = sorted(set(y_train))

    print("\nClassification Report:")

    print(
        classification_report(
            y_test,
            predictions,
            labels=labels,
            zero_division=0
        )
    )


    print("Confusion Matrix Labels:")

    print(labels)

    print("\nConfusion Matrix:")

    print(
        confusion_matrix(
            y_test,
            predictions,
            labels=labels
        )
    )


    MODEL_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    joblib.dump(model, MODEL_PATH)

    print("\nModel saved successfully!")

    print(MODEL_PATH)


if __name__ == "__main__":

    train_model()