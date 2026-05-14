import axios from "axios";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export const api = axios.create({
  baseURL: API_URL,
});

export type GenerateResponse = {
  id: number;
  tailored_resume: string;
};

export type MessageResponse = {
  recruiter_email: string;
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

export async function generateMessages(
  tailoredResume: string,
  jobDescription: string,
): Promise<MessageResponse> {
  const response = await api.post<MessageResponse>("/generate-message", {
    tailored_resume: tailoredResume,
    job_description: jobDescription,
  });
  return response.data;
}

export async function exportPdf(
  tailoredResume: string,
  accentColor = "#b91c1c",
): Promise<Blob> {
  const response = await api.post(
    "/export-pdf",
    { tailored_resume: tailoredResume, accent_color: accentColor },
    { responseType: "blob" },
  );
  return response.data;
}
