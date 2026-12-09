"""Generate the 10-essay parser audit suite and ground-truth dataset.

Creates 7 realistic multi-style crafted PDFs (from standard APA 7 / 2-column IEEE /
Harvard-Chicago-MLA / Vancouver / Vietnamese BGDĐT-TCVN to ad-hoc messy student
essays in English and Vietnamese) and copies 3 real-world PDFs from
`benchmarks/raw_pdfs/` into `benchmarks/parser_audit/essays/`, emitting
`benchmarks/parser_audit/ground_truth.json`.

Usage:
    python -m benchmarks.parser_audit.generate_audit_essays
"""

from __future__ import annotations

import glob
import json
import re
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pymupdf

PROJECT_ROOT = Path(__file__).resolve().parents[2]
FONT_DIR = PROJECT_ROOT / "backend" / "app" / "assets" / "fonts"
AUDIT_DIR = Path(__file__).resolve().parent
ESSAYS_DIR = AUDIT_DIR / "essays"
RAW_PDFS_DIR = PROJECT_ROOT / "benchmarks" / "raw_pdfs"
GROUND_TRUTH_PATH = AUDIT_DIR / "ground_truth.json"


def _resolve_fonts() -> Tuple[Path, Path, Path]:
    reg = FONT_DIR / "DejaVuSans.ttf"
    bold = FONT_DIR / "DejaVuSans-Bold.ttf"
    ital = FONT_DIR / "DejaVuSans-Oblique.ttf"
    if not reg.exists():
        raise FileNotFoundError(f"Bundled font missing: {reg}")
    return reg, bold if bold.exists() else reg, ital if ital.exists() else reg


def _wrap_text(text: str, font: pymupdf.Font, fontsize: float, max_width: float) -> List[str]:
    lines: List[str] = []
    for raw_line in text.split("\n"):
        words = raw_line.split()
        if not words:
            lines.append("")
            continue
        current = words[0]
        for word in words[1:]:
            candidate = f"{current} {word}"
            if font.text_length(candidate, fontsize=fontsize) <= max_width:
                current = candidate
            else:
                lines.append(current)
                current = word
        lines.append(current)
    return lines


def render_single_column_pdf(
    out_path: Path,
    blocks: List[Dict[str, Any]],
    running_header: Optional[str] = None,
    page_numbers: bool = True,
) -> Path:
    """Render structured blocks to a single-column A4 PDF with hanging-indent refs."""
    reg_path, bold_path, ital_path = _resolve_fonts()
    reg_font = pymupdf.Font(fontfile=str(reg_path))
    bold_font = pymupdf.Font(fontfile=str(bold_path))
    ital_font = pymupdf.Font(fontfile=str(ital_path))

    page_w, page_h = 595.0, 842.0
    margin_x = 54.0
    margin_top = 58.0
    margin_bottom = 54.0
    max_width = page_w - 2 * margin_x

    doc = pymupdf.open()

    def _new_page() -> pymupdf.Page:
        p = doc.new_page(width=page_w, height=page_h)
        p.insert_font(fontname="dv_reg", fontfile=str(reg_path))
        p.insert_font(fontname="dv_bold", fontfile=str(bold_path))
        p.insert_font(fontname="dv_ital", fontfile=str(ital_path))
        return p

    page = _new_page()
    y = margin_top

    style_map = {
        "title": (14.0, "dv_bold", bold_font, 19.0, 8.0, 0.0),
        "heading": (11.5, "dv_bold", bold_font, 16.0, 6.0, 0.0),
        "subheading": (10.5, "dv_bold", bold_font, 14.5, 4.0, 0.0),
        "body": (10.0, "dv_reg", reg_font, 14.2, 6.0, 0.0),
        "note": (9.5, "dv_ital", ital_font, 13.5, 5.0, 0.0),
        "ref": (9.5, "dv_reg", reg_font, 13.5, 5.5, 18.0),
    }

    for blk in blocks:
        kind = blk.get("type", "body")
        text = str(blk.get("text", "")).strip()
        if not text:
            continue
        fontsize, fontname, measure_font, line_h, space_after, indent = style_map.get(
            kind, style_map["body"]
        )
        wrapped = _wrap_text(text, measure_font, fontsize, max_width - indent)
        for idx, line in enumerate(wrapped):
            if y + line_h > page_h - margin_bottom:
                page = _new_page()
                y = margin_top
            x = margin_x + (indent if idx > 0 else 0.0)
            page.insert_text(
                (x, y + fontsize),
                line,
                fontname=fontname,
                fontsize=fontsize,
                color=(0.08, 0.08, 0.1),
            )
            y += line_h
        y += space_after

    for p_idx, p in enumerate(doc, start=1):
        if running_header:
            p.insert_text(
                (margin_x, 26.0),
                running_header,
                fontname="dv_reg",
                fontsize=8.5,
                color=(0.45, 0.45, 0.45),
            )
        if page_numbers:
            label = str(p_idx)
            tw = reg_font.text_length(label, fontsize=8.5)
            p.insert_text(
                ((page_w - tw) / 2.0, page_h - 24.0),
                label,
                fontname="dv_reg",
                fontsize=8.5,
                color=(0.45, 0.45, 0.45),
            )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_path))
    doc.close()
    return out_path


def render_two_column_pdf(
    out_path: Path,
    title_text: str,
    blocks: List[Dict[str, Any]],
    running_header: Optional[str] = None,
    page_numbers: bool = True,
) -> Path:
    """Render structured blocks into a 2-column A4 academic IEEE-style PDF."""
    reg_path, bold_path, ital_path = _resolve_fonts()
    reg_font = pymupdf.Font(fontfile=str(reg_path))
    bold_font = pymupdf.Font(fontfile=str(bold_path))
    ital_font = pymupdf.Font(fontfile=str(ital_path))

    page_w, page_h = 595.0, 842.0
    margin_x = 42.0
    gutter = 18.0
    col_w = (page_w - 2 * margin_x - gutter) / 2.0
    margin_top = 56.0
    margin_bottom = 52.0

    doc = pymupdf.open()

    def _new_page() -> pymupdf.Page:
        p = doc.new_page(width=page_w, height=page_h)
        p.insert_font(fontname="dv_reg", fontfile=str(reg_path))
        p.insert_font(fontname="dv_bold", fontfile=str(bold_path))
        p.insert_font(fontname="dv_ital", fontfile=str(ital_path))
        return p

    page = _new_page()
    y_top_title = margin_top
    for line in _wrap_text(title_text, bold_font, 13.5, page_w - 2 * margin_x):
        page.insert_text(
            (margin_x, y_top_title + 13.5),
            line,
            fontname="dv_bold",
            fontsize=13.5,
            color=(0.06, 0.06, 0.08),
        )
        y_top_title += 18.0
    y_top_title += 10.0

    col_idx = 0
    y = y_top_title
    first_page_col_start = y_top_title

    style_map = {
        "heading": (10.5, "dv_bold", bold_font, 14.0, 4.0, 0.0),
        "subheading": (9.8, "dv_bold", bold_font, 13.0, 3.0, 0.0),
        "body": (9.2, "dv_reg", reg_font, 12.6, 5.0, 0.0),
        "note": (8.8, "dv_ital", ital_font, 12.0, 4.0, 0.0),
        "ref": (8.6, "dv_reg", reg_font, 11.8, 4.5, 12.0),
    }

    for blk in blocks:
        kind = blk.get("type", "body")
        text = str(blk.get("text", "")).strip()
        if not text:
            continue
        fontsize, fontname, measure_font, line_h, space_after, indent = style_map.get(
            kind, style_map["body"]
        )
        wrapped = _wrap_text(text, measure_font, fontsize, col_w - indent)
        for idx, line in enumerate(wrapped):
            if y + line_h > page_h - margin_bottom:
                if col_idx == 0:
                    col_idx = 1
                    y = first_page_col_start if len(doc) == 1 else margin_top
                else:
                    page = _new_page()
                    col_idx = 0
                    y = margin_top
            col_x = margin_x + (col_idx * (col_w + gutter))
            x = col_x + (indent if idx > 0 else 0.0)
            page.insert_text(
                (x, y + fontsize),
                line,
                fontname=fontname,
                fontsize=fontsize,
                color=(0.08, 0.08, 0.1),
            )
            y += line_h
        y += space_after

    for p_idx, p in enumerate(doc, start=1):
        if running_header:
            p.insert_text(
                (margin_x, 26.0),
                running_header,
                fontname="dv_reg",
                fontsize=8.0,
                color=(0.45, 0.45, 0.45),
            )
        if page_numbers:
            label = f"Page {p_idx}"
            tw = reg_font.text_length(label, fontsize=8.0)
            p.insert_text(
                ((page_w - tw) / 2.0, page_h - 24.0),
                label,
                fontname="dv_reg",
                fontsize=8.0,
                color=(0.45, 0.45, 0.45),
            )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_path))
    doc.close()
    return out_path


def _ref(
    ref_id: str,
    authors: List[str],
    year: Optional[int],
    title: str,
    venue: Optional[str] = None,
    doi: Optional[str] = None,
    url: Optional[str] = None,
    year_suffix: Optional[str] = None,
) -> Dict[str, Any]:
    return {
        "ref_id": ref_id,
        "authors": authors,
        "year": year,
        "year_suffix": year_suffix,
        "title": title,
        "venue": venue,
        "doi": doi,
        "url": url,
    }


def _cit(
    marker: str,
    target_ref_ids: List[str],
    is_ghost: bool = False,
    author_hint: Optional[str] = None,
    year_hint: Optional[str] = None,
    number_hint: Optional[int] = None,
) -> Dict[str, Any]:
    return {
        "marker": marker,
        "target_ref_ids": target_ref_ids,
        "is_ghost": is_ghost,
        "author_hint": author_hint,
        "year_hint": year_hint,
        "number_hint": number_hint,
    }


