"use client";

type UploadProps = {
  resumeText: string;
  loading: boolean;
  onFileChange: (file: File) => void;
  onTextChange: (text: string) => void;
};

export default function Upload({
  resumeText,
  loading,
  onFileChange,
  onTextChange,
}: UploadProps) {
  return (
    <section className="space-y-3">
      <div>
        <h2 className="text-lg font-semibold">Resume</h2>
        <p className="text-sm text-slate-600">Upload PDF, DOCX, or TXT. You can edit parsed text.</p>
      </div>
      <input
        className="block w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm"
        type="file"
        accept=".pdf,.docx,.txt"
        disabled={loading}
        onChange={(event) => {
          const file = event.target.files?.[0];
          if (file) onFileChange(file);
        }}
      />
      <textarea
        className="min-h-64 w-full rounded-md border border-slate-300 bg-white p-3 text-sm outline-none focus:border-slate-500"
        placeholder="Parsed resume text will appear here..."
        value={resumeText}
        onChange={(event) => onTextChange(event.target.value)}
      />
    </section>
  );
}
