from datetime import date, datetime
from pydantic import BaseModel, ConfigDict, Field, model_validator
from typing import Optional, Literal


class JobCreate(BaseModel):
    company_name: str = Field(min_length=1, max_length=150)
    job_title: str = Field(min_length=1, max_length=150)
    location: Optional[str] = Field(default=None, max_length=150)
    salary: Optional[str] = Field(default=None, max_length=100)
    job_url: Optional[str] = None
    job_description: Optional[str] = None

    source: Optional[Literal["Greenhouse", "Adzuna", "Lever", "Ashby", "Jobicy", "Himalayas"]] = None
    external_id: Optional[str] = Field(
        default=None, min_length=1, max_length=150
    )

    status: Literal[
        "Saved",
        "Applied",
        "Interview",
        "Offered",
        "Rejected"
    ] = "Saved"

    application_date: Optional[date] = None
    deadline: Optional[date] = None
    notes: Optional[str] = None

    @model_validator(mode="after")
    def validate_external_identity(self):
        if self.external_id is not None:
            self.external_id = self.external_id.strip()

            if not self.external_id:
                raise ValueError("External ID cannot be empty")

        if (self.source is None) != (self.external_id is None):
            raise ValueError(
                "Source and external ID must be provided together"
            )

        return self


class JobResponse(JobCreate):
    id: int
    user_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class JobUpdate(BaseModel):
    company_name: Optional[str] = Field(
        default=None, min_length=1, max_length=150
    )
    job_title: Optional[str] = Field(
        default=None, min_length=1, max_length=150
    )
    location: Optional[str] = Field(default=None, max_length=150)
    salary: Optional[str] = Field(default=None, max_length=100)
    job_url: Optional[str] = None
    job_description: Optional[str] = None

    status: Optional[Literal[
        "Saved",
        "Applied",
        "Interview",
        "Offered",
        "Rejected"
    ]] = None

    application_date: Optional[date] = None
    deadline: Optional[date] = None
    notes: Optional[str] = None