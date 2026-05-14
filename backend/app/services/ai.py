import json
import time

from fastapi import HTTPException
from openai import OpenAI

from app.config import get_settings
from app.prompts import (
    linkedin_message_prompt,
    outreach_prompt,
    recruiter_email_prompt,
    tailor_resume_prompt,
)

MODEL = "gpt-4o-mini"


def get_client() -> OpenAI:
    api_key = get_settings().openai_api_key
    if not api_key:
        raise HTTPException(status_code=500, detail="OPENAI_API_KEY is not configured.")
    return OpenAI(api_key=api_key)


def call_openai(prompt: str, json_output: bool = False) -> str:
    client = get_client()
    last_error: Exception | None = None

    for attempt in range(3):
        try:
            params = {
                "model": MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a careful, truthful career writing assistant.",
                    },
                    {"role": "user", "content": prompt},
                ],
                "temperature": 0.3,
            }
            if json_output:
                params["response_format"] = {"type": "json_object"}

            response = client.chat.completions.create(**params)
            content = response.choices[0].message.content
            if not content:
                raise RuntimeError("OpenAI returned an empty response.")
            return content.strip()
        except Exception as exc:
            last_error = exc
            if attempt < 2:
                time.sleep(1 + attempt)

    raise HTTPException(status_code=502, detail=f"OpenAI request failed: {last_error}")


def generate_tailored_resume(resume_text: str, job_description: str) -> str:
    prompt = tailor_resume_prompt(resume_text, job_description)
    return call_openai(prompt)


def generate_messages(tailored_resume: str, job_description: str) -> dict[str, str]:
    prompt = outreach_prompt(tailored_resume, job_description)
    raw = call_openai(prompt, json_output=True)
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=502, detail="OpenAI returned invalid JSON.") from exc

    return {
        "recruiter_email": str(data.get("recruiter_email", "")).strip(),
        "linkedin_message": str(data.get("linkedin_message", "")).strip(),
    }


def generate_recruiter_email(tailored_resume: str, job_description: str) -> str:
    prompt = recruiter_email_prompt(tailored_resume, job_description)
    raw = call_openai(prompt, json_output=True)
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=502, detail="OpenAI returned invalid JSON.") from exc

    return str(data.get("recruiter_email", "")).strip()


def generate_linkedin_message(tailored_resume: str, job_description: str) -> str:
    prompt = linkedin_message_prompt(tailored_resume, job_description)
    raw = call_openai(prompt, json_output=True)
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=502, detail="OpenAI returned invalid JSON.") from exc

    return str(data.get("linkedin_message", "")).strip()
