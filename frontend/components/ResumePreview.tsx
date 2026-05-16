"use client";

import { useState, type ReactNode } from "react";

type ResumePreviewProps = {
  tailoredResume: string;
  recruiterEmail: string;
  linkedinMessage: string;
  typographyScale: number;
};

const SECTION_HEADINGS = new Set([
  "SUMMARY",
  "PROFILE",
  "PROFESSIONAL SUMMARY",
  "TECHNICAL SKILLS",
  "SKILLS",
  "EXPERIENCE",
  "PROFESSIONAL EXPERIENCE",
  "WORK EXPERIENCE",
  "PROJECTS",
  "EDUCATION",
  "CERTIFICATIONS",
  "CERTIFICATION",
  "AWARDS",
]);

const ACCENT_COLOR = "#b91c1c";
const DATE_VALUE =
  String.raw`(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}|(?:19|20)\d{2}|Present|Current|Ongoing`;
const DATE_PATTERN = new RegExp(
  String.raw`(?:${DATE_VALUE})(?:\s*(?:-|–|—|to)\s*(?:${DATE_VALUE}))?\s*$`,
  "i",
);
const EMAIL_PATTERN = /[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}/;
const PHONE_PATTERN = /(?<!\w)(?:\+?91[-\s]?)?(?:\(?\d{3,5}\)?[-\s]?){2,4}\d{3,5}(?!\w)/;
const DIVIDER_PATTERN = /^\s*[-_*]{3,}\s*$/;
const MARKDOWN_HEADING_PATTERN = /^#{1,6}\s+/;

export default function ResumePreview({
  tailoredResume,
  recruiterEmail,
  linkedinMessage,
  typographyScale,
}: ResumePreviewProps) {
  const [copiedLinkedin, setCopiedLinkedin] = useState(false);
  const wordCount = countWords(tailoredResume);

  async function copyLinkedinMessage() {
    if (!linkedinMessage) return;
    await navigator.clipboard.writeText(linkedinMessage);
    setCopiedLinkedin(true);
    window.setTimeout(() => setCopiedLinkedin(false), 1500);
  }

  return (
    <section className="space-y-4">
      <div>
        <h2 className="text-lg font-semibold">Result</h2>
        <p className="text-sm text-slate-600">Review before exporting.</p>
      </div>

      <div className="rounded-md border border-slate-200 bg-white p-4">
        <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
          <h3 className="text-sm font-semibold uppercase tracking-wide text-slate-500">
            Tailored Resume
          </h3>
          <span className="text-xs font-medium text-slate-500">{wordCount} words</span>
        </div>
        {tailoredResume ? (
          <ResumeDocument text={tailoredResume} typographyScale={typographyScale} />
        ) : (
          <p className="text-sm text-slate-500">Generated resume will appear here.</p>
        )}
      </div>

      {(recruiterEmail || linkedinMessage) && (
        <div className="grid gap-4 md:grid-cols-2">
          <div className="rounded-md border border-slate-200 bg-white p-4">
            <h3 className="mb-2 text-sm font-semibold uppercase tracking-wide text-slate-500">
              Email
            </h3>
            <pre className="whitespace-pre-wrap text-sm leading-6">{recruiterEmail}</pre>
          </div>
          <div className="rounded-md border border-slate-200 bg-white p-4">
            <div className="mb-2 flex items-center justify-between gap-3">
              <h3 className="text-sm font-semibold uppercase tracking-wide text-slate-500">
                LinkedIn Message
              </h3>
              {linkedinMessage && (
                <button
                  className="rounded border border-slate-300 px-2 py-1 text-xs font-medium text-slate-700 hover:bg-slate-50"
                  onClick={copyLinkedinMessage}
                  type="button"
                >
                  {copiedLinkedin ? "Copied" : "Copy"}
                </button>
              )}
            </div>
            <pre className="whitespace-pre-wrap text-sm leading-6">{linkedinMessage}</pre>
          </div>
        </div>
      )}
    </section>
  );
}

