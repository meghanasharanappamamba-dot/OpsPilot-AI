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
from datetime import datetime, timezone

from sqlalchemy import func, and_

from auth import require_admin

from schemas import (
    IncidentAssignment,
    IncidentStatusUpdate,
    EngineerWorkloadResponse
)
from incident_service import is_valid_transition
from typing import Literal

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

    limit: int = Query(
        default=50,
        ge=1,
        le=100
    ),

    search: str | None = Query(
        default=None,
        max_length=200
    ),

    status: Literal[
        "open",
        "assigned",
        "in_progress",
        "resolved",
        "closed"
    ] | None = None,

    priority: Literal[
        "low",
        "medium",
        "high",
        "critical"
    ] | None = None,

    user: User = Depends(get_current_user),

    db: Session = Depends(get_db)
):

    query = accessible_incidents(db, user)

    if search and search.strip():

        query = query.filter(

            or_(

                Incident.title.icontains(
                    search.strip(),
                    autoescape=True
                ),

                Incident.description.icontains(
                    search.strip(),
                    autoescape=True
                )

            )

        )

    if status:

        query = query.filter(
            Incident.status == status
        )

    if priority:

        query = query.filter(
            Incident.priority == priority
        )

    return query.order_by(

        Incident.created_at.desc(),
        Incident.id.desc()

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

@router.patch(
    "/{incident_id}/assign",
    response_model=IncidentResponse
)
def assign_incident(
    incident_id: int,
    assignment: IncidentAssignment,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):

    incident = db.query(Incident).filter(
        Incident.id == incident_id
    ).with_for_update().first()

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
            detail="Incident cannot be assigned in its current status"
        )

    engineer = db.query(User).filter(
        User.id == assignment.engineer_id,
        User.role == "engineer",
        User.is_active.is_(True)
    ).first()

    if not engineer:
        raise HTTPException(
            status_code=404,
            detail="Active engineer not found"
        )

    previous_engineer = incident.assigned_to

    incident.assigned_to = engineer.id
    incident.status = "assigned"

    update = IncidentUpdate(
        incident_id=incident.id,
        user_id=admin.id,
        action="assigned",
        message=(
            f"Assigned to {engineer.name} "
            f"(Engineer ID: {engineer.id}). "
            f"Previous engineer ID: {previous_engineer}"
        )
    )

    db.add(update)
    db.commit()
    db.refresh(incident)

    return incident

@router.patch(
    "/{incident_id}/status",
    response_model=IncidentResponse
)
def update_incident_status(
    incident_id: int,
    data: IncidentStatusUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    incident = accessible_incidents(
        db,
        user
    ).filter(
        Incident.id == incident_id
    ).with_for_update().first()

    if not incident:
        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )

    if data.status == "closed":

        if (
            user.role != "admin"
            and incident.reported_by != user.id
        ):
            raise HTTPException(
                status_code=403,
                detail="Only the reporter or admin can close an incident"
            )

    else:

        if (
            user.role != "admin"
            and (
                user.role != "engineer"
                or incident.assigned_to != user.id
            )
        ):
            raise HTTPException(
                status_code=403,
                detail="You cannot update this incident"
            )

    if not is_valid_transition(
        incident.status,
        data.status
    ):
        raise HTTPException(
            status_code=409,
            detail=(
                f"Cannot change status from "
                f"{incident.status} to {data.status}"
            )
        )

    if (
        data.status != "resolved"
        and data.resolution is not None
    ):
        raise HTTPException(
            status_code=422,
            detail="Resolution is only accepted when resolving an incident"
        )

    old_status = incident.status

    if data.status == "resolved":

        if not data.resolution or len(
            data.resolution.strip()
        ) < 10:
            raise HTTPException(
                status_code=422,
                detail="Provide a valid resolution of at least 10 characters"
            )

        incident.resolution = data.resolution

        incident.resolved_at = datetime.now(
            timezone.utc
        )

    incident.status = data.status

    update = IncidentUpdate(
        incident_id=incident.id,
        user_id=user.id,
        action="status_changed",
        message=(
            f"Status changed from {old_status} "
            f"to {data.status}"
        )
    )

    db.add(update)

    db.commit()
    db.refresh(incident)

    return incident

@router.get(
    "/engineers/workload",
    response_model=list[EngineerWorkloadResponse]
)
def get_engineer_workload(
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):

    workload = db.query(
        User.id.label("engineer_id"),
        User.name,
        User.email,
        func.count(Incident.id).label(
            "active_incidents"
        )
    ).outerjoin(
        Incident,
        and_(
            Incident.assigned_to == User.id,
            Incident.status.in_([
                "assigned",
                "in_progress"
            ])
        )
    ).filter(
        User.role == "engineer",
        User.is_active.is_(True)
    ).group_by(
        User.id,
        User.name,
        User.email
    ).order_by(
        func.count(Incident.id).asc(),
        User.id.asc()
    ).all()

    return workload