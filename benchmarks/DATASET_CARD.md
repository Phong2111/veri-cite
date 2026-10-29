# Dataset Card: VeriCite Academic Citation Ground Truth Benchmark
*(Thẻ dữ liệu & Hướng dẫn sử dụng tập Benchmark Kiểm chứng Trích dẫn VeriCite)*

---

## 1. Tổng quan Bộ dữ liệu (Dataset Summary)

- **Tên bộ dữ liệu**: VeriCite Ground Truth Citation Benchmark (v2.0)
- **Đơn vị phát triển / Nghiên cứu**: Dự án VeriCite — Đề tài Liêm chính Học thuật & Phát hiện Trích dẫn Ma
- **Mục tiêu nghiên cứu (Thesis Scope)**: Đánh giá khả năng phát hiện các dạng sai sót, bịa đặt (hallucination) và bóp méo ngữ cảnh trích dẫn sinh ra bởi mô hình ngôn ngữ lớn (LLMs) trong văn bản học thuật.
- **Quy mô hiện tại**: **110 mẫu trích dẫn đã kiểm chứng (Verified Ground Truth)** + **40 mẫu trong hàng đợi kiểm duyệt (Annotation Review Queue)**.
- **Tiêu chuẩn dữ liệu**: 100% bản ghi tuân thủ Pydantic schema chuẩn hóa (`benchmarks/schema.py`) kèm đầy đủ siêu dữ liệu nguồn gốc (provenance), mã DOI / lý do vắng mặt DOI, bằng chứng đối soát công khai, và phân định rõ ràng giữa dữ liệu thực tế (`real`) và dữ liệu tạo dựng (`synthetic`).

---

## 2. Mục đích Sử dụng & Nhiệm vụ Đánh giá (Tasks & Purpose)

Bộ dữ liệu phục vụ đối chuẩn (benchmark) độc lập cho 4 tầng xử lý trong hệ thống VeriCite:

1. **Tầng 1: Parser & Citation Mapper Benchmark**
   - Đánh giá độ chính xác bóc tách danh mục tài liệu tham khảo (References Extraction).
   - Đánh giá khả năng liên kết marker trong bài với mục tương ứng (In-text Mapping).
   - Phát hiện **Ghost Citations** (trích dẫn trong bài nhưng thiếu reference) và **Orphan References** (tài liệu mồ côi trong danh mục không được trích dẫn).
2. **Tầng 2: Existence & Metadata Validator Benchmark**
   - Đánh giá độ chính xác tra cứu tồn tại trên CSDL Crossref, Semantic Scholar, OpenAlex.
   - Phát hiện nguồn bịa đặt hoàn toàn (**Type 1: Fabricated**).
   - Phát hiện sai lệch tác giả / năm xuất bản (**Type 2: Metadata Mismatch**).
3. **Tầng 3: Neuro Semantic & NLI Alignment Benchmark**
   - Đánh giá mức độ phát hiện câu khẳng định trong bài trái ngược hoặc không được hỗ trợ bởi tóm tắt khoa học (**Type 3: Context Mismatch**).
4. **Tầng 4: Neuro-Symbolic Decision Engine Benchmark**
   - Đánh giá khả năng đưa ra phán quyết cuối cùng (`VERIFIED`, `SUSPICIOUS`, `HALLUCINATED`, `METADATA_MISMATCH`) và tính toán điểm liêm chính học thuật (Academic Integrity Score).

---

## 3. Hệ Thống Phân Loại Nhãn & Phân Định Rạch Ròi (Taxonomy)

VeriCite phân định rạch ròi giữa các hiện tượng sai sót học thuật, **tuyệt đối không gộp chung các khái niệm có bản chất nghiệp vụ khác nhau**:

