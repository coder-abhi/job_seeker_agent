import axios from "axios";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export const api = axios.create({
  baseURL: API_URL,
});

export type GenerateResponse = {
  id: number;
  tailored_resume: string;
};

export type EmailResponse = {
  recruiter_email: string;
};

export type LinkedinResponse = {
  linkedin_message: string;
};

export async function uploadResume(file: File): Promise<string> {
  const formData = new FormData();
  formData.append("file", file);
  const response = await api.post<{ resume_text: string }>("/upload-resume", formData);
  return response.data.resume_text;
}

export async function generateResume(
  resumeText: string,
  jobDescription: string,
): Promise<GenerateResponse> {
  const response = await api.post<GenerateResponse>("/generate", {
    resume_text: resumeText,
    job_description: jobDescription,
  });
  return response.data;
}

export async function generateEmail(
  tailoredResume: string,
  jobDescription: string,
): Promise<EmailResponse> {
  const response = await api.post<EmailResponse>("/generate-email", {
    tailored_resume: tailoredResume,
    job_description: jobDescription,
  });
  return response.data;
}

export async function generateLinkedin(
  tailoredResume: string,
  jobDescription: string,
): Promise<LinkedinResponse> {
  const response = await api.post<LinkedinResponse>("/generate-linkedin", {
    tailored_resume: tailoredResume,
    job_description: jobDescription,
  });
  return response.data;
}

export async function exportPdf(
  tailoredResume: string,
  accentColor = "#b91c1c",
  typographyScale = 0,
): Promise<Blob> {
  const response = await api.post(
    "/export-pdf",
    {
      tailored_resume: tailoredResume,
      accent_color: accentColor,
      typography_scale: typographyScale,
    },
    { responseType: "blob" },
  );
  return response.data;
}
