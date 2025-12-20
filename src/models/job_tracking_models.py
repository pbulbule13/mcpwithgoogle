"""
Pydantic models for job application tracking
"""

from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from enum import Enum


class ApplicationStatus(str, Enum):
    """Job application status"""

    APPLIED = "applied"
    PHONE_SCREEN = "phone_screen"
    INTERVIEW_SCHEDULED = "interview_scheduled"
    INTERVIEW_COMPLETED = "interview_completed"
    OFFER_RECEIVED = "offer_received"
    REJECTED = "rejected"
    WITHDRAWN = "withdrawn"
    ACCEPTED = "accepted"


class JobApplicationPriority(str, Enum):
    """Application priority"""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class InterviewType(str, Enum):
    """Interview types"""

    PHONE = "phone"
    VIDEO = "video"
    ONSITE = "onsite"
    TECHNICAL = "technical"
    BEHAVIORAL = "behavioral"
    CASE_STUDY = "case_study"


class JobApplication(BaseModel):
    """Job application tracking"""

    id: Optional[str] = None
    company_name: str = Field(..., description="Company name")
    position_title: str = Field(..., description="Job title")
    job_url: Optional[HttpUrl] = None
    application_date: date = Field(default_factory=date.today)
    status: ApplicationStatus = ApplicationStatus.APPLIED
    priority: JobApplicationPriority = JobApplicationPriority.MEDIUM

    # Contact information
    recruiter_name: Optional[str] = None
    recruiter_email: Optional[str] = None
    hiring_manager: Optional[str] = None

    # Application details
    job_description: Optional[str] = None
    salary_range: Optional[str] = None
    location: Optional[str] = None
    remote: bool = False

    # Timeline
    last_contact_date: Optional[date] = None
    next_follow_up_date: Optional[date] = None
    expected_response_date: Optional[date] = None

    # Interview information
    interviews: List[Dict[str, Any]] = Field(default_factory=list)

    # Email tracking
    related_email_ids: List[str] = Field(default_factory=list)
    source_email_id: Optional[str] = None

    # Notes and metadata
    notes: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)

    # Tracking
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)


class Interview(BaseModel):
    """Interview details"""

    id: Optional[str] = None
    application_id: str
    interview_type: InterviewType
    scheduled_date: datetime
    duration_minutes: int = 60
    interviewer_name: Optional[str] = None
    interviewer_email: Optional[str] = None
    location: Optional[str] = None
    meeting_link: Optional[str] = None
    calendar_event_id: Optional[str] = None
    completed: bool = False
    feedback: Optional[str] = None
    notes: Optional[str] = None


class JobApplicationSummary(BaseModel):
    """Summary of job applications"""

    total_applications: int
    by_status: Dict[str, int]
    by_priority: Dict[str, int]
    applications_this_week: int
    applications_this_month: int
    response_rate: float
    average_response_days: Optional[float]
    pending_follow_ups: List[JobApplication]
    upcoming_interviews: List[Interview]
    period: str
    generated_at: datetime = Field(default_factory=datetime.now)


class JobApplicationFilter(BaseModel):
    """Filter for job applications"""

    status: Optional[ApplicationStatus] = None
    priority: Optional[JobApplicationPriority] = None
    company_name: Optional[str] = None
    position_title: Optional[str] = None
    applied_after: Optional[date] = None
    applied_before: Optional[date] = None
    needs_follow_up: Optional[bool] = None
    has_interview: Optional[bool] = None
    tags: Optional[List[str]] = None