function ResumeDocument({ text, typographyScale }: { text: string; typographyScale: number }) {
  const lines = text
    .split("\n")
    .map((line) => cleanMarkdownLine(line.trim()))
    .filter((line) => !DIVIDER_PATTERN.test(line))
    .filter(Boolean);
  let inSkills = false;
  let pendingSkills: string[] = [];
  const content: ReactNode[] = [];
  const fontSize = 13 + typographyScale;
  const lineHeight = 1.54 + typographyScale * 0.08;
  const sectionMarginTop = 16 + typographyScale * 4;
  const sectionMarginBottom = 8 + typographyScale * 1.5;
  const paragraphMarginBottom = 4 + typographyScale * 0.8;
  const bulletMarginBottom = 2 + typographyScale * 0.5;
  const skillsMarginBottom = 8 + typographyScale;

  function flushSkills(key: string) {
    if (!pendingSkills.length) return;
    content.push(
      <div
        key={`skills-${key}`}
        className="mb-2 flex flex-wrap gap-x-2.5 gap-y-1.5"
        style={{ marginBottom: `${skillsMarginBottom}px` }}
      >
        {pendingSkills.map((skill, skillIndex) => (
          <span
            key={`${skill}-${skillIndex}`}
            className="rounded border border-slate-300 bg-slate-100 px-2 py-0.5 text-xs font-medium text-slate-700"
          >
            {skill}
          </span>
        ))}
      </div>,
    );
    pendingSkills = [];
  }

  lines.forEach((line, index) => {
    const normalized = line.replace(/:$/, "").toUpperCase();
    const isHeading = SECTION_HEADINGS.has(normalized);
    if (isHeading) {
      flushSkills(`before-heading-${index}`);
      inSkills = normalized === "SKILLS" || normalized === "TECHNICAL SKILLS";
      content.push(
        <h4
          key={`${line}-${index}`}
          className="mb-2 mt-4 border-b border-slate-300 pb-1 text-xs font-bold uppercase tracking-wide first:mt-0"
          style={{
            color: ACCENT_COLOR,
            marginBottom: `${sectionMarginBottom}px`,
            marginTop: index === 0 ? 0 : `${sectionMarginTop}px`,
          }}
        >
          {normalized}
        </h4>,
      );
      return;
    }

    if (inSkills) {
      const skills = splitSkills(line);
      if (skills.length) {
        pendingSkills = pendingSkills.concat(skills);
        return;
      }
      flushSkills(`empty-skills-${index}`);
    }

    flushSkills(`line-${index}`);

    if (index <= 1 && isContactLine(line)) {
      content.push(<ContactLine key={`${line}-${index}`} line={line} />);
      return;
    }

    if (/^[-•*]\s+/.test(line)) {
      content.push(
        <p
          key={`${line}-${index}`}
          className="ml-4 list-item text-slate-700"
          style={{ marginBottom: `${bulletMarginBottom}px` }}
        >
          {line.replace(/^[-•*]\s+/, "")}
        </p>,
      );
      return;
    }

    if (index === 0) {
      content.push(
        <p
          key={`${line}-${index}`}
          className="text-center text-xl font-bold text-slate-950"
          style={{ marginBottom: `${paragraphMarginBottom}px` }}
        >
          {line}
        </p>,
      );
      return;
    }

    const meta = splitMetaLine(line);
    if (meta) {
      content.push(
        <p
          key={`${line}-${index}`}
          className="mb-1 grid grid-cols-[minmax(0,1fr)_auto] items-baseline gap-4"
          style={{ marginBottom: `${paragraphMarginBottom}px` }}
        >
          <strong className="min-w-0">{meta.left}</strong>
          <span className="whitespace-nowrap text-right font-normal text-slate-600">{meta.right}</span>
        </p>,
      );
      return;
    }

    content.push(
      <p
        key={`${line}-${index}`}
        className="mb-1 font-normal text-slate-900"
        style={{ marginBottom: `${paragraphMarginBottom}px` }}
      >
        {line}
      </p>,
    );
  });

  flushSkills("end");

  return (
    <div
      className="rounded-sm border border-slate-100 bg-white px-5 py-6 text-slate-900 shadow-sm"
      style={{ fontSize: `${fontSize}px`, lineHeight }}
    >
      {content}
    </div>
  );
}

