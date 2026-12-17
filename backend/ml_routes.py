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

from sqlalchemy import func

from models import Incident

from incidents import accessible_incidents

from schemas import (
    ResolutionRecommendationResponse
)

from ml.semantic_search import (
    rank_similar_incidents
)

from models import IncidentUpdate

from auth import require_admin

from schemas import EngineerRecommendationResponse

from ml.engineer_recommender import (
    calculate_engineer_score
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

@router.get(

    "/incidents/{incident_id}/similar-resolutions",

    response_model=ResolutionRecommendationResponse

)
def recommend_resolutions(

    incident_id: int,

    user: User = Depends(get_current_user),

    db: Session = Depends(get_db)

):

    if user.role not in ["admin", "engineer"]:

        raise HTTPException(
            status_code=403,
            detail="Engineer or administrator access required"
        )


    incident = accessible_incidents(
        db,
        user
    ).filter(

        Incident.id == incident_id

    ).first()


    if not incident:

        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )


    if (

        user.role == "engineer"

        and incident.assigned_to != user.id

    ):

        raise HTTPException(
            status_code=403,
            detail="Only the assigned engineer can access recommendations"
        )


    candidates = accessible_incidents(
        db,
        user
    ).filter(

        Incident.id != incident_id,

        Incident.status.in_([
            "resolved",
            "closed"
        ]),

        Incident.resolution.isnot(None),

        func.length(
            func.trim(Incident.resolution)
        ) > 0

    ).order_by(

        Incident.resolved_at.desc().nullslast(),

        Incident.id.desc()

    ).limit(200).all()


    if not candidates:

        return {

            "searched_count": 0,

            "matches": [],

            "message": (
                "No accessible resolved incidents "
                "are available for comparison."
            )

        }


    query_text = (
        f"{incident.title} "
        f"{incident.description}"
    )


    candidate_texts = [

        f"{record.title} {record.description}"

        for record in candidates

    ]


    try:

        ranked_results = rank_similar_incidents(

            query_text,

            candidate_texts,

            top_k=3

        )

    except (OSError, RuntimeError):

        raise HTTPException(
            status_code=503,
            detail="Semantic search model is unavailable"
        )


    recommendations = []


    for result in ranked_results:

        record = candidates[
            result["index"]
        ]

        recommendations.append({

            "incident_id": record.id,

            "title": record.title,

            "category_id": record.category_id,

            "resolution": record.resolution,

            "similarity": result["similarity"]

        })


    return {

        "searched_count": len(candidates),

        "matches": recommendations,

        "message": (

            "Review similar resolved incidents "
            "before applying any solution."

            if recommendations

            else

            "No sufficiently similar resolved incidents found."

        )

    }

@router.get(

    "/incidents/{incident_id}/recommend-engineers",

    response_model=EngineerRecommendationResponse

)
def recommend_engineers(

    incident_id: int,

    admin: User = Depends(require_admin),

    db: Session = Depends(get_db)

):

    incident = db.get(
        Incident,
        incident_id
    )


    if not incident:

        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )


    if incident.status not in [
        "open",
        "assigned"
    ]:

        raise HTTPException(
            status_code=409,
            detail="Incident is not eligible for assignment"
        )


    engineers = db.query(User).filter(

        User.role == "engineer",

        User.is_active.is_(True)

    ).all()


    category = (

        db.get(
            Category,
            incident.category_id
        )

        if incident.category_id is not None

        else None

    )


    workload_rows = db.query(

        Incident.assigned_to,

        func.count(Incident.id)

    ).filter(

        Incident.status.in_([
            "assigned",
            "in_progress"
        ]),

        Incident.assigned_to.isnot(None),

        Incident.id != incident_id

    ).group_by(

        Incident.assigned_to

    ).all()


    workloads = {

        engineer_id: count

        for engineer_id, count in workload_rows

    }


    experience = {}


    if incident.category_id is not None:

        experience_rows = db.query(

            IncidentUpdate.user_id,

            func.count(
                func.distinct(Incident.id)
            )

        ).join(

            Incident,

            Incident.id == IncidentUpdate.incident_id

        ).filter(

            Incident.category_id == incident.category_id,

            Incident.status.in_([
                "resolved",
                "closed"
            ]),

            IncidentUpdate.action == "status_changed",

            IncidentUpdate.message ==
                "Status changed from in_progress to resolved"

        ).group_by(

            IncidentUpdate.user_id

        ).all()


        experience = {

            engineer_id: count

            for engineer_id, count in experience_rows

        }


    use_experience = any(

        experience.get(engineer.id, 0) > 0

        for engineer in engineers

    )


    recommendations = []


    for engineer in engineers:

        active_count = workloads.get(
            engineer.id,
            0
        )

        resolution_count = experience.get(
            engineer.id,
            0
        )


        score = calculate_engineer_score(

            resolution_count,

            active_count,

            use_experience

        )


        recommendations.append({

            "engineer_id": engineer.id,

            "name": engineer.name,

            "active_incidents": active_count,

            "category_resolutions": resolution_count,

            "score": score

        })


    recommendations.sort(

        key=lambda item: (

            -item["score"],

            item["active_incidents"],

            -item["category_resolutions"],

            item["engineer_id"]

        )

    )


    return {

        "category_name": (

            category.name

            if category

            else None

        ),

        "ranking_basis": (

            "category_experience_and_workload"

            if use_experience

            else "workload_only"

        ),

        "recommendations": recommendations[:3]

    }