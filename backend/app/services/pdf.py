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
TYPOGRAPHY_PRESETS = {
    "roomy": {
        "body_font": 9.35,
        "line_height": 1.28,
        "headline_font": 16.0,
        "contact_font": 9.0,
        "contact_icon_font": 8.5,
        "heading_font": 9.7,
        "skill_font": 8.8,
        "page_margin_y": 0.46,
        "page_margin_x": 0.52,
        "heading_margin_top": 9,
        "paragraph_margin": 4.4,
        "list_margin": 4.2,
        "li_margin": 2.2,
    },
    "standard": {
        "body_font": 9.1,
        "line_height": 1.24,
        "headline_font": 15.5,
        "contact_font": 8.8,
        "contact_icon_font": 8.4,
        "heading_font": 9.5,
        "skill_font": 8.6,
        "page_margin_y": 0.42,
        "page_margin_x": 0.5,
        "heading_margin_top": 8,
        "paragraph_margin": 4,
        "list_margin": 4,
        "li_margin": 2,
    },
    "compact": {
        "body_font": 8.72,
        "line_height": 1.18,
        "headline_font": 14.8,
        "contact_font": 8.45,
        "contact_icon_font": 8.15,
        "heading_font": 9.05,
        "skill_font": 8.25,
        "page_margin_y": 0.36,
        "page_margin_x": 0.46,
        "heading_margin_top": 6,
        "paragraph_margin": 3,
        "list_margin": 3,
        "li_margin": 1.4,
    },
}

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

