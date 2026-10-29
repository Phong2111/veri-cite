"""
Unit test OFFLINE cho pipeline dựng corpus parser arXiv (benchmarks/scripts/arxiv_corpus_lib.py).

Không gọi mạng, không cần PDF thật: dùng mã nguồn LaTeX tổng hợp để chứng minh ground truth
(references, in-text citations, ghost/orphan) được suy ra xác định từ nguồn, và split chống rò rỉ.
"""

import gzip
import io
import sys
import tarfile
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from benchmarks.scripts import arxiv_corpus_lib as lib  # noqa: E402

MAIN_TEX = r"""
\documentclass{article}
\begin{document}
\section{Introduction}
Transformers changed NLP \cite{vaswani2017}. Deep residual nets help too \citep{he2016, ghostkey}.
See also e.g. prior work \citet{bert}; results on GLUE are strong~\cite{bert,gpt3}.
% a commented cite \cite{commented}
\begin{figure}\caption{x \cite{infig}}\end{figure}
\section{Method}
We use Adam \cite{adam}. Dropout is standard \cite{dropout}.
\bibliographystyle{plain}
\bibliography{refs}
\end{document}
"""

BBL = r"""
\begin{thebibliography}{9}
\bibitem[Vaswani et~al.(2017)]{vaswani2017}
A.~Vaswani, N.~Shazeer, N.~Parmar.
\newblock Attention is all you need.
\newblock In \emph{NeurIPS}, 2017.
\bibitem[He et~al.(2016)]{he2016}
K.~He, X.~Zhang, S.~Ren, J.~Sun.
\newblock Deep residual learning for image recognition.
\newblock In \emph{CVPR}, 2016.
\bibitem{bert} J.~Devlin, M.-W. Chang, K.~Lee, K.~Toutanova. BERT: pre-training of deep bidirectional transformers. 2019.
\bibitem{gpt3} T.~Brown et~al. Language models are few-shot learners. NeurIPS, 2020.
\bibitem{adam} D.~Kingma and J.~Ba. Adam: a method for stochastic optimization. ICLR, 2015.
\bibitem{dropout} N.~Srivastava, G.~Hinton. Dropout: a simple way to prevent overfitting. JMLR, 2014.
\bibitem{infig} F.~Figure. A paper that is only cited inside a figure caption. 2018.
\bibitem{unused} A.~Nobody. A reference that no one cites in the body. 2001.
\end{thebibliography}
"""


def _files(**overrides):
    files = {"main.tex": MAIN_TEX, "main.bbl": BBL}
    files.update(overrides)
    return files


class TestLatexToText:
    def test_accents_and_commands(self):
        s = r"M.~M{\"u}ller, J.~Gonz\'{a}lez and \c{C}elik. \emph{On {\em things}}, \url{http://x.org}"
        out = lib.latex_to_text(s)
        assert "Müller" in out and "González" in out and "Çelik" in out
        assert "On things" in out and "http://x.org" in out
        assert "\\" not in out and "{" not in out

    def test_escaped_symbols(self):
        assert lib.latex_to_text(r"AT\&T 50\% R\_D") == "AT&T 50% R_D"


