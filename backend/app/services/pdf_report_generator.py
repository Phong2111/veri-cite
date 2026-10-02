"""
PDF Report Generator Service for VeriCite.

Generates publication-quality, paginated Academic Citation & Source Verification
audit reports using PyMuPDF (vector rendering, custom typography, status badges,
scorecard metrics, and forensic claim audit trail). Supports UTF-8 / Vietnamese diacritics.
"""

import os
from typing import Optional
import unicodedata
import pymupdf

from backend.app.schemas.api_response import AnalysisReportResponse, CitationResponse

# Candidate TrueType fonts with full Unicode / Vietnamese diacritic support
_REGULAR_FONTS = [
    "C:/Windows/Fonts/arial.ttf",
    "C:/Windows/Fonts/segoeui.ttf",
    "C:/Windows/Fonts/tahoma.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
]
_BOLD_FONTS = [
    "C:/Windows/Fonts/arialbd.ttf",
    "C:/Windows/Fonts/segoeuib.ttf",
    "C:/Windows/Fonts/tahomabd.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]
_ITALIC_FONTS = [
    "C:/Windows/Fonts/ariali.ttf",
    "C:/Windows/Fonts/segoeuii.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf",
]


def _find_font(candidates: list[str]) -> Optional[str]:
    for p in candidates:
        if os.path.exists(p):
            return p
    return None


def generate_report_pdf(report: AnalysisReportResponse) -> bytes:
    """
    Generate a complete, professionally formatted PDF verification report.

    Args:
        report: The AnalysisReportResponse data object.

    Returns:
        bytes: Raw PDF file bytes ready for download or streaming.
    """
    doc = pymupdf.open()

    regular_font_file = _find_font(_REGULAR_FONTS)
    bold_font_file = _find_font(_BOLD_FONTS)
    italic_font_file = _find_font(_ITALIC_FONTS)

    # ── Color Palette ────────────────────────────────────────────────────────
    COLOR_PRIMARY = (0.09, 0.12, 0.20)     # Slate 900
    COLOR_SECONDARY = (0.28, 0.35, 0.45)   # Slate 600
    COLOR_MUTED = (0.50, 0.55, 0.62)       # Slate 500
    COLOR_BORDER = (0.85, 0.88, 0.92)      # Slate 200
    COLOR_CARD_BG = (0.97, 0.98, 0.99)     # Slate 50
    COLOR_BRAND = (0.25, 0.35, 0.92)       # Indigo 600
    COLOR_BRAND_LIGHT = (0.93, 0.95, 1.0)  # Indigo 50

    # Status colors: (text_color, bg_color, border_color)
    STATUS_PALETTE = {
        "VERIFIED": ((0.05, 0.55, 0.28), (0.93, 0.98, 0.95), (0.65, 0.88, 0.75)),
        "SUSPICIOUS": ((0.80, 0.48, 0.05), (1.00, 0.98, 0.92), (0.95, 0.82, 0.55)),
        "HALLUCINATED": ((0.82, 0.15, 0.18), (1.00, 0.93, 0.94), (0.96, 0.65, 0.70)),
        "METADATA_MISMATCH": ((0.75, 0.40, 0.10), (1.00, 0.96, 0.92), (0.95, 0.78, 0.60)),
        "UNVERIFIABLE": ((0.40, 0.45, 0.55), (0.95, 0.96, 0.98), (0.82, 0.85, 0.90)),
        "UNVERIFIED": ((0.40, 0.45, 0.55), (0.95, 0.96, 0.98), (0.82, 0.85, 0.90)),
    }

    PAGE_WIDTH = 595.28
    PAGE_HEIGHT = 841.89
    MARGIN_LEFT = 40.0
    MARGIN_RIGHT = 555.28
    CONTENT_WIDTH = MARGIN_RIGHT - MARGIN_LEFT
    FOOTER_TOP = 804.0

    current_page = None
    y = 0.0

    def clean_str(s: Optional[str]) -> str:
        """Sanitize text for PDF font rendering."""
        if not s:
            return ""
        if regular_font_file:
            # Full unicode font available
            return s.strip()
        # Fallback to normalized ASCII if no system unicode font
        return (
            unicodedata.normalize("NFKD", s)
            .encode("ascii", "ignore")
            .decode("ascii")
            .strip()
        )

    def add_page():
        nonlocal current_page, y
        current_page = doc.new_page(width=PAGE_WIDTH, height=PAGE_HEIGHT)
        if regular_font_file:
            current_page.insert_font(fontname="u-reg", fontfile=regular_font_file)
        if bold_font_file:
            current_page.insert_font(fontname="u-bold", fontfile=bold_font_file)
        if italic_font_file:
            current_page.insert_font(fontname="u-it", fontfile=italic_font_file)
        y = 36.0
        return current_page

    FN_REG = "u-reg" if regular_font_file else "helv"
    FN_BOLD = "u-bold" if bold_font_file else "hebo"
    FN_IT = "u-it" if italic_font_file else "tiit"
    FN_MONO = "courier"

    def draw_header(is_first_page: bool):
        nonlocal y
        # Top brand stripe
        shape = current_page.new_shape()
        shape.draw_rect(pymupdf.Rect(MARGIN_LEFT, y, MARGIN_RIGHT, y + 4))
        shape.finish(fill=COLOR_BRAND)
        shape.commit()
        y += 12.0

        # Brand header line
        current_page.insert_text(
            (MARGIN_LEFT, y + 14),
            "VERICITE",
            fontname=FN_BOLD,
            fontsize=17,
            color=COLOR_PRIMARY,
        )
        current_page.insert_text(
            (MARGIN_LEFT + 92, y + 13),
            "— Academic Citation & Source Verification",
            fontname=FN_REG,
            fontsize=9.5,
            color=COLOR_MUTED,
        )

        # Right audit tag
        tag_text = "OFFICIAL AUDIT REPORT"
        tag_w = 114.0
        shape = current_page.new_shape()
        shape.draw_rect(pymupdf.Rect(MARGIN_RIGHT - tag_w, y, MARGIN_RIGHT, y + 18))
        shape.finish(fill=COLOR_BRAND_LIGHT, color=COLOR_BRAND, width=0.75)
        shape.commit()
        current_page.insert_text(
            (MARGIN_RIGHT - tag_w + 8, y + 12),
            tag_text,
            fontname=FN_BOLD,
            fontsize=7.5,
            color=COLOR_BRAND,
        )
        y += 24.0

        # Meta summary card
        card_h = 36.0
        shape = current_page.new_shape()
        shape.draw_rect(pymupdf.Rect(MARGIN_LEFT, y, MARGIN_RIGHT, y + card_h))
        shape.finish(fill=COLOR_CARD_BG, color=COLOR_BORDER, width=0.75)
        shape.commit()

        col1_x = MARGIN_LEFT + 10
        col2_x = MARGIN_LEFT + 250
        col3_x = MARGIN_LEFT + 400

        current_page.insert_text((col1_x, y + 14), "Document:", fontname=FN_BOLD, fontsize=8, color=COLOR_SECONDARY)
        cleaned_fn = clean_str(report.filename)
        doc_name = cleaned_fn if len(cleaned_fn) <= 36 else cleaned_fn[:33] + "..."
        current_page.insert_text((col1_x + 50, y + 14), doc_name, fontname=FN_REG, fontsize=8.5, color=COLOR_PRIMARY)

        current_page.insert_text((col1_x, y + 27), "Report ID:", fontname=FN_BOLD, fontsize=8, color=COLOR_SECONDARY)
        current_page.insert_text((col1_x + 50, y + 27), report.id, fontname=FN_MONO, fontsize=8, color=COLOR_SECONDARY)

        current_page.insert_text((col2_x, y + 14), "Analyzed:", fontname=FN_BOLD, fontsize=8, color=COLOR_SECONDARY)
        current_page.insert_text((col2_x + 48, y + 14), clean_str(str(report.uploadDate)), fontname=FN_REG, fontsize=8.5, color=COLOR_PRIMARY)

        current_page.insert_text((col2_x, y + 27), "Engine:", fontname=FN_BOLD, fontsize=8, color=COLOR_SECONDARY)
        current_page.insert_text((col2_x + 48, y + 27), "Neuro-Symbolic v1.0", fontname=FN_REG, fontsize=8.5, color=COLOR_PRIMARY)

        current_page.insert_text((col3_x, y + 14), "Status:", fontname=FN_BOLD, fontsize=8, color=COLOR_SECONDARY)
        current_page.insert_text((col3_x + 36, y + 14), str(report.status), fontname=FN_BOLD, fontsize=8.5, color=(0.05, 0.55, 0.28))

        current_page.insert_text((col3_x, y + 27), "File Size:", fontname=FN_BOLD, fontsize=8, color=COLOR_SECONDARY)
        current_page.insert_text((col3_x + 42, y + 27), clean_str(str(report.fileSize or "N/A")), fontname=FN_REG, fontsize=8.5, color=COLOR_SECONDARY)

        y += card_h + 12.0

    def draw_scorecard():
        nonlocal y
        card_h = 68.0
        shape = current_page.new_shape()
        shape.draw_rect(pymupdf.Rect(MARGIN_LEFT, y, MARGIN_RIGHT, y + card_h))
        shape.finish(fill=(1.0, 1.0, 1.0), color=COLOR_BORDER, width=1.0)
        shape.commit()

        # Left Score Badge
        score = report.integrityScore
        if score >= 80:
            score_col, score_bg, score_border = STATUS_PALETTE["VERIFIED"]
            verdict_text = "HIGH INTEGRITY"
        elif score >= 50:
            score_col, score_bg, score_border = STATUS_PALETTE["SUSPICIOUS"]
            verdict_text = "MODERATE RISK"
        else:
            score_col, score_bg, score_border = STATUS_PALETTE["HALLUCINATED"]
            verdict_text = "HIGH FABRICATION RISK"

        badge_w = 145.0
        shape = current_page.new_shape()
        shape.draw_rect(pymupdf.Rect(MARGIN_LEFT + 8, y + 8, MARGIN_LEFT + badge_w, y + card_h - 8))
        shape.finish(fill=score_bg, color=score_border, width=0.75)
        shape.commit()

        current_page.insert_text(
            (MARGIN_LEFT + 16, y + 21),
            "ACADEMIC INTEGRITY",
            fontname=FN_BOLD,
            fontsize=7,
            color=score_col,
        )
        current_page.insert_text(
            (MARGIN_LEFT + 16, y + 42),
            f"{score}",
            fontname=FN_BOLD,
            fontsize=22,
            color=score_col,
        )
        current_page.insert_text(
            (MARGIN_LEFT + 56, y + 42),
            "/ 100",
            fontname=FN_REG,
            fontsize=11,
            color=COLOR_MUTED,
        )
        current_page.insert_text(
            (MARGIN_LEFT + 16, y + 54),
            verdict_text,
            fontname=FN_BOLD,
            fontsize=7.5,
            color=score_col,
        )

        # Right Metric Counters (4 boxes)
        stats = [
            ("TOTAL CITATIONS", str(report.totalCitations), COLOR_PRIMARY),
            ("VERIFIED", str(report.verified), STATUS_PALETTE["VERIFIED"][0]),
            ("SUSPICIOUS", str(report.suspicious), STATUS_PALETTE["SUSPICIOUS"][0]),
            ("FABRICATED", str(report.hallucinated), STATUS_PALETTE["HALLUCINATED"][0]),
        ]

        stat_start_x = MARGIN_LEFT + badge_w + 14
        stat_w = (MARGIN_RIGHT - stat_start_x - 10) / 4.0
        for i, (label, val, col) in enumerate(stats):
            sx = stat_start_x + i * stat_w
            shape = current_page.new_shape()
            shape.draw_rect(pymupdf.Rect(sx, y + 8, sx + stat_w - 6, y + card_h - 8))
            shape.finish(fill=COLOR_CARD_BG, color=COLOR_BORDER, width=0.5)
            shape.commit()

            current_page.insert_text((sx + 6, y + 22), label, fontname=FN_BOLD, fontsize=6.5, color=COLOR_MUTED)
            current_page.insert_text((sx + 6, y + 45), val, fontname=FN_BOLD, fontsize=18, color=col)

        y += card_h + 14.0

    def draw_citation_card(cit: CitationResponse, index: int):
        nonlocal y

        has_claim = bool(cit.claimSentence)
        has_abstract = bool(cit.sourceAbstract)
        has_rule = bool(cit.decisionRule)

        base_h = 92.0
        claim_h = 32.0 if has_claim else 0.0
        abstract_h = 32.0 if has_abstract else 0.0
        rule_h = 12.0 if has_rule else 0.0
        card_h = base_h + claim_h + abstract_h + rule_h

        # Page boundary check
        if y + card_h > FOOTER_TOP - 16:
            add_page()
            draw_header(is_first_page=False)
            current_page.insert_text(
                (MARGIN_LEFT, y + 10),
                "CITATION AUDIT TRAIL (CONTINUED)",
                fontname=FN_BOLD,
                fontsize=11,
                color=COLOR_PRIMARY,
            )
            y += 22.0

        st = cit.status.upper()
        text_col, bg_col, border_col = STATUS_PALETTE.get(st, STATUS_PALETTE["UNVERIFIABLE"])

        card_rect = pymupdf.Rect(MARGIN_LEFT, y, MARGIN_RIGHT, y + card_h)
        shape = current_page.new_shape()
        shape.draw_rect(card_rect)
        shape.finish(fill=(1.0, 1.0, 1.0), color=border_col, width=1.0)
        shape.commit()

        # Left status indicator bar
        shape = current_page.new_shape()
        shape.draw_rect(pymupdf.Rect(MARGIN_LEFT, y, MARGIN_LEFT + 4, y + card_h))
        shape.finish(fill=text_col)
        shape.commit()

        # Marker & Badge
        cy = y + 14.0
        marker = clean_str(cit.marker) or f"[{index + 1}]"
        current_page.insert_text((MARGIN_LEFT + 12, cy), marker, fontname=FN_BOLD, fontsize=11, color=COLOR_PRIMARY)

        # Status Pill Badge
        badge_w = 92.0
        bx = MARGIN_RIGHT - badge_w - 8
        shape = current_page.new_shape()
        shape.draw_rect(pymupdf.Rect(bx, cy - 10, bx + badge_w, cy + 5))
        shape.finish(fill=bg_col, color=border_col, width=0.5)
        shape.commit()
        current_page.insert_text((bx + 8, cy - 1), f"● {st}", fontname=FN_BOLD, fontsize=7.5, color=text_col)

        # Title
        title_rect = pymupdf.Rect(MARGIN_LEFT + 38, cy - 11, bx - 8, cy + 8)
        raw_title = clean_str(cit.title or cit.citationText or "Untitled Citation")
        current_page.insert_textbox(title_rect, raw_title, fontname=FN_BOLD, fontsize=9.5, color=COLOR_PRIMARY)
        cy += 14.0

        # Authors & Year & Venue
        cleaned_authors = [clean_str(a) for a in cit.authors]
        authors_str = ", ".join(cleaned_authors[:3]) if cleaned_authors else "Unknown Authors"
        if len(cleaned_authors) > 3:
            authors_str += " et al."
        meta_str = f"Authors: {authors_str}"
        if cit.year:
            meta_str += f" • Year: {cit.year}"
        if cit.venue:
            meta_str += f" • Venue: {clean_str(cit.venue)}"
        current_page.insert_text((MARGIN_LEFT + 12, cy), meta_str[:90], fontname=FN_REG, fontsize=8, color=COLOR_SECONDARY)
        cy += 12.0

        # DOI / URL
        if cit.doi or cit.url:
            link_url = cit.url or (f"https://doi.org/{cit.doi}" if cit.doi else "")
            link_display = f"DOI: {cit.doi}" if cit.doi else f"Link: {link_url}"
            current_page.insert_text((MARGIN_LEFT + 12, cy), link_display[:90], fontname=FN_REG, fontsize=7.5, color=COLOR_BRAND)
            link_rect = pymupdf.Rect(MARGIN_LEFT + 12, cy - 8, MARGIN_LEFT + 320, cy + 2)
            current_page.insert_link({"kind": pymupdf.LINK_URI, "from": link_rect, "uri": link_url})
            cy += 12.0

        # Forensic metrics bar (2 clean rows to prevent overlapping)
        metric_bar_h = 24.0
        shape = current_page.new_shape()
        shape.draw_rect(pymupdf.Rect(MARGIN_LEFT + 10, cy - 2, MARGIN_RIGHT - 10, cy + metric_bar_h))
        shape.finish(fill=COLOR_CARD_BG, color=COLOR_BORDER, width=0.5)
        shape.commit()

        src_text = f"Source: {cit.apiSource or 'Not Found'}"
        exist_text = f"Existence: {'Verified' if cit.existenceVerified else 'Unverified'}"
        sim_text = f"Similarity: {cit.semanticSimilarity:.2f}" if cit.semanticSimilarity is not None else "Similarity: N/A"
        nli_text = f"NLI: {cit.nliLabel or 'N/A'}"
        conf_text = f"Confidence: {int(cit.confidence * 100)}%" if cit.confidence else "Confidence: N/A"

        fx = MARGIN_LEFT + 16
        current_page.insert_text((fx, cy + 8), src_text[:45], fontname=FN_BOLD, fontsize=7, color=COLOR_SECONDARY)
        current_page.insert_text((fx + 240, cy + 8), exist_text, fontname=FN_BOLD, fontsize=7, color=COLOR_SECONDARY)
        current_page.insert_text((fx, cy + 19), sim_text, fontname=FN_BOLD, fontsize=7, color=COLOR_SECONDARY)
        current_page.insert_text((fx + 120, cy + 19), nli_text, fontname=FN_BOLD, fontsize=7, color=COLOR_SECONDARY)
        current_page.insert_text((fx + 240, cy + 19), conf_text, fontname=FN_BOLD, fontsize=7, color=COLOR_SECONDARY)
        cy += metric_bar_h + 8.0

        # In-text Claim Box
        if has_claim:
            shape = current_page.new_shape()
            shape.draw_rect(pymupdf.Rect(MARGIN_LEFT + 10, cy - 2, MARGIN_RIGHT - 10, cy + 22))
            shape.finish(fill=(0.98, 0.98, 1.0), color=(0.88, 0.90, 0.96), width=0.5)
            shape.commit()
            current_page.insert_text((MARGIN_LEFT + 14, cy + 6), "In-Text Claim Context:", fontname=FN_BOLD, fontsize=7, color=COLOR_BRAND)
            cleaned_claim = clean_str(cit.claimSentence)
            claim_txt = cleaned_claim[:140] + ("..." if len(cleaned_claim) > 140 else "")
            current_page.insert_text((MARGIN_LEFT + 14, cy + 17), f'"{claim_txt}"', fontname=FN_IT, fontsize=7.5, color=COLOR_PRIMARY)
            cy += 28.0

        # Source Abstract Snippet
        if has_abstract:
            shape = current_page.new_shape()
            shape.draw_rect(pymupdf.Rect(MARGIN_LEFT + 10, cy - 2, MARGIN_RIGHT - 10, cy + 22))
            shape.finish(fill=(0.98, 0.99, 0.98), color=(0.88, 0.94, 0.88), width=0.5)
            shape.commit()
            current_page.insert_text((MARGIN_LEFT + 14, cy + 6), "Verified Source Abstract Snippet:", fontname=FN_BOLD, fontsize=7, color=(0.05, 0.55, 0.28))
            cleaned_abs = clean_str(cit.sourceAbstract)
            abs_txt = cleaned_abs[:140] + ("..." if len(cleaned_abs) > 140 else "")
            current_page.insert_text((MARGIN_LEFT + 14, cy + 17), f'"{abs_txt}"', fontname=FN_REG, fontsize=7.5, color=COLOR_SECONDARY)
            cy += 28.0

        # Verdict Explanation
        expl_text = clean_str(cit.explanation) or "No anomaly detected."
        current_page.insert_text((MARGIN_LEFT + 12, cy + 4), f"Verdict Explanation: {expl_text}"[:115], fontname=FN_REG, fontsize=7.5, color=COLOR_SECONDARY)

        if has_rule:
            cy += 11.0
            current_page.insert_text((MARGIN_LEFT + 12, cy + 4), f"Engine Rule: {cit.decisionRule}"[:115], fontname=FN_MONO, fontsize=6.8, color=COLOR_MUTED)

        y += card_h + 10.0

    # ── Render Pages ─────────────────────────────────────────────────────────
    add_page()
    draw_header(is_first_page=True)
    draw_scorecard()

    # Section Heading
    current_page.insert_text(
        (MARGIN_LEFT, y + 10),
        f"CITATION AUDIT TRAIL ({report.totalCitations} CITATIONS)",
        fontname=FN_BOLD,
        fontsize=11,
        color=COLOR_PRIMARY,
    )
    y += 22.0

    if not report.citations:
        shape = current_page.new_shape()
        shape.draw_rect(pymupdf.Rect(MARGIN_LEFT, y, MARGIN_RIGHT, y + 46))
        shape.finish(fill=COLOR_CARD_BG, color=COLOR_BORDER, width=0.75)
        shape.commit()
        current_page.insert_text(
            (MARGIN_LEFT + 20, y + 26),
            "No citation references were detected in this document.",
            fontname=FN_REG,
            fontsize=10,
            color=COLOR_MUTED,
        )
        y += 56.0
    else:
        for idx, citation in enumerate(report.citations):
            draw_citation_card(citation, idx)

    # ── Footers on all pages ─────────────────────────────────────────────────
    total_pages = len(doc)
    for p_idx in range(total_pages):
        p = doc[p_idx]
        shape = p.new_shape()
        shape.draw_line(pymupdf.Point(MARGIN_LEFT, FOOTER_TOP), pymupdf.Point(MARGIN_RIGHT, FOOTER_TOP))
        shape.finish(color=COLOR_BORDER, width=0.5)
        shape.commit()

        p.insert_text(
            (MARGIN_LEFT, FOOTER_TOP + 14),
            "VeriCite Academic Integrity Platform • Generated via Neuro-Symbolic Verification Engine",
            fontname=FN_REG,
            fontsize=7.5,
            color=COLOR_MUTED,
        )
        page_str = f"Page {p_idx + 1} of {total_pages}"
        p.insert_text(
            (MARGIN_RIGHT - 55, FOOTER_TOP + 14),
            page_str,
            fontname=FN_BOLD,
            fontsize=7.5,
            color=COLOR_SECONDARY,
        )

    try:
        doc.subset_fonts()
    except Exception:
        pass

    pdf_bytes = doc.tobytes(deflate=True, garbage=4)
    doc.close()
    return pdf_bytes
