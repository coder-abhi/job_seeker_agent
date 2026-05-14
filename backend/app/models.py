from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, Text

from app.database import Base


class ResumeGeneration(Base):
    __tablename__ = "resume_generations"

    id = Column(Integer, primary_key=True, index=True)
    original_resume = Column(Text, nullable=False)
    job_description = Column(Text, nullable=False)
    tailored_resume = Column(Text, nullable=False)
    recruiter_email = Column(Text, nullable=True)
    linkedin_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