class TestGroundTruth:
    def test_references_in_bbl_order(self):
        gt = lib.build_ground_truth(_files())
        keys = [r["key"] for r in gt["references"]]
        assert keys == ["vaswani2017", "he2016", "bert", "gpt3", "adam", "dropout", "infig", "unused"]
        assert gt["references"][0]["index"] == 1
        assert "Attention is all you need" in gt["references"][0]["raw_text"]
        assert gt["bibliography_source"] == "bbl"

    def test_ghost_and_orphan_are_distinct_and_correct(self):
        gt = lib.build_ground_truth(_files())
        assert gt["ghost_keys"] == ["ghostkey"]          # cite có, bib không
        assert gt["orphan_keys"] == ["unused"]           # bib có, không cite
        assert not set(gt["ghost_keys"]) & set(gt["orphan_keys"])

    def test_commented_and_float_citations(self):
        gt = lib.build_ground_truth(_files())
        cited = {k for o in gt["in_text_citations"] for k in o["keys"]}
        assert "commented" not in cited                  # bị comment
        assert "infig" in cited                          # vẫn đếm nhưng không có câu ngữ cảnh
        infig = next(o for o in gt["in_text_citations"] if o["keys"] == ["infig"])
        assert infig["sentence"] is None

    def test_context_sentence_and_ref_indices(self):
        gt = lib.build_ground_truth(_files())
        first = gt["in_text_citations"][0]
        assert first["ref_indices"] == [1]
        assert first["sentence"].startswith("Transformers changed NLP")
        assert "[CITE]" in first["sentence"] and "\\cite" not in first["sentence"]
        multi = next(o for o in gt["in_text_citations"] if o["keys"] == ["he2016", "ghostkey"])
        assert multi["ref_indices"] == [2]               # ghost không có chỉ số

    def test_abbreviation_not_split_in_sentence(self):
        gt = lib.build_ground_truth(_files())
        bert = next(o for o in gt["in_text_citations"] if o["keys"] == ["bert"])
        assert "e.g." in bert["sentence"] and "prior work" in bert["sentence"]

    def test_cited_counts(self):
        gt = lib.build_ground_truth(_files())
        counts = {r["key"]: r["cited_count"] for r in gt["references"]}
        assert counts["bert"] == 2 and counts["unused"] == 0

    def test_deterministic(self):
        assert lib.build_ground_truth(_files()) == lib.build_ground_truth(_files())

    def test_inline_thebibliography(self):
        tex = MAIN_TEX.replace(r"\bibliography{refs}", BBL)
        gt = lib.build_ground_truth({"main.tex": tex})
        assert gt["bibliography_source"] == "inline"
        assert len(gt["references"]) == 8

    def test_input_flattening(self):
        main = MAIN_TEX.replace(r"\section{Method}", r"\input{sec_method}\section{Method}")
        gt = lib.build_ground_truth(_files(**{"main.tex": main, "sec_method.tex": "Extra \\cite{adam}."}))
        assert sum(1 for o in gt["in_text_citations"] if o["keys"] == ["adam"]) == 2


class TestRejections:
    @pytest.mark.parametrize(
        "files,reason",
        [
            ({"main.tex": MAIN_TEX}, "no_bbl"),
            ({"x.tex": "no document here", "main.bbl": BBL}, "no_main_tex"),
            ({"main.tex": MAIN_TEX.replace(r"\bibliography{refs}", r"\printbibliography"), "main.bbl": BBL},
             "biblatex_bibliography"),
            ({"main.tex": MAIN_TEX.replace(r"\bibliography{refs}", ""), "main.bbl": BBL},
             "no_bibliography_command"),
            ({"main.tex": MAIN_TEX.replace(r"\section{Method}", r"\nocite{*}\section{Method}"), "main.bbl": BBL},
             "nocite_star"),
        ],
    )
    def test_reject_reason(self, files, reason):
        with pytest.raises(lib.Reject) as ei:
            lib.build_ground_truth(files)
        assert ei.value.reason == reason

    def test_too_few_refs(self):
        small = "\\begin{thebibliography}{9}\n\\bibitem{a} Some long enough reference text A.\n\\end{thebibliography}"
        with pytest.raises(lib.Reject) as ei:
            lib.build_ground_truth({"main.tex": MAIN_TEX, "main.bbl": small})
        assert ei.value.reason == "too_few_refs"

    def test_ghost_ratio_guard(self):
        body = " ".join(f"claim {i} \\cite{{missing{i}}}." for i in range(8)) + " \\cite{adam}."
        tex = MAIN_TEX.split(r"\section{Introduction}")[0] + r"\begin{document}" + body + r"\bibliography{refs}\end{document}"
        with pytest.raises(lib.Reject) as ei:
            lib.build_ground_truth({"main.tex": tex, "main.bbl": BBL})
        assert ei.value.reason in {"ghost_ratio_high", "too_few_cites"}


