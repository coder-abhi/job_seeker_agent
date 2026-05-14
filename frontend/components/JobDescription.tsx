"use client";

type JobDescriptionProps = {
  value: string;
  onChange: (value: string) => void;
};

export default function JobDescription({ value, onChange }: JobDescriptionProps) {
  return (
    <section className="space-y-3">
      <div>
        <h2 className="text-lg font-semibold">Job Description</h2>
        <p className="text-sm text-slate-600">Paste the role description you want to target.</p>
      </div>
      <textarea
        className="min-h-64 w-full rounded-md border border-slate-300 bg-white p-3 text-sm outline-none focus:border-slate-500"
        placeholder="Paste job description..."
        value={value}
        onChange={(event) => onChange(event.target.value)}
      />
    </section>
  );
}
