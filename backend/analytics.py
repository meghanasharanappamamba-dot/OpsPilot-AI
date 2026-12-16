from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from database import get_db
from models import Incident, Category, User

from auth import get_current_user

from incidents import accessible_incidents

from schemas import (
    DashboardResponse,
    IncidentResponse
)


router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"]
)


ACTIVE_STATUSES = [
    "open",
    "assigned",
    "in_progress"
]

COMPLETED_STATUSES = [
    "resolved",
    "closed"
]

@router.get(
    "/dashboard",
    response_model=DashboardResponse
)
def get_dashboard(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    now = datetime.now(timezone.utc)
    soon = now + timedelta(hours=4)

    scope = accessible_incidents(
        db,
        user
    ).subquery()

    stats = db.query(

        func.count(scope.c.id).label("total"),

        func.count(scope.c.id).filter(
            scope.c.status.in_(ACTIVE_STATUSES)
        ).label("active"),

        func.count(scope.c.id).filter(
            scope.c.status.in_(COMPLETED_STATUSES)
        ).label("completed"),

        func.count(scope.c.id).filter(
            scope.c.status.in_(ACTIVE_STATUSES),
            scope.c.deadline < now
        ).label("overdue"),

        func.count(scope.c.id).filter(
            scope.c.status.in_(ACTIVE_STATUSES),
            scope.c.deadline >= now,
            scope.c.deadline <= soon
        ).label("due_soon"),

        func.count(scope.c.id).filter(
            scope.c.status.in_(COMPLETED_STATUSES),
            scope.c.resolved_at <= scope.c.deadline
        ).label("within_sla"),

        func.count(scope.c.id).filter(
            scope.c.status.in_(COMPLETED_STATUSES),
            scope.c.resolved_at > scope.c.deadline
        ).label("after_sla"),

        func.avg(
            func.extract(
                "epoch",
                scope.c.resolved_at - scope.c.created_at
            ) / 3600
        ).filter(
            scope.c.status.in_(COMPLETED_STATUSES)
        ).label("average_hours")

    ).one()

    evaluated = stats.within_sla + stats.after_sla

    compliance_rate = (
        round(stats.within_sla / evaluated * 100, 2)
        if evaluated > 0
        else None
    )

    average_hours = (
        round(float(stats.average_hours), 2)
        if stats.average_hours is not None
        else None
    )

    by_status = {
        "open": 0,
        "assigned": 0,
        "in_progress": 0,
        "resolved": 0,
        "closed": 0
    }

    status_counts = db.query(
        scope.c.status,
        func.count(scope.c.id)
    ).group_by(scope.c.status).all()

    for status, count in status_counts:
        by_status[status] = count

    by_priority = {
        "low": 0,
        "medium": 0,
        "high": 0,
        "critical": 0
    }

    priority_counts = db.query(
        scope.c.priority,
        func.count(scope.c.id)
    ).group_by(scope.c.priority).all()

    for priority, count in priority_counts:
        by_priority[priority] = count

    category_counts = db.query(
        Category.name,
        func.count(scope.c.id)
    ).select_from(
        scope
    ).outerjoin(
        Category,
        scope.c.category_id == Category.id
    ).group_by(
        Category.name
    ).all()

    by_category = [
        {
            "category": name or "Uncategorized",
            "count": count
        }
        for name, count in category_counts
    ]

    return {
        "total_incidents": stats.total,
        "active_incidents": stats.active,
        "completed_incidents": stats.completed,
        "overdue_incidents": stats.overdue,
        "due_soon_incidents": stats.due_soon,
        "resolved_within_sla": stats.within_sla,
        "resolved_after_sla": stats.after_sla,
        "sla_compliance_rate": compliance_rate,
        "average_resolution_hours": average_hours,
        "by_status": by_status,
        "by_priority": by_priority,
        "by_category": by_category
    }


@router.get(
    "/overdue",
    response_model=list[IncidentResponse]
)
def get_overdue_incidents(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    now = datetime.now(timezone.utc)

    return accessible_incidents(
        db,
        user
    ).filter(

        Incident.status.in_(ACTIVE_STATUSES),

        Incident.deadline < now

    ).order_by(

        Incident.deadline.asc()

    ).offset(skip).limit(limit).all()


@router.get(
    "/due-soon",
    response_model=list[IncidentResponse]
)
def get_due_soon_incidents(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    now = datetime.now(timezone.utc)

    soon = now + timedelta(hours=4)

    return accessible_incidents(
        db,
        user
    ).filter(

        Incident.status.in_(ACTIVE_STATUSES),

        Incident.deadline >= now,

        Incident.deadline <= soon

    ).order_by(

        Incident.deadline.asc()

    ).offset(skip).limit(limit).all()