function ContactLine({ line }: { line: string }) {
  const parts = line
    .split(/\s*(?:\||•|,|;)\s*/)
    .map((part) => part.trim())
    .filter(Boolean);

  return (
    <p className="mb-3 flex flex-wrap justify-center gap-x-3 gap-y-1 text-center text-xs font-bold text-slate-600">
      {(parts.length ? parts : [line]).map((part) => {
        const email = part.match(EMAIL_PATTERN)?.[0];
        if (email) {
          return (
            <span key={part}>
              <span style={{ color: ACCENT_COLOR }}>✉</span> {email}
            </span>
          );
        }

        const phone = part.match(PHONE_PATTERN)?.[0];
        if (phone && phone.replace(/\D/g, "").length >= 10) {
          return (
            <span key={part}>
              <span style={{ color: ACCENT_COLOR }}>☎</span> {normalizePhone(phone)}
            </span>
          );
        }

        return <span key={part}>{part}</span>;
      })}
    </p>
  );
}

function cleanMarkdownLine(line: string): string {
  let clean = line.replace(MARKDOWN_HEADING_PATTERN, "").trim();
  while (
    clean.length >= 4 &&
    ((clean.startsWith("**") && clean.endsWith("**")) ||
      (clean.startsWith("__") && clean.endsWith("__")))
  ) {
    clean = clean.slice(2, -2).trim();
  }
  while (
    clean.length >= 2 &&
    ((clean.startsWith("*") && clean.endsWith("*")) ||
      (clean.startsWith("_") && clean.endsWith("_")))
  ) {
    clean = clean.slice(1, -1).trim();
  }
  return clean.replaceAll("**", "").replaceAll("__", "");
}

function isContactLine(line: string): boolean {
  const phone = line.match(PHONE_PATTERN)?.[0];
  return EMAIL_PATTERN.test(line) || Boolean(phone && phone.replace(/\D/g, "").length >= 10);
}

function normalizePhone(value: string): string {
  const digits = value.replace(/\D/g, "");
  if (digits.length === 10) return `+91 ${digits.slice(0, 5)} ${digits.slice(5)}`;
  if (digits.length === 12 && digits.startsWith("91")) {
    return `+91 ${digits.slice(2, 7)} ${digits.slice(7)}`;
  }
  return value.trim();
}

function splitMetaLine(line: string): { left: string; right: string } | null {
  const lineMatch = line.match(DATE_PATTERN);
  if (lineMatch?.index !== undefined) {
    const left = cleanMetaLeft(line.slice(0, lineMatch.index));
    if (left) return { left, right: lineMatch[0].trim() };
  }

  const pieces = line.split(/\s+\|\s+|\s+•\s+/).map((piece) => piece.trim()).filter(Boolean);
  if (pieces.length >= 2) {
    const datePieceIndex = pieces.findLastIndex((piece) => DATE_PATTERN.test(piece));
    if (datePieceIndex >= 0) {
      const dateMatch = pieces[datePieceIndex].match(DATE_PATTERN);
      if (!dateMatch) return null;

      const leftPieces = pieces
        .map((piece, pieceIndex) =>
          pieceIndex === datePieceIndex ? cleanMetaLeft(piece.slice(0, dateMatch.index)) : piece,
        )
        .filter(Boolean);
      const left = cleanMetaLeft(leftPieces.join(" | "));
      if (left) return { left, right: dateMatch[0].trim() };
    }
  }

  return null;
}

function cleanMetaLeft(value: string): string {
  return value.replace(/[-–—|•,\s]+$/, "").trim();
}

function splitSkills(line: string): string[] {
  const clean = line.replace(/^[-•*]\s+/, "").split(":").pop() || "";
  return clean
    .replaceAll("|", ",")
    .split(",")
    .map((skill) => skill.trim())
    .filter(Boolean);
}

function countWords(text: string): number {
  return text.trim().match(/[A-Za-z0-9]+(?:[-'][A-Za-z0-9]+)*/g)?.length ?? 0;
}
