"use client";

import { useState } from "react";
import JobDescription from "@/components/JobDescription";
import ResumePreview from "@/components/ResumePreview";
import Upload from "@/components/Upload";
import {
  exportPdf,
  generateEmail,
  generateLinkedin,
  generateResume,
  uploadResume,
} from "@/lib/api";

export default function Home() {
  const [resumeText, setResumeText] = useState("");
  const [jobDescription, setJobDescription] = useState("");
  const [tailoredResume, setTailoredResume] = useState("");
  const [recruiterEmail, setRecruiterEmail] = useState("");
  const [linkedinMessage, setLinkedinMessage] = useState("");
  const [typographyScale, setTypographyScale] = useState(0);
  const [loading, setLoading] = useState("");
  const [error, setError] = useState("");

  async function handleUpload(file: File) {
    setError("");
    setLoading("Parsing resume...");
    try {
      const text = await uploadResume(file);
      setResumeText(text);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading("");
    }
  }

  async function handleGenerate() {
    setError("");
    setLoading("Generating tailored resume...");
    setRecruiterEmail("");
    setLinkedinMessage("");
    try {
      const result = await generateResume(resumeText, jobDescription);
      setTailoredResume(result.tailored_resume);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading("");
    }
  }

  async function handleLinkedin() {
    setError("");
    setLoading("Generating LinkedIn message...");
    try {
      const result = await generateLinkedin(tailoredResume, jobDescription);
      setLinkedinMessage(result.linkedin_message);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading("");
    }
  }

  async function handleEmail() {
    setError("");
    setLoading("Generating email...");
    try {
      const result = await generateEmail(tailoredResume, jobDescription);
      setRecruiterEmail(result.recruiter_email);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading("");
    }
  }

  async function handleExportPdf() {
    setError("");
    setLoading("Exporting PDF...");
    try {
      const blob = await exportPdf(tailoredResume, "#b91c1c", typographyScale);
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = "tailored-resume.pdf";
      link.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading("");
    }
  }

  const canGenerate = resumeText.trim().length > 20 && jobDescription.trim().length > 20 && !loading;
  const hasResume = tailoredResume.trim().length > 0;

  return (
    <main className="mx-auto max-w-6xl px-4 py-8">
      <header className="mb-8">
        <h1 className="text-3xl font-bold tracking-tight">AI Resume Tailor</h1>
        <p className="mt-2 max-w-2xl text-slate-600">
          Upload a resume, paste a job description, and generate a truthful tailored resume,
          email, LinkedIn message, and ATS-friendly PDF.
        </p>
      </header>

      <div className="grid gap-6 lg:grid-cols-2">
        <Upload
          resumeText={resumeText}
          loading={Boolean(loading)}
          onFileChange={handleUpload}
          onTextChange={setResumeText}
        />
        <JobDescription value={jobDescription} onChange={setJobDescription} />
      </div>

      <div className="mt-6 flex flex-wrap gap-3">
        <button
          className="rounded-md bg-slate-900 px-4 py-2 text-sm font-medium text-white disabled:cursor-not-allowed disabled:bg-slate-400"
          disabled={!canGenerate}
          onClick={handleGenerate}
        >
          Generate Resume
        </button>
        <button
          className="rounded-md border border-slate-300 bg-white px-4 py-2 text-sm font-medium disabled:cursor-not-allowed disabled:text-slate-400"
          disabled={!hasResume || Boolean(loading)}
          onClick={handleLinkedin}
        >
          Generate LinkedIn
        </button>
        <button
          className="rounded-md border border-slate-300 bg-white px-4 py-2 text-sm font-medium disabled:cursor-not-allowed disabled:text-slate-400"
          disabled={!hasResume || Boolean(loading)}
          onClick={handleEmail}
        >
          Generate Email
        </button>
        <button
          className="rounded-md border border-slate-300 bg-white px-4 py-2 text-sm font-medium disabled:cursor-not-allowed disabled:text-slate-400"
          disabled={!hasResume || Boolean(loading)}
          onClick={handleExportPdf}
        >
          Download PDF
        </button>
        <div className="flex items-center gap-1 rounded-md border border-slate-300 bg-white p-1">
          <button
            className="h-8 w-8 rounded text-sm font-semibold text-slate-700 hover:bg-slate-50 disabled:cursor-not-allowed disabled:text-slate-300"
            disabled={!hasResume || Boolean(loading) || typographyScale <= -2}
            onClick={() => setTypographyScale((value) => Math.max(-2, value - 1))}
            title="Decrease resume font size and line spacing"
            type="button"
          >
            A-
          </button>
          <span className="min-w-12 text-center text-xs font-medium text-slate-600">
            {typographyScale > 0 ? `+${typographyScale}` : typographyScale}
          </span>
          <button
            className="h-8 w-8 rounded text-sm font-semibold text-slate-700 hover:bg-slate-50 disabled:cursor-not-allowed disabled:text-slate-300"
            disabled={!hasResume || Boolean(loading) || typographyScale >= 3}
            onClick={() => setTypographyScale((value) => Math.min(3, value + 1))}
            title="Increase resume font size and line spacing"
            type="button"
          >
            A+
          </button>
        </div>
      </div>

      {loading && <p className="mt-4 text-sm font-medium text-slate-700">{loading}</p>}
      {error && <p className="mt-4 rounded-md bg-red-50 p-3 text-sm text-red-700">{error}</p>}

      <div className="mt-8">
        <ResumePreview
          tailoredResume={tailoredResume}
          recruiterEmail={recruiterEmail}
          linkedinMessage={linkedinMessage}
          typographyScale={typographyScale}
        />
      </div>
    </main>
  );
}

function getErrorMessage(error: unknown): string {
  if (typeof error === "object" && error && "response" in error) {
    const response = error.response as { data?: { detail?: string } };
    return response.data?.detail || "Request failed.";
  }
  if (error instanceof Error) return error.message;
  return "Something went wrong.";
}
