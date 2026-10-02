import pymupdf
from backend.app.schemas.api_response import AnalysisReportResponse, CitationResponse

def generate_report_pdf(report: AnalysisReportResponse) -> bytes:
    doc = pymupdf.open()
    
    # Colors (0.0 to 1.0)
    COLOR_PRIMARY = (0.09, 0.12, 0.20)      # Slate 900
    COLOR_SECONDARY = (0.28, 0.35, 0.45)    # Slate 600
    COLOR_MUTED = (0.50, 0.55, 0.62)        # Slate 500
    COLOR_BORDER = (0.85, 0.88, 0.92)       # Slate 200
    COLOR_CARD_BG = (0.97, 0.98, 0.99)      # Slate 50
    COLOR_BRAND = (0.25, 0.35, 0.92)        # Indigo 600
    
    # Status colors: (text_color, bg_color, border_color)
    STATUS_PALETTE = {
        "VERIFIED": ((0.05, 0.55, 0.28), (0.93, 0.98, 0.95), (0.65, 0.88, 0.75)),
        "SUSPICIOUS": ((0.80, 0.48, 0.05), (1.00, 0.98, 0.92), (0.95, 0.82, 0.55)),
        "HALLUCINATED": ((0.82, 0.15, 0.18), (1.00, 0.93, 0.94), (0.96, 0.65, 0.70)),
        "METADATA_MISMATCH": ((0.75, 0.40, 0.10), (1.00, 0.96, 0.92), (0.95, 0.78, 0.60)),
        "UNVERIFIABLE": ((0.40, 0.45, 0.55), (0.95, 0.96, 0.98), (0.82, 0.85, 0.90)),
    }
    
    PAGE_WIDTH = 595.28
    PAGE_HEIGHT = 841.89
    MARGIN_LEFT = 40.0
    MARGIN_RIGHT = 555.28
    CONTENT_WIDTH = MARGIN_RIGHT - MARGIN_LEFT
    FOOTER_TOP = 800.0
    
    current_page = None
    y = 0.0
    
    def add_page():
        nonlocal current_page, y
        current_page = doc.new_page(width=PAGE_WIDTH, height=PAGE_HEIGHT)
        y = 40.0
        return current_page

    def draw_header(is_first_page: bool):
        nonlocal y
        # Top brand stripe
        shape = current_page.new_shape()
        shape.draw_rect(pymupdf.Rect(MARGIN_LEFT, y, MARGIN_RIGHT, y + 4))
        shape.finish(fill=COLOR_BRAND)
        shape.commit()
        y += 14.0
        
        # Brand logo / title
        current_page.insert_text(
            (MARGIN_LEFT, y + 14),
            "VERICITE",
            fontname="hebo",
            fontsize=18,
            color=COLOR_PRIMARY,
        )
        current_page.insert_text(
            (MARGIN_LEFT + 95, y + 13),
            "— Academic Citation & Source Verification",
            fontname="helv",
            fontsize=10,
            color=COLOR_MUTED,
        )
        
        # Right tag
        tag_text = "OFFICIAL AUDIT REPORT"
        tag_w = 110.0
        shape = current_page.new_shape()
        shape.draw_rect(pymupdf.Rect(MARGIN_RIGHT - tag_w, y, MARGIN_RIGHT, y + 18))
        shape.finish(fill=(0.93, 0.95, 1.0), color=COLOR_BRAND, width=0.75)
        shape.commit()
        current_page.insert_text(
            (MARGIN_RIGHT - tag_w + 8, y + 12),
            tag_text,
            fontname="hebo",
            fontsize=7.5,
            color=COLOR_BRAND,
        )
        y += 26.0
        
        # Meta info box
        shape = current_page.new_shape()
        shape.draw_rect(pymupdf.Rect(MARGIN_LEFT, y, MARGIN_RIGHT, y + 36))
        shape.finish(fill=COLOR_CARD_BG, color=COLOR_BORDER, width=0.75)
        shape.commit()
        
        col1_x = MARGIN_LEFT + 10
        col2_x = MARGIN_LEFT + 260
        col3_x = MARGIN_LEFT + 400
        
        current_page.insert_text((col1_x, y + 14), "Document:", fontname="hebo", fontsize=8, color=COLOR_SECONDARY)
        doc_name = report.filename if len(report.filename) <= 38 else report.filename[:35] + "..."
        current_page.insert_text((col1_x + 50, y + 14), doc_name, fontname="helv", fontsize=8.5, color=COLOR_PRIMARY)
        
        current_page.insert_text((col1_x, y + 27), "Report ID:", fontname="hebo", fontsize=8, color=COLOR_SECONDARY)
        current_page.insert_text((col1_x + 50, y + 27), report.id, fontname="courier", fontsize=8, color=COLOR_SECONDARY)
        
        current_page.insert_text((col2_x, y + 14), "Analyzed:", fontname="hebo", fontsize=8, color=COLOR_SECONDARY)
        current_page.insert_text((col2_x + 48, y + 14), str(report.uploadDate), fontname="helv", fontsize=8.5, color=COLOR_PRIMARY)
        
        current_page.insert_text((col2_x, y + 27), "Engine:", fontname="hebo", fontsize=8, color=COLOR_SECONDARY)
        current_page.insert_text((col2_x + 48, y + 27), "Neuro-Symbolic v1.0", fontname="helv", fontsize=8.5, color=COLOR_PRIMARY)
        
        current_page.insert_text((col3_x, y + 14), "Status:", fontname="hebo", fontsize=8, color=COLOR_SECONDARY)
        current_page.insert_text((col3_x + 36, y + 14), str(report.status), fontname="hebo", fontsize=8.5, color=(0.05, 0.55, 0.28))
        
        current_page.insert_text((col3_x, y + 27), "File Size:", fontname="hebo", fontsize=8, color=COLOR_SECONDARY)
        current_page.insert_text((col3_x + 42, y + 27), str(report.fileSize or "N/A"), fontname="helv", fontsize=8.5, color=COLOR_SECONDARY)
        
        y += 46.0

    def draw_scorecard():
        nonlocal y
        card_h = 70.0
        shape = current_page.new_shape()
        shape.draw_rect(pymupdf.Rect(MARGIN_LEFT, y, MARGIN_RIGHT, y + card_h))
        shape.finish(fill=(1.0, 1.0, 1.0), color=COLOR_BORDER, width=1.0)
        shape.commit()
        
        # Left Score Badge Block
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
            (MARGIN_LEFT + 16, y + 22),
            "ACADEMIC INTEGRITY",
            fontname="hebo",
            fontsize=7,
            color=score_col,
        )
        current_page.insert_text(
            (MARGIN_LEFT + 16, y + 43),
            f"{score}",
            fontname="hebo",
            fontsize=22,
            color=score_col,
        )
        current_page.insert_text(
            (MARGIN_LEFT + 56, y + 43),
            "/ 100",
            fontname="helv",
            fontsize=11,
            color=COLOR_MUTED,
        )
        current_page.insert_text(
            (MARGIN_LEFT + 16, y + 55),
            verdict_text,
            fontname="hebo",
            fontsize=7.5,
            color=score_col,
        )
        
        # Right metrics counters (4 boxes)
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
            
            current_page.insert_text((sx + 6, y + 23), label, fontname="hebo", fontsize=6.5, color=COLOR_MUTED)
            current_page.insert_text((sx + 6, y + 46), val, fontname="hebo", fontsize=18, color=col)
            
        y += card_h + 16.0

    def draw_citation_item(cit: CitationResponse, index: int):
        nonlocal y
        # Estimate height needed for citation card:
        # Title & Meta: ~30
        # Metrics: ~20
        # Claim box: ~30-40 (if present)
        # Explanation: ~30-40
        # Total estimated: 130-170 pt.
        has_claim = bool(cit.claimSentence)
        has_abstract = bool(cit.sourceAbstract)
        extra_h = (32 if has_claim else 0) + (32 if has_abstract else 0)
        card_h = 105.0 + extra_h
        
        if y + card_h > FOOTER_TOP - 20:
            add_page()
            draw_header(is_first_page=False)
            current_page.insert_text(
                (MARGIN_LEFT, y + 10),
                "CITATION AUDIT TRAIL (CONTINUED)",
                fontname="hebo",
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
        
        # Marker & Status Badge
        cy = y + 14.0
        marker = cit.marker or f"[{index + 1}]"
        current_page.insert_text((MARGIN_LEFT + 12, cy), marker, fontname="hebo", fontsize=11, color=COLOR_PRIMARY)
        
        # Status Pill Badge
        badge_w = 90.0
        bx = MARGIN_RIGHT - badge_w - 8
        shape = current_page.new_shape()
        shape.draw_rect(pymupdf.Rect(bx, cy - 10, bx + badge_w, cy + 5))
        shape.finish(fill=bg_col, color=border_col, width=0.5)
        shape.commit()
        current_page.insert_text((bx + 8, cy - 1), f"● {st}", fontname="hebo", fontsize=7.5, color=text_col)
        
        # Title
        title_rect = pymupdf.Rect(MARGIN_LEFT + 38, cy - 11, bx - 8, cy + 8)
        raw_title = cit.title or cit.citationText or "Untitled Citation"
        current_page.insert_textbox(title_rect, raw_title, fontname="hebo", fontsize=9.5, color=COLOR_PRIMARY)
        cy += 14.0
        
        # Authors & Year & Venue
        authors_str = ", ".join(cit.authors[:3]) if cit.authors else "Unknown Authors"
        if len(cit.authors) > 3:
            authors_str += " et al."
        meta_str = f"Authors: {authors_str}"
        if cit.year:
            meta_str += f" • Year: {cit.year}"
        if cit.venue:
            meta_str += f" • Venue: {cit.venue}"
        current_page.insert_text((MARGIN_LEFT + 12, cy), meta_str[:90], fontname="helv", fontsize=8, color=COLOR_SECONDARY)
        cy += 12.0
        
        # DOI / URL if present
        if cit.doi or cit.url:
            link_url = cit.url or (f"https://doi.org/{cit.doi}" if cit.doi else "")
            link_display = f"DOI: {cit.doi}" if cit.doi else f"Link: {link_url}"
            current_page.insert_text((MARGIN_LEFT + 12, cy), link_display[:90], fontname="helv", fontsize=7.5, color=COLOR_BRAND)
            # Add clickable link
            link_rect = pymupdf.Rect(MARGIN_LEFT + 12, cy - 8, MARGIN_LEFT + 300, cy + 2)
            current_page.insert_link({"kind": pymupdf.LINK_URI, "from": link_rect, "uri": link_url})
            cy += 12.0
            
        # Forensic metrics bar
        shape = current_page.new_shape()
        shape.draw_rect(pymupdf.Rect(MARGIN_LEFT + 10, cy - 2, MARGIN_RIGHT - 10, cy + 14))
        shape.finish(fill=COLOR_CARD_BG, color=COLOR_BORDER, width=0.5)
        shape.commit()
        
        src_text = f"Source: {cit.apiSource or 'Not Found'}"
        exist_text = f"Existence: {'Verified' if cit.existenceVerified else 'Unverified'}"
        sim_text = f"Similarity: {cit.semanticSimilarity:.2f}" if cit.semanticSimilarity is not None else "Similarity: N/A"
        nli_text = f"NLI: {cit.nliLabel or 'N/A'}"
        conf_text = f"Confidence: {int(cit.confidence * 100)}%" if cit.confidence else "Confidence: N/A"
        
        fx = MARGIN_LEFT + 14
        current_page.insert_text((fx, cy + 9), src_text, fontname="hebo", fontsize=7, color=COLOR_SECONDARY)
        current_page.insert_text((fx + 115, cy + 9), exist_text, fontname="hebo", fontsize=7, color=COLOR_SECONDARY)
        current_page.insert_text((fx + 215, cy + 9), sim_text, fontname="hebo", fontsize=7, color=COLOR_SECONDARY)
        current_page.insert_text((fx + 305, cy + 9), nli_text, fontname="hebo", fontsize=7, color=COLOR_SECONDARY)
        current_page.insert_text((fx + 380, cy + 9), conf_text, fontname="hebo", fontsize=7, color=COLOR_SECONDARY)
        cy += 20.0
        
        # In-text Claim Box
        if has_claim:
            shape = current_page.new_shape()
            shape.draw_rect(pymupdf.Rect(MARGIN_LEFT + 10, cy - 2, MARGIN_RIGHT - 10, cy + 22))
            shape.finish(fill=(0.98, 0.98, 1.0), color=(0.88, 0.90, 0.96), width=0.5)
            shape.commit()
            current_page.insert_text((MARGIN_LEFT + 14, cy + 6), "In-Text Claim Context:", fontname="hebo", fontsize=7, color=COLOR_BRAND)
            claim_txt = cit.claimSentence[:140] + ("..." if len(cit.claimSentence) > 140 else "")
            current_page.insert_text((MARGIN_LEFT + 14, cy + 17), f'"{claim_txt}"', fontname="tiit", fontsize=7.5, color=COLOR_PRIMARY)
            cy += 27.0
            
        # Source Abstract / Matching context snippet
        if has_abstract:
            shape = current_page.new_shape()
            shape.draw_rect(pymupdf.Rect(MARGIN_LEFT + 10, cy - 2, MARGIN_RIGHT - 10, cy + 22))
            shape.finish(fill=(0.98, 0.99, 0.98), color=(0.88, 0.94, 0.88), width=0.5)
            shape.commit()
            current_page.insert_text((MARGIN_LEFT + 14, cy + 6), "Verified Source Abstract Snippet:", fontname="hebo", fontsize=7, color=(0.05, 0.55, 0.28))
            abs_txt = cit.sourceAbstract[:140] + ("..." if len(cit.sourceAbstract) > 140 else "")
            current_page.insert_text((MARGIN_LEFT + 14, cy + 17), f'"{abs_txt}"', fontname="helv", fontsize=7.5, color=COLOR_SECONDARY)
            cy += 27.0
            
        # Explanation & Decision Rule
        expl_text = cit.explanation or "No anomaly detected."
        current_page.insert_text((MARGIN_LEFT + 12, cy + 4), f"Verdict Explanation: {expl_text}"[:115], fontname="helv", fontsize=7.5, color=COLOR_SECONDARY)
        if cit.decisionRule:
            cy += 11.0
            current_page.insert_text((MARGIN_LEFT + 12, cy + 4), f"Engine Rule: {cit.decisionRule}"[:115], fontname="courier", fontsize=6.8, color=COLOR_MUTED)
            
        y += card_h + 10.0

    # Start generation
    add_page()
    draw_header(is_first_page=True)
    draw_scorecard()
    
    # Section Heading
    current_page.insert_text(
        (MARGIN_LEFT, y + 10),
        f"CITATION AUDIT TRAIL ({report.totalCitations} CITATIONS)",
        fontname="hebo",
        fontsize=11,
        color=COLOR_PRIMARY,
    )
    y += 22.0
    
    if not report.citations:
        shape = current_page.new_shape()
        shape.draw_rect(pymupdf.Rect(MARGIN_LEFT, y, MARGIN_RIGHT, y + 50))
        shape.finish(fill=COLOR_CARD_BG, color=COLOR_BORDER, width=0.75)
        shape.commit()
        current_page.insert_text(
            (MARGIN_LEFT + 20, y + 28),
            "No citation references were detected in this document.",
            fontname="helv",
            fontsize=10,
            color=COLOR_MUTED,
        )
        y += 60.0
    else:
        for idx, citation in enumerate(report.citations):
            draw_citation_item(citation, idx)
            
    # Draw Footers on all pages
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
            fontname="helv",
            fontsize=7.5,
            color=COLOR_MUTED,
        )
        page_str = f"Page {p_idx + 1} of {total_pages}"
        p.insert_text(
            (MARGIN_RIGHT - 55, FOOTER_TOP + 14),
            page_str,
            fontname="hebo",
            fontsize=7.5,
            color=COLOR_SECONDARY,
        )
        
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes

