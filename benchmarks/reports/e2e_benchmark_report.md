# Báo cáo Thực nghiệm: End-to-End Pipeline Benchmark

**Chế độ Benchmark:** `e2e_replay`  
**Môi trường thực thi:** OFFLINE REPLAY / FIXTURE BENCHMARK (Simulated Cache)  
**Ngày thực nghiệm:** 2026-10-05T09:54:48.897156+00:00  
**Tổng số tài liệu:** 45 (15 có nhãn + 30 chưa có nhãn)  
**Tầng hệ thống đã chạy:** Tầng 1: PDF Extractor & Citation Mapper, Tầng 2: Verification Service (Replay / Live API), Tầng 3: Semantic Similarity & NLI, Tầng 4: Neuro-Symbolic Decision Engine  
**Nguồn dữ liệu:** 15 Synthetic PDFs + 30 Real arXiv papers; Verification resolved via Pre-recorded E2E Replay Records  
**Giới hạn thực nghiệm:** In offline replay mode, unrecorded papers return not found or unverified. Live mode is polite, rate-limited, and capped to avoid API exhaustion.  

---

## 1. Phân bổ Thời gian Xử lý Chi tiết qua Cả 4 Tầng (End-to-End Latency)

> [!IMPORTANT]
> Thời gian dưới đây là độ trễ thực tế qua toàn bộ 4 tầng xử lý của VeriCite.

| Tầng Xử lý (Pipeline Stage) | Thời gian Trung bình (ms) | Tỷ trọng Thời gian (%) |
| :--- | :---: | :---: |
| **Tầng 1: Parser & Citation Mapper (PyMuPDF/Regex)** | 45.06 ms | 4.3% |
| **Tầng 2: Provider Lookup (VerificationService)** | 533.28 ms | 51.0% |
| **Tầng 3: Neuro Similarity & NLI (Sentence-Transformer)** | 466.15 ms | 44.6% |
| **Tầng 4: Neuro-Symbolic Decision & XAI Report** | 1.14 ms | 0.1% |
| **Tổng độ trễ End-to-End trung bình mỗi file** | **1045.63 ms (1.046s)** | **100.0%** |
| **Độ trễ trung vị (Median)** | 271.07 ms | — |
| **Phân vị P95** | 3217.75 ms | — |

---

## 2. Kết quả Phân loại Đánh giá trên Citations có Nhãn Ground Truth

| Chỉ số Đánh giá | Giá trị Thực nghiệm | Ghi chú |
| :--- | :---: | :--- |
| **Số citations có nhãn được đánh giá** | **60** | Mẫu citation từ 15 bài synthetic |
| **Overall Accuracy** | **31.7%** | Tỷ lệ dự đoán đúng qua cả 4 tầng |
| **Multi-Class Macro F1-Score** | **78.8%** | Trung bình F1 các lớp nhãn |
| **Binary Defect Detection F1-Score** | **81.5%** | Phân loại Lỗi vs. Hợp lệ |
| **30 bài Real arXiv Papers** | *N/A* | Chưa có nhãn đối chứng ground-truth cho arXiv |
