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


_PDF_STRINGS = {
    "vi": {
        "subtitle": "— Báo cáo kiểm định trích dẫn học thuật",
        "tag_summary": "BẢN TÓM TẮT",
        "tag_full": "KIỂM ĐỊNH TOÀN DIỆN",
        "unnamed_doc": "Tài liệu chưa đặt tên",
        "doc_label": "Tài liệu:",
        "report_id_label": "Mã báo cáo:",
        "date_label": "Ngày phân tích:",
        "engine_label": "Động cơ:",
        "status_label": "Trạng thái:",
        "size_label": "Dung lượng:",
        "status_completed": "HOÀN TẤT",
        "integrity_title": "LIÊM CHÍNH HỌC THUẬT",
        "verdict_high": "ĐỘ TIN CẬY CAO",
        "verdict_mid": "RỦI RO TRUNG BÌNH",
        "verdict_low": "RỦI RO BỊA ĐẶT CAO",
        "stat_total": "TỔNG SỐ",
        "stat_verified": "HỢP LỆ",
        "stat_suspicious": "ĐÁNG NGỜ",
        "stat_hallucinated": "BỊA ĐẶT",
        "stat_other": "KHÁC / CẢNH BÁO",
        "summary_heading": "DANH SÁCH TRÍCH DẪN ĐÁNG CHÚ Ý",
        "summary_heading_cont": "DANH SÁCH TRÍCH DẪN ĐÁNG CHÚ Ý (TIẾP THEO)",
        "notice_empty": "Bản tóm tắt báo cáo: Không phát hiện trích dẫn nào trong tài liệu được tải lên.",
        "notice_all_ok_1": "Bản tóm tắt báo cáo: Tất cả {total} trích dẫn đều HỢP LỆ.",
        "notice_all_ok_2": "Không phát hiện dấu hiệu trích dẫn bịa đặt, sai lệch metadata hoặc sai ngữ cảnh trong tài liệu.",
        "notice_all_ok_3": "Để xem toàn bộ bằng chứng kiểm định của tất cả trích dẫn, vui lòng xuất 'Bản kiểm định đầy đủ (Full Audit PDF)'.",
        "notice_flagged_1": "Bản tóm tắt báo cáo: Đang hiển thị {shown} / {total} trích dẫn đáng chú ý cần rà soát.",
        "notice_flagged_2": "Đã lược bớt {omitted} trích dẫn trong bản tóm tắt này ({verified} trích dẫn hợp lệ{more}).",
        "notice_flagged_more": " và {count} trích dẫn cảnh báo khác",
        "notice_flagged_3": "Lưu ý: Đây là bản tóm tắt thu gọn. Để xem đầy đủ toàn bộ trích dẫn và bằng chứng kiểm tra, vui lòng xuất 'Full Audit PDF'.",
        "top_verified_heading": "TRÍCH DẪN MẪU ĐÃ XÁC MINH HỢP LỆ:",
        "untitled_citation": "Trích dẫn chưa rõ tiêu đề",
        "first_author": "Tác giả đầu",
        "unknown_author": "Chưa rõ tác giả",
        "year": "Năm",
        "venue": "Nơi công bố",
        "source": "Nguồn",
        "unknown_src": "Chưa rõ",
        "existence": "Tồn tại",
        "exist_yes": "Đã xác minh",
        "exist_no": "Không tìm thấy",
        "exist_short_yes": "Tồn tại: Có",
        "exist_short_no": "Tồn tại: Không",
        "sim_label": "Tương đồng",
        "confidence": "Độ tin cậy",
        "claim_heading": "Ngữ cảnh trích dẫn trong bài:",
        "claim_prefix": "Trích dẫn",
        "verdict_prefix": "Kết luận & Lý do",
        "verdict_short": "Nhận định",
        "default_expl": "Không phát hiện bất thường.",
        "default_expl_short": "Hợp lệ.",
        "rule_prefix": "Quy tắc phát hiện",
        "admin_override_prefix": "Quản trị viên đã duyệt lại",
        "full_heading": "BẢNG KIỂM ĐỊNH TOÀN BỘ TRÍCH DẪN ({total} MỤC)",
        "full_heading_cont": "BẢNG KIỂM ĐỊNH TOÀN BỘ TRÍCH DẪN (TIẾP THEO)",
        "full_empty": "Không có trích dẫn nào được phát hiện trong tài liệu này.",
        "col_headers": ["#", "Trạng thái", "Tác giả đầu & Năm", "Tiêu đề, Nguồn & Nhận định", "Bằng chứng đối chiếu"],
        "footer_summary": "Báo cáo tóm tắt",
        "footer_full": "Toàn bộ bảng kiểm định ({total} trích dẫn)",
        "footer_brand": "Nền tảng Kiểm định Liêm chính Học thuật VeriCite",
        "page_label": "Trang {cur} / {total}",
        "status_pills": {
            "VERIFIED": "HỢP LỆ",
            "SUSPICIOUS": "ĐÁNG NGỜ",
            "HALLUCINATED": "BỊA ĐẶT",
            "METADATA_MISMATCH": "SAI METADATA",
            "UNVERIFIABLE": "THIẾU DỮ LIỆU",
            "UNVERIFIED": "CHƯA XÁC MINH",
        },
    },
    "en": {
        "subtitle": "— Academic Citation Integrity Audit Report",
        "tag_summary": "EXECUTIVE SUMMARY",
        "tag_full": "FULL AUDIT TRAIL",
        "unnamed_doc": "Unnamed Document",
        "doc_label": "Document:",
        "report_id_label": "Report ID:",
        "date_label": "Analyzed:",
        "engine_label": "Engine:",
        "status_label": "Status:",
        "size_label": "File size:",
        "status_completed": "COMPLETED",
        "integrity_title": "ACADEMIC INTEGRITY",
        "verdict_high": "HIGH INTEGRITY",
        "verdict_mid": "MODERATE RISK",
        "verdict_low": "HIGH FABRICATION RISK",
        "stat_total": "TOTAL",
        "stat_verified": "VERIFIED",
        "stat_suspicious": "SUSPICIOUS",
        "stat_hallucinated": "FABRICATED",
        "stat_other": "OTHER / FLAGGED",
        "summary_heading": "FLAGGED & NOTABLE CITATIONS (SUMMARY HIGHLIGHTS)",
        "summary_heading_cont": "FLAGGED & NOTABLE CITATIONS (CONTINUED)",
        "notice_empty": "Summary Report: No citations were detected in the uploaded document.",
        "notice_all_ok_1": "Summary Report: All {total} citations are VERIFIED.",
        "notice_all_ok_2": "No signs of fabricated citations, metadata discrepancies, or context mismatches were detected.",
        "notice_all_ok_3": "To inspect the complete evidence trail for all citations, export 'Full Audit PDF'.",
        "notice_flagged_1": "Summary Report: Showing {shown} of {total} citations requiring review.",
        "notice_flagged_2": "{omitted} citations omitted from this summary ({verified} verified{more}).",
        "notice_flagged_more": " and {count} additional flagged items",
        "notice_flagged_3": "Note: This is a condensed summary, not the complete audit trail. Export 'Full Audit PDF' to view every citation.",
        "top_verified_heading": "SAMPLE VERIFIED CITATIONS:",
        "untitled_citation": "Untitled Citation",
        "first_author": "First Author",
        "unknown_author": "Unknown Author",
        "year": "Year",
        "venue": "Venue",
        "source": "Source",
        "unknown_src": "Unknown",
        "existence": "Existence",
        "exist_yes": "Verified",
        "exist_no": "Not found",
        "exist_short_yes": "Exists: Yes",
        "exist_short_no": "Exists: No",
        "sim_label": "Semantic Sim",
        "confidence": "Confidence",
        "claim_heading": "In-Text Citation Context (Claim):",
        "claim_prefix": "Claim",
        "verdict_prefix": "Verdict & Reason",
        "verdict_short": "Verdict",
        "default_expl": "No anomalies detected.",
        "default_expl_short": "Valid.",
        "rule_prefix": "Decision Rule",
        "admin_override_prefix": "Admin Reviewed",
        "full_heading": "COMPLETE CITATION AUDIT TABLE ({total} CITATIONS)",
        "full_heading_cont": "COMPLETE CITATION AUDIT TABLE (CONTINUED)",
        "full_empty": "No citations were detected in this document.",
        "col_headers": ["#", "Status", "First Author & Year", "Title, Source & Verdict", "Forensic Evidence"],
        "footer_summary": "Summary Report",
        "footer_full": "Full Audit Trail ({total} citations)",
        "footer_brand": "VeriCite Academic Integrity Platform",
        "page_label": "Page {cur} / {total}",
        "status_pills": {
            "VERIFIED": "VERIFIED",
            "SUSPICIOUS": "SUSPICIOUS",
            "HALLUCINATED": "HALLUCINATED",
            "METADATA_MISMATCH": "MISMATCH",
            "UNVERIFIABLE": "UNVERIFIABLE",
            "UNVERIFIED": "UNVERIFIED",
        },
    },
}


