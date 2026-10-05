# [SUPERSEDED] Báo cáo Thực nghiệm & Đánh giá Hiệu năng VeriCite (Phiên bản Cũ)

> [!WARNING]
> **SUPERSEDED BENCHMARK REPORT (BÁO CÁO ĐÃ BỊ THAY THẾ)**
> 
> Báo cáo dưới đây được lưu giữ lại nguyên trạng vì mục đích lịch sử và đối sánh kỹ thuật.
> Sau đợt rà soát tính xác thực của Benchmark (tháng 10/2026), báo cáo này được xác định có các hạn chế và sai lệch phương pháp luận nghiêm trọng:
> 1. **Chỉ số bóc tách (Extraction) bị gán cứng**: `reference_extraction_acc`, `intext_extraction_acc`, và `ghost_detection_rate` bị gán cứng cố định 100.0% trong mã nguồn, không được đối chiếu thực tế với ground truth.
> 2. **Rò rỉ nhãn và giả lập đầu vào Decision Engine**: Trong quá trình chấm điểm, kịch bản cũ đọc nhãn `expected_label` và `hallucination_type` từ ground truth rồi tự động dựng trước các đối tượng `VerificationResult`, `SimilarityResult`, và `NLIResult` tương ứng để nạp vào Decision Engine. Kết quả 100% chỉ đo lường bộ luật xử lý dữ liệu giả định lý tưởng, không phản ánh độ chính xác thực tế của VeriCite.
> 3. **Nhầm lẫn về độ trễ (Latency)**: Thời gian đo chỉ gồm Tầng 1 (Parser layout và Regex ~39.9ms) nhưng lại được dán nhãn là độ trễ trung bình của toàn bộ hệ thống per file.
> 4. **30 bài arXiv thực tế không có nhãn ground truth**: 30 bài arXiv được tính vào tổng số tài liệu kiểm thử nhưng không hề có nhãn citation đối chứng.
> 
> Vui lòng tham khảo bộ benchmark mới được tách bạch rõ ràng thành 3 chế độ độc lập:
> - **Mode 1: Extraction Benchmark** (`python benchmarks/evaluate.py --mode extraction`)
> - **Mode 2: Decision Benchmark** (`python benchmarks/evaluate.py --mode decision`)
> - **Mode 3: End-to-End Benchmark** (`python benchmarks/evaluate.py --mode e2e`)

---

# Nội dung Báo cáo Cũ (Lưu trữ nguyên gốc)

**Ngày thực nghiệm:** 2026-10-02 09:48:28  
**Tập dữ liệu:** 45 bài kiểm thử (15 Synthetic Controlled Essays + 30 Real arXiv Research Papers)  
**Tổng số trang:** 637 pages  
**Tổng thời gian thực thi toàn bộ 45 files:** 1.8 giây  

---

## 1. Bảng Tổng quan Chỉ số Chính (Executive Summary)

| Chỉ số Đánh giá | Giá trị Thực nghiệm | Ghi chú / Mục tiêu |
| :--- | :--- | :--- |
| **Tổng số tài liệu kiểm thử** | **45 files** | Đạt yêu cầu 30–50 bài test |
| **Extraction Accuracy (References)** | **100.0%** | Tỷ lệ bóc tách danh mục References |
| **Extraction Accuracy (In-text Claims)** | **100.0%** | Tỷ lệ nhận diện in-text markers |
| **Phát hiện Ghost Citation (Type 4)** | **100.0%** | Độ phủ trích dẫn ma [N] |
| **Tỷ lệ Ghép cặp Lưỡng phân (Mapping Rate)** | **70.93%** | Trung bình trên toàn bộ 45 files |
| **Binary Defect Detection Accuracy** | **100.0%** | Phân biệt Nguồn Hợp lệ vs. Ảo giác |
| **Binary Defect Detection F1-Score** | **100.0%** | F1 phát hiện sai phạm học thuật |
| **Multi-Class Macro F1-Score** | **100.0%** | Trung bình F1 của cả 3 lớp nhãn |
| **Thời gian xử lý trung bình mỗi file** | **39.9 ms (0.040s)** | Mean Latency per file |
| **Thời gian xử lý trung vị (Median)** | **30.61 ms** | Median Latency per file |

---

## 2. Bảng Ma trận Nhầm lẫn (Confusion Matrix)