def _build_essay_01() -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """01_standard_apa7_en.pdf — Standard APA 7 English."""
    blocks = [
        {"type": "title", "text": "Citation Reliability and Bibliographic Structure in Automated Verification"},
        {"type": "heading", "text": "1. Introduction"},
        {
            "type": "body",
            "text": (
                "Modern sequence transduction relies heavily on self-attention architectures (Vaswani et al., 2017). "
                "When evaluating automated citation checkers, prior benchmarks demonstrated that large language models "
                "frequently fabricate references or invert author attributions, as documented by Smith (2023a, 2023b). "
                "As shown in (Table 1, 2022), error rates climb sharply on noisy PDF layouts."
            ),
        },
        {
            "type": "body",
            "text": (
                "Bibliographic parsing must also preserve compound surnames with lowercase particles, such as "
                "Dutch and Spanish names (van der Berg & de la Cruz, 2020, p. 14). "
                "Indeed, van der Berg and de la Cruz (2020) emphasized that naive comma splitting corrupts multi-word family names. "
                "Furthermore, institutional guidelines issued by international bodies (World Health Organization, 2022) "
                "are often abbreviated in subsequent mentions (WHO, 2022), creating challenging coreference links."
            ),
        },
        {"type": "heading", "text": "2. Background and Experimental Context"},
        {
            "type": "body",
            "text": (
                "Pretrained language encoders and autoregressive scaling laws reshaped NLP benchmarks "
                "(Devlin et al., 2019; Brown et al., 2020). Our implementation runs on (Python 3.11, released 2023), "
                "and follows the protocol outlined in (see Figure 2, 2021) and Section 3 (2020). "
                "However, speculative claims regarding quantum citation engines remain unverified (Hallucinated, 2025)."
            ),
        },
        {
            "type": "body",
            "text": (
                "Additional historical context on neural architectures appears in standard literature, "
                "though deeper ablation studies on residual blocks are left for future appendices "
                "to keep the main experimental narrative concise across pages."
            ),
        },
        {"type": "heading", "text": "References"},
        {
            "type": "ref",
            "text": "Brown, T. B., Mann, B., Ryder, N., & Amodei, D. (2020). Language models are few-shot learners. Advances in Neural Information Processing Systems, 33, 1877-1901.",
        },
        {
            "type": "ref",
            "text": "Devlin, J., Chang, M.-W., Lee, K., & Toutanova, K. (2019). BERT: Pre-training of deep bidirectional transformers for language understanding. Proceedings of NAACL-HLT, 4171-4186. https://doi.org/10.18653/v1/N19-1423",
        },
        {
            "type": "ref",
            "text": "He, K., Zhang, X., Ren, S., & Sun, J. (2016). Deep residual learning for image recognition. IEEE CVPR, 770-778. https://doi.org/10.1109/CVPR.2016.90",
        },
        {
            "type": "ref",
            "text": "Smith, J. A. (2023a). Evaluating citation fidelity in generative models. Journal of AI Integrity, 14(2), 101-118. https://doi.org/10.1000/jai.2023.01",
        },
        {
            "type": "ref",
            "text": "Smith, J. A. (2023b). Benchmarks for reference verification pipelines. Journal of AI Integrity, 14(4), 210-229. https://doi.org/10.1000/jai.2023.02",
        },
        {
            "type": "ref",
            "text": "van der Berg, M., & de la Cruz, R. (2020). Structured parsing of noisy bibliographies. Information Processing & Management, 57(3), 102210.",
        },
        {
            "type": "ref",
            "text": "Vaswani, A., Shazeer, N., Parmar, N., & Uszkoreit, J. (2017). Attention is all you need. Advances in Neural Information Processing Systems, 30, 5998-6008. https://doi.org/10.48550/arXiv.1706.03762",
        },
        {
            "type": "ref",
            "text": "World Health Organization. (2022). Ethics and governance of artificial intelligence for health. WHO Press. https://www.who.int/publications/i/item/9789240029200",
        },
    ]
    gt = {
        "essay_id": "01_standard_apa7_en",
        "filename": "01_standard_apa7_en.pdf",
        "source_type": "crafted",
        "style_category": "Standard APA 7 (English, hanging indent, corporate author, year suffixes)",
        "expected_style": "APA",
        "expected_has_references": True,
        "trailing_noise_section": None,
        "expected_references": [
            _ref("Brown2020", ["Brown, T. B.", "Mann, B.", "Ryder, N.", "Amodei, D."], 2020, "Language models are few-shot learners", "Advances in Neural Information Processing Systems"),
            _ref("Devlin2019", ["Devlin, J.", "Chang, M.-W.", "Lee, K.", "Toutanova, K."], 2019, "BERT: Pre-training of deep bidirectional transformers for language understanding", "Proceedings of NAACL-HLT", doi="10.18653/v1/N19-1423"),
            _ref("He2016", ["He, K.", "Zhang, X.", "Ren, S.", "Sun, J."], 2016, "Deep residual learning for image recognition", "IEEE CVPR", doi="10.1109/CVPR.2016.90"),
            _ref("Smith2023a", ["Smith, J. A."], 2023, "Evaluating citation fidelity in generative models", "Journal of AI Integrity", doi="10.1000/jai.2023.01", year_suffix="2023a"),
            _ref("Smith2023b", ["Smith, J. A."], 2023, "Benchmarks for reference verification pipelines", "Journal of AI Integrity", doi="10.1000/jai.2023.02", year_suffix="2023b"),
            _ref("van der Berg2020", ["van der Berg, M.", "de la Cruz, R."], 2020, "Structured parsing of noisy bibliographies", "Information Processing & Management"),
            _ref("Vaswani2017", ["Vaswani, A.", "Shazeer, N.", "Parmar, N.", "Uszkoreit, J."], 2017, "Attention is all you need", "Advances in Neural Information Processing Systems", doi="10.48550/arXiv.1706.03762"),
            _ref("World Health Organization2022", ["World Health Organization"], 2022, "Ethics and governance of artificial intelligence for health", "WHO Press", url="https://www.who.int/publications/i/item/9789240029200"),
        ],
        "expected_intext": [
            _cit("(Vaswani et al., 2017)", ["Vaswani2017"], author_hint="Vaswani", year_hint="2017"),
            _cit("Smith (2023a, 2023b)", ["Smith2023a"], author_hint="Smith", year_hint="2023a"),
            _cit("Smith (2023a, 2023b)", ["Smith2023b"], author_hint="Smith", year_hint="2023b"),
            _cit("(van der Berg & de la Cruz, 2020, p. 14)", ["van der Berg2020"], author_hint="van der Berg", year_hint="2020"),
            _cit("van der Berg and de la Cruz (2020)", ["van der Berg2020"], author_hint="van der Berg", year_hint="2020"),
            _cit("(World Health Organization, 2022)", ["World Health Organization2022"], author_hint="World Health Organization", year_hint="2022"),
            _cit("(WHO, 2022)", ["World Health Organization2022"], author_hint="WHO", year_hint="2022"),
            _cit("(Devlin et al., 2019; Brown et al., 2020)", ["Devlin2019"], author_hint="Devlin", year_hint="2019"),
            _cit("(Devlin et al., 2019; Brown et al., 2020)", ["Brown2020"], author_hint="Brown", year_hint="2020"),
            _cit("(Hallucinated, 2025)", [], is_ghost=True, author_hint="Hallucinated", year_hint="2025"),
        ],
        "expected_ghost_count": 1,
        "expected_orphan_ref_ids": ["He2016"],
        "false_positive_traps": ["(Table 1, 2022)", "(see Figure 2, 2021)", "(Python 3.11, released 2023)", "Section 3 (2020)"],
    }
    return blocks, gt