| Nhãn chính (Primary Label) | Phân loại phụ (Subtype) | Định nghĩa nghiệp vụ | Yêu cầu cấu trúc dữ liệu |
| :--- | :--- | :--- | :--- |
| `VERIFIED` | `valid_citation` | Bài báo tồn tại thật, tác giả/năm chuẩn xác, câu trích dẫn phản ánh đúng nội dung tóm tắt khoa học. | Có `raw_reference`, `doi`, `in_text_claim`. |
| `HALLUCINATED` | `fabricated_source` | Nguồn tài liệu hoàn toàn được bịa đặt (Type 1), không tồn tại trong bất kỳ CSDL học thuật nào. | `doi: null`, bắt buộc có `doi_absence_reason = "fabricated_source_non_existent"`. |
| `METADATA_MISMATCH` | `metadata_mismatch` | Bài báo có thật nhưng tên tác giả, năm xuất bản hoặc tên tạp chí bị sửa đổi sai lệch (Type 2). | Có `doi` của bài báo gốc, `raw_reference` bị lệch so với metadata CSDL. |
| `SUSPICIOUS` | `context_mismatch` | Bài báo có thật nhưng câu khẳng định trong bài phóng đại, bịa đặt hoặc trái ngược với kết luận trong abstract (Type 3). | Có `doi`, `in_text_claim` bị mâu thuẫn (contradiction) hoặc không liên quan (neutral). |
| `HALLUCINATED` | `ghost_in_text` | Xuất hiện marker trích dẫn (ví dụ `[5]`) trong thân bài luận nhưng **hoàn toàn không có mục tương ứng trong danh mục References**. | `raw_reference: null`, `doi: null`, `doi_absence_reason = "ghost_citation_missing_from_references"`. |
| `SUSPICIOUS` | `orphan_reference` | Có mục tài liệu trong danh mục References nhưng **hoàn toàn không có bất kỳ marker nào viện dẫn trong thân bài**. | `in_text_claim: null`, bắt buộc có `raw_reference` thật và `doi` thật. |

> [!IMPORTANT]
> **Điểm mấu chốt**: `ghost_in_text` và `orphan_reference` là hai chiều sai phạm đối nghịch nhau:
> - `ghost_in_text`: Lỗi thân bài thừa citation không có nguồn kiểm chứng.
> - `orphan_reference`: Lỗi danh mục độn tài liệu để "làm đẹp" hồ sơ tham khảo mà không sử dụng.
> Hai subtype này được gán nhãn riêng biệt và có bộ kiểm tra logic độc lập (`test_sublabel_separation_ghost_vs_orphan`).

---

## 4. Đặc tả Siêu dữ liệu Nguồn gốc (Provenance Schema)

Mỗi mẫu citation trong file `benchmarks/data/verified_citations_benchmark.json` có cấu trúc:

```json
{
  "document_id": "synthetic_essay_01.pdf",
  "citation_id": "CIT_01_01",
  "raw_reference": "Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit (2017). Attention Is All You Need. NeurIPS. https://doi.org/10.48550/arXiv.1706.03762",
  "doi": "10.48550/arXiv.1706.03762",
  "doi_absence_reason": null,
  "in_text_claim": "The Transformer architecture completely removes recurrent layers, relying purely on self-attention mechanisms to handle sequence dependencies.",
  "marker": "[1]",
  "label": "VERIFIED",
  "subtype": "valid_citation",
  "evidence_source_url": "https://doi.org/10.48550/arXiv.1706.03762",
  "evidence_source_id": "10.48550/arXiv.1706.03762",
  "verification_date": "2026-09-25",
  "rationale": "Nguồn tài liệu tồn tại thực tế và claim phù hợp chính xác với nội dung nghiên cứu.",
  "annotator": "thesis_researcher",
  "adjudicator": "academic_advisor",
  "license": "CC0-1.0-Evaluation",
  "sample_type": "synthetic",
  "review_status": "verified"
}
```

---

## 5. Phân bố Thống kê Hiện tại (Class Distribution & Balance)

Tổng số mẫu kiểm chứng: **110 mẫu**

### 5.1. Phân bố theo Nhãn chính (Primary Label):
- `VERIFIED`: 35 mẫu (**31.8%**)
- `HALLUCINATED`: 30 mẫu (**27.3%**)
- `SUSPICIOUS`: 30 mẫu (**27.3%**)
- `METADATA_MISMATCH`: 15 mẫu (**13.6%**)

### 5.2. Phân bố theo Subtype:
- `valid_citation`: 35 mẫu (**31.8%**)
- `fabricated_source`: 15 mẫu (**13.6%**)
- `metadata_mismatch`: 15 mẫu (**13.6%**)
- `context_mismatch`: 15 mẫu (**13.6%**)
- `ghost_in_text`: 15 mẫu (**13.6%**)
- `orphan_reference`: 15 mẫu (**13.6%**)

