"""
PDF Report Generator Service for VeriCite.

Generates publication-quality, paginated Academic Citation & Source Verification
audit reports using PyMuPDF.

Supports two export modes:
1. "summary" (Default):
   - First page scorecard, metadata, and status distribution.
   - Highlights notable/uncertain citations (up to 10 flagged items).
   - Clear disclosure stating total citations, summary limitation, omitted count,
     and instructions on how to access the full audit trail.
   - Focuses on claim, verdict, primary reason, and source link (no long abstract clutter).
2. "full":
   - Complete audit trail of ALL citations (no omission).
   - High-density compact structured audit table.
   - Smart multi-line text wrapping without arbitrary character truncation.
   - Repeating table headers across page breaks.
   - Page numbering (Trang X / Y) on every page.

Display requirements:
- Displays only the first author (primaryAuthor / displayAuthor / authors[0]),
  consistent with the citation detail in the application UI.
- Preserves full Vietnamese diacritics via TrueType Unicode fonts.
- Content-aware line wrapping (no text collisions, no clipping, no overflow).
"""

import os
from typing import List, Optional
import unicodedata
import pymupdf

from backend.app.schemas.api_response import AnalysisReportResponse, CitationResponse

_ASSETS_FONT_DIR = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "assets", "fonts"
)

# Candidate TrueType fonts with full Unicode / Vietnamese diacritic / Czech glyph support.
# Bundled open-source DejaVu Sans fonts take highest priority for cross-platform determinism.
_REGULAR_FONTS = [
    os.path.join(_ASSETS_FONT_DIR, "DejaVuSans.ttf"),
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "C:/Windows/Fonts/arial.ttf",
    "C:/Windows/Fonts/segoeui.ttf",
    "C:/Windows/Fonts/tahoma.ttf",
]
_BOLD_FONTS = [
    os.path.join(_ASSETS_FONT_DIR, "DejaVuSans-Bold.ttf"),
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
    "C:/Windows/Fonts/segoeuib.ttf",
    "C:/Windows/Fonts/tahomabd.ttf",
]
_ITALIC_FONTS = [
    os.path.join(_ASSETS_FONT_DIR, "DejaVuSans-Oblique.ttf"),
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf",
    "C:/Windows/Fonts/ariali.ttf",
    "C:/Windows/Fonts/segoeuii.ttf",
    "C:/Windows/Fonts/tahomai.ttf",
]


def _find_font(candidates: List[str]) -> Optional[str]:
    for p in candidates:
        if os.path.exists(p):
            return p
    return None


def _format_first_author(cit: CitationResponse) -> str:
    """Extract and format only the first / primary author."""
    candidate = cit.displayAuthor or cit.primaryAuthor
    if candidate and candidate.strip() and candidate.strip() != "Unknown Author":
        val = candidate.strip()
        if val.endswith(" et al."):
            val = val[:-7].strip()
        return val
    if cit.authors:
        for a in cit.authors:
            clean_a = (a or "").strip()
            if clean_a:
                if clean_a.endswith(" et al."):
                    clean_a = clean_a[:-7].strip()
                return clean_a
    return "Unknown Author"


def _wrap_text_lines(
    text: str,
    font: pymupdf.Font,
    fontsize: float,
    max_width: float,
) -> List[str]:
    """
    Wrap text cleanly to fit within max_width points using true font metrics.
    Handles abnormally long tokens (e.g. long URLs/DOIs) without overflow.
    """
    if not text:
        return []
    lines: List[str] = []
    for raw_para in text.splitlines():
        para = raw_para.strip()
        if not para:
            continue
        words = para.split()
        if not words:
            continue
        curr = ""
        for word in words:
            # Check if a single token exceeds max_width (e.g. huge DOI or URL)
            if font.text_length(word, fontsize=fontsize) > max_width:
                if curr:
                    lines.append(curr)
                    curr = ""
                # Break long token into sub-chunks
                chunk = ""
                for ch in word:
                    if font.text_length(chunk + ch, fontsize=fontsize) <= max_width:
                        chunk += ch
                    else:
                        if chunk:
                            lines.append(chunk)
                        chunk = ch
                if chunk:
                    curr = chunk
                continue

            candidate = f"{curr} {word}" if curr else word
            if font.text_length(candidate, fontsize=fontsize) <= max_width:
                curr = candidate
            else:
                if curr:
                    lines.append(curr)
                curr = word
        if curr:
            lines.append(curr)
    return lines