def _build_essay_02() -> Tuple[str, List[Dict[str, Any]], Dict[str, Any]]:
    """02_standard_ieee_2col.pdf — Standard IEEE 2-column with trailing Appendix."""
    title = "Structured Citation Extraction Across Two-Column Scientific Manuscripts"
    blocks = [
        {"type": "heading", "text": "I. INTRODUCTION"},
        {
            "type": "body",
            "text": (
                "Attention mechanisms revolutionized neural sequence modeling [1]. Subsequent vision and "
                "language representation frameworks established strong empirical baselines [2, 3]. "
                "In retrieval-augmented generation and hallucination surveys [4]-[6], researchers documented "
                "systematic attribution failures across open-domain benchmarks."
            ),
        },
        {
            "type": "body",
            "text": (
                "Every normalized score lies in the closed interval [0, 1], and our feature extractor "
                "outputs an embedding tensor of shape [16, 32] before pooling with batch size [64]. "
                "As formalized in Eq. (1), standard model toolkits [7] provide deterministic tokenizers "
                "compatible with retrieval encoders [1, 4]. Finally, unverified claims remain unsupported [99]."
            ),
        },
        {"type": "heading", "text": "II. METHODOLOGY"},
        {
            "type": "body",
            "text": (
                "We evaluate layout extraction under dense two-column typesetting, running headers, "
                "and trailing appendices. Proper boundary detection ensures that hyperparameter tables "
                "and numbered experimental notes in the appendix never contaminate the reference list."
            ),
        },
        {"type": "heading", "text": "REFERENCES"},
        {"type": "ref", "text": '[1] A. Vaswani, N. Shazeer, N. Parmar, and J. Uszkoreit, "Attention is all you need," in Proc. NeurIPS, vol. 30, pp. 5998-6008, 2017, doi: 10.48550/arXiv.1706.03762.'},
        {"type": "ref", "text": '[2] K. He, X. Zhang, S. Ren, and J. Sun, "Deep residual learning for image recognition," in Proc. IEEE CVPR, pp. 770-778, 2016, doi: 10.1109/CVPR.2016.90.'},
        {"type": "ref", "text": '[3] J. Devlin, M.-W. Chang, K. Lee, and K. Toutanova, "BERT: Pre-training of deep bidirectional transformers for language understanding," in Proc. NAACL-HLT, pp. 4171-4186, 2019.'},
        {"type": "ref", "text": '[4] P. Lewis et al., "Retrieval-augmented generation for knowledge-intensive NLP tasks," in Proc. NeurIPS, vol. 33, pp. 9459-9474, 2020.'},
        {"type": "ref", "text": '[5] Z. Ji et al., "Survey of hallucination in natural language generation," ACM Comput. Surv., vol. 55, no. 12, pp. 1-38, 2023.'},
        {"type": "ref", "text": '[6] L. Huang et al., "A survey on hallucination in large language models," ACM Trans. Inf. Syst., vol. 43, no. 2, pp. 1-55, 2025.'},
        {"type": "ref", "text": '[7] HuggingFace, "Transformers Documentation," [Online]. Available: https://huggingface.co/docs/transformers. [Accessed: Oct. 12, 2025].'},
        {"type": "ref", "text": '[8] Y. Liu et al., "RoBERTa: A robustly optimized BERT pretraining approach," arXiv preprint arXiv:1907.11692, 2019.'},
        {"type": "heading", "text": "Appendix A: Experimental Hyperparameters"},
        {"type": "body", "text": "1. Learning rate is fixed at 2e-5 with linear warmup over 500 steps."},
        {"type": "body", "text": "2. Batch size is 64 across two A100 GPUs for 10 epochs."},
    ]
    gt = {
        "essay_id": "02_standard_ieee_2col",
        "filename": "02_standard_ieee_2col.pdf",
        "source_type": "crafted",
        "style_category": "Standard IEEE (2-Column, [4]-[6] ranges, math bracket traps, Appendix A)",
        "expected_style": "IEEE",
        "expected_has_references": True,
        "trailing_noise_section": "Experimental Hyperparameters",
        "expected_references": [
            _ref("1", ["A. Vaswani", "N. Shazeer", "N. Parmar", "J. Uszkoreit"], 2017, "Attention is all you need", "in Proc. NeurIPS", doi="10.48550/arXiv.1706.03762"),
            _ref("2", ["K. He", "X. Zhang", "S. Ren", "J. Sun"], 2016, "Deep residual learning for image recognition", "in Proc. IEEE CVPR", doi="10.1109/CVPR.2016.90"),
            _ref("3", ["J. Devlin", "M.-W. Chang", "K. Lee", "K. Toutanova"], 2019, "BERT: Pre-training of deep bidirectional transformers for language understanding", "in Proc. NAACL-HLT"),
            _ref("4", ["P. Lewis"], 2020, "Retrieval-augmented generation for knowledge-intensive NLP tasks", "in Proc. NeurIPS"),
            _ref("5", ["Z. Ji"], 2023, "Survey of hallucination in natural language generation", "ACM Comput. Surv."),
            _ref("6", ["L. Huang"], 2025, "A survey on hallucination in large language models", "ACM Trans. Inf. Syst."),
            _ref("7", ["HuggingFace"], 2025, "Transformers Documentation", None, url="https://huggingface.co/docs/transformers"),
            _ref("8", ["Y. Liu"], 2019, "RoBERTa: A robustly optimized BERT pretraining approach", "arXiv preprint", doi="10.48550/arXiv.1907.11692"),
        ],
        "expected_intext": [
            _cit("[1]", ["1"], number_hint=1),
            _cit("[2, 3]", ["2"], number_hint=2),
            _cit("[2, 3]", ["3"], number_hint=3),
            _cit("[4]-[6]", ["4"], number_hint=4),
            _cit("[4]-[6]", ["5"], number_hint=5),
            _cit("[4]-[6]", ["6"], number_hint=6),
            _cit("[7]", ["7"], number_hint=7),
            _cit("[1, 4]", ["1"], number_hint=1),
            _cit("[1, 4]", ["4"], number_hint=4),
            _cit("[99]", [], is_ghost=True, number_hint=99),
        ],
        "expected_ghost_count": 1,
        "expected_orphan_ref_ids": ["8"],
        "false_positive_traps": ["[0, 1]", "[16, 32]", "Eq. (1)", "[64]"],
    }
    return title, blocks, gt


def _build_essay_03() -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """03_harvard_chicago_mla_en.pdf — Harvard / Chicago Author-Date / MLA mix."""
    blocks = [
        {"type": "title", "text": "Comparative Analysis of Author-Date and Humanities Citation Styles"},
        {"type": "heading", "text": "1. Literature Survey"},
        {
            "type": "body",
            "text": (
                "Digital libraries frequently rely on author-date references without separating commas (Smith 2020), "
                "often attaching explicit page locators via colons (Smith 2020: 815). In comparative studies, "
                "multiple works are sometimes joined by commas rather than semicolons (Miller and Chen 2019, Garcia 2021)."
            ),
        },
        {
            "type": "body",
            "text": (
                "Additionally, Romance-language surnames containing particles appear in narrative form, as in "
                "da Silva and Dutra (2022), while three-author narrative citations such as "
                "Kahneman, Sibony, and Sunstein (2021) omit 'et al.' on first mention. "
                "Peer-review automation surveys (Patel 2023) contrast with unverified claims (FakeAuthor 2024). "
                "Standards compliance follows (ISO 27001, 2022) and guidelines from (Conference Proceedings, 2020)."
            ),
        },
        {"type": "heading", "text": "Works Cited"},
        {"type": "ref", "text": "da Silva, E. M. and Dutra, M. L. 2022. 'A roadmap toward automatic literature reviews', Scientometrics, 127(1), pp. 45-68."},
        {"type": "ref", "text": 'Garcia, Maria. "Evaluating Bibliographic Parsers on Noisy PDFs." Review of Digital Humanities, vol. 8, no. 2, 2021, pp. 112-130.'},
        {"type": "ref", "text": "Kahneman, D., Sibony, O. and Sunstein, C. R. 2021. Noise: A Flaw in Human Judgment. Little, Brown Spark."},
        {"type": "ref", "text": "Miller, R. and Chen, L. 2019. Automated Scholarly Information Extraction. Cambridge University Press."},
        {"type": "ref", "text": "O'Connor, P. 2018. Academic Writing Standards. Oxford University Press."},
        {"type": "ref", "text": "Patel, A. 2023. 'Large language models in peer review', Nature Machine Intelligence, 5(6), pp. 501-510. https://doi.org/10.1038/s42256-023-00650-x"},
        {"type": "ref", "text": "Smith, J. 2020. 'Citation verification in digital libraries', Journal of Documentation, 76(4), pp. 812-829."},
    ]
    gt = {
        "essay_id": "03_harvard_chicago_mla_en",
        "filename": "03_harvard_chicago_mla_en.pdf",
        "source_type": "crafted",
        "style_category": "Harvard / Chicago Author-Date / MLA ('Works Cited', single quotes, space-separated)",
        "expected_style": "APA",
        "expected_has_references": True,
        "trailing_noise_section": None,
        "expected_references": [
            _ref("da Silva2022", ["da Silva, E. M.", "Dutra, M. L."], 2022, "A roadmap toward automatic literature reviews", "Scientometrics"),
            _ref("Garcia2021", ["Garcia, Maria"], 2021, "Evaluating Bibliographic Parsers on Noisy PDFs", "Review of Digital Humanities"),
            _ref("Kahneman2021", ["Kahneman, D.", "Sibony, O.", "Sunstein, C. R."], 2021, "Noise: A Flaw in Human Judgment", "Little, Brown Spark"),
            _ref("Miller2019", ["Miller, R.", "Chen, L."], 2019, "Automated Scholarly Information Extraction", "Cambridge University Press"),
            _ref("O'Connor2018", ["O'Connor, P."], 2018, "Academic Writing Standards", "Oxford University Press"),
            _ref("Patel2023", ["Patel, A."], 2023, "Large language models in peer review", "Nature Machine Intelligence", doi="10.1038/s42256-023-00650-x"),
            _ref("Smith2020", ["Smith, J."], 2020, "Citation verification in digital libraries", "Journal of Documentation"),
        ],
        "expected_intext": [
            _cit("(Smith 2020)", ["Smith2020"], author_hint="Smith", year_hint="2020"),
            _cit("(Smith 2020: 815)", ["Smith2020"], author_hint="Smith", year_hint="2020"),
            _cit("(Miller and Chen 2019, Garcia 2021)", ["Miller2019"], author_hint="Miller", year_hint="2019"),
            _cit("(Miller and Chen 2019, Garcia 2021)", ["Garcia2021"], author_hint="Garcia", year_hint="2021"),
            _cit("da Silva and Dutra (2022)", ["da Silva2022"], author_hint="da Silva", year_hint="2022"),
            _cit("Kahneman, Sibony, and Sunstein (2021)", ["Kahneman2021"], author_hint="Kahneman", year_hint="2021"),
            _cit("(Patel 2023)", ["Patel2023"], author_hint="Patel", year_hint="2023"),
            _cit("(FakeAuthor 2024)", [], is_ghost=True, author_hint="FakeAuthor", year_hint="2024"),
        ],
        "expected_ghost_count": 1,
        "expected_orphan_ref_ids": ["O'Connor2018"],
        "false_positive_traps": ["(ISO 27001, 2022)", "(Conference Proceedings, 2020)"],
    }
    return blocks, gt


