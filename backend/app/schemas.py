from pydantic import BaseModel, Field


class UploadResponse(BaseModel):
    resume_text: str


class GenerateRequest(BaseModel):
    resume_text: str = Field(..., min_length=20)
    job_description: str = Field(..., min_length=20)


class GenerateResponse(BaseModel):
    id: int
    tailored_resume: str


class MessageRequest(BaseModel):
    tailored_resume: str = Field(..., min_length=20)
    job_description: str = Field(..., min_length=20)


class MessageResponse(BaseModel):
    recruiter_email: str
    linkedin_message: str


class ExportPdfRequest(BaseModel):
    tailored_resume: str = Field(..., min_length=20)
    accent_color: str = Field("#b91c1c", pattern=r"^#[0-9a-fA-F]{6}$")
