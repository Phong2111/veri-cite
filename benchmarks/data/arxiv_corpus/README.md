# VeriCite arXiv Parser Corpus (Tầng 1)

Corpus bài báo CNTT (cs.*) dùng để **đánh giá Parser**: bóc tách danh mục tài liệu tham khảo,
liên kết trích dẫn trong bài với mục tương ứng, phát hiện ghost citation / orphan reference.
Số liệu thực tế (số tài liệu, tham khảo, phân bố chuyên ngành, lý do loại…) nằm trong
[`corpus_manifest.json`](corpus_manifest.json) sau khi chạy `split`.

## Vì sao là arXiv chứ không phải essay sinh viên

- Essay/luận văn sinh viên không có giấy phép phân phối lại rõ ràng và chứa dữ liệu cá nhân → không thể cào hàng loạt một cách hợp pháp (xem `docs/DATA_PROVENANCE_AND_RETENTION.md`).
- Corpus chỉ nhận bài **CC BY / CC BY-SA / CC0** (đọc từ trường `license` của arXiv OAI-PMH), nên có thể công bố nhãn và manifest.
- Ưu tiên bài "dạng essay": có `comments` cho thấy 5–25 trang; bài có từ khóa sinh viên (student, course project, capstone…) được đưa lên đầu hàng đợi và gắn cờ `student_related` — nhưng đây **vẫn là bài báo arXiv**, không phải bài nộp của sinh viên.

## Cách sinh nhãn (không dùng LLM, không dùng output VeriCite)

Nhãn được suy ra **xác định** từ mã nguồn LaTeX của chính bài báo:

| Nhãn | Nguồn |
|---|---|
| `references[]` (thứ tự, key, văn bản đã render) | `\bibitem` trong `.bbl` hoặc `thebibliography` |
| `in_text_citations[]` (lệnh, key, câu ngữ cảnh) | các lệnh `\cite*` trong thân bài (bỏ comment, bỏ định nghĩa macro) |
| `ghost_keys` | key được `\cite` nhưng không có `\bibitem` |
| `orphan_keys` | `\bibitem` không bao giờ được `\cite` |

Cổng chất lượng — tài liệu bị loại (ghi trong `collect_log.jsonl`) nếu:

- nguồn chỉ có PDF, dùng `biblatex/biber`, thiếu `.bbl`, `\nocite{*}`, nhiều `\input` không tìm thấy;
- < 5 hoặc > 150 tham khảo, < 5 lệnh cite; tỉ lệ ghost > 15% hoặc orphan > 25% (dấu hiệu parse sai macro);
- PDF không đọc được, ngoài 4–35 trang, không có text layer;
- **< 70% mục tham khảo từ nguồn xuất hiện trong PDF** (nguồn và PDF không cùng một bài).

## Chia Train / Dev / Test (70/15/15, chống rò rỉ cấp tài liệu)

Tài liệu chung **tiêu đề chuẩn hóa** hoặc chung **tên tác giả đầy đủ** được gộp vào một cụm (union-find) và luôn cùng một split; cụm được gán tham lam theo độ thiếu hụt tổng và theo chuyên ngành. Seed cố định (`--seed 42`). Test split đóng băng: chỉ chạy đánh giá cuối trên đó.

## Định dạng

`train.jsonl`, `dev.jsonl`, `test.jsonl` — mỗi dòng một tài liệu:

```jsonc
{
  "document_id": "arxiv_2405.02543", "arxiv_id": "2405.02543",
  "title": "...", "authors": ["..."], "primary_category": "cs.CL",
  "license": "CC-BY-4.0", "student_related": false,
  "pdf_file": "benchmarks/raw_pdfs/arxiv_corpus/2405.02543.pdf",   // không commit, tải lại bằng script
  "pdf_sha256": "...", "pdf_pages": 5, "marker_style": "numeric",
  "ref_pdf_match_ratio": 1.0,
  "ground_truth": {
    "bibliography_source": "bbl",
    "references": [{"index": 1, "key": "...", "raw_text": "...", "cited_count": 2, "first_sentence": "..."}],
    "in_text_citations": [{"id": 0, "cmd": "cite", "keys": ["..."], "ref_indices": [47], "sentence": "... [CITE]."}],
    "ghost_keys": [], "orphan_keys": [],
    "stats": {"n_references": 21, "n_in_text_citations": 36, "n_ghost": 0, "n_orphan": 0}
  },
  "provenance": {"labeler": "latex_source_deterministic", "llm_used": false, "retrieved_at": "2026-10-29"}
}
```

## Tái lập

```bash
export ARXIV_CONTACT_EMAIL=you@university.edu     # đưa vào User-Agent theo khuyến nghị arXiv
python benchmarks/scripts/build_arxiv_corpus.py harvest              # metadata (OAI-PMH)
python benchmarks/scripts/build_arxiv_corpus.py collect --target 1000  # ~3 giờ, throttle 3s/request, resume được
python benchmarks/scripts/build_arxiv_corpus.py split                # train/dev/test + manifest
python -m pytest backend/tests/test_arxiv_corpus_lib.py -v           # test offline
```

`collect` có thể ngắt (Ctrl+C) và chạy lại: tiến độ nằm trong `collect_log.jsonl`; e-print được cache ở `_cache/` (bị gitignore).

## Giới hạn

1. **Không phải essay sinh viên** (lý do ở trên); là bài báo/preprint chuyên ngành CNTT, văn phong và độ dài khác bài luận sinh viên.
2. **Orphan rất hiếm**: BibTeX chỉ đưa vào `.bbl` các mục đã được cite, nên `orphan_keys` chủ yếu rỗng; corpus mạnh ở danh mục tham khảo và liên kết cite → reference, yếu ở orphan. Ghost cũng ít (bài biên dịch được thường không còn cite hỏng).
3. **Thiên lệch chọn mẫu**: bài có nguồn LaTeX + `.bbl` + giấy phép mở; bài dùng `biblatex/biber` hoặc chỉ nộp PDF bị loại.
4. **Nhãn đến từ nguồn LaTeX**, không phải gán tay: `label_confidence = source_derived`. Lỗi parse macro hiếm gặp được giảm bằng các ngưỡng loại ở trên và đối chiếu PDF, nhưng không bằng 0.
5. Ground truth chỉ nói **parser cần trích ra gì**, không có nhãn VERIFIED/HALLUCINATED… — đó là việc của benchmark citation-level trong `verified_citations_benchmark.json`.
6. PDF là bản mới nhất tại thời điểm tải; nếu tác giả cập nhật bản sau này, `pdf_sha256` sẽ khác.