def _build_essay_04() -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """04_vancouver_numbered_variants.pdf — Vancouver with 1) and (1) markers."""
    blocks = [
        {"type": "title", "text": "Systematic Review Automation in Biomedical and Software Engineering"},
        {"type": "heading", "text": "1. Overview"},
        {
            "type": "body",
            "text": (
                "Early systematic literature review pipelines relied on rule-based screening (1). "
                "Subsequent extractive summarization pipelines (2, 3) improved recall across large corpora. "
                "Across cohort size (n = 120) with significance (p < 0.05), recent synthesis tools (4-6) "
                "demonstrated high reproducibility since (2021), as illustrated in (Fig. 1) and Eq. (2). "
                "Re-evaluating primary baselines (1) against unindexed reports (12) confirms the need for strict verification."
            ),
        },
        {"type": "heading", "text": "References"},
        {"type": "ref", "text": "1) Felizardo KR, Carver JC. Automating systematic literature review. Empir Softw Eng. 2020 Mar;25(2):327-355."},
        {"type": "ref", "text": "2) Adhikari S. NLP based machine learning approaches for text summarization. Proc ICCMC. 2020 Mar;11:535-538."},
        {"type": "ref", "text": "3) Yuan W, Liu P, Neubig G. Can we automate scientific reviewing? J Artif Intell Res. 2022 Sep;75:171-212."},
        {"type": "ref", "text": "4) Cachola I, Lo K, Cohan A, Weld DS. TLDR: Extreme summarization of scientific documents. arXiv:2004.15011. 2020."},
        {"type": "ref", "text": "5) Jaspers S, De Troyer E, Aerts M. Machine learning techniques for systematic reviews. EFSA Support Publ. 2018 Jun;15(6):1427E."},
        {"type": "ref", "text": "6) Susnjak T, Hwang P, Reyes NH. Automating research synthesis with domain-specific LLMs. arXiv:2404.08680. 2024 Apr."},
        {"type": "ref", "text": "7) Karakan B, Wagner S, Bogner J. Tool support for systematic literature reviews. Univ Stuttgart. 2021."},
        {"type": "heading", "text": "Supplementary Material"},
        {"type": "body", "text": "Table S1 lists the screening prompts and manual audit criteria used in Section 1."},
    ]
    gt = {
        "essay_id": "04_vancouver_numbered_variants",
        "filename": "04_vancouver_numbered_variants.pdf",
        "source_type": "crafted",
        "style_category": "Vancouver / Numbered Variants (1) refs + (1), (2,3), (4-6) in-text + Supplementary",
        "expected_style": "IEEE",
        "expected_has_references": True,
        "trailing_noise_section": "Table S1 lists the screening prompts",
        "expected_references": [
            _ref("1", ["Felizardo KR", "Carver JC"], 2020, "Automating systematic literature review", "Empir Softw Eng"),
            _ref("2", ["Adhikari S"], 2020, "NLP based machine learning approaches for text summarization", "Proc ICCMC"),
            _ref("3", ["Yuan W", "Liu P", "Neubig G"], 2022, "Can we automate scientific reviewing?", "J Artif Intell Res"),
            _ref("4", ["Cachola I", "Lo K", "Cohan A", "Weld DS"], 2020, "TLDR: Extreme summarization of scientific documents", None, doi="10.48550/arXiv.2004.15011"),
            _ref("5", ["Jaspers S", "De Troyer E", "Aerts M"], 2018, "Machine learning techniques for systematic reviews", "EFSA Support Publ"),
            _ref("6", ["Susnjak T", "Hwang P", "Reyes NH"], 2024, "Automating research synthesis with domain-specific LLMs", None, doi="10.48550/arXiv.2404.08680"),
            _ref("7", ["Karakan B", "Wagner S", "Bogner J"], 2021, "Tool support for systematic literature reviews", "Univ Stuttgart"),
        ],
        "expected_intext": [
            _cit("(1)", ["1"], number_hint=1),
            _cit("(2, 3)", ["2"], number_hint=2),
            _cit("(2, 3)", ["3"], number_hint=3),
            _cit("(4-6)", ["4"], number_hint=4),
            _cit("(4-6)", ["5"], number_hint=5),
            _cit("(4-6)", ["6"], number_hint=6),
            _cit("(1)", ["1"], number_hint=1),
            _cit("(12)", [], is_ghost=True, number_hint=12),
        ],
        "expected_ghost_count": 1,
        "expected_orphan_ref_ids": ["7"],
        "false_positive_traps": ["(n = 120)", "(p < 0.05)", "(2021)", "(Fig. 1)", "Eq. (2)"],
    }
    return blocks, gt


def _build_essay_05() -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """05_vietnamese_bgddt_tcvn.pdf — Vietnamese BGDĐT / TCVN with subgroups & Phụ lục."""
    blocks = [
        {"type": "title", "text": "ỨNG DỤNG MÔ HÌNH NGÔN NGỮ LỚN TRONG KIỂM CHỨNG TÀI LIỆU KHOA HỌC"},
        {"type": "heading", "text": "1. Đặt vấn đề và Tổng quan"},
        {
            "type": "body",
            "text": (
                "Theo Nguyễn Văn An (2022), việc ứng dụng trí tuệ nhân tạo tại các cơ sở giáo dục đại học "
                "đã thúc đẩy nhu cầu kiểm chứng trích dẫn tự động; kết quả này cũng được ghi nhận trong "
                "báo cáo song ngữ (Nguyen Van An, 2022). Phân tích định lượng trên luận văn sau đại học "
                "cho thấy tỉ lệ lỗi trích dẫn đáng kể (Nguyễn Minh Tuấn, 2023, tr. 48). Đồng thời, "
                "nhóm nghiên cứu khác đã đánh giá độ tin cậy của mô hình ngôn ngữ lớn tiếng Việt "
                "(Nguyễn Thị Lan và Trần Quốc Hùng, 2023)."
            ),
        },
        {
            "type": "body",
            "text": (
                "Tại khu vực Đồng bằng sông Cửu Long, Đặng Thị Hoa (2021) phân tích tiến trình chuyển đổi số. "
                "Về mặt kiến trúc mô hình, cơ chế tự chú ý (Vaswani và cs., 2017) cùng mô hình PhoBERT "
                "của Nguyen và Nguyen (2020) đóng vai trò nền tảng. Khung pháp lý tuân thủ Luật An ninh mạng (2018), "
                "Nghị định số 13/2023/NĐ-CP (2023) và Bộ luật Hình sự (2015), xem thống kê tại (xem Bảng 2, 2022). "
                "Số liệu toàn ngành được tổng hợp gần đây (Bộ Giáo dục và Đào tạo, 2024), trong khi "
                "đề xuất về lượng tử hóa mô hình chưa có nguồn đối chứng (Hoàng Gia Bảo, 2025)."
            ),
        },
        {"type": "heading", "text": "DANH MỤC TÀI LIỆU THAM KHẢO"},
        {"type": "subheading", "text": "I. Tài liệu tiếng Việt"},
        {"type": "ref", "text": "1. Nguyễn Văn An (2022), Ứng dụng trí tuệ nhân tạo trong giáo dục đại học Việt Nam, Tạp chí Khoa học Giáo dục, số 18(3), tr. 10-22."},
        {"type": "ref", "text": "2. Nguyễn Minh Tuấn (2023), Phân tích trích dẫn học thuật trong luận văn sau đại học, Tạp chí Khoa học và Công nghệ, số 15(2), tr. 45-58."},
        {"type": "ref", "text": "3. Nguyễn Thị Lan và Trần Quốc Hùng (2023), Đánh giá độ tin cậy của mô hình ngôn ngữ lớn tiếng Việt, Tạp chí Công nghệ Thông tin và Truyền thông, số 12(1), tr. 30-42."},
        {"type": "ref", "text": "4. Đặng Thị Hoa (2021), Chuyển đổi số tại các trường đại học vùng Đồng bằng sông Cửu Long, Tạp chí Giáo dục, tập 20, số 1, tr. 5-14."},
        {"type": "ref", "text": "5. Lê Thành Tâm (2019), Phương pháp nghiên cứu khoa học xã hội, NXB Đại học Quốc gia TP.HCM."},
        {"type": "subheading", "text": "II. Tài liệu tiếng Anh"},
        {"type": "ref", "text": "6. Vaswani, A., Shazeer, N., & Parmar, N. (2017), Attention is all you need, Advances in Neural Information Processing Systems, 30, 5998-6008."},
        {"type": "ref", "text": "7. Nguyen, D. Q., & Nguyen, A. T. (2020), PhoBERT: Pre-trained language models for Vietnamese, Findings of EMNLP 2020, 1037-1042. https://doi.org/10.18653/v1/2020.findings-emnlp.92"},
        {"type": "subheading", "text": "III. Tài liệu trực tuyến"},
        {"type": "ref", "text": "8. Bộ Giáo dục và Đào tạo (2024), Báo cáo tổng kết chuyển đổi số ngành giáo dục năm 2024, https://moet.gov.vn/chuyen-doi-so-2024 [Truy cập ngày 15/10/2025]."},
        {"type": "heading", "text": "PHỤ LỤC A: Bảng khảo sát ý kiến sinh viên"},
        {"type": "body", "text": "Phụ lục này trình bày 25 câu hỏi khảo sát và không phải tài liệu tham khảo."},
    ]
    gt = {
        "essay_id": "05_vietnamese_bgddt_tcvn",
        "filename": "05_vietnamese_bgddt_tcvn.pdf",
        "source_type": "crafted",
        "style_category": "Vietnamese BGDĐT/TCVN (comma-separated, subgroups I/II/III, Phụ lục A, VN legal traps)",
        "expected_style": "APA",
        "expected_has_references": True,
        "trailing_noise_section": "Bảng khảo sát ý kiến sinh viên",
        "expected_references": [
            _ref("1", ["Nguyễn Văn An"], 2022, "Ứng dụng trí tuệ nhân tạo trong giáo dục đại học Việt Nam", "Tạp chí Khoa học Giáo dục"),
            _ref("2", ["Nguyễn Minh Tuấn"], 2023, "Phân tích trích dẫn học thuật trong luận văn sau đại học", "Tạp chí Khoa học và Công nghệ"),
            _ref("3", ["Nguyễn Thị Lan", "Trần Quốc Hùng"], 2023, "Đánh giá độ tin cậy của mô hình ngôn ngữ lớn tiếng Việt", "Tạp chí Công nghệ Thông tin và Truyền thông"),
            _ref("4", ["Đặng Thị Hoa"], 2021, "Chuyển đổi số tại các trường đại học vùng Đồng bằng sông Cửu Long", "Tạp chí Giáo dục"),
            _ref("5", ["Lê Thành Tâm"], 2019, "Phương pháp nghiên cứu khoa học xã hội", "NXB Đại học Quốc gia TP.HCM"),
            _ref("6", ["Vaswani, A.", "Shazeer, N.", "Parmar, N."], 2017, "Attention is all you need", "Advances in Neural Information Processing Systems"),
            _ref("7", ["Nguyen, D. Q.", "Nguyen, A. T."], 2020, "PhoBERT: Pre-trained language models for Vietnamese", "Findings of EMNLP 2020", doi="10.18653/v1/2020.findings-emnlp.92"),
            _ref("8", ["Bộ Giáo dục và Đào tạo"], 2024, "Báo cáo tổng kết chuyển đổi số ngành giáo dục năm 2024", None, url="https://moet.gov.vn/chuyen-doi-so-2024"),
        ],
        "expected_intext": [
            _cit("Theo Nguyễn Văn An (2022)", ["1"], author_hint="Nguyễn Văn An", year_hint="2022"),
            _cit("(Nguyen Van An, 2022)", ["1"], author_hint="Nguyen Van An", year_hint="2022"),
            _cit("(Nguyễn Minh Tuấn, 2023, tr. 48)", ["2"], author_hint="Nguyễn Minh Tuấn", year_hint="2023"),
            _cit("(Nguyễn Thị Lan và Trần Quốc Hùng, 2023)", ["3"], author_hint="Nguyễn Thị Lan", year_hint="2023"),
            _cit("Đặng Thị Hoa (2021)", ["4"], author_hint="Đặng Thị Hoa", year_hint="2021"),
            _cit("(Vaswani và cs., 2017)", ["6"], author_hint="Vaswani", year_hint="2017"),
            _cit("Nguyen và Nguyen (2020)", ["7"], author_hint="Nguyen", year_hint="2020"),
            _cit("(Bộ Giáo dục và Đào tạo, 2024)", ["8"], author_hint="Bộ Giáo dục và Đào tạo", year_hint="2024"),
            _cit("(Hoàng Gia Bảo, 2025)", [], is_ghost=True, author_hint="Hoàng Gia Bảo", year_hint="2025"),
        ],
        "expected_ghost_count": 1,
        "expected_orphan_ref_ids": ["5"],
        "false_positive_traps": ["Luật An ninh mạng (2018)", "Nghị định số 13/2023/NĐ-CP (2023)", "Bộ luật Hình sự (2015)", "(xem Bảng 2, 2022)"],
    }
    return blocks, gt


