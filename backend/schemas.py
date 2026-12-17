from pydantic import BaseModel, EmailStr, Field, ConfigDict
from datetime import datetime
from typing import Literal


class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)


class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str


class CategoryCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    description: str | None = None


class CategoryResponse(BaseModel):
    id: int
    name: str
    description: str | None

    model_config = ConfigDict(from_attributes=True)

class IncidentCreate(BaseModel):

    title: str = Field(
        min_length=5,
        max_length=200
    )

    description: str = Field(
        min_length=10,
        max_length=5000
    )

    category_id: int | None = Field(
        default=None,
        gt=0
    )

    impact: Literal["low", "medium", "high"]

    urgency: Literal["low", "medium", "high"]

    model_config = ConfigDict(
        str_strip_whitespace=True
    )


class IncidentResponse(BaseModel):

    id: int
    title: str
    description: str

    category_id: int | None

    reported_by: int
    assigned_to: int | None

    priority: str
    status: str

    resolution: str | None

    created_at: datetime
    updated_at: datetime

    deadline: datetime | None
    resolved_at: datetime | None

    model_config = ConfigDict(
        from_attributes=True
    )


class IncidentUpdateResponse(BaseModel):

    id: int
    incident_id: int
    user_id: int
    action: str
    message: str
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )

class IncidentAssignment(BaseModel):

    engineer_id: int = Field(gt=0)


class IncidentStatusUpdate(BaseModel):

    status: Literal[
        "in_progress",
        "resolved",
        "closed"
    ]

    resolution: str | None = Field(
        default=None,
        max_length=5000
    )

    model_config = ConfigDict(
        str_strip_whitespace=True
    )


class EngineerWorkloadResponse(BaseModel):

    engineer_id: int
    name: str
    email: EmailStr
    active_incidents: int

class CategoryCount(BaseModel):

    category: str
    count: int


class DashboardResponse(BaseModel):

    total_incidents: int
    active_incidents: int
    completed_incidents: int

    overdue_incidents: int
    due_soon_incidents: int

    resolved_within_sla: int
    resolved_after_sla: int

    sla_compliance_rate: float | None
    average_resolution_hours: float | None

    by_status: dict[str, int]
    by_priority: dict[str, int]
    by_category: list[CategoryCount]


class CategorySuggestionRequest(BaseModel):

    title: str = Field(
        min_length=5,
        max_length=200
    )

    description: str = Field(
        min_length=10,
        max_length=5000
    )

    model_config = ConfigDict(
        str_strip_whitespace=True
    )


class CategorySuggestionResponse(BaseModel):

    category_id: int | None

    category: str | None

    model_score: float | None

    message: str

class SimilarIncidentResponse(BaseModel):

    incident_id: int

    title: str

    category_id: int | None

    resolution: str

    similarity: float


class ResolutionRecommendationResponse(BaseModel):

    searched_count: int

    matches: list[SimilarIncidentResponse]

    message: str

class EngineerRecommendation(BaseModel):

    engineer_id: int

    name: str

    active_incidents: int

    category_resolutions: int

    score: float


class EngineerRecommendationResponse(BaseModel):

    category_name: str | None

    ranking_basis: str

    recommendations: list[EngineerRecommendation]