class TestEprintReader:
    def _tar(self, members):
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w:gz") as tf:
            for name, data in members.items():
                info = tarfile.TarInfo(name)
                info.size = len(data)
                tf.addfile(info, io.BytesIO(data))
        return buf.getvalue()

    def test_tar_only_keeps_tex_and_bbl(self):
        blob = self._tar({"main.tex": b"x", "main.bbl": b"y", "fig.png": b"\x89PNG", "../evil.tex": b"z"})
        files = lib.read_eprint(blob)
        assert "main.tex" in files and "main.bbl" in files and "fig.png" not in files

    def test_single_gzip_tex(self):
        raw = gzip.compress(MAIN_TEX.encode())
        assert "main.tex" in lib.read_eprint(raw)

    def test_pdf_only_source_rejected(self):
        with pytest.raises(lib.Reject) as ei:
            lib.read_eprint(b"%PDF-1.5 ...")
        assert ei.value.reason == "pdf_only_source"


class TestPdfCrossCheck:
    def test_ref_match_ratio_tolerates_hyphenation_and_layout(self):
        refs = [
            {"raw_text": "A. Vaswani, N. Shazeer. Attention is all you need. In NeurIPS, 2017."},
            {"raw_text": "K. He, X. Zhang. Deep residual learning for image recognition. In CVPR, 2016."},
            {"raw_text": "Totally absent reference about quantum widgets and gizmos here."},
        ]
        pdf = "References\nA. Vaswani, N. Shazeer. Attention is all you\nneed. In NeurIPS, 2017.\nK. He, X. Zhang. Deep resid-\nual learning for image recognition. In CVPR, 2016."
        assert lib.ref_match_ratio(refs, pdf) == pytest.approx(2 / 3)

    def test_marker_style(self):
        assert lib.detect_marker_style(" ".join(f"text [{i}]" for i in range(1, 12))) == "numeric"
        ay = " ".join(f"as shown (Smith et al., 20{10 + i})" for i in range(8))
        assert lib.detect_marker_style(ay) == "author_year"
        assert lib.detect_marker_style("nothing here") == "mixed_or_unknown"


OAI_SAMPLE = b"""<?xml version="1.0"?>
<OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/"><ListRecords>
<record><header><identifier>oai:arXiv.org:2401.00001</identifier></header><metadata>
<arXiv xmlns="http://arxiv.org/OAI/arXiv/"><id>2401.00001</id><created>2024-01-01</created>
<authors><author><keyname>Nguyen</keyname><forenames>An</forenames></author></authors>
<title>A student course project on SQL</title><categories>cs.DB cs.SE</categories>
<comments>10 pages, 3 figures</comments><license>http://creativecommons.org/licenses/by/4.0/</license>
<abstract>We describe a course project.</abstract></arXiv></metadata></record>
<record><header><identifier>oai:arXiv.org:2401.00002</identifier></header><metadata>
<arXiv xmlns="http://arxiv.org/OAI/arXiv/"><id>2401.00002</id><created>2024-01-01</created>
<authors><author><keyname>Tran</keyname><forenames>Binh</forenames></author></authors>
<title>Restricted paper</title><categories>cs.AI</categories><comments>8 pages</comments>
<license>http://arxiv.org/licenses/nonexclusive-distrib/1.0/</license><abstract>x</abstract></arXiv></metadata></record>
<record><header><identifier>oai:arXiv.org:2401.00003</identifier></header><metadata>
<arXiv xmlns="http://arxiv.org/OAI/arXiv/"><id>2401.00003</id><created>2024-01-01</created>
<authors><author><keyname>Le</keyname><forenames>Chi</forenames></author></authors>
<title>Huge survey</title><categories>cs.LG</categories><comments>120 pages</comments>
<license>http://creativecommons.org/licenses/by-sa/4.0/</license><abstract>x</abstract></arXiv></metadata></record>
</ListRecords></OAI-PMH>"""


