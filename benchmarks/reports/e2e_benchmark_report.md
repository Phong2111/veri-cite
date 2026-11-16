# Báo cáo Thực nghiệm: End-to-End Pipeline Benchmark

**Chế độ Benchmark:** `e2e_replay`  
**Phân tập Đánh giá (Split):** `ALL` (300 verified benchmark samples)  
**Môi trường thực thi:** OFFLINE REPLAY / FIXTURE BENCHMARK (Simulated Cache)  
**Ngày thực nghiệm:** 2026-11-16T08:18:05.400378+00:00  
**Tổng số tài liệu:** 78 (40 có nhãn + 38 chưa có nhãn)  
**Tầng hệ thống đã chạy:** Tầng 1: PDF Extractor & Citation Mapper, Tầng 2: Verification Service (Replay / Live API), Tầng 3: Semantic Similarity & NLI, Tầng 4: Neuro-Symbolic Decision Engine  
**Nguồn dữ liệu:** 40 Synthetic PDFs + 38 Real arXiv papers (split=all); Verification resolved via Pre-recorded E2E Replay Records  
**Giới hạn thực nghiệm:** In offline replay mode, unrecorded papers return not found or unverified. Live mode is polite, rate-limited, and capped to avoid API exhaustion.  

---

## 1. Phân bổ Thời gian Xử lý Chi tiết qua Cả 4 Tầng (End-to-End Latency)

> [!IMPORTANT]
> Thời gian dưới đây là độ trễ thực tế qua toàn bộ 4 tầng xử lý của VeriCite.

| Tầng Xử lý (Pipeline Stage) | Thời gian Trung bình (ms) | Tỷ trọng Thời gian (%) |
| :--- | :---: | :---: |
| **Tầng 1: Parser & Citation Mapper (PyMuPDF/Regex)** | 40.57 ms | 13.8% |
| **Tầng 2: Provider Lookup (VerificationService)** | 8.88 ms | 3.0% |
| **Tầng 3: Neuro Similarity & NLI (Sentence-Transformer)** | 244.27 ms | 82.9% |
| **Tầng 4: Neuro-Symbolic Decision & XAI Report** | 1.07 ms | 0.4% |
| **Tổng độ trễ End-to-End trung bình mỗi file** | **294.79 ms (0.295s)** | **100.0%** |
| **Độ trễ trung vị (Median)** | 115.11 ms | — |
| **Phân vị P95** | 229.99 ms | — |

---

## 2. Kết quả Phân loại Đánh giá trên Citations có Nhãn Ground Truth

| Chỉ số Đánh giá | Giá trị Thực nghiệm | Ghi chú |
| :--- | :---: | :--- |
| **Số citations có nhãn được đánh giá** | **200** | Mẫu citation từ 40 bài synthetic (split=`all`) |
| **Overall Accuracy** | **100.0%** | Tỷ lệ dự đoán đúng qua cả 4 tầng |
| **Multi-Class Macro F1-Score** | **100.0%** | Trung bình F1 các lớp nhãn |
| **Binary Defect Detection F1-Score** | **100.0%** | Phân loại Lỗi vs. Hợp lệ |
| **38 bài Real arXiv Papers** | *N/A* | Chưa có nhãn đối chứng toàn văn cho arXiv |