DATE_VALUE_PATTERN = (
    r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}"
    r"|(?:19|20)\d{2}|Present|Current|Ongoing"
)
DATE_PATTERN = re.compile(
    rf"(?:{DATE_VALUE_PATTERN})(?:\s*(?:-|–|—|to)\s*(?:{DATE_VALUE_PATTERN}))?\s*$",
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


def clamp_typography_scale(scale: int) -> int:
    return max(-2, min(3, scale))


def scale_preset(preset: dict[str, float], typography_scale: int) -> dict[str, float]:
    typography_scale = clamp_typography_scale(typography_scale)
    font_multiplier = 1 + (typography_scale * 0.055)
    line_height_delta = typography_scale * 0.035
    scaled = preset.copy()
    for key in (
        "body_font",
        "headline_font",
        "contact_font",
        "contact_icon_font",
        "heading_font",
        "skill_font",
    ):
        scaled[key] = round(preset[key] * font_multiplier, 3)
    scaled["line_height"] = round(preset["line_height"] + line_height_delta, 3)
    scaled["heading_margin_top"] = round(max(3, preset["heading_margin_top"] + typography_scale * 1.7), 3)
    scaled["paragraph_margin"] = round(max(1.5, preset["paragraph_margin"] + typography_scale * 0.75), 3)
    scaled["list_margin"] = round(max(1.5, preset["list_margin"] + typography_scale * 0.7), 3)
    scaled["li_margin"] = round(max(0.8, preset["li_margin"] + typography_scale * 0.45), 3)
    scaled["contact_margin_bottom"] = round(max(4, 8 + typography_scale * 1.1), 3)
    scaled["meta_margin_top"] = round(max(3, 5 + typography_scale * 0.9), 3)
    scaled["meta_margin_bottom"] = round(max(1, 2 + typography_scale * 0.45), 3)
    scaled["skills_margin_bottom"] = round(max(3, 5 + typography_scale * 0.7), 3)
    scaled["skill_margin_bottom"] = round(max(3, 5 + typography_scale * 0.45), 3)
    return scaled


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


def clean_meta_left(value: str) -> str:
    return value.rstrip(" -–—|•,").strip()


def split_meta_line(line: str) -> tuple[str, str] | None:
    match = DATE_PATTERN.search(line)
    if match:
        right = match.group(0).strip()
        left = clean_meta_left(line[: match.start()])
        if left:
            return left, right

    pieces = [piece.strip() for piece in re.split(r"\s+\|\s+|\s+•\s+", line) if piece.strip()]
    if len(pieces) >= 2:
        for date_piece_index in range(len(pieces) - 1, -1, -1):
            date_match = DATE_PATTERN.search(pieces[date_piece_index])
            if not date_match:
                continue

            left_pieces = pieces.copy()
            left_pieces[date_piece_index] = clean_meta_left(pieces[date_piece_index][: date_match.start()])
            left = clean_meta_left(" | ".join(piece for piece in left_pieces if piece))
            if left:
                return left, date_match.group(0).strip()

    return None


def choose_typography_preset(tailored_resume: str) -> str:
    cleaned_lines = [
        clean_markdown_line(line.strip())
        for line in tailored_resume.splitlines()
        if clean_markdown_line(line.strip()) and not DIVIDER_PATTERN.match(line.strip())
    ]
    char_count = sum(len(line) for line in cleaned_lines)
    bullet_count = sum(1 for line in cleaned_lines if line.startswith(("-", "•", "*")))
    volume_score = char_count + (len(cleaned_lines) * 24) + (bullet_count * 28)

    if volume_score < 2700:
        return "roomy"
    if volume_score > 4700 or len(cleaned_lines) > 62:
        return "compact"
    return "standard"


def resume_to_html(
    tailored_resume: str,
    accent_color: str = DEFAULT_ACCENT_COLOR,
    typography: str | None = None,
    typography_scale: int = 0,
) -> str:
    accent_color = sanitize_accent_color(accent_color)
    preset = scale_preset(
        TYPOGRAPHY_PRESETS[typography or choose_typography_preset(tailored_resume)],
        typography_scale,
    )
    parts = []
    in_list = False
    in_skills = False
    in_skills_block = False

    def close_list() -> None:
        nonlocal in_list
        if in_list:
            parts.append("</ul>")
            in_list = False

    def close_skills() -> None:
        nonlocal in_skills_block
        if in_skills_block:
            parts.append("</div>")
            in_skills_block = False

    for block in tailored_resume.split("\n"):
        raw_line = block.strip()
        if DIVIDER_PATTERN.match(raw_line):
            close_list()
            close_skills()
            continue

        line = clean_markdown_line(raw_line)
        if not line:
            close_list()
            close_skills()
            continue

        if is_heading(line):
            close_list()
            close_skills()
            in_skills = is_skills_heading(line)
            parts.append(f"<h2>{escape(line.strip().rstrip(':').upper())}</h2>")
            continue

        if in_skills:
            skills = split_skills(line)
            if skills:
                if not in_skills_block:
                    parts.append("<div class=\"skills\">")
                    in_skills_block = True
                parts.extend(f"<span>{escape(skill)}</span>" for skill in skills)
                continue
            close_skills()

        close_skills()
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

            meta = split_meta_line(line)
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
    close_skills()

    body = "\n".join(parts)
    return f"""
<!doctype html>
<html>
  <head>
    <meta charset="utf-8">
    <style>
      @page {{ size: A4; margin: {preset["page_margin_y"]}in {preset["page_margin_x"]}in; }}
      body {{
        color: #1f2937;
        font-family: Arial, Helvetica, sans-serif;
        font-size: {preset["body_font"]}pt;
        line-height: {preset["line_height"]};
      }}
      .headline {{
        color: #0f172a;
        font-size: {preset["headline_font"]}pt;
        font-weight: 700;
        letter-spacing: 0;
        margin: 0 0 2px;
        text-align: center;
      }}
      .contact {{
        color: #334155;
        display: flex;
        flex-wrap: wrap;
        font-size: {preset["contact_font"]}pt;
        font-weight: 700;
        gap: 3px 12px;
        justify-content: center;
        margin: 0 0 {preset["contact_margin_bottom"]}px;
        text-align: center;
      }}
      .contact-icon {{
        color: {accent_color};
        font-size: {preset["contact_icon_font"]}pt;
        margin-right: 3px;
      }}
      h2 {{
        border-bottom: 1px solid #94a3b8;
        color: {accent_color};
        font-size: {preset["heading_font"]}pt;
        font-weight: 700;
        letter-spacing: 0.5px;
        margin: {preset["heading_margin_top"]}px 0 {preset["paragraph_margin"]}px;
        padding-bottom: 2px;
      }}
      p {{
        margin: 0 0 {preset["paragraph_margin"]}px;
      }}
      .meta-row {{
        align-items: baseline;
        color: #111827;
        display: grid;
        grid-template-columns: minmax(0, 1fr) auto;
        gap: 12px;
        margin: {preset["meta_margin_top"]}px 0 {preset["meta_margin_bottom"]}px;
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
        white-space: nowrap;
      }}
      .body-line {{
        color: #1f2937;
        font-weight: 400;
      }}
      ul {{
        margin: 0 0 {preset["list_margin"]}px 14px;
        padding: 0;
      }}
      li {{
        margin: 0 0 {preset["li_margin"]}px;
        padding-left: 2px;
      }}
      .skills {{
        display: block;
        margin: 0 0 {preset["skills_margin_bottom"]}px;
      }}
      .skills span {{
        background: #eef2f7;
        border: 1px solid #cbd5e1;
        border-radius: 4px;
        color: #1e293b;
        display: inline-block;
        font-size: {preset["skill_font"]}pt;
        margin: 0 9px {preset["skill_margin_bottom"]}px 0;
        padding: 1px 6px;
      }}
    </style>
  </head>
  <body>{body}</body>
</html>
""".strip()


def build_resume_pdf(
    tailored_resume: str,
    accent_color: str = DEFAULT_ACCENT_COLOR,
    typography_scale: int = 0,
) -> bytes:
    typography_scale = clamp_typography_scale(typography_scale)
    typography = choose_typography_preset(tailored_resume)
    html = resume_to_html(tailored_resume, accent_color, typography, typography_scale)
    document = HTML(string=html).render()
    if typography_scale == 0 and len(document.pages) > 1 and typography != "compact":
        html = resume_to_html(tailored_resume, accent_color, "compact", typography_scale)
        document = HTML(string=html).render()
    return document.write_pdf()