def _build_essay_06() -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """06_adhoc_messy_student_en.pdf — Ad-hoc chaotic English student essay."""
    blocks = [
        {"type": "title", "text": "Course Essay: Practical Foundation Models in Software Engineering"},
        {"type": "heading", "text": "Discussion"},
        {
            "type": "body",
            "text": (
                "The Transformer paper changed deep learning completely (Vaswani et al., 2017). "
                "Later, OpenAI (2023) released a comprehensive technical report on multimodal reasoning. "
                "For visual backbones, He et al. (2016) introduced residual skip connections, while "
                "bidirectional masked modeling [4] became standard for text encoders. Annual industry "
                "trends are summarized in (Stanford HAI, 2024), using (Version 2.0, 2023) software "
                "(see link in appendix). Rumors of an unsubmitted preprint (Zuckerberg, 2025) are unverified."
            ),
        },
        {"type": "heading", "text": "Sources"},
        {"type": "ref", "text": "• Vaswani et al. - Attention Is All You Need - NeurIPS 2017"},
        {"type": "ref", "text": "- OpenAI (2023) - GPT-4 Technical Report - https://arxiv.org/abs/2303.08774"},
        {"type": "ref", "text": '* "Deep Residual Learning for Image Recognition" by Kaiming He et al., CVPR 2016'},
        {"type": "ref", "text": "[4] Devlin, J. et al. BERT: Pre-training of Deep Bidirectional Transformers. NAACL 2019."},
        {"type": "ref", "text": "5) Stanford HAI AI Index Report 2024: https://aiindex.stanford.edu/report/"},
        {"type": "ref", "text": "• Mozilla MDN Web Docs (n.d.). HTTP Security Headers. https://developer.mozilla.org/en-US/docs/Web/HTTP"},
        {"type": "ref", "text": "https://github.com/huggingface/transformers"},
        {"type": "heading", "text": "Author Notes"},
        {"type": "note", "text": "This draft was prepared for the CS401 seminar and informally lists sources."},
    ]
    gt = {
        "essay_id": "06_adhoc_messy_student_en",
        "filename": "06_adhoc_messy_student_en.pdf",
        "source_type": "crafted",
        "style_category": "Ad-hoc / Chaotic English Student Essay ('Sources', bullets/dashes/URL-only, mixed APA+IEEE)",
        "expected_style": "MIXED",
        "expected_has_references": True,
        "trailing_noise_section": "prepared for the CS401 seminar",
        "expected_references": [
            _ref("Vaswani2017", ["Vaswani"], 2017, "Attention Is All You Need", "NeurIPS"),
            _ref("OpenAI2023", ["OpenAI"], 2023, "GPT-4 Technical Report", None, doi="10.48550/arXiv.2303.08774", url="https://arxiv.org/abs/2303.08774"),
            _ref("He2016", ["Kaiming He"], 2016, "Deep Residual Learning for Image Recognition", "CVPR"),
            _ref("4", ["Devlin, J."], 2019, "BERT: Pre-training of Deep Bidirectional Transformers", "NAACL"),
            _ref("Stanford2024", ["Stanford HAI"], 2024, "AI Index Report", None, url="https://aiindex.stanford.edu/report/"),
            _ref("Mozilla_nd", ["Mozilla MDN Web Docs"], None, "HTTP Security Headers", None, url="https://developer.mozilla.org/en-US/docs/Web/HTTP"),
            _ref("url_github", [], None, "github.com/huggingface/transformers", None, url="https://github.com/huggingface/transformers"),
        ],
        "expected_intext": [
            _cit("(Vaswani et al., 2017)", ["Vaswani2017"], author_hint="Vaswani", year_hint="2017"),
            _cit("OpenAI (2023)", ["OpenAI2023"], author_hint="OpenAI", year_hint="2023"),
            _cit("He et al. (2016)", ["He2016"], author_hint="He", year_hint="2016"),
            _cit("[4]", ["4"], number_hint=4),
            _cit("(Stanford HAI, 2024)", ["Stanford2024"], author_hint="Stanford HAI", year_hint="2024"),
            _cit("(Zuckerberg, 2025)", [], is_ghost=True, author_hint="Zuckerberg", year_hint="2025"),
        ],
        "expected_ghost_count": 1,
        "expected_orphan_ref_ids": ["Mozilla_nd", "url_github"],
        "false_positive_traps": ["(see link in appendix)", "(Version 2.0, 2023)"],
    }
    return blocks, gt


