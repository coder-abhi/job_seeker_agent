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
Write two truthful outreach messages from this candidate to a hiring contact for this role.

Rules:
- Do not invent experience, relationships, referrals, companies, skills, or achievements.
- Write from the applicant's perspective. The candidate is seeking the job, not hiring for it.
- The email must be brief: one short paragraph saying the candidate wants to apply for the position name found in the job description, followed by one brief paragraph explaining why the candidate is a good fit.
- The LinkedIn message must be very short and ask for a referral.
- The LinkedIn message must include this exact placeholder text for the user to fill: Job ID: [enter job ID]
- The LinkedIn message must not sound like the candidate already works at the company.
- The LinkedIn message must be 2 to 4 short sentences total: ask for referral, mention the job ID placeholder, and include 1 to 2 lines on fit.
- Return valid JSON with exactly these keys: recruiter_email, linkedin_message.

Tailored resume:
{tailored_resume}

Job description:
{job_description}
""".strip()


def recruiter_email_prompt(tailored_resume: str, job_description: str) -> str:
    return f"""
Write one truthful email from this candidate to a hiring contact for this role.

Rules:
- Do not invent experience, relationships, referrals, companies, skills, or achievements.
- Write from the applicant's perspective. The candidate is seeking the job, not hiring for it.
- Pick the position name from the job description when it is available.
- Keep it briefer than a normal cover letter.
- Structure it as exactly two short paragraphs.
- First paragraph: say the candidate wants to apply for the position.
- Second paragraph: briefly explain why the candidate is a good fit using only real details from the tailored resume.
- Do not add a long greeting, subject line, bullet list, or signature.
- Return valid JSON with exactly this key: recruiter_email.

Tailored resume:
{tailored_resume}

Job description:
{job_description}
""".strip()


def linkedin_message_prompt(tailored_resume: str, job_description: str) -> str:
    return f"""
Write one truthful LinkedIn referral request from this candidate to a hiring contact for this role.

Rules:
- Do not invent experience, relationships, referrals, companies, skills, or achievements.
- Write from the applicant's perspective. The candidate is seeking the job, not hiring for it.
- The message must ask for a referral.
- The message must be very short, warm, and direct.
- The message must not sound like the candidate already works at the company.
- Include this exact placeholder text for the user to fill: Job ID: [enter job ID]
- Use 2 to 4 short sentences total.
- Sentence 1 should say the candidate wants this role and would appreciate a referral.
- One short sentence should mention the Job ID placeholder.
- Include only 1 to 2 short lines about why the candidate is a good fit, using real details from the tailored resume.
- Keep it under 450 characters.
- Return valid JSON with exactly this key: linkedin_message.

Tailored resume:
{tailored_resume}

Job description:
{job_description}
""".strip()
