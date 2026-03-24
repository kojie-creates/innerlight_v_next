#!/usr/bin/env python3
"""
InnerLight /client renderer for normalized client context.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import stat
import time
from datetime import date
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

THEMES = {
    "dark": {
        "PRIMARY": "#0D4F5C",
        "ACCENT": "#1A7A8A",
        "LIGHT": "#E8F4F7",
        "HIGHLIGHT": "#C8963E",
        "TEXT": "#2D2D2D",
        "SECONDARY": "#666666",
        "HEADER_STYLE": "bar",
        "FOOTER_STYLE": "bar",
        "SECTION_STYLE": "band",
        "TITLE_SIZE": 24,
        "SUBTITLE_SIZE": 14,
        "SECTION_SIZE": 16,
        "BODY_SIZE": 10.5,
        "META_SIZE": 9,
        "LEFT_MARGIN": 0.7,
        "RIGHT_MARGIN": 0.7,
    },
    "minimal": {
        "PRIMARY": "#2D2D2D",
        "ACCENT": "#666666",
        "LIGHT": "#F5F5F5",
        "HIGHLIGHT": "#C8963E",
        "TEXT": "#2D2D2D",
        "SECONDARY": "#666666",
        "HEADER_STYLE": "rule",
        "FOOTER_STYLE": "rule",
        "SECTION_STYLE": "spaced",
        "TITLE_SIZE": 22,
        "SUBTITLE_SIZE": 13,
        "SECTION_SIZE": 16,
        "BODY_SIZE": 10.5,
        "META_SIZE": 9,
        "LEFT_MARGIN": 0.75,
        "RIGHT_MARGIN": 0.75,
    },
    "classic": {
        "PRIMARY": "#1F3E46",
        "ACCENT": "#4F6B73",
        "LIGHT": "#EEF3F4",
        "HIGHLIGHT": "#B58A3A",
        "TEXT": "#2D2D2D",
        "SECONDARY": "#666666",
        "HEADER_STYLE": "rule-bold",
        "FOOTER_STYLE": "rule",
        "SECTION_STYLE": "boxed",
        "TITLE_SIZE": 24,
        "SUBTITLE_SIZE": 14,
        "SECTION_SIZE": 16,
        "BODY_SIZE": 10.5,
        "META_SIZE": 9,
        "LEFT_MARGIN": 0.75,
        "RIGHT_MARGIN": 0.75,
    },
}


def resolve_theme(theme_mode: str = "dark") -> dict:
    return THEMES.get((theme_mode or "dark").strip().lower(), THEMES["dark"])


def resolve_path(path_str: str | None) -> Path | None:
    if not path_str:
        return None
    return Path(path_str).expanduser().resolve()


def slugify(value: str) -> str:
    value = value.strip().lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    value = re.sub(r"-+", "-", value).strip("-")
    return value or "client"


def _handle_remove_readonly(func, path, exc_info):
    try:
        os.chmod(path, stat.S_IWRITE)
        func(path)
    except Exception:
        pass


def clear_folder(folder: Path) -> None:
    if not folder.exists():
        folder.mkdir(parents=True, exist_ok=True)
        return
    for item in folder.iterdir():
        try:
            if item.is_dir():
                shutil.rmtree(item, onexc=_handle_remove_readonly)
            else:
                item.unlink()
        except PermissionError:
            time.sleep(0.2)
            try:
                if item.is_dir():
                    shutil.rmtree(item, onexc=_handle_remove_readonly)
                else:
                    item.unlink()
            except Exception:
                pass


def load_json(path: Path) -> dict:
    path = path.expanduser().resolve()
    if not path.exists():
        raise FileNotFoundError(f"Profile JSON not found: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def load_text_if_present(path_str: str | None) -> str:
    path = resolve_path(path_str)
    if path is None or not path.exists():
        return ""
    return path.read_text(encoding="utf-8").strip()


def copy_prompts_dir(src_str: str | None, dst: Path) -> None:
    dst.mkdir(parents=True, exist_ok=True)
    src = resolve_path(src_str)
    if src is None or not src.exists() or not src.is_dir():
        return
    for item in src.iterdir():
        if not item.is_file():
            continue
        if item.suffix.lower() not in {".md", ".txt"}:
            continue
        shutil.copy2(item, dst / item.name)


def strip_duplicate_leading_h1(text: str, expected_title: str, aliases: list[str] | None = None) -> str:
    text = (text or "").strip()
    if not text:
        return ""
    lines = text.splitlines()
    if not lines:
        return text
    first = lines[0].strip()
    first_match = re.match(r"^#\s+(.*)$", first)
    if not first_match:
        return text
    found_title = re.sub(r"\s+", " ", first_match.group(1)).strip().lower()
    valid_titles = [expected_title, *(aliases or [])]
    valid_titles = [re.sub(r"\s+", " ", title).strip().lower() for title in valid_titles]
    if found_title not in valid_titles:
        return text
    remaining = lines[1:]
    while remaining and not remaining[0].strip():
        remaining.pop(0)
    return "\n".join(remaining).strip()


def _strip_inline_markdown(text: str) -> str:
    text = text.replace("**", "")
    text = text.replace("__", "")
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"\[(.*?)\]\((.*?)\)", r"\1", text)
    return text.strip()


def normalize_markdown_body(text: str) -> str:
    lines = []
    for raw_line in (text or "").splitlines():
        line = raw_line.rstrip()
        stripped = line.strip()
        if not stripped:
            lines.append("")
            continue
        if re.match(r"^#{1,6}\s+", stripped):
            stripped = re.sub(r"^#{1,6}\s+", "", stripped)
        elif re.match(r"^[-*+]\s+", stripped):
            stripped = re.sub(r"^[-*+]\s+", "", stripped)
        elif re.match(r"^\d+[.)]\s+", stripped):
            stripped = re.sub(r"^\d+[.)]\s+", "", stripped)
        lines.append(_strip_inline_markdown(stripped))
    cleaned = "\n".join(lines)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def split_paragraphs(text: str) -> list[str]:
    text = normalize_markdown_body(text)
    if not text:
        return ["No content provided."]
    parts = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    return parts or [text]


def build_section_heading(heading: str, theme: dict, styles: dict[str, ParagraphStyle]) -> Paragraph:
    style_name = theme["SECTION_STYLE"]
    if style_name == "band":
        return Paragraph(
            f'<para backColor="{theme["ACCENT"]}"><font color="white">{heading}</font></para>',
            styles["section_band"],
        )
    if style_name == "boxed":
        return Paragraph(
            f'<para backColor="{theme["LIGHT"]}" borderColor="{theme["PRIMARY"]}" borderWidth="1" borderPadding="8">'
            f'<font color="{theme["PRIMARY"]}">{heading}</font></para>',
            styles["section_boxed"],
        )
    return Paragraph(
        f'<para spaceBefore="4" spaceAfter="4"><font color="{theme["PRIMARY"]}">{heading}</font></para>',
        styles["section_plain"],
    )


def build_pdf(pdf_path: Path, client_name: str, title_text: str, subtitle_text: str, sections: list[tuple[str, str]], theme_mode: str = "dark") -> None:
    theme = resolve_theme(theme_mode)
    styles = getSampleStyleSheet()

    primary = colors.HexColor(theme["PRIMARY"])
    accent = colors.HexColor(theme["ACCENT"])
    highlight = colors.HexColor(theme["HIGHLIGHT"])
    body_text = colors.HexColor(theme["TEXT"])
    secondary_text = colors.HexColor(theme["SECONDARY"])

    cover_title_style = ParagraphStyle("CoverTitle", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=theme["TITLE_SIZE"], leading=theme["TITLE_SIZE"] + 4, textColor=primary, spaceAfter=8, alignment=0)
    cover_subtitle_style = ParagraphStyle("CoverSubtitle", parent=styles["Normal"], fontName="Helvetica", fontSize=theme["SUBTITLE_SIZE"], leading=theme["SUBTITLE_SIZE"] + 4, textColor=secondary_text, spaceAfter=18)
    body_style = ParagraphStyle("Body", parent=styles["BodyText"], fontName="Helvetica", fontSize=theme["BODY_SIZE"], leading=14, textColor=body_text, spaceAfter=8)
    meta_style = ParagraphStyle("Meta", parent=styles["Normal"], fontName="Helvetica", fontSize=theme["META_SIZE"], leading=12, textColor=secondary_text, spaceAfter=6)
    section_band_style = ParagraphStyle("SectionBand", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=theme["SECTION_SIZE"], leading=theme["SECTION_SIZE"] + 2, textColor=colors.white, spaceAfter=0)
    section_boxed_style = ParagraphStyle("SectionBoxed", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=theme["SECTION_SIZE"], leading=theme["SECTION_SIZE"] + 2, textColor=primary, spaceAfter=0)
    section_plain_style = ParagraphStyle("SectionPlain", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=theme["SECTION_SIZE"], leading=theme["SECTION_SIZE"] + 2, textColor=primary, spaceAfter=0)
    style_map = {"section_band": section_band_style, "section_boxed": section_boxed_style, "section_plain": section_plain_style}

    story = [
        Spacer(1, 0.2 * inch),
        Paragraph(title_text, cover_title_style),
        Paragraph(subtitle_text, cover_subtitle_style),
        Paragraph(f"Prepared for {client_name}", meta_style),
        Paragraph(f"Generated on {date.today().isoformat()}", meta_style),
        Spacer(1, 0.18 * inch),
    ]

    for heading, content in sections:
        story.append(build_section_heading(heading, theme, style_map))
        story.append(Spacer(1, 0.07 * inch))
        for paragraph in split_paragraphs(content):
            story.append(Paragraph(paragraph, body_style))
        story.append(Spacer(1, 0.08 * inch))

    doc = SimpleDocTemplate(str(pdf_path), pagesize=LETTER, leftMargin=theme["LEFT_MARGIN"] * inch, rightMargin=theme["RIGHT_MARGIN"] * inch, topMargin=1.0 * inch, bottomMargin=0.75 * inch)

    def draw_header_footer(canvas, doc_obj):
        canvas.saveState()
        page_width, page_height = LETTER
        left_x = doc_obj.leftMargin
        right_x = page_width - doc_obj.rightMargin

        if theme["HEADER_STYLE"] == "bar":
            canvas.setFillColor(primary)
            canvas.rect(0, page_height - 0.55 * inch, page_width, 0.55 * inch, stroke=0, fill=1)
            canvas.setFillColor(colors.white)
            header_y = page_height - 0.34 * inch
            header_font = "Helvetica-Bold"
        elif theme["HEADER_STYLE"] == "rule-bold":
            canvas.setStrokeColor(primary)
            canvas.setLineWidth(1.5)
            canvas.line(left_x, page_height - 0.33 * inch, right_x, page_height - 0.33 * inch)
            canvas.setFillColor(primary)
            header_y = page_height - 0.28 * inch
            header_font = "Helvetica-Bold"
        else:
            canvas.setStrokeColor(accent)
            canvas.setLineWidth(0.8)
            canvas.line(left_x, page_height - 0.33 * inch, right_x, page_height - 0.33 * inch)
            canvas.setFillColor(primary)
            header_y = page_height - 0.28 * inch
            header_font = "Helvetica"

        canvas.setFont(header_font, 9)
        canvas.drawString(left_x, header_y, "INNERLIGHT")
        canvas.setFont("Helvetica", 9)
        right_text = client_name
        right_width = canvas.stringWidth(right_text, "Helvetica", 9)
        canvas.drawString(right_x - right_width, header_y, right_text)

        if theme["FOOTER_STYLE"] == "bar":
            canvas.setFillColor(primary)
            canvas.rect(0, 0, page_width, 0.45 * inch, stroke=0, fill=1)
            canvas.setFillColor(colors.white)
            footer_y = 0.17 * inch
        else:
            canvas.setStrokeColor(accent)
            canvas.setLineWidth(0.8)
            canvas.line(left_x, 0.42 * inch, right_x, 0.42 * inch)
            canvas.setFillColor(primary)
            footer_y = 0.18 * inch

        canvas.setFont("Helvetica", 8.5)
        canvas.drawString(left_x, footer_y, "Confidential · InnerLight")
        page_number = str(canvas.getPageNumber())
        page_width_text = canvas.stringWidth(page_number, "Helvetica", 8.5)
        canvas.drawString(right_x - page_width_text, footer_y, page_number)

        if canvas.getPageNumber() == 1 and theme_mode == "classic":
            canvas.setFillColor(highlight)
            canvas.circle(right_x, page_height - 0.78 * inch, 0.04 * inch, stroke=0, fill=1)

        canvas.restoreState()

    doc.build(story, onFirstPage=draw_header_footer, onLaterPages=draw_header_footer)


def build_profession_sections(profile: dict, staged_md: str) -> list[tuple[str, str]]:
    if staged_md:
        cleaned = strip_duplicate_leading_h1(staged_md, "InnerLight Profession Operating System", aliases=["Profession Operating System", "InnerLight Profession OS", "InnerLight"])
        return [("InnerLight Profession Operating System", cleaned)]
    return [
        ("Orientation", profile.get("summary") or "This InnerLight guide was generated from normalized client context."),
        ("Primary Use Case", profile.get("primary_use_case") or "Not provided."),
        ("Target Audience", profile.get("target_audience") or "Not provided."),
        ("Current Friction", profile.get("biggest_current_friction") or "Not provided."),
        ("Desired Outcome", profile.get("desired_outcome") or "Not provided."),
        ("Profile Context", profile.get("profile_context") or "Not provided."),
    ]


def build_reflection_sections(profile: dict, staged_md: str) -> list[tuple[str, str]]:
    if staged_md:
        cleaned = strip_duplicate_leading_h1(staged_md, "Reflection")
        return [("Reflection", cleaned)]
    return [
        ("Reflection", profile.get("reflection") or "This reflection captures the normalized signal available at build time."),
        ("Builder Notes", "The current /client renderer consumed normalized client context rather than legacy CSV intake."),
    ]


def write_default_prompts(profile: dict, prompts_dir: Path) -> None:
    prompts_dir.mkdir(parents=True, exist_ok=True)
    prompt_text = (
        f"Client: {profile.get('name', 'Client')}\n\n"
        f"Primary use case: {profile.get('primary_use_case', 'Not provided.')}\n\n"
        f"Target audience: {profile.get('target_audience', 'Not provided.')}\n\n"
        f"Current friction: {profile.get('biggest_current_friction', 'Not provided.')}\n\n"
        f"Desired outcome: {profile.get('desired_outcome', 'Not provided.')}\n"
    )
    (prompts_dir / "01_core_agent.md").write_text(prompt_text, encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Render InnerLight /client package from normalized context.")
    parser.add_argument("--slug", required=False, help="Normalized client slug")
    parser.add_argument("--profile-json", required=True, help="Path to normalized client context JSON")
    parser.add_argument("--out", required=True, help="Delivered output root, e.g. artifacts/delivered")
    parser.add_argument("--profession-md", required=False, help="Optional staged profession OS markdown")
    parser.add_argument("--reflection-md", required=False, help="Optional staged reflection markdown")
    parser.add_argument("--prompts-dir", required=False, help="Optional staged agent prompts directory")
    parser.add_argument("--theme-mode", required=False, default="dark", choices=["dark", "minimal", "classic"], help="Approved theme mode for PDF rendering")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    profile_json_path = resolve_path(args.profile_json)
    if profile_json_path is None:
        raise FileNotFoundError("Profile JSON path was not provided.")

    profile = load_json(profile_json_path)
    client_name = str(profile.get("name") or profile.get("client_name") or "Client").strip()
    slug = args.slug.strip() if args.slug else slugify(client_name)

    out_root = Path(args.out).expanduser().resolve()
    out_root.mkdir(parents=True, exist_ok=True)
    client_dir = out_root / slug
    clear_folder(client_dir)

    profession_md = load_text_if_present(args.profession_md)
    reflection_md = load_text_if_present(args.reflection_md)
    profession_sections = build_profession_sections(profile, profession_md)
    reflection_sections = build_reflection_sections(profile, reflection_md)

    build_pdf(client_dir / "profession_os.pdf", client_name=client_name, title_text="InnerLight", subtitle_text="Profession Operating System", sections=profession_sections, theme_mode=args.theme_mode)
    build_pdf(client_dir / "reflection.pdf", client_name=client_name, title_text="Reflection", subtitle_text="InnerLight reflection delivery", sections=reflection_sections, theme_mode=args.theme_mode)

    prompts_dir = client_dir / "agent_prompts"
    copy_prompts_dir(args.prompts_dir, prompts_dir)
    if not any(prompts_dir.iterdir()):
        write_default_prompts(profile, prompts_dir)


if __name__ == "__main__":
    main()
