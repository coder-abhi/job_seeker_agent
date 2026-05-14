def tailor_resume_prompt(resume_text: str, job_description: str) -> str:
    return f"""
You are an expert resume editor. Tailor the resume to the job description while staying truthful.

Rules:
- Do not invent companies, titles, employers, schools, dates, certifications, projects, metrics, or skills.
- Keep the resume close to the original candidate background.
- You may rewrite bullets for clarity and ATS alignment.
- You may reorder sections and naturally reuse relevant keywords from the job description.
- If a requirement is not supported by the resume, do not add it.
- Do not claim AI, machine learning, LLM, data science, or application development experience unless those exact areas are clearly supported by the original resume.
- Do not summarize the candidate as having a number of years in a field unless the same field and duration are directly supported by the original resume.
- Preserve the meaning of the original resume. Prefer clearer wording over stronger wording.
- Put sections in this order when present: Contact/Header, Summary, Skills, Projects, Experience, Education.
- Projects must appear above Experience, and both must appear above Education. Education must be the final section unless certifications are present.
- Keep Skills compact and aesthetic: group related skills with commas, about 3 to 4 skills per line. Do not output every skill as its own bullet.
- Use clear section headings in uppercase, concise role/project headings, and bullet points for experience/projects.
- Do not use Markdown formatting such as **bold**, ### headings, tables, or --- divider lines.
- Output only the finished resume text. Do not add notes, explanations, or unsupported claims.

Original resume:
{resume_text}

Job description:
{job_description}
""".strip()


def outreach_prompt(tailored_resume: str, job_description: str) -> str:
    return f"""
Write two truthful outreach messages for this candidate and role.

Rules:
- Do not invent experience, relationships, referrals, companies, skills, or achievements.
- Keep the email concise, warm, and specific.
- Keep the LinkedIn message under 700 characters.
- Return valid JSON with exactly these keys: recruiter_email, linkedin_message.

Tailored resume:
{tailored_resume}

Job description:
{job_description}
""".strip()