def _build_essay_07() -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """07_adhoc_messy_student_vi.pdf — Ad-hoc chaotic Vietnamese student essay."""
    blocks = [
        {"type": "title", "text": "Tiểu luận: Trí tuệ nhân tạo và Dữ liệu lớn trong Giáo dục và Kinh tế số"},
        {"type": "heading", "text": "Nội dung chính"},
        {
            "type": "body",
            "text": (
                "Nhiều sinh viên tìm hiểu ứng dụng AI trong lớp học theo tổng hợp của Nguyễn Văn Hùng (2023). "
                "Trong thương mại điện tử, dữ liệu hành vi khách hàng được phân tích sâu (Tran Thi Mai, 2022). "
                "Một số kỹ thuật phát hiện gian lận tài chính bằng học máy đã được trình bày tại hội thảo [1], "
                "cũng như các hệ thống gợi ý môn học cho sinh viên (Lê Minh Đức và cs., 2024). "
                "Ngoài ra, mô hình ngôn ngữ lớn có khả năng học từ ít ví dụ (Brown et al., 2020). "
                "Bối cảnh chung tuân theo Chiến lược Quốc gia (2021) số liệu (năm 2023) (xem thêm tại https://example.com), "
                "còn nhận định của (Vũ Hoàng Nam, 2025) không có trong nguồn."
            ),
        },
        {"type": "heading", "text": "Nguồn tham khảo"},
        {"type": "ref", "text": "- Nguyễn Văn Hùng - Trí tuệ nhân tạo trong giáo dục Việt Nam (2023) - Tạp chí Giáo dục"},
        {"type": "ref", "text": "+ Trần Thị Mai (2022) - Phân tích dữ liệu lớn trong thương mại điện tử - https://vjol.info.vn/example/2022"},
        {"type": "ref", "text": '1) Phạm Quang Huy, "Ứng dụng học máy phát hiện gian lận tài chính", Kỷ yếu Hội thảo CNTT, 2021.'},
        {"type": "ref", "text": "2) Lê Minh Đức và cộng sự, Xây dựng hệ thống gợi ý cho sinh viên, 2024."},
        {"type": "ref", "text": "• Bộ Giáo dục và Đào tạo (2023). Báo cáo chuyển đổi số giáo dục đại học. https://moet.gov.vn/bao-cao-2023"},
        {"type": "ref", "text": "https://vnexpress.net/ai-trong-giao-duc-2024.html (VnExpress, 2024)"},
        {"type": "ref", "text": "Brown et al. 2020 - Language Models are Few-Shot Learners (arXiv:2005.14165)"},
        {"type": "heading", "text": "Lời cảm ơn"},
        {"type": "note", "text": "Em xin chân thành cảm ơn thầy cô đã hướng dẫn bài tiểu luận này."},
    ]
    gt = {
        "essay_id": "07_adhoc_messy_student_vi",
        "filename": "07_adhoc_messy_student_vi.pdf",
        "source_type": "crafted",
        "style_category": "Ad-hoc / Chaotic Vietnamese Student Essay ('Nguồn tham khảo', dashes/+/1)/URL, mixed)",
        "expected_style": "MIXED",
        "expected_has_references": True,
        "trailing_noise_section": "cảm ơn thầy cô đã hướng dẫn",
        "expected_references": [
            _ref("Nguyen2023", ["Nguyễn Văn Hùng"], 2023, "Trí tuệ nhân tạo trong giáo dục Việt Nam", "Tạp chí Giáo dục"),
            _ref("Tran2022", ["Trần Thị Mai"], 2022, "Phân tích dữ liệu lớn trong thương mại điện tử", None, url="https://vjol.info.vn/example/2022"),
            _ref("1", ["Phạm Quang Huy"], 2021, "Ứng dụng học máy phát hiện gian lận tài chính", "Kỷ yếu Hội thảo CNTT"),
            _ref("2", ["Lê Minh Đức"], 2024, "Xây dựng hệ thống gợi ý cho sinh viên", None),
            _ref("Bo2023", ["Bộ Giáo dục và Đào tạo"], 2023, "Báo cáo chuyển đổi số giáo dục đại học", None, url="https://moet.gov.vn/bao-cao-2023"),
            _ref("VnExpress2024", ["VnExpress"], 2024, "ai-trong-giao-duc-2024.html", None, url="https://vnexpress.net/ai-trong-giao-duc-2024.html"),
            _ref("Brown2020", ["Brown"], 2020, "Language Models are Few-Shot Learners", None, doi="10.48550/arXiv.2005.14165"),
        ],
        "expected_intext": [
            _cit("Nguyễn Văn Hùng (2023)", ["Nguyen2023"], author_hint="Nguyễn Văn Hùng", year_hint="2023"),
            _cit("(Tran Thi Mai, 2022)", ["Tran2022"], author_hint="Tran Thi Mai", year_hint="2022"),
            _cit("[1]", ["1"], number_hint=1),
            _cit("(Lê Minh Đức và cs., 2024)", ["2"], author_hint="Lê Minh Đức", year_hint="2024"),
            _cit("(Brown et al., 2020)", ["Brown2020"], author_hint="Brown", year_hint="2020"),
            _cit("(Vũ Hoàng Nam, 2025)", [], is_ghost=True, author_hint="Vũ Hoàng Nam", year_hint="2025"),
        ],
        "expected_ghost_count": 1,
        "expected_orphan_ref_ids": ["Bo2023", "VnExpress2024"],
        "false_positive_traps": ["(năm 2023)", "(xem thêm tại https://example.com)", "Chiến lược Quốc gia (2021)"],
    }
    return blocks, gt


def _build_essay_08() -> Dict[str, Any]:
    """08_real_vn_essay.pdf — Real Vietnamese APA sample PDF from benchmarks/raw_pdfs."""
    src = RAW_PDFS_DIR / "vn_essay_sample.pdf"
    if not src.exists():
        raise FileNotFoundError(f"Missing real PDF: {src}")
    shutil.copy2(src, ESSAYS_DIR / "08_real_vn_essay.pdf")
    return {
        "essay_id": "08_real_vn_essay",
        "filename": "08_real_vn_essay.pdf",
        "source_type": "real",
        "style_category": "Real Vietnamese APA Essay (single-column, single-newline wrapped entries)",
        "expected_style": "APA",
        "expected_has_references": True,
        "trailing_noise_section": None,
        "expected_references": [
            _ref("Đinh2023", ["Đinh Hồng Hải"], 2023, "Nghiên cứu tôn giáo, tín ngưỡng và sự phát triển của Nhân học Tôn giáo ở Việt Nam", "Tạp chí Nghiên cứu Tôn Giáo"),
            _ref("NguyễnVân2023", ["Nguyễn Thị Thanh Vân", "Hoàng Văn Chung"], 2023, "Một số vấn đề về công tác bảo tồn di tích tín ngưỡng ở Hà Nội hiện nay", "Tạp chí Nghiên cứu Tôn Giáo"),
            _ref("NguyễnHoàng2023", ["Nguyễn Quốc Hoàng"], 2023, "Hoạt động giáo dục của Giáo hội Phật giáo Việt Nam tỉnh Kiên Giang hiện nay: Kết quả đạt được và những vấn đề đạt ra", "Tạp chí Nghiên cứu Tôn Giáo"),
            _ref("NguyễnDung2004", ["Nguyễn Nhựt Xuân Dung", "Đào Thị Mỹ Tiên", "Lưu Hữu Mãnh"], 2004, "Ảnh hưởng các mức độ đồng và kẽm lên năng suất heo con theo mẹ đến cai sữa", "CTU Journal of Science"),
            _ref("TrầnMinh2025", ["Trần Quang Minh"], 2025, "Mô hình ngôn ngữ lớn chuyên biệt cho phân tích ngữ nghĩa văn bản pháp luật Việt Nam", "Tạp chí Khoa học Công nghệ và Trí tuệ nhân tạo Quốc gia"),
            _ref("Lê2019", ["Lê Thành Tâm"], 2019, "Công giáo ở tỉnh Tây Ninh", "Tạp chí Nghiên cứu Tôn Giáo"),
            _ref("TrầnNgọc2023", ["Trần Thị Thúy Ngọc"], 2023, "Phật giáo dấn thân của Thiền sư Thích Nhất Hạnh", "Tạp chí Nghiên cứu Tôn Giáo"),
            _ref("Dương2023", ["Dương Thanh Mừng"], 2023, "Quá trình hình thành và hoạt động của Hội Thiên Thai thiền Giáo tông Liên hữu", "Tạp chí Nghiên cứu Tôn Giáo"),
        ],
        "expected_intext": [
            _cit("(Đinh Hồng Hải, 2023)", ["Đinh2023"], author_hint="Đinh Hồng Hải", year_hint="2023"),
            _cit("(Nguyễn Thị Thanh Vân & Hoàng Văn Chung, 2023)", ["NguyễnVân2023"], author_hint="Nguyễn Thị Thanh Vân", year_hint="2023"),
            _cit("(Nguyễn Quốc Hoàng, 2023)", ["NguyễnHoàng2023"], author_hint="Nguyễn Quốc Hoàng", year_hint="2023"),
            _cit("Nguyễn Nhựt Xuân Dung và cộng sự (2004)", ["NguyễnDung2004"], author_hint="Nguyễn Nhựt Xuân Dung", year_hint="2004"),
            _cit("(Trần Quang Minh, 2025)", ["TrầnMinh2025"], author_hint="Trần Quang Minh", year_hint="2025"),
            _cit("(Lê Thành Tâm, 2019)", ["Lê2019"], author_hint="Lê Thành Tâm", year_hint="2019"),
            _cit("Trần Thị Thúy Ngọc (2023)", ["TrầnNgọc2023"], author_hint="Trần Thị Thúy Ngọc", year_hint="2023"),
            _cit("(Phạm Đức Anh, 2024)", [], is_ghost=True, author_hint="Phạm Đức Anh", year_hint="2024"),
        ],
        "expected_ghost_count": 1,
        "expected_orphan_ref_ids": ["Dương2023"],
        "false_positive_traps": [],
    }