class TestMetadata:
    def test_oai_parse_and_filter(self):
        recs, token = lib.parse_oai_records(OAI_SAMPLE)
        assert token is None and len(recs) == 3
        first = recs[0]
        assert first["authors"] == ["An Nguyen"] and first["pages"] == 10
        assert first["student_related"] is True and first["license"] == "CC-BY-4.0"
        kept = lib.filter_candidates(recs)
        assert [c["arxiv_id"] for c in kept] == ["2401.00001"]  # bỏ license đóng + 120 trang

    @pytest.mark.parametrize(
        "url,ok",
        [
            ("http://creativecommons.org/licenses/by/4.0/", True),
            ("http://creativecommons.org/licenses/by-sa/3.0/", True),
            ("http://creativecommons.org/publicdomain/zero/1.0/", True),
            ("http://creativecommons.org/licenses/by-nc-sa/4.0/", False),
            ("http://creativecommons.org/licenses/by-nc-nd/4.0/", False),
            ("http://arxiv.org/licenses/nonexclusive-distrib/1.0/", False),
            ("", False),
        ],
    )
    def test_license_policy(self, url, ok):
        assert lib.is_permissive_license(url) is ok

    def test_order_candidates_student_first_and_deterministic(self):
        cands = [
            {"arxiv_id": f"1.{i}", "primary_category": c, "pages": 10, "student_related": i == 5}
            for i, c in enumerate(["cs.AI", "cs.SE", "cs.DB"] * 4)
        ]
        a, b = lib.order_candidates(cands, 1), lib.order_candidates(cands, 1)
        assert a == b and a[0]["student_related"] is True and len(a) == len(cands)


def _docs(n=200):
    cats = ["cs.AI", "cs.SE", "cs.CL", "cs.DB", "cs.CR"]
    docs = [
        {"arxiv_id": f"2401.{i:05d}", "title": f"Unique title number {i}", "primary_category": cats[i % 5],
         "authors": [f"First{i} Last{i}", f"Second{i} Person{i}"]}
        for i in range(n)
    ]
    # cụm bắt buộc cùng split: trùng tác giả + trùng tiêu đề
    docs[10]["authors"].append("Shared Author")
    docs[11]["authors"].append("Shared Author")
    docs[12]["authors"].append("Shared Author")
    docs[20]["title"] = docs[21]["title"] = "Exactly   the SAME Title!"
    return docs


class TestSplit:
    def test_partition_disjoint_and_complete(self):
        docs = _docs()
        parts = lib.split_documents(docs, seed=7)
        all_idx = [i for p in parts.values() for i in p]
        assert sorted(all_idx) == list(range(len(docs)))
        assert len(set(all_idx)) == len(all_idx)

    def test_ratios_close_to_target(self):
        docs = _docs(400)
        parts = lib.split_documents(docs, seed=7)
        n = len(docs)
        assert abs(len(parts["train"]) / n - 0.70) < 0.04
        assert abs(len(parts["dev"]) / n - 0.15) < 0.04
        assert abs(len(parts["test"]) / n - 0.15) < 0.04

    def test_no_author_or_title_leakage(self):
        docs = _docs()
        parts = lib.split_documents(docs, seed=3)
        where = {i: s for s, idxs in parts.items() for i in idxs}
        assert len({where[10], where[11], where[12]}) == 1
        assert where[20] == where[21]
        authors_by_split = {s: {a for i in idxs for a in docs[i]["authors"]} for s, idxs in parts.items()}
        for a, b in (("train", "dev"), ("train", "test"), ("dev", "test")):
            assert not authors_by_split[a] & authors_by_split[b]

    def test_reproducible_with_seed_and_varies_with_other_seed(self):
        docs = _docs()
        assert lib.split_documents(docs, 5) == lib.split_documents(docs, 5)
        assert lib.split_documents(docs, 5) != lib.split_documents(docs, 6)

    def test_category_balance(self):
        docs = _docs(500)
        parts = lib.split_documents(docs, seed=1)
        for s, idxs in parts.items():
            cats = {docs[i]["primary_category"] for i in idxs}
            assert len(cats) == 5, f"split {s} thiếu chuyên ngành"
