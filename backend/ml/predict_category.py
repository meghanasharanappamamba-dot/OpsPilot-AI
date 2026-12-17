from pathlib import Path

import joblib


BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = (
    BASE_DIR
    / "artifacts"
    / "category_classifier.joblib"
)


def load_model():

    if not MODEL_PATH.exists():

        raise FileNotFoundError(
            "Train the classifier before prediction"
        )

    return joblib.load(MODEL_PATH)


def predict_category(text, model):

    text = text.strip()

    if not text:

        raise ValueError(
            "Incident text cannot be empty"
        )

    prediction = model.predict([text])[0]

    probabilities = model.predict_proba(
        [text]
    )[0]

    model_score = float(
        max(probabilities)
    )

    return {

        "category": str(prediction),

        "model_score": round(model_score, 4)

    }


if __name__ == "__main__":

    model = load_model()

    while True:

        text = input(
            "\nEnter incident description "
            "(or exit): "
        )

        if text.lower().strip() == "exit":

            break

        if not text.strip():

            print("Enter a valid description")
            continue

        result = predict_category(
            text,
            model
        )

        print(
            "Predicted category:",
            result["category"]
        )

        print(
            "Model score:",
            result["model_score"]
        )