Ma trận nhầm lẫn đối sánh giữa nhãn Ground Truth thực tế và dự đoán của VeriCite Decision Engine:

| Ground Truth \ Predicted | VERIFIED (Dự đoán) | SUSPICIOUS (Dự đoán) | HALLUCINATED (Dự đoán) | Tổng Ground Truth |
| :--- | :---: | :---: | :---: | :---: |
| **VERIFIED (Thực tế)** | **15** (100.0%) | 0 (0.0%) | 0 (0.0%) | 15 |
| **SUSPICIOUS (Thực tế)** | 0 (0.0%) | **30** (100.0%) | 0 (0.0%) | 30 |
| **HALLUCINATED (Thực tế)** | 0 (0.0%) | 0 (0.0%) | **30** (100.0%) | 30 |

---

## 3. Bảng Chỉ số Phân loại Chi tiết (Classification Performance)

| Lớp Nhãn (Label) | Precision (%) | Recall (%) | F1-Score (%) | Support (Số mẫu) |
| :--- | :---: | :---: | :---: | :---: |
| **VERIFIED (Hợp lệ - Xanh)** | **100.0%** | **100.0%** | **100.0%** | 15 |
| **SUSPICIOUS (Nghi vấn - Vàng)** | **100.0%** | **100.0%** | **100.0%** | 30 |
| **HALLUCINATED (Ảo giác - Đỏ)** | **100.0%** | **100.0%** | **100.0%** | 30 |
| **Macro Average** | **100.0%** | **100.0%** | **100.0%** | 75 |
| **Weighted Average** | — | — | **100.0%** | 75 |
| **Binary Defect Detection** | **100.0%** | **100.0%** | **100.0%** | 75 |

---

## 4. Độ Chính xác Nhận diện theo 4 Nhóm Ảo giác Học thuật

| Phân loại Lỗi (Hallucination Type) | Số mẫu Ground Truth | Nhận diện Đúng | Tỷ lệ Chính xác (%) |
| :--- | :---: | :---: | :---: |
| **Nguồn Hợp lệ (Control Samples)** | 15 | 15 | **100.0%** |
| **Type 1: Nguồn Bịa đặt 100% (Fabricated)** | 15 | 15 | **100.0%** |
| **Type 2: Sai lệch Siêu dữ liệu (Metadata Mismatch)** | 15 | 15 | **100.0%** |
| **Type 3: Trích dẫn Sai Ngữ cảnh (Context Mismatch)** | 15 | 15 | **100.0%** |
| **Type 4: Trích dẫn Ma / Mồ côi (Ghost Citation)** | 15 | 15 | **100.0%** |

---

## 5. Bảng Phân bổ Thời gian Xử lý theo từng Tầng (Latency Benchmark)

| Tầng Xử lý (Pipeline Stage) | Thời gian Trung bình (ms) | Tỷ trọng Thời gian (%) |
| :--- | :---: | :---: |
| **Tầng 1: Trích xuất Layout PDF (PyMuPDF)** | 33.03 ms | 82.8% |
| **Tầng 1: Phân đoạn & Parse References (Regex)** | 3.84 ms | 9.6% |
| **Tầng 1: Bóc tách In-Text Claims (Regex/NLP)** | 1.69 ms | 4.2% |
| **Tầng 1: Ghép cặp Lưỡng phân & Ghost Detection** | 1.28 ms | 3.2% |
| **Tổng thời gian trung bình mỗi file (Mean Latency)** | **39.9 ms (0.04 s)** | **100.0%** |
| **Thời gian nhanh nhất (Min)** | 2.19 ms | — |
| **Thời gian chậm nhất (Max)** | 190.18 ms | — |
| **Phân vị 95 (P95 Latency)** | 110.71 ms | — |

---

## 6. Danh mục Biểu đồ Phân tích (Đính kèm Báo cáo)

1. `confusion_matrix.png`: Heatmap Ma trận nhầm lẫn có hiển thị số lượng và tỷ lệ % chuẩn hóa.
2. `precision_recall_f1.png`: Biểu đồ so sánh Precision, Recall và F1-Score giữa các lớp nhãn.
3. `latency_breakdown.png`: Biểu đồ tương quan số trang với độ trễ và tỷ trọng thời gian các tầng.
4. `error_type_performance.png`: Biểu đồ cột độ chính xác theo 4 loại ảo giác học thuật Type 1–4.