def _build_essay_09() -> Dict[str, Any]:
    """09_real_arxiv_hybrid_messy.pdf — Real arXiv PDF with [N] + APA + bullets + word-per-line."""
    matches = glob.glob(str(RAW_PDFS_DIR / "arxiv_2411.04143v1_*.pdf"))
    if not matches:
        raise FileNotFoundError("Missing real PDF arxiv_2411.04143v1_*.pdf")
    src = Path(matches[0])
    shutil.copy2(src, ESSAYS_DIR / "09_real_arxiv_hybrid_messy.pdf")

    # Exact 84 expanded numeric citations verified from body brackets of arxiv_2411.04143v1
    doc = pymupdf.open(str(src))
    full = "\n".join(pg.get_text("text") for pg in doc)
    doc.close()
    body = full.split("REFERENCES")[0]
    expected_intext: List[Dict[str, Any]] = []
    for m in re.finditer(r"\[([^\]]{1,25})\]", body):
        raw = m.group(0)
        inner = m.group(1).strip()
        for part in inner.split(","):
            part = part.strip()
            if "-" in part:
                lo, hi = map(int, part.split("-"))
                for n in range(lo, hi + 1):
                    expected_intext.append(_cit(raw, [str(n)], number_hint=n))
            else:
                n = int(part)
                expected_intext.append(_cit(raw, [str(n)], number_hint=n))

    expected_refs = [
        _ref("1", ["Li, S.", "Zhang, H.", "Jia, Z.", "Zhong, C.", "Zhang, C.", "Shan, Z.", "Babar, M. A."], 2021, "Understanding and addressing quality attributes of microservices architecture: A Systematic literature review", "Information and software technology"),
        _ref("2", ["Yarahmadi, H.", "Hasheminejad, S. M. H."], 2020, "Design pattern detection approaches: A systematic review of the literature", "Artificial Intelligence Review"),
        _ref("3", ["Deryabin, S.", "Temkin, I.", "Rzazade, U.", "Kondratev, E."], 2023, "Models and Methods of Designing Data-Centric Microservice Architectures of Digital Enterprises", "Informatics"),
        _ref("4", ["Cui, J.", "Wan, Q.", "Wang, W.", "Hu, S.", "Gan, Z.", "Ning, Z."], 2024, "Research on Alibaba company's Digital Human Resource management and Recruitment Information Platform: A systematic case study", "International Journal of Global Economics and Management"),
        _ref("5", ["Cormen, T. H.", "Leiserson, C. E.", "Rivest, R. L.", "Stein, C."], 2009, "Introduction to algorithms", "MIT Press"),
        _ref("6", ["Evans, E."], 2004, "Domain-driven design: Tackling complexity in the heart of software", "Addison-Wesley"),
        _ref("7", ["Gamma, E.", "Helm, R.", "Johnson, R.", "Vlissides, J."], 1994, "Design patterns: Elements of reusable object-oriented software", "Addison-Wesley"),
        _ref("8", ["Newman, S."], 2015, "Building microservices: Designing fine-grained systems", "O'Reilly Media"),
        _ref("9", ["Pahl, C.", "G, K."], 2019, "Microservices: A systematic mapping study", "IEEE Access", doi="10.1109/ACCESS.2019.2942792"),
        _ref("10", ["Fowler, M."], 2014, "Microservices: A definition of this new architectural term", "MartinFowler.com", url="https://martinfowler.com/articles/microservices.html"),
        _ref("11", ["Chen, L.", "Zhang, J."], 2018, "Performance evaluation of microservices architectures: A systematic literature review", "IEEE Access", doi="10.1109/ACCESS.2018.2816890"),
        _ref("12", ["Dragoni, N.", "Giallorenzi, S.", "Litoiu, M."], 2018, "Microservices: A systematic mapping study", "Journal of Systems and Software", doi="10.1016/j.jss.2018.11.018"),
        _ref("13", ["Zhamak Dehghani"], 2019, "How to Move Beyond a Monolith to a Distributed System", "MartinFowler.com", url="https://martinfowler.com/articles/transformingToMicroservices.html"),
        _ref("14", ["Richardson, C."], 2018, "Microservices patterns: With examples in Java", "Manning Publications"),
        _ref("15", ["Cui, J.", "Liu, H.", "Wan, Q."], 2024, "Measuring the Digital Assets, Brand Services and Service Quality Quantitative Analysis: Evidence from China", "International Journal of Social Sciences and Public Administration"),
        _ref("16", ["Hohpe, G.", "Wolf, B."], 2012, "Enterprise integration patterns: Designing, building, and deploying messaging solutions", "Addison-Wesley"),
        _ref("17", ["Gorton, I.", "Liu, H."], 2018, "A survey of microservices: A classification of microservice architectures", "Journal of Computer Languages, Systems & Structures", doi="10.1016/j.cl.2018.05.001"),
        _ref("18", ["Waseem, M.", "Liang, P.", "Shahin, M."], 2020, "A systematic mapping study on microservices architecture in devops", "Journal of Systems and Software"),
        _ref("19", ["Velepucha, V.", "Flores, P."], 2023, "A survey on microservices architecture: Principles, patterns and migration challenges", "IEEE Access"),
        _ref("20", ["Blinowski, G.", "Ojdowska, A.", "Przybyłek, A."], 2022, "Monolithic vs. microservice architecture: A performance and scalability evaluation", "IEEE Access"),
        _ref("21", ["Li, S.", "Zhang, H.", "Jia, Z.", "Zhong, C.", "Zhang, C.", "Shan, Z.", "Babar, M. A."], 2021, "Understanding and addressing quality attributes of microservices architecture: A Systematic literature review", "Information and software technology"),
        _ref("22", ["Kazanavičius, J.", "Mažeika, D.", "Kalibatienė, D."], 2022, "An approach to migrate a monolith database into multi-model polyglot persistence based on microservice architecture: A case study for mainframe database", "Applied Sciences"),
        _ref("23", ["Gortney, M. E.", "Harris, P. E.", "Cerny, T.", "Al Maruf, A.", "Bures, M.", "Taibi, D.", "Tisnovsky, P."], 2022, "Visualizing microservice architecture in the dynamic perspective: A systematic mapping study", "IEEE Access"),
    ]
    return {
        "essay_id": "09_real_arxiv_hybrid_messy",
        "filename": "09_real_arxiv_hybrid_messy.pdf",
        "source_type": "real",
        "style_category": "Real arXiv Hybrid IEEE+APA+Markdown/Bullets (arxiv_2411.04143v1)",
        "expected_style": "IEEE",
        "expected_has_references": True,
        "trailing_noise_section": None,
        "expected_references": expected_refs,
        "expected_intext": expected_intext,
        "expected_ghost_count": 0,
        "expected_orphan_ref_ids": ["23"],
        "false_positive_traps": [],
    }