def generate_report_pdf(
    report: AnalysisReportResponse,
    mode: str = "summary",
) -> bytes:
    """
    Generate a complete, professionally formatted PDF verification report.

    Args:
        report: The AnalysisReportResponse data object.
        mode: "summary" (default, executive overview + up to 10 flagged items)
              or "full" (dense structured audit table of ALL citations).

    Returns:
        bytes: Raw PDF file bytes ready for download or streaming.
    """
    normalized_mode = "full" if (mode or "").strip().lower() == "full" else "summary"
    doc = pymupdf.open()

    regular_font_file = _find_font(_REGULAR_FONTS)
    bold_font_file = _find_font(_BOLD_FONTS)
    italic_font_file = _find_font(_ITALIC_FONTS)

    if not regular_font_file:
        raise RuntimeError(
            "Không tìm thấy font TrueType Unicode hỗ trợ tiếng Việt và ký tự quốc tế. "
            "Vui lòng đảm bảo các font DejaVuSans (.ttf) tồn tại trong 'backend/app/assets/fonts/' "
            "hoặc cài đặt gói 'fonts-dejavu-core' trên hệ thống."
        )

    # Use regular font as fallback for bold/italic if not found, preserving Unicode
    if not bold_font_file:
        bold_font_file = regular_font_file
    if not italic_font_file:
        italic_font_file = regular_font_file

    # Initialize PyMuPDF Font objects for deterministic metric measurements
    meas_reg = pymupdf.Font(fontfile=regular_font_file)
    meas_bold = pymupdf.Font(fontfile=bold_font_file)
    meas_it = pymupdf.Font(fontfile=italic_font_file)

    # ── Color Palette ────────────────────────────────────────────────────────
    COLOR_PRIMARY = (0.09, 0.12, 0.18)       # Slate 900
    COLOR_SECONDARY = (0.28, 0.35, 0.45)     # Slate 600
    COLOR_MUTED = (0.50, 0.55, 0.62)         # Slate 500
    COLOR_BORDER = (0.85, 0.88, 0.92)        # Slate 200
    COLOR_CARD_BG = (0.97, 0.98, 0.99)       # Slate 50
    COLOR_CARD_ALT = (0.94, 0.96, 0.98)      # Slate 100/Row alt
    COLOR_BRAND = (0.25, 0.35, 0.92)         # Indigo 600
    COLOR_BRAND_LIGHT = (0.93, 0.95, 1.0)    # Indigo 50
    COLOR_WHITE = (1.0, 1.0, 1.0)

    # Status colors: (text_color, bg_color, border_color)
    STATUS_PALETTE = {
        "VERIFIED": ((0.05, 0.55, 0.28), (0.93, 0.98, 0.95), (0.65, 0.88, 0.75)),
        "SUSPICIOUS": ((0.80, 0.48, 0.05), (1.00, 0.98, 0.92), (0.95, 0.82, 0.55)),
        "HALLUCINATED": ((0.82, 0.15, 0.18), (1.00, 0.93, 0.94), (0.96, 0.65, 0.70)),
        "METADATA_MISMATCH": ((0.75, 0.40, 0.10), (1.00, 0.96, 0.92), (0.95, 0.78, 0.60)),
        "UNVERIFIABLE": ((0.40, 0.45, 0.55), (0.95, 0.96, 0.98), (0.82, 0.85, 0.90)),
        "UNVERIFIED": ((0.40, 0.45, 0.55), (0.95, 0.96, 0.98), (0.82, 0.85, 0.90)),
    }

    PAGE_WIDTH = 595.28    # A4
    PAGE_HEIGHT = 841.89   # A4
    MARGIN_LEFT = 36.0
    MARGIN_RIGHT = 559.28
    CONTENT_WIDTH = MARGIN_RIGHT - MARGIN_LEFT  # 523.28 pt
    FOOTER_TOP = 808.0

    current_page = None
    y = 0.0

    def clean_str(s: Optional[str]) -> str:
        """Sanitize text for PDF font rendering, preserving Unicode diacritics."""
        if not s:
            return ""
        return unicodedata.normalize("NFC", s).strip()

    def add_page():
        nonlocal current_page, y
        current_page = doc.new_page(width=PAGE_WIDTH, height=PAGE_HEIGHT)
        current_page.insert_font(fontname="u-reg", fontfile=regular_font_file)
        current_page.insert_font(fontname="u-bold", fontfile=bold_font_file)
        current_page.insert_font(fontname="u-it", fontfile=italic_font_file)
        y = 32.0
        return current_page

    FN_REG = "u-reg"
    FN_BOLD = "u-bold"
    FN_IT = "u-it"
    FN_MONO = "courier"

    def draw_cover_header():
        """Draw top brand bar, document metadata, and mode tag on page 1."""
        nonlocal y

        # Top brand stripe
        shape = current_page.new_shape()
        shape.draw_rect(pymupdf.Rect(MARGIN_LEFT, y, MARGIN_RIGHT, y + 3.5))
        shape.finish(fill=COLOR_BRAND)
        shape.commit()
        y += 10.0

        # Brand header line
        current_page.insert_text(
            (MARGIN_LEFT, y + 14),
            "VERICITE",
            fontname=FN_BOLD,
            fontsize=17,
            color=COLOR_PRIMARY,
        )
        current_page.insert_text(
            (MARGIN_LEFT + 86, y + 13),
            "— Báo cáo kiểm định trích dẫn học thuật",
            fontname=FN_REG,
            fontsize=9.0,
            color=COLOR_MUTED,
        )

        # Right mode badge
        is_summary = normalized_mode == "summary"
        tag_text = "BẢN TÓM TẮT (SUMMARY)" if is_summary else "TOÀN DIỆN (FULL AUDIT)"
        tag_bg = COLOR_BRAND_LIGHT if is_summary else (0.92, 0.97, 0.94)
        tag_border = COLOR_BRAND if is_summary else (0.35, 0.75, 0.50)
        tag_col = COLOR_BRAND if is_summary else (0.05, 0.55, 0.28)
        tag_w = 132.0

        shape = current_page.new_shape()
        shape.draw_rect(pymupdf.Rect(MARGIN_RIGHT - tag_w, y, MARGIN_RIGHT, y + 18))
        shape.finish(fill=tag_bg, color=tag_border, width=0.75)
        shape.commit()
        current_page.insert_text(
            (MARGIN_RIGHT - tag_w + 8, y + 12),
            tag_text,
            fontname=FN_BOLD,
            fontsize=7.2,
            color=tag_col,
        )
        y += 24.0

        # Metadata summary card (content-wrapped document name)
        raw_doc_name = clean_str(report.filename or "Unnamed Document")
        name_lines = _wrap_text_lines(raw_doc_name, meas_reg, 8.0, 160.0)
        card_h = 36.0 if len(name_lines) <= 1 else 46.0

        shape = current_page.new_shape()
        shape.draw_rect(pymupdf.Rect(MARGIN_LEFT, y, MARGIN_RIGHT, y + card_h))
        shape.finish(fill=COLOR_CARD_BG, color=COLOR_BORDER, width=0.75)
        shape.commit()

        col1_x = MARGIN_LEFT + 8.0
        col2_x = MARGIN_LEFT + 210.0
        col3_x = MARGIN_LEFT + 412.0

        current_page.insert_text((col1_x, y + 13), "Tài liệu:", fontname=FN_BOLD, fontsize=7.5, color=COLOR_SECONDARY)
        if name_lines:
            current_page.insert_text((col1_x + 36, y + 13), name_lines[0], fontname=FN_REG, fontsize=8.0, color=COLOR_PRIMARY)
            if len(name_lines) > 1:
                current_page.insert_text((col1_x + 36, y + 23), name_lines[1], fontname=FN_REG, fontsize=8.0, color=COLOR_PRIMARY)
        else:
            current_page.insert_text((col1_x + 36, y + 13), "N/A", fontname=FN_REG, fontsize=8.0, color=COLOR_PRIMARY)

        meta_y2 = y + (25.0 if len(name_lines) <= 1 else 35.0)
        current_page.insert_text((col1_x, meta_y2), "Mã báo cáo:", fontname=FN_BOLD, fontsize=7.5, color=COLOR_SECONDARY)
        current_page.insert_text((col1_x + 48, meta_y2), report.id[:20], fontname=FN_MONO, fontsize=7.5, color=COLOR_SECONDARY)

        current_page.insert_text((col2_x, y + 13), "Ngày phân tích:", fontname=FN_BOLD, fontsize=7.5, color=COLOR_SECONDARY)
        current_page.insert_text((col2_x + 64, y + 13), clean_str(str(report.uploadDate)), fontname=FN_REG, fontsize=8.0, color=COLOR_PRIMARY)

        current_page.insert_text((col2_x, meta_y2), "Động cơ kiểm định:", fontname=FN_BOLD, fontsize=7.5, color=COLOR_SECONDARY)
        current_page.insert_text((col2_x + 78, meta_y2), "Neuro-Symbolic v1.0", fontname=FN_REG, fontsize=8.0, color=COLOR_PRIMARY)

        current_page.insert_text((col3_x, y + 13), "Trạng thái:", fontname=FN_BOLD, fontsize=7.5, color=COLOR_SECONDARY)
        current_page.insert_text((col3_x + 46, y + 13), str(report.status), fontname=FN_BOLD, fontsize=8.0, color=(0.05, 0.55, 0.28))

        current_page.insert_text((col3_x, meta_y2), "Dung lượng:", fontname=FN_BOLD, fontsize=7.5, color=COLOR_SECONDARY)
        current_page.insert_text((col3_x + 48, meta_y2), clean_str(str(report.fileSize or "N/A")), fontname=FN_REG, fontsize=8.0, color=COLOR_SECONDARY)

        y += card_h + 10.0

    def draw_scorecard():
        """Draw overall academic integrity gauge and status distribution boxes."""
        nonlocal y
        card_h = 62.0
        shape = current_page.new_shape()
        shape.draw_rect(pymupdf.Rect(MARGIN_LEFT, y, MARGIN_RIGHT, y + card_h))
        shape.finish(fill=COLOR_WHITE, color=COLOR_BORDER, width=1.0)
        shape.commit()

        # Left Score Badge
        score = report.integrityScore
        if score >= 80:
            score_col, score_bg, score_border = STATUS_PALETTE["VERIFIED"]
            verdict_text = "ĐỘ TIN CẬY CAO"
        elif score >= 50:
            score_col, score_bg, score_border = STATUS_PALETTE["SUSPICIOUS"]
            verdict_text = "RỦI RO TRUNG BÌNH"
        else:
            score_col, score_bg, score_border = STATUS_PALETTE["HALLUCINATED"]
            verdict_text = "RỦI RO BỊA ĐẶT CAO"

        badge_w = 126.0
        shape = current_page.new_shape()
        shape.draw_rect(pymupdf.Rect(MARGIN_LEFT + 6, y + 6, MARGIN_LEFT + badge_w, y + card_h - 6))
        shape.finish(fill=score_bg, color=score_border, width=0.75)
        shape.commit()

        current_page.insert_text(
            (MARGIN_LEFT + 12, y + 18),
            "ACADEMIC INTEGRITY",
            fontname=FN_BOLD,
            fontsize=6.8,
            color=score_col,
        )
        current_page.insert_text(
            (MARGIN_LEFT + 12, y + 38),
            f"{score}",
            fontname=FN_BOLD,
            fontsize=21,
            color=score_col,
        )
        current_page.insert_text(
            (MARGIN_LEFT + 48, y + 38),
            "/ 100",
            fontname=FN_REG,
            fontsize=10.5,
            color=COLOR_MUTED,
        )
        current_page.insert_text(
            (MARGIN_LEFT + 12, y + 50),
            verdict_text,
            fontname=FN_BOLD,
            fontsize=7.0,
            color=score_col,
        )

        # Right Metric Counters (5 metric boxes)
        other_count = (report.metadataMismatch or 0) + (report.unverifiable or 0) + (report.unverified or 0)
        stats = [
            ("TỔNG SỐ", str(report.totalCitations), COLOR_PRIMARY),
            ("HỢP LỆ", str(report.verified), STATUS_PALETTE["VERIFIED"][0]),
            ("ĐÁNG NGỜ", str(report.suspicious), STATUS_PALETTE["SUSPICIOUS"][0]),
            ("BỊA ĐẶT", str(report.hallucinated), STATUS_PALETTE["HALLUCINATED"][0]),
            ("KHÁC / CẢNH BÁO", str(other_count), (0.75, 0.40, 0.10)),
        ]

        stat_start_x = MARGIN_LEFT + badge_w + 10.0
        stat_w = (MARGIN_RIGHT - stat_start_x - 6.0) / float(len(stats))
        for i, (label, val, col) in enumerate(stats):
            sx = stat_start_x + i * stat_w
            shape = current_page.new_shape()
            shape.draw_rect(pymupdf.Rect(sx, y + 6, sx + stat_w - 5, y + card_h - 6))
            shape.finish(fill=COLOR_CARD_BG, color=COLOR_BORDER, width=0.5)
            shape.commit()

            current_page.insert_text((sx + 5, y + 18), label, fontname=FN_BOLD, fontsize=6.0, color=COLOR_MUTED)
            current_page.insert_text((sx + 5, y + 39), val, fontname=FN_BOLD, fontsize=16, color=col)

        y += card_h + 12.0

    def draw_page_header_continued(title_text: str):
        """Draw compact running header on continued pages."""
        nonlocal y
        shape = current_page.new_shape()
        shape.draw_rect(pymupdf.Rect(MARGIN_LEFT, y, MARGIN_RIGHT, y + 2.0))
        shape.finish(fill=COLOR_BRAND)
        shape.commit()
        y += 8.0

        current_page.insert_text(
            (MARGIN_LEFT, y + 10),
            f"VERICITE — {title_text}",
            fontname=FN_BOLD,
            fontsize=8.5,
            color=COLOR_PRIMARY,
        )
        current_page.insert_text(
            (MARGIN_RIGHT - 110, y + 10),
            f"ID: {report.id[:16]}",
            fontname=FN_MONO,
            fontsize=7.5,
            color=COLOR_MUTED,
        )
        y += 18.0

    # ═════════════════════════════════════════════════════════════════════════
    # MODE 1: SUMMARY MODE
    # ═════════════════════════════════════════════════════════════════════════
    def render_summary_mode():
        nonlocal y

        # Filter flagged citations: status != VERIFIED
        flagged = [c for c in report.citations if (c.status or "").upper() != "VERIFIED"]
        max_highlights = 10
        displayed_items = flagged[:max_highlights] if flagged else []
        omitted_flagged = max(0, len(flagged) - max_highlights)
        omitted_verified = len([c for c in report.citations if (c.status or "").upper() == "VERIFIED"])
        total_omitted = len(report.citations) - len(displayed_items)

        # Section Heading
        current_page.insert_text(
            (MARGIN_LEFT, y + 10),
            "DANH SÁCH TRÍCH DẪN ĐÁNG CHÚ Ý (SUMMARY HIGHLIGHTS)",
            fontname=FN_BOLD,
            fontsize=10.5,
            color=COLOR_PRIMARY,
        )
        y += 18.0

        # Disclaimer / Omission Notice Box
        if len(report.citations) == 0:
            notice_lines = [
                "Bản tóm tắt báo cáo: Không phát hiện trích dẫn nào trong tài liệu được tải lên."
            ]
            box_bg = COLOR_CARD_BG
            box_border = COLOR_BORDER
            box_text_col = COLOR_MUTED
        elif not flagged:
            notice_lines = [
                f"Bản tóm tắt báo cáo: Tất cả {report.totalCitations} trích dẫn đều HỢP LỆ (VERIFIED).",
                "Không phát hiện dấu hiệu trích dẫn bịa đặt, sai lệch metadata hoặc không có cơ sở trong tài liệu.",
                "Để xem toàn bộ audit trail của tất cả các trích dẫn, vui lòng xuất báo cáo 'Full Audit PDF'."
            ]
            box_bg = STATUS_PALETTE["VERIFIED"][1]
            box_border = STATUS_PALETTE["VERIFIED"][2]
            box_text_col = STATUS_PALETTE["VERIFIED"][0]
        else:
            notice_lines = [
                f"Bản tóm tắt báo cáo: Đang hiển thị {len(displayed_items)} / {report.totalCitations} trích dẫn đáng chú ý / cần lưu ý.",
                f"Đã lược bớt {total_omitted} trích dẫn trong bản tóm tắt này ({omitted_verified} trích dẫn hợp lệ"
                + (f" và {omitted_flagged} trích dẫn cảnh báo khác" if omitted_flagged > 0 else "")
                + ").",
                "Lưu ý đây là bản tóm tắt thu gọn, không phải toàn bộ audit trail. Để xem đầy đủ toàn bộ trích dẫn và bằng chứng kiểm tra, vui lòng xuất 'Full Audit PDF'."
            ]
            box_bg = (1.00, 0.98, 0.94)
            box_border = (0.95, 0.82, 0.55)
            box_text_col = (0.65, 0.38, 0.05)

        box_h = 10.0 + len(notice_lines) * 11.0
        shape = current_page.new_shape()
        shape.draw_rect(pymupdf.Rect(MARGIN_LEFT, y, MARGIN_RIGHT, y + box_h))
        shape.finish(fill=box_bg, color=box_border, width=0.75)
        shape.commit()

        for idx, line in enumerate(notice_lines):
            current_page.insert_text(
                (MARGIN_LEFT + 8, y + 9.5 + idx * 11.0),
                line,
                fontname=FN_BOLD if idx == 0 else FN_REG,
                fontsize=7.2,
                color=box_text_col,
            )
        y += box_h + 10.0

        if not displayed_items:
            # If all verified and some exist, display up to 3 exemplary verified citations
            if report.citations:
                current_page.insert_text(
                    (MARGIN_LEFT, y + 10),
                    "DANH SÁCH TRÍCH DẪN MẪU ĐÃ XÁC MINH HỢP LỆ (TOP VERIFIED CITATIONS):",
                    fontname=FN_BOLD,
                    fontsize=8.5,
                    color=COLOR_SECONDARY,
                )
                y += 18.0
                for idx, cit in enumerate(report.citations[:3]):
                    draw_summary_citation_card(cit, idx)
            return

        for idx, cit in enumerate(displayed_items):
            draw_summary_citation_card(cit, idx)

    def draw_summary_citation_card(cit: CitationResponse, index: int):
        nonlocal y

        st = (cit.status or "UNVERIFIABLE").upper()
        text_col, bg_col, border_col = STATUS_PALETTE.get(st, STATUS_PALETTE["UNVERIFIABLE"])

        # Extract only the first author
        first_author = _format_first_author(cit)

        # Wrap text components
        title_w = CONTENT_WIDTH - 120.0  # leave room for status badge
        raw_title = clean_str(cit.title or cit.citationText or "Untitled Citation")
        title_lines = _wrap_text_lines(raw_title, meas_bold, 8.5, title_w) or [raw_title[:60]]

        meta_line = f"Tác giả đầu: {first_author}"
        if cit.year:
            meta_line += f" • Năm: {cit.year}"
        if cit.venue:
            meta_line += f" • Nơi công bố: {clean_str(cit.venue)}"
        meta_lines = _wrap_text_lines(meta_line, meas_reg, 7.5, CONTENT_WIDTH - 24.0)

        # DOI / URL
        link_url = cit.url or (f"https://doi.org/{cit.doi}" if cit.doi else "")
        doi_display = f"DOI: {cit.doi}" if cit.doi else (f"Nguồn: {link_url}" if link_url else "")
        doi_lines = _wrap_text_lines(doi_display, meas_reg, 7.2, CONTENT_WIDTH - 24.0) if doi_display else []

        # Claim context (wrapped without arbitrary character cutoff)
        has_claim = bool(cit.claimSentence)
        claim_lines = []
        if has_claim:
            claim_text = clean_str(cit.claimSentence)
            claim_lines = _wrap_text_lines(f'"{claim_text}"', meas_it, 7.2, CONTENT_WIDTH - 30.0)

        # Verdict explanation (wrapped cleanly, prioritizing verdict & reason over raw abstract)
        expl_text = clean_str(cit.explanation) or "Không phát hiện bất thường."
        expl_lines = _wrap_text_lines(f"Kết luận & Lý do: {expl_text}", meas_reg, 7.2, CONTENT_WIDTH - 24.0)

        has_rule = bool(cit.decisionRule)

        # Compute dynamic card height
        h_title = len(title_lines) * 11.0
        h_meta = len(meta_lines) * 10.0
        h_doi = (len(doi_lines) * 10.0) if doi_lines else 0.0
        h_metrics = 18.0
        h_claim = (14.0 + len(claim_lines) * 9.5) if has_claim else 0.0
        h_expl = len(expl_lines) * 10.0
        h_rule = 10.0 if has_rule else 0.0

        card_h = 10.0 + h_title + 4.0 + h_meta + 4.0 + h_doi + 4.0 + h_metrics + 4.0 + h_claim + 4.0 + h_expl + h_rule + 8.0

        # Check page boundary
        if y + card_h > FOOTER_TOP - 10:
            add_page()
            draw_page_header_continued("DANH SÁCH TRÍCH DẪN ĐÁNG CHÚ Ý (TIẾP THEO)")

        card_rect = pymupdf.Rect(MARGIN_LEFT, y, MARGIN_RIGHT, y + card_h)
        shape = current_page.new_shape()
        shape.draw_rect(card_rect)
        shape.finish(fill=COLOR_WHITE, color=border_col, width=0.75)
        shape.commit()

        # Left status indicator bar
        shape = current_page.new_shape()
        shape.draw_rect(pymupdf.Rect(MARGIN_LEFT, y, MARGIN_LEFT + 3.5, y + card_h))
        shape.finish(fill=text_col)
        shape.commit()

        cy = y + 10.0

        # Marker
        marker = clean_str(cit.marker) or f"[{index + 1}]"
        current_page.insert_text((MARGIN_LEFT + 10, cy + 2), marker, fontname=FN_BOLD, fontsize=10, color=COLOR_PRIMARY)

        # Status Pill Badge (top-right)
        badge_w = 98.0
        bx = MARGIN_RIGHT - badge_w - 6.0
        shape = current_page.new_shape()
        shape.draw_rect(pymupdf.Rect(bx, cy - 8, bx + badge_w, cy + 6))
        shape.finish(fill=bg_col, color=border_col, width=0.5)
        shape.commit()
        current_page.insert_text((bx + 6, cy - 1), f"● {st}", fontname=FN_BOLD, fontsize=7.0, color=text_col)

        # Title lines
        tx = MARGIN_LEFT + 36.0
        for l_idx, t_line in enumerate(title_lines):
            current_page.insert_text((tx, cy + l_idx * 11.0), t_line, fontname=FN_BOLD, fontsize=8.5, color=COLOR_PRIMARY)
        cy += h_title + 3.0

        # Author & Meta lines
        for m_line in meta_lines:
            current_page.insert_text((MARGIN_LEFT + 10, cy), m_line, fontname=FN_REG, fontsize=7.5, color=COLOR_SECONDARY)
            cy += 10.0

        # DOI / URL line (clickable link)
        if doi_lines:
            for d_line in doi_lines:
                current_page.insert_text((MARGIN_LEFT + 10, cy), d_line, fontname=FN_REG, fontsize=7.2, color=COLOR_BRAND)
                if link_url:
                    link_r = pymupdf.Rect(MARGIN_LEFT + 10, cy - 7, MARGIN_RIGHT - 10, cy + 3)
                    current_page.insert_link({"kind": pymupdf.LINK_URI, "from": link_r, "uri": link_url})
                cy += 10.0

        # Forensic metrics strip
        shape = current_page.new_shape()
        shape.draw_rect(pymupdf.Rect(MARGIN_LEFT + 8, cy - 3, MARGIN_RIGHT - 8, cy + 15))
        shape.finish(fill=COLOR_CARD_BG, color=COLOR_BORDER, width=0.5)
        shape.commit()

        src_val = cit.apiSource or "Chưa rõ"
        exist_val = "Đã xác minh" if cit.existenceVerified else "Không tìm thấy"
        sim_val = f"{cit.semanticSimilarity:.2f}" if cit.semanticSimilarity is not None else "N/A"
        nli_val = cit.nliLabel or "N/A"
        conf_val = f"{int(cit.confidence * 100)}%" if cit.confidence else "N/A"

        fx = MARGIN_LEFT + 12.0
        current_page.insert_text((fx, cy + 7), f"Nguồn: {src_val}", fontname=FN_BOLD, fontsize=6.5, color=COLOR_SECONDARY)
        current_page.insert_text((fx + 100, cy + 7), f"Tồn tại: {exist_val}", fontname=FN_REG, fontsize=6.5, color=COLOR_SECONDARY)
        current_page.insert_text((fx + 215, cy + 7), f"Semantic Sim: {sim_val}", fontname=FN_REG, fontsize=6.5, color=COLOR_SECONDARY)
        current_page.insert_text((fx + 325, cy + 7), f"NLI: {nli_val}", fontname=FN_REG, fontsize=6.5, color=COLOR_SECONDARY)
        current_page.insert_text((fx + 420, cy + 7), f"Độ tin cậy: {conf_val}", fontname=FN_REG, fontsize=6.5, color=COLOR_SECONDARY)
        cy += 20.0

        # In-text claim box (if present)
        if has_claim and claim_lines:
            cbox_h = 10.0 + len(claim_lines) * 9.5
            shape = current_page.new_shape()
            shape.draw_rect(pymupdf.Rect(MARGIN_LEFT + 8, cy - 3, MARGIN_RIGHT - 8, cy - 3 + cbox_h))
            shape.finish(fill=(0.98, 0.98, 1.0), color=(0.88, 0.90, 0.96), width=0.5)
            shape.commit()

            current_page.insert_text((MARGIN_LEFT + 12, cy + 5), "Ngữ cảnh trích dẫn trong bài (In-Text Claim):", fontname=FN_BOLD, fontsize=6.5, color=COLOR_BRAND)
            for c_idx, cl in enumerate(claim_lines):
                current_page.insert_text((MARGIN_LEFT + 12, cy + 15 + c_idx * 9.5), cl, fontname=FN_IT, fontsize=7.2, color=COLOR_PRIMARY)
            cy += cbox_h + 3.0

        # Verdict explanation lines
        for e_line in expl_lines:
            current_page.insert_text((MARGIN_LEFT + 10, cy), e_line, fontname=FN_REG, fontsize=7.2, color=COLOR_SECONDARY)
            cy += 10.0

        # Engine rule
        if has_rule:
            current_page.insert_text(
                (MARGIN_LEFT + 10, cy),
                f"Quy tắc phát hiện: {cit.decisionRule}",
                fontname=FN_MONO,
                fontsize=6.5,
                color=COLOR_MUTED,
            )
            cy += 9.0

        y += card_h + 8.0

    # ═════════════════════════════════════════════════════════════════════════
    # MODE 2: FULL AUDIT MODE (COMPACT REPEATING-HEADER TABLE)
    # ═════════════════════════════════════════════════════════════════════════
    def render_full_audit_mode():
        nonlocal y

        # Section Heading
        current_page.insert_text(
            (MARGIN_LEFT, y + 10),
            f"BẢNG KIỂM ĐỊNH TOÀN BỘ TRÍCH DẪN ({report.totalCitations} CITATIONS)",
            fontname=FN_BOLD,
            fontsize=10.5,
            color=COLOR_PRIMARY,
        )
        y += 18.0

        if not report.citations:
            shape = current_page.new_shape()
            shape.draw_rect(pymupdf.Rect(MARGIN_LEFT, y, MARGIN_RIGHT, y + 36.0))
            shape.finish(fill=COLOR_CARD_BG, color=COLOR_BORDER, width=0.75)
            shape.commit()
            current_page.insert_text(
                (MARGIN_LEFT + 16, y + 20),
                "Không có trích dẫn nào được phát hiện trong tài liệu này.",
                fontname=FN_REG,
                fontsize=9.0,
                color=COLOR_MUTED,
            )
            y += 44.0
            return

        # Table Column Geometry
        # Total content width = 523.28 pt
        # Col 0 (# / Marker): 26 pt
        # Col 1 (Trạng thái / Status): 74 pt
        # Col 2 (Tác giả đầu & Năm): 86 pt
        # Col 3 (Tiêu đề, DOI & Nhận định): 216 pt
        # Col 4 (Bằng chứng & Số liệu): 121.28 pt
        col_w = [26.0, 74.0, 86.0, 216.0, 121.28]
        col_x = [MARGIN_LEFT]
        for w in col_w[:-1]:
            col_x.append(col_x[-1] + w)

        def draw_table_header_row():
            nonlocal y
            hdr_h = 16.0
            shape = current_page.new_shape()
            shape.draw_rect(pymupdf.Rect(MARGIN_LEFT, y, MARGIN_RIGHT, y + hdr_h))
            shape.finish(fill=COLOR_CARD_ALT, color=COLOR_BORDER, width=0.75)
            shape.commit()

            headers = [
                "#",
                "Trạng thái",
                "Tác giả đầu & Năm",
                "Tiêu đề, Nguồn & Nhận định",
                "Bằng chứng đối chiếu",
            ]
            for i, h in enumerate(headers):
                align_x = col_x[i] + 4.0
                current_page.insert_text(
                    (align_x, y + 11),
                    h,
                    fontname=FN_BOLD,
                    fontsize=6.8,
                    color=COLOR_PRIMARY,
                )
            y += hdr_h

        # Draw initial table header
        draw_table_header_row()

        # Render every single citation as a compact structured row
        for idx, cit in enumerate(report.citations):
            st = (cit.status or "UNVERIFIABLE").upper()
            text_col, bg_col, border_col = STATUS_PALETTE.get(st, STATUS_PALETTE["UNVERIFIABLE"])

            first_author = _format_first_author(cit)
            marker = clean_str(cit.marker) or f"[{idx + 1}]"

            # Column 2 (Author & Year)
            author_lines = _wrap_text_lines(first_author, meas_bold, 7.0, col_w[2] - 8.0) or ["Unknown Author"]
            year_str = str(cit.year) if cit.year else "—"

            # Column 3 (Title, DOI, Claim, Explanation)
            raw_title = clean_str(cit.title or cit.citationText or "Untitled Citation")
            title_lines = _wrap_text_lines(raw_title, meas_bold, 7.5, col_w[3] - 8.0) or [raw_title[:45]]

            link_url = cit.url or (f"https://doi.org/{cit.doi}" if cit.doi else "")
            doi_display = f"DOI: {cit.doi}" if cit.doi else (f"URL: {link_url}" if link_url else "")
            doi_lines = _wrap_text_lines(doi_display, meas_reg, 6.5, col_w[3] - 8.0) if doi_display else []

            claim_lines = []
            if cit.claimSentence:
                claim_lines = _wrap_text_lines(f'Claim: "{clean_str(cit.claimSentence)}"', meas_it, 6.5, col_w[3] - 8.0)

            expl_text = clean_str(cit.explanation) or "Hợp lệ."
            expl_lines = _wrap_text_lines(f"Nhận định: {expl_text}", meas_reg, 6.5, col_w[3] - 8.0)

            # Column 4 (Forensics)
            src_val = cit.apiSource or "Chưa rõ"
            exist_val = "Tồn tại: Có" if cit.existenceVerified else "Tồn tại: Không"
            sim_val = f"Sim: {cit.semanticSimilarity:.2f}" if cit.semanticSimilarity is not None else "Sim: N/A"
            nli_val = f"NLI: {cit.nliLabel}" if cit.nliLabel else "NLI: N/A"
            forensic_lines = [
                f"Nguồn: {src_val}",
                exist_val,
                f"{sim_val} | {nli_val}",
            ]
            if cit.decisionRule:
                rule_lines = _wrap_text_lines(f"Rule: {cit.decisionRule}", meas_reg, 6.0, col_w[4] - 8.0)
                forensic_lines.extend(rule_lines)

            # Measure required row height
            c2_h = len(author_lines) * 8.5 + 10.0
            c3_h = len(title_lines) * 9.0 + (len(doi_lines) * 8.0) + (len(claim_lines) * 8.0) + (len(expl_lines) * 8.0) + 6.0
            c4_h = len(forensic_lines) * 8.5 + 4.0

            row_h = max(26.0, c2_h, c3_h, c4_h) + 4.0

            # Page boundary check: repeat header on new page!
            if y + row_h > FOOTER_TOP - 8.0:
                add_page()
                draw_page_header_continued(f"BẢNG KIỂM ĐỊNH TOÀN BỘ TRÍCH DẪN (TIẾP THEO) — {report.filename}")
                draw_table_header_row()

            # Row background
            row_bg = COLOR_WHITE if (idx % 2 == 0) else (0.98, 0.985, 0.995)
            shape = current_page.new_shape()
            shape.draw_rect(pymupdf.Rect(MARGIN_LEFT, y, MARGIN_RIGHT, y + row_h))
            shape.finish(fill=row_bg, color=COLOR_BORDER, width=0.5)
            shape.commit()

            # Left mini status color notch
            shape = current_page.new_shape()
            shape.draw_rect(pymupdf.Rect(MARGIN_LEFT, y, MARGIN_LEFT + 2.5, y + row_h))
            shape.finish(fill=text_col)
            shape.commit()

            row_cy = y + 8.0

            # Cell 0: Marker
            current_page.insert_text((col_x[0] + 4, row_cy + 2), marker, fontname=FN_BOLD, fontsize=7.5, color=COLOR_PRIMARY)

            # Cell 1: Status Pill
            pill_w = col_w[1] - 8.0
            shape = current_page.new_shape()
            shape.draw_rect(pymupdf.Rect(col_x[1] + 4, row_cy - 6, col_x[1] + 4 + pill_w, row_cy + 7))
            shape.finish(fill=bg_col, color=border_col, width=0.5)
            shape.commit()
            current_page.insert_text(
                (col_x[1] + 7, row_cy + 2),
                st,
                fontname=FN_BOLD,
                fontsize=6.5,
                color=text_col,
            )

            # Cell 2: Author & Year
            c2_y = row_cy
            for a_line in author_lines:
                current_page.insert_text((col_x[2] + 4, c2_y), a_line, fontname=FN_BOLD, fontsize=7.0, color=COLOR_PRIMARY)
                c2_y += 8.5
            current_page.insert_text((col_x[2] + 4, c2_y), f"Năm: {year_str}", fontname=FN_REG, fontsize=6.5, color=COLOR_MUTED)

            # Cell 3: Title, DOI, Claim, Explanation
            c3_y = row_cy
            for t_line in title_lines:
                current_page.insert_text((col_x[3] + 4, c3_y), t_line, fontname=FN_BOLD, fontsize=7.5, color=COLOR_PRIMARY)
                c3_y += 9.0

            if doi_lines:
                for d_line in doi_lines:
                    current_page.insert_text((col_x[3] + 4, c3_y), d_line, fontname=FN_REG, fontsize=6.5, color=COLOR_BRAND)
                    if link_url:
                        lr = pymupdf.Rect(col_x[3] + 4, c3_y - 6, col_x[3] + 4 + col_w[3] - 8.0, c3_y + 2)
                        current_page.insert_link({"kind": pymupdf.LINK_URI, "from": lr, "uri": link_url})
                    c3_y += 8.0

            if claim_lines:
                for cl in claim_lines:
                    current_page.insert_text((col_x[3] + 4, c3_y), cl, fontname=FN_IT, fontsize=6.5, color=COLOR_SECONDARY)
                    c3_y += 8.0

            for el in expl_lines:
                current_page.insert_text((col_x[3] + 4, c3_y), el, fontname=FN_REG, fontsize=6.5, color=COLOR_MUTED)
                c3_y += 8.0

            # Cell 4: Forensic findings
            c4_y = row_cy
            for fl in forensic_lines:
                current_page.insert_text((col_x[4] + 4, c4_y), fl, fontname=FN_REG, fontsize=6.5, color=COLOR_SECONDARY)
                c4_y += 8.5

            y += row_h

    # ── Execute Generation ───────────────────────────────────────────────────
    add_page()
    draw_cover_header()
    draw_scorecard()

    if normalized_mode == "summary":
        render_summary_mode()
    else:
        render_full_audit_mode()

    # ── Add Professional Footers on All Pages ────────────────────────────────
    total_pages = len(doc)
    mode_label = (
        "Báo cáo tóm tắt (Summary Report)"
        if normalized_mode == "summary"
        else f"Toàn bộ audit trail ({report.totalCitations} trích dẫn)"
    )

    for p_idx in range(total_pages):
        p = doc[p_idx]
        shape = p.new_shape()
        shape.draw_line(pymupdf.Point(MARGIN_LEFT, FOOTER_TOP), pymupdf.Point(MARGIN_RIGHT, FOOTER_TOP))
        shape.finish(color=COLOR_BORDER, width=0.5)
        shape.commit()

        p.insert_text(
            (MARGIN_LEFT, FOOTER_TOP + 13),
            f"VeriCite Academic Integrity Platform • {mode_label} • Neuro-Symbolic Engine",
            fontname=FN_REG,
            fontsize=7.0,
            color=COLOR_MUTED,
        )
        page_str = f"Trang {p_idx + 1} / {total_pages}"
        p.insert_text(
            (MARGIN_RIGHT - 65, FOOTER_TOP + 13),
            page_str,
            fontname=FN_BOLD,
            fontsize=7.2,
            color=COLOR_SECONDARY,
        )

    try:
        doc.subset_fonts()
    except Exception:
        pass

    pdf_bytes = doc.tobytes(deflate=True, garbage=4)
    doc.close()
    return pdf_bytes
