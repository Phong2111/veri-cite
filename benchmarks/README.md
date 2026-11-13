# 📊 Hướng Dẫn Benchmark & Đánh Giá Hiệu Năng VeriCite

Hệ thống đánh giá benchmark của VeriCite được thiết kế theo nguyên tắc **Minh bạch (Transparency) và Phân tầng độc lập (Layer Separation)**, khắc phục hoàn toàn tình trạng gán cứng chỉ số 100% hoặc dựng giả lập đầu vào.

---

## 1. Ba Chế độ Benchmark Độc lập

Harness đánh giá hỗ trợ 3 chế độ (`--mode`):

### 1.1. Mode 1: Extraction & Parsing Benchmark (`--mode extraction`)
- **Mục tiêu:** Đánh giá Tầng 1 gồm `PDFExtractor`, `ReferenceListParser`, `InTextParser`, và `CitationMapper` trên các tệp PDF thực tế.
- **Dữ liệu kiểm thử:**
  - 15 bài Synthetic Essays: Có gắn nhãn ground truth đầy đủ (References, In-text markers, Ghost citations).
  - 30 bài arXiv thực tế: Dùng để đo lường thông lượng (throughput) và độ trễ phân tích PDF thực tế.
- **Tính toán chỉ số:**
  - So sánh động danh mục tài liệu trích xuất với ground truth.
  - Đo lường Precision, Recall, F1 cho Reference Parsing, In-Text Claims Parsing, và Ghost Citation Detection.
  - Đối với 30 bài arXiv chưa có nhãn ground truth ở cấp reference list: **Hệ thống trả về `N/A`** và nêu rõ lý do, tuyệt đối không gán cứng 100%.
- **Độ trễ:** Báo cáo tách riêng độ trễ từng phân đoạn Tầng 1 (Layout, Regex Refs, Intext, Bipartite Mapping) và **không gọi độ trễ parser là độ trễ end-to-end**.

### 1.2. Mode 2: Decision Engine Benchmark (`--mode decision`)
- **Mục tiêu:** Đánh giá bộ luật suy luận Neuro-Symbolic (`NeuroSymbolicRuleEngine` / `DecisionEngine`) trên tập dữ liệu chuẩn hóa độc lập.
- **Dữ liệu kiểm thử:** 85 fixtures có lưu vết nguồn gốc (**Provenance**) tại `benchmarks/data/decision_fixtures.json`, bao gồm:
  - 15 Control cases (Nguồn hợp lệ, đối soát đầy đủ).
  - 15 Type 1: Nguồn bịa đặt (Fabricated 404).
  - 15 Type 2: Sai lệch siêu dữ liệu (Metadata Mismatch).
  - 15 Type 3: Trích dẫn sai ngữ cảnh (Context Mismatch).
  - 15 Type 4: Trích dẫn ma trong thân bài (Forward Ghost).
  - 5 Tài liệu mồ côi (Backward Orphan).
  - 5 Nguồn không đủ dữ liệu tra cứu (Unverifiable).
- **Tính độc lập:** Đầu vào (`input`) được cấp cho engine độc lập, **tuyệt đối không đọc nhãn kỳ vọng (`expected_label`) để dựng giả lập kết quả tra cứu trong lúc chấm**.

### 1.3. Mode 3: End-to-End Pipeline Benchmark (`--mode e2e`)
- **Mục tiêu:** Chạy toàn bộ pipeline khép kín từ file PDF qua cả 4 tầng:
  1. *Tầng 1 (Parser & Mapping)*
  2. *Tầng 2 (Provider Verification)*
  3. *Tầng 3 (Neuro Semantic Similarity & NLI)*
  4. *Tầng 4 (Neuro-Symbolic Decision Engine)*
- **Chế độ Mặc định (Offline Replay / Fixtures):**
  - Mặc định **KHÔNG** gọi API bên ngoài hàng loạt để bảo vệ quota, chống nghẽn mạng và đảm bảo tính tái lập.
  - Sử dụng cơ chế replay cache (`benchmarks/data/e2e_replay_records.json`).
  - Báo cáo ghi rõ: `EXECUTION MODE: OFFLINE REPLAY / FIXTURE BENCHMARK`.
- **Chế độ Live Provider (`--live`):**
  - Bật tường minh qua cờ `--live`.
  - Giới hạn số lượng trích dẫn tra cứu: `--max-citations 5` (mặc định).
  - Áp dụng giãn cách rate-limit an toàn: `--rate-limit-delay 1.0` (mặc định 1 giây/request).
  - Tự động ghi cache SQLite và log chi tiết provider + timestamp của từng truy vấn.
- **Độ trễ End-to-End:** Tách bạch 4 phân đoạn độ trễ: `Parser`, `Provider Lookup`, `Neuro Similarity & NLI`, và `Decision Engine`.

---

## 2. Hướng Dẫn Câu Lệnh Thực Thi

