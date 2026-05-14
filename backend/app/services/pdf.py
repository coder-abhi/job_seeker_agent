from html import escape
import os
import re
import sys

if sys.platform == "darwin":
    homebrew_libs = "/opt/homebrew/lib:/usr/local/lib"
    existing_path = os.environ.get("DYLD_FALLBACK_LIBRARY_PATH")
    os.environ["DYLD_FALLBACK_LIBRARY_PATH"] = (
        f"{existing_path}:{homebrew_libs}" if existing_path else homebrew_libs
    )

from weasyprint import HTML


DEFAULT_ACCENT_COLOR = "#b91c1c"

SECTION_HEADINGS = {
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
}

DATE_PATTERN = re.compile(
    r"((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}"
    r"|(?:19|20)\d{2}|Present|Current|Ongoing)"
    r"(?:\s*(?:-|–|—|to)\s*"
    r"((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}"
    r"|(?:19|20)\d{2}|Present|Current|Ongoing))?$",
    re.IGNORECASE,
)
EMAIL_PATTERN = re.compile(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}")
PHONE_PATTERN = re.compile(r"(?<!\w)(?:\+?91[-\s]?)?(?:\(?\d{3,5}\)?[-\s]?){2,4}\d{3,5}(?!\w)")
HEX_COLOR_PATTERN = re.compile(r"^#[0-9a-fA-F]{6}$")
DIVIDER_PATTERN = re.compile(r"^\s*[-_*]{3,}\s*$")
MARKDOWN_HEADING_PATTERN = re.compile(r"^#{1,6}\s+")


def is_heading(line: str) -> bool:
    normalized = clean_markdown_line(line).rstrip(":")
    return normalized.upper() in SECTION_HEADINGS


def is_skills_heading(line: str) -> bool:
    return clean_markdown_line(line).rstrip(":").upper() in {"SKILLS", "TECHNICAL SKILLS"}


def clean_markdown_line(line: str) -> str:
    clean = MARKDOWN_HEADING_PATTERN.sub("", line.strip())
    clean = clean.strip()
    while len(clean) >= 4 and (
        (clean.startswith("**") and clean.endswith("**"))
        or (clean.startswith("__") and clean.endswith("__"))
    ):
        clean = clean[2:-2].strip()
    while len(clean) >= 2 and (
        (clean.startswith("*") and clean.endswith("*"))
        or (clean.startswith("_") and clean.endswith("_"))
    ):
        clean = clean[1:-1].strip()
    return clean.replace("**", "").replace("__", "")


def split_skills(line: str) -> list[str]:
    clean = line.lstrip("-•* ").strip()
    if ":" in clean:
        clean = clean.split(":", 1)[1].strip()
    return [skill.strip() for skill in clean.replace("|", ",").split(",") if skill.strip()]


def sanitize_accent_color(color: str) -> str:
    return color if HEX_COLOR_PATTERN.match(color) else DEFAULT_ACCENT_COLOR


def is_contact_line(line: str) -> bool:
    phone = PHONE_PATTERN.search(line)
    has_phone = bool(phone and len(re.sub(r"\D", "", phone.group(0))) >= 10)
    return bool(EMAIL_PATTERN.search(line) or has_phone)


def normalize_phone(value: str) -> str:
    digits = re.sub(r"\D", "", value)
    if len(digits) == 10:
        return f"+91 {digits[:5]} {digits[5:]}"
    if len(digits) == 12 and digits.startswith("91"):
        return f"+91 {digits[2:7]} {digits[7:]}"
    return value.strip()


def contact_to_html(line: str) -> str:
    separators = r"\s*(?:\||•|,|;)\s*"
    items = [item.strip() for item in re.split(separators, line) if item.strip()]
    if not items:
        items = [line]

    contact_items = []
    for item in items:
        email = EMAIL_PATTERN.search(item)
        if email:
            contact_items.append(f"<span><span class=\"contact-icon\">✉</span>{escape(email.group(0))}</span>")
            continue

        phone = PHONE_PATTERN.search(item)
        if phone and len(re.sub(r"\D", "", phone.group(0))) >= 10:
            contact_items.append(
                f"<span><span class=\"contact-icon\">☎</span>{escape(normalize_phone(phone.group(0)))}</span>"
            )
            continue

        contact_items.append(f"<span>{escape(item)}</span>")

    return f"<p class=\"contact\">{' '.join(contact_items)}</p>"


def split_meta_line(line: str, in_education: bool) -> tuple[str, str] | None:
    pieces = [piece.strip() for piece in re.split(r"\s+\|\s+|\s+•\s+", line) if piece.strip()]
    if len(pieces) >= 2:
        left = pieces[0]
        right = " | ".join(pieces[1:]) if in_education else pieces[-1]
        if in_education or DATE_PATTERN.search(right):
            return left, right

    match = DATE_PATTERN.search(line)
    if not match:
        return None

    right = match.group(0).strip()
    left = line[: match.start()].strip(" -–—|•")
    if left:
        return left, right
    return None


