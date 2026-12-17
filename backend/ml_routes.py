from functools import lru_cache

from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session

from database import get_db

from models import Category, User

from auth import get_current_user

from schemas import (
    CategorySuggestionRequest,
    CategorySuggestionResponse
)

from ml.predict_category import (
    load_model,
    predict_category
)


router = APIRouter(
    prefix="/ml",
    tags=["Machine Learning"]
)


@lru_cache(maxsize=1)
def get_classifier():

    return load_model()


@router.post(
    "/suggest-category",
    response_model=CategorySuggestionResponse
)
def suggest_category(

    data: CategorySuggestionRequest,

    user: User = Depends(get_current_user),

    db: Session = Depends(get_db)

):

    try:

        model = get_classifier()

    except FileNotFoundError:

        raise HTTPException(
            status_code=503,
            detail="Classification model is unavailable"
        )

    text = f"{data.title} {data.description}"


    features = model.named_steps[
        "tfidf"
    ].transform([text])

    if features.nnz == 0:

        return {

            "category_id": None,

            "category": None,

            "model_score": None,

            "message": (
                "No recognizable incident features. "
                "Please select a category manually."
            )

        }


    prediction = predict_category(
        text,
        model
    )


    category = db.query(Category).filter(
        Category.name == prediction["category"]
    ).first()


    if not category:

        return {

            "category_id": None,

            "category": None,

            "model_score": prediction["model_score"],

            "message": (
                "Predicted category is unavailable. "
                "Please select a category manually."
            )

        }


    return {

        "category_id": category.id,

        "category": category.name,

        "model_score": prediction["model_score"],

        "message": (
            "AI-generated category suggestion. "
            "Please review before accepting."
        )

    }