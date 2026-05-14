from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import ResumeGeneration
from app.schemas import (
    EmailResponse,
    ExportPdfRequest,
    GenerateRequest,
    GenerateResponse,
    LinkedinResponse,
    MessageRequest,
    MessageResponse,
    UploadResponse,
)
from app.services.ai import (
    generate_linkedin_message,
    generate_messages,
    generate_recruiter_email,
    generate_tailored_resume,
)
from app.services.parser import parse_resume
from app.services.pdf import build_resume_pdf

router = APIRouter()


@router.post("/upload-resume", response_model=UploadResponse)
async def upload_resume(file: UploadFile = File(...)):
    file_bytes = await file.read()
    try:
        resume_text = parse_resume(file.filename or "", file_bytes)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    if not resume_text:
        raise HTTPException(status_code=400, detail="Could not extract text from this resume.")

    return UploadResponse(resume_text=resume_text)


@router.post("/generate", response_model=GenerateResponse)
def generate(request: GenerateRequest, db: Session = Depends(get_db)):
    tailored_resume = generate_tailored_resume(request.resume_text, request.job_description)
    record = ResumeGeneration(
        original_resume=request.resume_text,
        job_description=request.job_description,
        tailored_resume=tailored_resume,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return GenerateResponse(id=record.id, tailored_resume=tailored_resume)


@router.post("/generate-message", response_model=MessageResponse)
def generate_message(request: MessageRequest):
    messages = generate_messages(request.tailored_resume, request.job_description)
    return MessageResponse(**messages)


@router.post("/generate-email", response_model=EmailResponse)
def generate_email(request: MessageRequest):
    email = generate_recruiter_email(request.tailored_resume, request.job_description)
    return EmailResponse(recruiter_email=email)


@router.post("/generate-linkedin", response_model=LinkedinResponse)
def generate_linkedin(request: MessageRequest):
    linkedin_message = generate_linkedin_message(request.tailored_resume, request.job_description)
    return LinkedinResponse(linkedin_message=linkedin_message)


@router.post("/export-pdf")
def export_pdf(request: ExportPdfRequest):
    pdf_bytes = build_resume_pdf(
        request.tailored_resume,
        request.accent_color,
        request.typography_scale,
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="tailored-resume.pdf"'},
    )