def generate_report_pdf(
    report: AnalysisReportResponse,
    mode: str = "summary",
    lang: str = "vi",
) -> bytes:
    """
    Generate a complete, professionally formatted PDF verification report.

    Args:
        report: The AnalysisReportResponse data object.
        mode: "summary" (default, executive overview + up to 10 flagged items)
              or "full" (dense structured audit table of ALL citations).
        lang: "vi" (Vietnamese, default) or "en" (English).

    Returns:
        bytes: Raw PDF file bytes ready for download or streaming.
    """
    normalized_mode = "full" if (mode or "").strip().lower() == "full" else "summary"
    s = _PDF_STRINGS["en" if (lang or "").strip().lower() == "en" else "vi"]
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
            s["subtitle"],
            fontname=FN_REG,
            fontsize=9.0,
            color=COLOR_MUTED,
        )

        # Right mode badge
        is_summary = normalized_mode == "summary"
        tag_text = s["tag_summary"] if is_summary else s["tag_full"]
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
        raw_doc_name = clean_str(report.filename or s["unnamed_doc"])
        name_lines = _wrap_text_lines(raw_doc_name, meas_reg, 8.0, 155.0)
        card_h = 36.0 if len(name_lines) <= 1 else 46.0

        shape = current_page.new_shape()
        shape.draw_rect(pymupdf.Rect(MARGIN_LEFT, y, MARGIN_RIGHT, y + card_h))
        shape.finish(fill=COLOR_CARD_BG, color=COLOR_BORDER, width=0.75)
        shape.commit()

        col1_x = MARGIN_LEFT + 8.0
        col2_x = MARGIN_LEFT + 210.0
        col3_x = MARGIN_LEFT + 412.0

        current_page.insert_text((col1_x, y + 13), s["doc_label"], fontname=FN_BOLD, fontsize=7.5, color=COLOR_SECONDARY)
        if name_lines:
            current_page.insert_text((col1_x + 44, y + 13), name_lines[0], fontname=FN_REG, fontsize=8.0, color=COLOR_PRIMARY)
            if len(name_lines) > 1:
                current_page.insert_text((col1_x + 44, y + 23), name_lines[1], fontname=FN_REG, fontsize=8.0, color=COLOR_PRIMARY)
        else:
            current_page.insert_text((col1_x + 44, y + 13), "N/A", fontname=FN_REG, fontsize=8.0, color=COLOR_PRIMARY)

        meta_y2 = y + (25.0 if len(name_lines) <= 1 else 35.0)
        current_page.insert_text((col1_x, meta_y2), s["report_id_label"], fontname=FN_BOLD, fontsize=7.5, color=COLOR_SECONDARY)
        current_page.insert_text((col1_x + 50, meta_y2), report.id[:20], fontname=FN_MONO, fontsize=7.5, color=COLOR_SECONDARY)

        current_page.insert_text((col2_x, y + 13), s["date_label"], fontname=FN_BOLD, fontsize=7.5, color=COLOR_SECONDARY)
        current_page.insert_text((col2_x + 64, y + 13), clean_str(str(report.uploadDate)), fontname=FN_REG, fontsize=8.0, color=COLOR_PRIMARY)

        current_page.insert_text((col2_x, meta_y2), s["engine_label"], fontname=FN_BOLD, fontsize=7.5, color=COLOR_SECONDARY)
        current_page.insert_text((col2_x + 64, meta_y2), "Neuro-Symbolic v1.0", fontname=FN_REG, fontsize=8.0, color=COLOR_PRIMARY)

        current_page.insert_text((col3_x, y + 13), s["status_label"], fontname=FN_BOLD, fontsize=7.5, color=COLOR_SECONDARY)
        status_disp = s["status_completed"] if str(report.status).upper() == "COMPLETED" else str(report.status)
        current_page.insert_text((col3_x + 48, y + 13), status_disp, fontname=FN_BOLD, fontsize=8.0, color=(0.05, 0.55, 0.28))

        current_page.insert_text((col3_x, meta_y2), s["size_label"], fontname=FN_BOLD, fontsize=7.5, color=COLOR_SECONDARY)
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
            verdict_text = s["verdict_high"]
        elif score >= 50:
            score_col, score_bg, score_border = STATUS_PALETTE["SUSPICIOUS"]
            verdict_text = s["verdict_mid"]
        else:
            score_col, score_bg, score_border = STATUS_PALETTE["HALLUCINATED"]
            verdict_text = s["verdict_low"]

        badge_w = 126.0
        shape = current_page.new_shape()
        shape.draw_rect(pymupdf.Rect(MARGIN_LEFT + 6, y + 6, MARGIN_LEFT + badge_w, y + card_h - 6))
        shape.finish(fill=score_bg, color=score_border, width=0.75)
        shape.commit()

        current_page.insert_text(
            (MARGIN_LEFT + 12, y + 18),
            s["integrity_title"],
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
            (s["stat_total"], str(report.totalCitations), COLOR_PRIMARY),
            (s["stat_verified"], str(report.verified), STATUS_PALETTE["VERIFIED"][0]),
            (s["stat_suspicious"], str(report.suspicious), STATUS_PALETTE["SUSPICIOUS"][0]),
            (s["stat_hallucinated"], str(report.hallucinated), STATUS_PALETTE["HALLUCINATED"][0]),
            (s["stat_other"], str(other_count), (0.75, 0.40, 0.10)),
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
            s["summary_heading"],
            fontname=FN_BOLD,
            fontsize=10.5,
            color=COLOR_PRIMARY,
        )
        y += 18.0

        # Disclaimer / Omission Notice Box
        if len(report.citations) == 0:
            notice_lines = [s["notice_empty"]]
            box_bg = COLOR_CARD_BG
            box_border = COLOR_BORDER
            box_text_col = COLOR_MUTED
        elif not flagged:
            notice_lines = [
                s["notice_all_ok_1"].format(total=report.totalCitations),
                s["notice_all_ok_2"],
                s["notice_all_ok_3"],
            ]
            box_bg = STATUS_PALETTE["VERIFIED"][1]
            box_border = STATUS_PALETTE["VERIFIED"][2]
            box_text_col = STATUS_PALETTE["VERIFIED"][0]
        else:
            more_txt = s["notice_flagged_more"].format(count=omitted_flagged) if omitted_flagged > 0 else ""
            notice_lines = [
                s["notice_flagged_1"].format(shown=len(displayed_items), total=report.totalCitations),
                s["notice_flagged_2"].format(omitted=total_omitted, verified=omitted_verified, more=more_txt),
                s["notice_flagged_3"],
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
                    s["top_verified_heading"],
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
        st_label = s["status_pills"].get(st, st)
        text_col, bg_col, border_col = STATUS_PALETTE.get(st, STATUS_PALETTE["UNVERIFIABLE"])

        # Extract only the first author
        first_author = _format_first_author(cit)
        if first_author == "Unknown Author":
            first_author = s["unknown_author"]

        # Wrap text components
        title_w = CONTENT_WIDTH - 120.0  # leave room for status badge
        raw_title = clean_str(cit.title or cit.citationText or s["untitled_citation"])
        title_lines = _wrap_text_lines(raw_title, meas_bold, 8.5, title_w) or [raw_title[:60]]

        meta_line = f"{s['first_author']}: {first_author}"
        if cit.year:
            meta_line += f" • {s['year']}: {cit.year}"
        if cit.venue:
            meta_line += f" • {s['venue']}: {clean_str(cit.venue)}"
        meta_lines = _wrap_text_lines(meta_line, meas_reg, 7.5, CONTENT_WIDTH - 24.0)

        # DOI / URL
        link_url = cit.url or (f"https://doi.org/{cit.doi}" if cit.doi else "")
        doi_display = f"DOI: {cit.doi}" if cit.doi else (f"{s['source']}: {link_url}" if link_url else "")
        doi_lines = _wrap_text_lines(doi_display, meas_reg, 7.2, CONTENT_WIDTH - 24.0) if doi_display else []

        # Claim context (wrapped without arbitrary character cutoff)
        has_claim = bool(cit.claimSentence)
        claim_lines = []
        if has_claim:
            claim_text = clean_str(cit.claimSentence)
            claim_lines = _wrap_text_lines(f'"{claim_text}"', meas_it, 7.2, CONTENT_WIDTH - 30.0)

        # Verdict explanation (wrapped cleanly, prioritizing verdict & reason over raw abstract)
        expl_text = clean_str(cit.explanation) or s["default_expl"]
        if cit.adminOverride and isinstance(cit.adminOverride, dict):
            ovr_reason = clean_str(cit.adminOverride.get("reason") or "")
            ovr_by = clean_str(cit.adminOverride.get("reviewerName") or "Admin")
            expl_text = f"[{s['admin_override_prefix']} — {ovr_by}: {ovr_reason}] {expl_text}"
        expl_lines = _wrap_text_lines(f"{s['verdict_prefix']}: {expl_text}", meas_reg, 7.2, CONTENT_WIDTH - 24.0)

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
            draw_page_header_continued(s["summary_heading_cont"])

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
        current_page.insert_text((bx + 6, cy - 1), f"● {st_label}", fontname=FN_BOLD, fontsize=7.0, color=text_col)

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

        src_val = cit.apiSource or s["unknown_src"]
        exist_val = s["exist_yes"] if cit.existenceVerified else s["exist_no"]
        sim_val = f"{cit.semanticSimilarity:.2f}" if cit.semanticSimilarity is not None else "N/A"
        nli_val = cit.nliLabel or "N/A"
        conf_val = f"{int(cit.confidence * 100)}%" if cit.confidence else "N/A"

        fx = MARGIN_LEFT + 12.0
        current_page.insert_text((fx, cy + 7), f"{s['source']}: {src_val}", fontname=FN_BOLD, fontsize=6.5, color=COLOR_SECONDARY)
        current_page.insert_text((fx + 100, cy + 7), f"{s['existence']}: {exist_val}", fontname=FN_REG, fontsize=6.5, color=COLOR_SECONDARY)
        current_page.insert_text((fx + 215, cy + 7), f"{s['sim_label']}: {sim_val}", fontname=FN_REG, fontsize=6.5, color=COLOR_SECONDARY)
        current_page.insert_text((fx + 325, cy + 7), f"NLI: {nli_val}", fontname=FN_REG, fontsize=6.5, color=COLOR_SECONDARY)
        current_page.insert_text((fx + 420, cy + 7), f"{s['confidence']}: {conf_val}", fontname=FN_REG, fontsize=6.5, color=COLOR_SECONDARY)
        cy += 20.0

        # In-text claim box (if present)
        if has_claim and claim_lines:
            cbox_h = 10.0 + len(claim_lines) * 9.5
            shape = current_page.new_shape()
            shape.draw_rect(pymupdf.Rect(MARGIN_LEFT + 8, cy - 3, MARGIN_RIGHT - 8, cy - 3 + cbox_h))
            shape.finish(fill=(0.98, 0.98, 1.0), color=(0.88, 0.90, 0.96), width=0.5)
            shape.commit()

            current_page.insert_text((MARGIN_LEFT + 12, cy + 5), s["claim_heading"], fontname=FN_BOLD, fontsize=6.5, color=COLOR_BRAND)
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
                f"{s['rule_prefix']}: {cit.decisionRule}",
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
            s["full_heading"].format(total=report.totalCitations),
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
                s["full_empty"],
                fontname=FN_REG,
                fontsize=9.0,
                color=COLOR_MUTED,
            )
            y += 44.0
            return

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

            for i, h in enumerate(s["col_headers"]):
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
            st_label = s["status_pills"].get(st, st)
            text_col, bg_col, border_col = STATUS_PALETTE.get(st, STATUS_PALETTE["UNVERIFIABLE"])

            first_author = _format_first_author(cit)
            if first_author == "Unknown Author":
                first_author = s["unknown_author"]
            marker = clean_str(cit.marker) or f"[{idx + 1}]"

            # Column 2 (Author & Year)
            author_lines = _wrap_text_lines(first_author, meas_bold, 7.0, col_w[2] - 8.0) or [s["unknown_author"]]
            year_str = str(cit.year) if cit.year else "—"

            # Column 3 (Title, DOI, Claim, Explanation)
            raw_title = clean_str(cit.title or cit.citationText or s["untitled_citation"])
            title_lines = _wrap_text_lines(raw_title, meas_bold, 7.5, col_w[3] - 8.0) or [raw_title[:45]]

            link_url = cit.url or (f"https://doi.org/{cit.doi}" if cit.doi else "")
            doi_display = f"DOI: {cit.doi}" if cit.doi else (f"URL: {link_url}" if link_url else "")
            doi_lines = _wrap_text_lines(doi_display, meas_reg, 6.5, col_w[3] - 8.0) if doi_display else []

            claim_lines = []
            if cit.claimSentence:
                claim_lines = _wrap_text_lines(
                    f'{s["claim_prefix"]}: "{clean_str(cit.claimSentence)}"', meas_it, 6.5, col_w[3] - 8.0
                )

            expl_text = clean_str(cit.explanation) or s["default_expl_short"]
            expl_lines = _wrap_text_lines(f"{s['verdict_short']}: {expl_text}", meas_reg, 6.5, col_w[3] - 8.0)

            # Column 4 (Forensics)
            src_val = cit.apiSource or s["unknown_src"]
            exist_val = s["exist_short_yes"] if cit.existenceVerified else s["exist_short_no"]
            sim_val = f"Sim: {cit.semanticSimilarity:.2f}" if cit.semanticSimilarity is not None else "Sim: N/A"
            nli_val = f"NLI: {cit.nliLabel}" if cit.nliLabel else "NLI: N/A"
            forensic_lines = [
                f"{s['source']}: {src_val}",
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
                draw_page_header_continued(f"{s['full_heading_cont']} — {report.filename}")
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
                st_label,
                fontname=FN_BOLD,
                fontsize=6.2,
                color=text_col,
            )

            # Cell 2: Author & Year
            c2_y = row_cy
            for a_line in author_lines:
                current_page.insert_text((col_x[2] + 4, c2_y), a_line, fontname=FN_BOLD, fontsize=7.0, color=COLOR_PRIMARY)
                c2_y += 8.5
            current_page.insert_text((col_x[2] + 4, c2_y), f"{s['year']}: {year_str}", fontname=FN_REG, fontsize=6.5, color=COLOR_MUTED)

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
        s["footer_summary"]
        if normalized_mode == "summary"
        else s["footer_full"].format(total=report.totalCitations)
    )

    for p_idx in range(total_pages):
        p = doc[p_idx]
        shape = p.new_shape()
        shape.draw_line(pymupdf.Point(MARGIN_LEFT, FOOTER_TOP), pymupdf.Point(MARGIN_RIGHT, FOOTER_TOP))
        shape.finish(color=COLOR_BORDER, width=0.5)
        shape.commit()

        p.insert_text(
            (MARGIN_LEFT, FOOTER_TOP + 13),
            f"{s['footer_brand']} • {mode_label} • Neuro-Symbolic Engine",
            fontname=FN_REG,
            fontsize=7.0,
            color=COLOR_MUTED,
        )
        page_str = s["page_label"].format(cur=p_idx + 1, total=total_pages)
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