def test_prototype():
    report = AnalysisReportResponse(
        id="rep-12345",
        documentId="doc-12345",
        filename="Machine_Learning_Thesis_Draft.pdf",
        fileSize="1.8 MB",
        uploadDate="2026-10-02 10:30",
        status="COMPLETED",
        totalCitations=2,
        verified=1,
        suspicious=1,
        hallucinated=0,
        integrityScore=75,
        createdAt="2026-10-02T10:30:00Z",
        citations=[
            CitationResponse(
                id="cit-1",
                ref_id="ref-1",
                citationText="Vaswani, A. et al. (2017). Attention is all you need. NeurIPS.",
                marker="[1]",
                title="Attention Is All You Need",
                authors=["Vaswani, Ashish", "Shazeer, Noam", "Parmar, Niki"],
                year=2017,
                doi="10.48550/arXiv.1706.03762",
                url="https://arxiv.org/abs/1706.03762",
                status="VERIFIED",
                existenceVerified=True,
                apiSource="Semantic Scholar / CrossRef",
                semanticSimilarity=0.91,
                nliLabel="entailment",
                confidence=0.95,
                explanation="Citation verified in Semantic Scholar. Semantic similarity 0.91 indicates strong contextual alignment.",
                claimSentence="The Transformer architecture eliminates recurrence, relying entirely on self-attention.",
                sourceAbstract="The dominant sequence transduction models are based on complex recurrent or convolutional neural networks...",
                decisionRule="RULE_1: Verified existence + high semantic similarity (>0.75) + NLI entailment.",
            ),
            CitationResponse(
                id="cit-2",
                ref_id="ref-2",
                citationText="Smith, J. (2024). Hallucinations in LLMs: A comprehensive survey. Nature Machine Intelligence.",
                marker="[2]",
                title="Hallucinations in LLMs: A comprehensive survey",
                authors=["Smith, John"],
                year=2024,
                doi=None,
                url=None,
                status="SUSPICIOUS",
                existenceVerified=False,
                apiSource="None",
                semanticSimilarity=0.42,
                nliLabel="neutral",
                confidence=0.68,
                explanation="Paper not found in CrossRef, Semantic Scholar, or OpenAlex. Title matches general keywords but no published DOI matches.",
                claimSentence="Recent surveys indicate that 40% of generated citations in LLMs are non-existent.",
                decisionRule="RULE_4: Unverified source existence + moderate contextual claim mismatch.",
            )
        ]
    )
    b = generate_report_pdf(report)
    print("Generated PDF byte size:", len(b), "Header:", b[:15])
    with open("scratch/sample_output_report.pdf", "wb") as f:
        f.write(b)
    print("Saved sample_output_report.pdf successfully")

if __name__ == "__main__":
    test_prototype()