Mở terminal tại thư mục gốc của dự án (`veri-cite`):

```bash
# 1. Chạy chế độ Extraction Benchmark (Tầng 1):
python benchmarks/evaluate.py --mode extraction

# 2. Chạy chế độ Decision Engine Benchmark (Tầng 4):
python benchmarks/evaluate.py --mode decision

# 3. Chạy chế độ End-to-End Pipeline ở chế độ Offline Replay (Mặc định an toàn):
python benchmarks/evaluate.py --mode e2e

# 4. Chạy toàn bộ cả 3 chế độ và tổng hợp báo cáo:
python benchmarks/evaluate.py --mode all

# 5. Chạy nhanh (Quick Mode) trên tập con mẫu:
python benchmarks/evaluate.py --mode all --quick

# 6. Chạy Live Provider Benchmark (Chỉ khi cần thiết và có kết nối mạng):
python benchmarks/evaluate.py --mode e2e --live --max-citations 3 --rate-limit-delay 1.5
```

---

## 3. Kiểm Thử Tính Xác Thực của Benchmark (Pytest)

Để chứng minh benchmark không gán cứng chỉ số và nhạy bén với sự thay đổi của dữ liệu, bộ unit test tự động được tích hợp tại `backend/tests/test_benchmark_validity.py`:

```bash
python -m pytest backend/tests/test_benchmark_validity.py -v
```

Bộ test tự động chứng minh:
1. `test_metric_sensitivity_to_prediction_changes`: Thay đổi dự đoán làm thay đổi trực tiếp Precision, Recall, F1.
2. `test_missing_annotations_never_yield_default_100`: Thiếu annotation trả về `None` / `N/A`, không bao giờ mặc định 100%.
3. `test_decision_fixtures_provenance_and_no_label_leakage`: Fixture có provenance rõ ràng, không rò rỉ nhãn sang input.
4. `test_report_metadata_and_limitations_completeness`: Báo cáo ghi đầy đủ chế độ, số lượng mẫu, tầng đã chạy và giới hạn.
5. `test_unannotated_documents_do_not_produce_100_percent_extraction`: Tài liệu arXiv chưa gắn nhãn trả về `N/A`.
6. `test_latency_breakdown_stages_separation`: Phân tách độ trễ 4 tầng, không nhầm lẫn parser-only là end-to-end.

---

## 4. Các Artifacts Sinh Ra

Kết quả sau khi chạy được lưu tại `benchmarks/reports/`:
- `evaluation_report.md`: Báo cáo tổng hợp minh bạch (kèm link báo cáo lịch sử cũ).
- `extraction_benchmark_report.md` & `extraction_results.csv`: Kết quả bóc tách Tầng 1.
- `decision_benchmark_report.md` & `decision_results.csv`: Kết quả suy luận luật Tầng 4.
- `e2e_benchmark_report.md` & `e2e_results.csv`: Kết quả pipeline đầy đủ 4 tầng.
- Biểu đồ phân tích: `confusion_matrix.png`, `precision_recall_f1.png`, `latency_breakdown.png`, `error_type_performance.png`.

---

## 5. Vietnamese & Bilingual Scholarly Benchmark (VJOL / OAI-PMH PoC)

Bộ dữ liệu và script đánh giá tiếng Việt / song ngữ sử dụng dữ liệu OAI-PMH thực tế từ **VJOL**, **CTU Journal of Science**, **HCMCOU Journal of Science** kết hợp cùng mẫu tổng hợp kiểm soát lỗi (Type 1–4):

```bash
# 1. Thu thập siêu dữ liệu OAI-PMH 2.0 vào SQLite FTS5 local index (backend/data/vn_index.db):
python -m benchmarks.scripts.harvest_vn_sources --sources vjol,ctu_js,ou_js --from 2023-01-01 --limit 50

# 2. Sinh file PDF tiếng Việt & song ngữ (APA + IEEE, nhúng Unicode font DejaVuSans):
python -m benchmarks.scripts.generate_vn_sample_pdfs

# 3. Đánh giá E2E 4 tầng + đo độ trễ FTS5 + kiểm tra xuất PDF UTF-8:
python -m benchmarks.scripts.evaluate_vn_benchmark --vn-db backend/data/vn_index.db --pdf-report-dir benchmarks/reports
```

Artifacts & dữ liệu liên quan:
- `benchmarks/data/vn_citations_benchmark.json`: 16 mẫu chú giải (APA tiếng Việt + IEEE song ngữ Việt-Anh).
- `benchmarks/raw_pdfs/vn_essay_sample.pdf` & `vn_en_bilingual_sample.pdf`: PDF mẫu có nhúng Unicode đầy đủ dấu.
- `benchmarks/reports/vn_benchmark_results.json`: Kết quả F1/độ chính xác, độ trễ FTS5 và kiểm tra xuất PDF.