### 5.3. Phân bố theo Nguồn gốc Mẫu (Sample Origin):
- **Trích dẫn thực nghiệm từ bài báo thật (`real`)**: 20 mẫu (**18.2%**) trích xuất từ các công trình nghiên cứu mở thuộc arXiv CS (Transformers, ResNet, FlashAttention, GPT-3, LoRA, GCN...).
- **Trích dẫn tạo dựng có kiểm soát (`synthetic`)**: 90 mẫu (**81.8%**) từ 15 bài luận thực nghiệm đối kháng có kiểm soát.

---

## 6. Lộ trình Mở rộng Quy mô (Roadmap to 300 Citations)

Nhằm đảm bảo tính trung thực khoa học cho luận văn, **tuyệt đối không sử dụng LLM để tự động sinh nhãn "thật" hoặc dùng output của VeriCite để tự phong nhãn**:

1. **Giai đoạn 1 (Hiện tại - Đã hoàn thành)**:
   - Đạt mốc tối thiểu ban đầu: **110 mẫu kiểm chứng 100%**.
   - Chuẩn hóa Pydantic schema, kiểm toán provenance và bộ công cụ thẩm định tự động.
2. **Giai đoạn 2 (Mục tiêu 150 - 200 mẫu)**:
   - Thẩm định 40 ứng viên trong `benchmarks/data/annotation_review_queue.json` (tập mẫu lấy từ SciCite CS và arXiv).
   - Kiểm tra chéo DOI, tóm tắt khoa học và xác nhận bởi 2 annotator độc lập.
3. **Giai đoạn 3 (Mục tiêu 250 - 300 mẫu hoàn thiện luận văn)**:
   - Trích xuất thêm các citation từ 30 bài báo arXiv có sẵn trong thư mục `benchmarks/raw_pdfs/`.
   - Bổ sung các ca biên (edge cases): trích dẫn sách không có DOI, kỷ yếu hội thảo cũ, bài báo bị đính chính (retracted).

---

---

## 7. Chính Sách Phân Chia Tập Dữ Liệu Train / Dev / Test Chống Rò Rỉ (Group-Level Anti-Leakage Split)

Để đảm bảo tính khách quan và khoa học khi đánh giá hệ thống, VeriCite triển khai thuật toán phân cụm chống rò rỉ triệt để ở **cấp độ bài báo/tài liệu (Paper/Document Group-Level)** thay vì phân chia ngẫu nhiên từng citation riêng lẻ.

### 7.1. Nguyên tắc Chống Rò rỉ (Zero-Leakage Constraints)
1. **Co-location tài liệu**: Tất cả các citation nằm trong cùng một tài liệu gốc (`document_id`) bắt buộc phải thuộc cùng một split.
2. **Co-location bài báo được viện dẫn**: Tất cả các citation viện dẫn hoặc tạo biến thể từ cùng một bài báo chuẩn hóa (`doi` chuẩn hóa hoặc canonical identifier) bắt buộc phải thuộc cùng một split.
3. **Co-location biến thể đối kháng**: Các biến thể hợp lệ, sai metadata, sai claim (adversarial perturbations) dựa trên cùng một công trình gốc không được phép xuất hiện ở hai split khác nhau.
4. **Cụm quan hệ đồ thị liên thông (Disjoint Set / Union-Find)**: Nếu tài liệu $A$ và tài liệu $B$ cùng viện dẫn một bài báo $P$, cả hai tài liệu và toàn bộ trích dẫn của chúng được gộp vào cùng một cụm không thể chia cắt.

### 7.2. Tỷ lệ Phân bổ và Tính Đóng Băng của Test Set
- **Mục tiêu lý thuyết**: 70% Train / 15% Dev / 15% Test.
- **Tỷ lệ rời rạc thực tế (Ràng buộc toán học trên 11 cụm)**:
  - **Train**: 78 mẫu (**70.91%**) — 6 groups, 14 documents, 25 unique DOIs.
  - **Dev (Validation)**: 16 mẫu (**14.55%**) — 2 groups, 3 documents, 7 unique DOIs.
  - **Test (FROZEN)**: 16 mẫu (**14.55%**) — 3 groups, 3 documents, 7 unique DOIs.
