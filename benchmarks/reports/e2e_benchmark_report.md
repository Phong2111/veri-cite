# Báo cáo Thực nghiệm: End-to-End Pipeline Benchmark

**Chế độ Benchmark:** `e2e_replay`  
**Phân tập Đánh giá (Split):** `ALL` (300 verified benchmark samples)  
**Môi trường thực thi:** OFFLINE REPLAY / FIXTURE BENCHMARK (Simulated Cache)  
**Ngày thực nghiệm:** 2026-11-18T03:08:19.018833+00:00  
**Tổng số tài liệu:** 3 (0 có nhãn + 3 chưa có nhãn)  
**Tầng hệ thống đã chạy:** Tầng 1: PDF Extractor & Citation Mapper, Tầng 2: Verification Service (Replay / Live API), Tầng 3: Semantic Similarity & NLI, Tầng 4: Neuro-Symbolic Decision Engine  
**Nguồn dữ liệu:** 0 Synthetic PDFs + 3 Real arXiv papers (split=all); Verification resolved via Pre-recorded E2E Replay Records  
**Giới hạn thực nghiệm:** In offline replay mode, unrecorded papers return not found or unverified. Live mode is polite, rate-limited, and capped to avoid API exhaustion.  

---

## 1. Phân bổ Thời gian Xử lý Chi tiết qua Cả 4 Tầng (End-to-End Latency)

> [!IMPORTANT]
> Thời gian dưới đây là độ trễ thực tế qua toàn bộ 4 tầng xử lý của VeriCite.

| Tầng Xử lý (Pipeline Stage) | Thời gian Trung bình (ms) | Tỷ trọng Thời gian (%) |
| :--- | :---: | :---: |
| **Tầng 1: Parser & Citation Mapper (PyMuPDF/Regex)** | 52.15 ms | 95.8% |
| **Tầng 2: Provider Lookup (VerificationService)** | 1.89 ms | 3.5% |
| **Tầng 3: Neuro Similarity & NLI (Sentence-Transformer)** | 0.01 ms | 0.0% |
| **Tầng 4: Neuro-Symbolic Decision & XAI Report** | 0.41 ms | 0.8% |
| **Tổng độ trễ End-to-End trung bình mỗi file** | **54.46 ms (0.054s)** | **100.0%** |
| **Độ trễ trung vị (Median)** | 17.38 ms | — |
| **Phân vị P95** | 134.33 ms | — |

---

## 2. Kết quả Phân loại Đánh giá trên Citations có Nhãn Ground Truth

| Chỉ số Đánh giá | Giá trị Thực nghiệm | Ghi chú |
| :--- | :---: | :--- |
| **Số citations có nhãn được đánh giá** | **0** | Mẫu citation từ 0 bài synthetic (split=`all`) |
| **Overall Accuracy** | **N/A** | Tỷ lệ dự đoán đúng qua cả 4 tầng |
| **Multi-Class Macro F1-Score** | **N/A** | Trung bình F1 các lớp nhãn |
| **Binary Defect Detection F1-Score** | **N/A** | Phân loại Lỗi vs. Hợp lệ |
| **3 bài Real arXiv Papers** | *N/A* | Chưa có nhãn đối chứng toàn văn cho arXiv |
