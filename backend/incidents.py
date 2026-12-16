from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query
)

from sqlalchemy.orm import Session
from sqlalchemy import or_

from database import get_db

from models import (
    Incident,
    Category,
    User,
    IncidentUpdate
)

from schemas import (
    IncidentCreate,
    IncidentResponse,
    IncidentUpdateResponse
)

from auth import get_current_user

from incident_service import (
    calculate_priority,
    calculate_deadline
)


router = APIRouter(
    prefix="/incidents",
    tags=["Incidents"]
)

@router.post(
    "/",
    response_model=IncidentResponse,
    status_code=201
)
def create_incident(
    incident: IncidentCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    if incident.category_id is not None:

        category = db.get(
            Category,
            incident.category_id
        )

        if not category:
            raise HTTPException(
                status_code=404,
                detail="Category not found"
            )

    priority = calculate_priority(
        incident.impact,
        incident.urgency
    )

    deadline = calculate_deadline(priority)

    new_incident = Incident(
        title=incident.title,
        description=incident.description,
        category_id=incident.category_id,
        reported_by=user.id,
        priority=priority,
        status="open",
        deadline=deadline
    )

    db.add(new_incident)
    db.flush()

    update = IncidentUpdate(
        incident_id=new_incident.id,
        user_id=user.id,
        action="created",
        message=(
            f"Incident created. Impact: {incident.impact}, "
            f"Urgency: {incident.urgency}, Priority: {priority}"
        )
    )

    db.add(update)

    db.commit()
    db.refresh(new_incident)

    return new_incident

def accessible_incidents(db: Session, user: User):

    query = db.query(Incident)

    if user.role == "admin":
        return query

    if user.role == "engineer":
        return query.filter(
            or_(
                Incident.assigned_to == user.id,
                Incident.reported_by == user.id
            )
        )

    return query.filter(
        Incident.reported_by == user.id
    )

@router.get(
    "/",
    response_model=list[IncidentResponse]
)
def get_incidents(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    return accessible_incidents(
        db,
        user
    ).order_by(
        Incident.created_at.desc()
    ).offset(skip).limit(limit).all()

@router.get(
    "/{incident_id}",
    response_model=IncidentResponse
)
def get_incident(
    incident_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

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

    return incident

@router.get(
    "/{incident_id}/updates",
    response_model=list[IncidentUpdateResponse]
)
def get_incident_updates(
    incident_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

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

    return db.query(IncidentUpdate).filter(
        IncidentUpdate.incident_id == incident_id
    ).order_by(
        IncidentUpdate.created_at.asc(),
        IncidentUpdate.id.asc()
    ).all()