- **Quy tắc Đóng Băng Test Set (Strictly Frozen Test Set)**:
  - Tập Test được niêm phong hoàn toàn. Mọi tinh chỉnh ngưỡng quyết định (thresholds), thiết kế prompt, hay điều chỉnh trọng số rule engine **chỉ được phép thực hiện trên tập Train/Dev**.
  - Kết quả trên tập Test chỉ được chạy một lần ở giai đoạn thẩm định độc lập cuối cùng cho báo cáo luận văn.

### 7.3. Cân bằng Subtype giữa các Split
Nhờ thuật toán tối ưu hóa đa mục tiêu, cả 6 subtype đều xuất hiện cân đối ở cả 3 tập:
- `valid_citation`: Train (23), Dev (6), Test (6)
- `fabricated_source`: Train (11), Dev (2), Test (2)
- `metadata_mismatch`: Train (11), Dev (2), Test (2)
- `context_mismatch`: Train (11), Dev (2), Test (2)
- `ghost_in_text`: Train (11), Dev (2), Test (2)
- `orphan_reference`: Train (11), Dev (2), Test (2)

---

## 8. Giới hạn Nghiên cứu (Limitations & Threats to Validity)

1. **Tập trung chuyên ngành (Domain Bias)**: Dữ liệu hiện tại chủ yếu tập trung vào Khoa học Máy tính (AI / Machine Learning / NLP / Distributed Systems), phản ánh đặc thù của các bài báo mở trên arXiv.
2. **Tóm tắt thay vì Toàn văn**: Việc kiểm tra ngữ nghĩa dựa trên Tóm tắt (Abstract) của CSDL; một số trích dẫn trong thực tế có thể viện dẫn chi tiết ở phần Phụ lục (Appendix) hoặc Phương pháp (Methods) mà Abstract không đề cập.
3. **Ngôn ngữ**: Toàn bộ tập trích dẫn hiện tại là tiếng Anh học thuật.
4. **Quy mô cụm**: Do một số bài báo kinh điển (như Transformer Vaswani 2017 hay ResNet He 2016) được viện dẫn chéo trong nhiều tài liệu, các cụm liên thông có kích thước lớn (như Group 1 có 26 citations). Khi mở rộng lên 300 mẫu, số lượng cụm độc lập sẽ tăng thêm, cho phép tinh chỉnh tỷ lệ mượt mà hơn.

---

## 9. Hướng dẫn Tái lập & Kiểm thử Cục bộ (Offline Reproducibility)

Để thẩm định bộ dữ liệu và kiểm tra chống rò rỉ mà **hoàn toàn không gọi API bên ngoài hay crawl mạng**:

```bash
# 1. Chạy phân chia tập dữ liệu chống rò rỉ và sinh manifest
python benchmarks/scripts/split_benchmark.py --seed 42

# 2. Chạy công cụ thẩm định tính toàn vẹn bộ dữ liệu
python benchmarks/scripts/validate_dataset.py --strict

# 3. Kiểm thử tự động chống rò rỉ giữa Train, Dev và Test (Pairwise Disjoint & Co-location)
pytest backend/tests/test_benchmark_split_leakage.py -v

# 4. Kiểm thử toàn bộ tính toàn vẹn dataset, provenance và evaluator
pytest backend/tests/test_benchmark_dataset_integrity.py backend/tests/test_benchmark_validity.py -v
```


---

## 10. Corpus Parser mở rộng (arXiv, Tầng 1)

Ngoài benchmark citation-level ở trên, repo có thêm **corpus đánh giá Parser** quy mô ~1000 bài báo cs.* giấy phép mở (CC BY / BY-SA / CC0) tại `benchmarks/data/arxiv_corpus/` (train/dev/test 70/15/15, chia chống rò rỉ theo tài liệu/tác giả/tiêu đề). Nhãn references / in-text citations / ghost / orphan được suy ra xác định từ mã nguồn LaTeX (không dùng LLM hay output VeriCite) và đối chiếu với PDF. Chi tiết, giới hạn (không phải essay sinh viên, orphan hiếm) và cách tái lập: `benchmarks/data/arxiv_corpus/README.md`.