def _build_essay_10() -> Dict[str, Any]:
    """10_real_arxiv_aaai_2col.pdf — Real arXiv 2-col AAAI PDF (arxiv_2407.08029v1)."""
    matches = glob.glob(str(RAW_PDFS_DIR / "arxiv_2407.08029v1_*.pdf"))
    if not matches:
        raise FileNotFoundError("Missing real PDF arxiv_2407.08029v1_*.pdf")
    src = Path(matches[0])
    shutil.copy2(src, ESSAYS_DIR / "10_real_arxiv_aaai_2col.pdf")

    expected_refs = [
        _ref("Caselli2017", ["Caselli, T.", "Vossen, P."], 2017, "The event storyline corpus: A new benchmark for causal and temporal relation extraction", "Proceedings of the Events and Stories in the News Workshop"),
        _ref("Frohberg2021", ["Frohberg, J.", "Binder, F."], 2021, "Crass: A novel data set and benchmark to test counterfactual reasoning of large language models", "arXiv preprint", doi="10.48550/arXiv.2112.11941"),
        _ref("Gao2023", ["Gao, J.", "Ding, X.", "Qin, B.", "Liu, T."], 2023, "Is ChatGPT a Good Causal Reasoner? A Comprehensive Evaluation", "arXiv preprint", doi="10.48550/arXiv.2305.07375"),
        _ref("Gordon2012", ["Gordon, A.", "Kozareva, Z.", "Roemmele, M."], 2012, "SemEval-2012 task 7: Choice of plausible alternatives: An evaluation of commonsense causal reasoning", "In * SEM 2012"),
        _ref("Jin2023", ["Jin, Z.", "Liu, J.", "Lyu, Z.", "Poff, S.", "Sachan, M.", "Mihalcea, R.", "Diab, M.", "Schölkopf, B."], 2023, "Can Large Language Models Infer Causation from Correlation?", "arXiv preprint", doi="10.48550/arXiv.2306.05836"),
        _ref("Kaddour2023", ["Kaddour, J.", "Harris, J.", "Mozes, M.", "Bradley, H.", "Raileanu, R.", "McHardy, R."], 2023, "Challenges and applications of large language models", "arXiv preprint", doi="10.48550/arXiv.2307.10169"),
        _ref("Karttunen2012", ["Karttunen, L."], 2012, "Simple and phrasal implicatives", "In * SEM 2012"),
        _ref("Kıcıman2023", ["Kıcıman, E.", "Ness, R.", "Sharma, A.", "Tan, C."], 2023, "Causal reasoning and large language models: Opening a new frontier for causality", "arXiv preprint", doi="10.48550/arXiv.2305.00050"),
        _ref("Lal2021", ["Lal, Y. K.", "Chambers, N.", "Mooney, R.", "Balasubramanian, N."], 2021, "Tellmewhy: A dataset for answering why-questions in narratives", "arXiv preprint", doi="10.48550/arXiv.2106.06132"),
        _ref("Li2022", ["Li, J.", "Yu, L.", "Ettinger, A."], 2022, "Counterfactual reasoning: Do Language Models need world knowledge for causal inference?", "NeurIPS 2022 Workshop on Neuro Causal and Symbolic AI"),
        _ref("Li2021", ["Li, Z.", "Ding, X.", "Liu, T.", "Hu, J. E.", "Van Durme, B."], 2021, "Guided generation of cause and effect", "arXiv preprint", doi="10.48550/arXiv.2107.09846"),
        _ref("Liu2023", ["Liu, X.", "Yin, D.", "Zhang, C.", "Feng, Y.", "Zhao, D."], 2023, "The Magic of IF: Investigating Causal Reasoning Abilities in Large Language Models of Code", "arXiv preprint", doi="10.48550/arXiv.2305.19213"),
        _ref("Mariko2020", ["Mariko, D.", "Akl, H. A.", "Labidurie, E.", "Durfort, S.", "De Mazancourt, H.", "El-Haj, M."], 2020, "Financial document causality detection shared task (fincausal 2020)", "arXiv preprint", doi="10.48550/arXiv.2012.02505"),
        _ref("Mooij2016", ["Mooij, J. M.", "Peters, J.", "Janzing, D.", "Zscheischler, J.", "Schölkopf, B."], 2016, "Distinguishing cause from effect using observational data: methods and benchmarks", "The Journal of Machine Learning Research"),
        _ref("Pearl2018", ["Pearl, J.", "Mackenzie, D."], 2018, "The book of why: the new science of cause and effect", "Basic books"),
        _ref("Singh2021", ["Singh, S.", "Wen, N.", "Hou, Y.", "Alipoormolabashi, P.", "Wu, T.-L.", "Ma, X.", "Peng, N."], 2021, "COM2SENSE: A commonsense reasoning benchmark with complementary sentences", "arXiv preprint", doi="10.48550/arXiv.2106.00969"),
        _ref("Srivastava2022", ["Srivastava, A.", "Rastogi, A.", "Rao, A."], 2022, "Beyond the imitation game: Quantifying and extrapolating the capabilities of language models", "arXiv preprint", doi="10.48550/arXiv.2206.04615"),
        _ref("Tu2023", ["Tu, R.", "Ma, C.", "Zhang, C."], 2023, "Causal-discovery performance of chatgpt in the context of neuropathic pain diagnosis", "arXiv preprint", doi="10.48550/arXiv.2301.13819"),
        _ref("Tu2019", ["Tu, R.", "Zhang, K.", "Bertilson, B.", "Kjellstrom, H.", "Zhang, C."], 2019, "Neuropathic pain diagnosis simulator for causal discovery algorithm evaluation", "Advances in Neural Information Processing Systems"),
        _ref("Valmeekam2023", ["Valmeekam, K.", "Marquez, M.", "Olmo, A.", "Sreedharan, S.", "Kambhampati, S."], 2023, "PlanBench: An Extensible Benchmark for Evaluating Large Language Models on Planning and Reasoning about Change", "Thirty-seventh Conference on Neural Information Processing Systems"),
        _ref("Valmeekam2022", ["Valmeekam, K.", "Olmo, A.", "Sreedharan, S.", "Kambhampati, S."], 2022, "Large Language Models Still Can't Plan (A Benchmark for LLMs on Planning and Reasoning about Change)", "arXiv preprint", doi="10.48550/arXiv.2206.10498"),
        _ref("Wang2018", ["Wang, A.", "Singh, A.", "Michael, J.", "Hill, F.", "Levy, O.", "Bowman, S. R."], 2018, "GLUE: A multi-task benchmark and analysis platform for natural language understanding", "arXiv preprint", doi="10.48550/arXiv.1804.07461"),
        _ref("Wang2022", ["Wang, Y.", "Mishra, S.", "Alipoormolabashi, P."], 2022, "Super-naturalinstructions: Generalization via declarative instructions on 1600+ nlp tasks", "arXiv preprint", doi="10.48550/arXiv.2204.07705"),
        _ref("Yang2022", ["Yang, L.", "Wang, Z.", "Wu, Y.", "Yang, J.", "Zhang, Y."], 2022, "Towards fine-grained causal reasoning and qa", "arXiv preprint", doi="10.48550/arXiv.2204.07408"),
        _ref("Zečević2023", ["Zečević, M.", "Willig, M.", "Dhami, D. S.", "Kersting, K."], 2023, "Causal parrots: Large language models may talk causality but are not causal", "arXiv preprint", doi="10.48550/arXiv.2308.13067"),
        _ref("Zhang2023", ["Zhang, C.", "Bauer, S.", "Bennett, P.", "Gao, J.", "Gong, W."], 2023, "Understanding causality with large language models: Feasibility and opportunities", "arXiv preprint", doi="10.48550/arXiv.2304.05524"),
        _ref("Zhang2020_H", ["Zhang, H.", "Zhao, X.", "Song, Y."], 2020, "WinoWhy: A deep diagnosis of essential commonsense knowledge for answering Winograd schema challenge", "arXiv preprint", doi="10.48550/arXiv.2005.05763"),
        _ref("Zhang2020_L", ["Zhang, L.", "Lyu, Q.", "Callison-Burch, C."], 2020, "Reasoning about goals, steps, and temporal ordering with WikiHow", "arXiv preprint", doi="10.48550/arXiv.2009.07690"),
    ]

    # Build exact in-text citation list from body text (60 real parens expanded + 15 narratives)
    doc = pymupdf.open(str(src))
    full = "\n".join(pg.get_text("text") for pg in doc)
    doc.close()
    body = full.split("Acknowledgments")[0]

    def _resolve_ref_id(author_part: str, year_str: str) -> str:
        low = author_part.lower()
        if "caselli" in low:
            return "Caselli2017"
        if "frohberg" in low:
            return "Frohberg2021"
        if "gao" in low:
            return "Gao2023"
        if "gordon" in low:
            return "Gordon2012"
        if "jin" in low:
            return "Jin2023"
        if "kaddour" in low:
            return "Kaddour2023"
        if "karttunen" in low:
            return "Karttunen2012"
        if "kıcıman" in low or "kiciman" in low:
            return "Kıcıman2023"
        if "lal" in low:
            return "Lal2021"
        if "yu, and" in low or "ettinger" in low:
            return "Li2022"
        if low.startswith("li"):
            return "Li2021"
        if "liu" in low:
            return "Liu2023"
        if "mariko" in low:
            return "Mariko2020"
        if "mooij" in low:
            return "Mooij2016"
        if "pearl" in low:
            return "Pearl2018"
        if "singh" in low:
            return "Singh2021"
        if re.search(r"srivas|sri-\s*vastava", low):
            return "Srivastava2022"
        if re.search(r"\btu\b", low):
            return "Tu2023" if year_str == "2023" else "Tu2019"
        if re.search(r"\bvalmeekam\b", low):
            return "Valmeekam2023" if year_str == "2023" else "Valmeekam2022"
        if re.search(r"\bwang\b", low):
            return "Wang2018" if year_str == "2018" else "Wang2022"
        if re.search(r"\byang\b", low):
            return "Yang2022"
        if re.search(r"\bze", low):
            return "Zečević2023"
        if re.search(r"\bzhang\b", low):
            if year_str == "2023":
                return "Zhang2023"
            if "zhao" in low:
                return "Zhang2020_H"
            return "Zhang2020_L"
        raise ValueError(f"Unmapped author {author_part!r} ({year_str})")

    expected_intext: List[Dict[str, Any]] = []
    # 1) Parenthetical citations (skip bare '(YYYY)' and arXiv watermark trap)
    for m in re.finditer(r"\(([^()]{2,220})\)", body):
        norm = re.sub(r"\s+", " ", m.group(1)).strip()
        if not re.search(r"(?:19|20)\d{2}", norm):
            continue
        if "arXiv:2407.08029" in norm:
            continue
        if re.fullmatch(r"(?:19|20)\d{2}[a-z]?", norm):
            continue
        for part in norm.split(";"):
            part = part.strip()
            ym = re.search(r"((?:19|20)\d{2})", part)
            if not ym:
                continue
            yr = ym.group(1)
            auth_raw = part[: ym.start()].strip()
            rid = _resolve_ref_id(auth_raw, yr)
            first_word = re.split(r"[\s,;]+", auth_raw.replace("-\n", "").replace("- ", ""))[0]
            expected_intext.append(
                _cit(m.group(0), [rid], author_hint=first_word, year_hint=yr)
            )
    # 2) Narrative citations (preceding bare '(YYYY)')
    for m in re.finditer(r"\(\s*((?:19|20)\d{2})\s*\)", body):
        yr = m.group(1)
        prefix_raw = re.sub(r"\s+", " ", body[max(0, m.start() - 45) : m.start()]).strip()
        # Keep only the immediate clause after a prior citation/sentence break
        prefix = re.split(r"(?:\(\d{4}\)\s+and\s+|\.\s+)", prefix_raw)[-1].strip()
        rid = _resolve_ref_id(prefix, yr)
        first_word = rid.rstrip("0123456789_HL")
        expected_intext.append(
            _cit(f"{prefix} ({yr})", [rid], author_hint=first_word, year_hint=yr)
        )

    return {
        "essay_id": "10_real_arxiv_aaai_2col",
        "filename": "10_real_arxiv_aaai_2col.pdf",
        "source_type": "real",
        "style_category": "Real arXiv 2-Column AAAI Author-Year (arxiv_2407.08029v1, semicolon authors, LaTeX diacritics)",
        "expected_style": "APA",
        "expected_has_references": True,
        "trailing_noise_section": None,
        "expected_references": expected_refs,
        "expected_intext": expected_intext,
        "expected_ghost_count": 0,
        "expected_orphan_ref_ids": [],
        "false_positive_traps": ["(39 arXiv:2407.08029v1 [cs.LG] 10 Jul 2024 in total)"],
    }


def generate_all() -> List[Dict[str, Any]]:
    ESSAYS_DIR.mkdir(parents=True, exist_ok=True)
    records: List[Dict[str, Any]] = []

    b1, gt1 = _build_essay_01()
    render_single_column_pdf(
        ESSAYS_DIR / gt1["filename"],
        b1,
        running_header="Citation Reliability and Bibliographic Structure",
    )
    records.append(gt1)

    t2, b2, gt2 = _build_essay_02()
    render_two_column_pdf(
        ESSAYS_DIR / gt2["filename"],
        t2,
        b2,
        running_header="IEEE TRANSACTIONS ON KNOWLEDGE ENGINEERING, VOL. 12, 2025",
    )
    records.append(gt2)

    for builder in (_build_essay_03, _build_essay_04, _build_essay_05, _build_essay_06, _build_essay_07):
        blocks, gt = builder()
        render_single_column_pdf(ESSAYS_DIR / gt["filename"], blocks)
        records.append(gt)

    records.append(_build_essay_08())
    records.append(_build_essay_09())
    records.append(_build_essay_10())

    with open(GROUND_TRUTH_PATH, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)
    return records


if __name__ == "__main__":
    recs = generate_all()
    print(f"Generated {len(recs)} audit essays in {ESSAYS_DIR}")
    for r in recs:
        print(
            f"  - {r['filename']}: refs={len(r['expected_references'])}, "
            f"intext={len(r['expected_intext'])}, ghosts={r['expected_ghost_count']}, "
            f"orphans={len(r['expected_orphan_ref_ids'])}"
        )