def resume_to_html(tailored_resume: str, accent_color: str = DEFAULT_ACCENT_COLOR) -> str:
    accent_color = sanitize_accent_color(accent_color)
    parts = []
    in_list = False
    in_skills = False
    current_heading = ""

    def close_list() -> None:
        nonlocal in_list
        if in_list:
            parts.append("</ul>")
            in_list = False

    for block in tailored_resume.split("\n"):
        raw_line = block.strip()
        if DIVIDER_PATTERN.match(raw_line):
            close_list()
            continue

        line = clean_markdown_line(raw_line)
        if not line:
            close_list()
            continue

        if is_heading(line):
            close_list()
            current_heading = line.strip().rstrip(":").upper()
            in_skills = is_skills_heading(line)
            parts.append(f"<h2>{escape(current_heading)}</h2>")
            continue

        if in_skills:
            skills = split_skills(line)
            if skills:
                skill_html = "".join(f"<span>{escape(skill)}</span>" for skill in skills)
                parts.append(f"<div class=\"skills\">{skill_html}</div>")
                continue

        if len(parts) <= 2 and is_contact_line(line):
            close_list()
            parts.append(contact_to_html(line))
            continue

        if line.startswith(("-", "•", "*")):
            if not in_list:
                parts.append("<ul>")
                in_list = True
            parts.append(f"<li>{escape(line.lstrip('-•* ').strip())}</li>")
        else:
            close_list()
            if not parts:
                parts.append(f"<p class=\"headline\">{escape(line)}</p>")
                continue

            meta = split_meta_line(line, current_heading == "EDUCATION")
            if meta:
                left, right = meta
                parts.append(
                    "<p class=\"meta-row\">"
                    f"<strong>{escape(left)}</strong>"
                    f"<span>{escape(right)}</span>"
                    "</p>"
                )
                continue

            parts.append(f"<p class=\"body-line\">{escape(line)}</p>")

    close_list()

    body = "\n".join(parts)
    return f"""
<!doctype html>
<html>
  <head>
    <meta charset="utf-8">
    <style>
      @page {{ size: A4; margin: 0.42in 0.5in; }}
      body {{
        color: #1f2937;
        font-family: Arial, Helvetica, sans-serif;
        font-size: 9.1pt;
        line-height: 1.24;
      }}
      .headline {{
        color: #0f172a;
        font-size: 15.5pt;
        font-weight: 700;
        letter-spacing: 0;
        margin: 0 0 2px;
        text-align: center;
      }}
      .contact {{
        color: #334155;
        display: flex;
        flex-wrap: wrap;
        font-size: 8.8pt;
        font-weight: 700;
        gap: 3px 12px;
        justify-content: center;
        margin: 0 0 8px;
        text-align: center;
      }}
      .contact-icon {{
        color: {accent_color};
        font-size: 8.4pt;
        margin-right: 3px;
      }}
      h2 {{
        border-bottom: 1px solid #94a3b8;
        color: {accent_color};
        font-size: 9.5pt;
        font-weight: 700;
        letter-spacing: 0.5px;
        margin: 8px 0 4px;
        padding-bottom: 2px;
      }}
      p {{
        margin: 0 0 4px;
      }}
      .meta-row {{
        align-items: baseline;
        color: #111827;
        display: flex;
        gap: 12px;
        justify-content: space-between;
        margin: 5px 0 2px;
        width: 100%;
      }}
      .meta-row strong {{
        font-weight: 700;
      }}
      .meta-row span {{
        color: #334155;
        flex: 0 0 auto;
        font-weight: 400;
        text-align: right;
      }}
      .body-line {{
        color: #1f2937;
        font-weight: 400;
      }}
      ul {{
        margin: 0 0 4px 14px;
        padding: 0;
      }}
      li {{
        margin: 0 0 2px;
        padding-left: 2px;
      }}
      .skills {{
        display: flex;
        flex-wrap: wrap;
        gap: 5px 9px;
        margin: 0 0 5px;
      }}
      .skills span {{
        background: #eef2f7;
        border: 1px solid #cbd5e1;
        border-radius: 4px;
        color: #1e293b;
        display: inline-block;
        font-size: 8.6pt;
        padding: 1px 6px;
      }}
    </style>
  </head>
  <body>{body}</body>
</html>
""".strip()


def build_resume_pdf(tailored_resume: str, accent_color: str = DEFAULT_ACCENT_COLOR) -> bytes:
    html = resume_to_html(tailored_resume, accent_color)
    return HTML(string=html).write_pdf()
