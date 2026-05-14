# AI Resume Tailor MVP

A small working MVP for tailoring a resume to a job description with FastAPI, Next.js, SQLite, OpenAI, and WeasyPrint.

## What It Does

- Upload a PDF, DOCX, or TXT resume
- Parse resume text
- Paste a job description
- Generate a truthful tailored resume
- Generate an applicant email and LinkedIn message
- Export the tailored resume as an ATS-friendly PDF

## Project Structure

```text
backend/
  app/
    main.py
    config.py
    database.py
    models.py
    schemas.py
    routes.py
    prompts.py
    services/
      ai.py
      parser.py
      pdf.py
    templates/
  requirements.txt
  .env.example

frontend/
  app/
    page.tsx
  components/
    Upload.tsx
    JobDescription.tsx
    ResumePreview.tsx
  lib/
    api.ts
```

## Backend Setup

On macOS, install WeasyPrint's native dependency first:

```bash
brew install pango
```

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `backend/.env`:

```env
OPENAI_API_KEY=your_openai_api_key_here
DATABASE_URL=sqlite:///./app.db
FRONTEND_ORIGIN=http://localhost:3000
```

Run the API:

```bash
uvicorn app.main:app --reload
```

The backend runs at `http://localhost:8000`.

## Frontend Setup

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

The frontend runs at `http://localhost:3000`.

## API Endpoints

- `POST /upload-resume`
- `POST /generate`
- `POST /generate-message`
- `POST /generate-email`
- `POST /generate-linkedin`
- `POST /export-pdf`

## Notes

- No auth, dashboard, email sending, queues, or extra infrastructure.
- SQLite is the default database. To move to PostgreSQL later, change `DATABASE_URL`.
- The prompt explicitly tells the model not to invent experience, companies, skills, certifications, or projects.
