# Báo cáo Thực nghiệm: End-to-End Pipeline Benchmark

**Chế độ Benchmark:** `e2e_replay`  
**Phân tập Đánh giá (Split):** `TEST` (45 verified benchmark samples)  
**Môi trường thực thi:** OFFLINE REPLAY / FIXTURE BENCHMARK (Simulated Cache)  
**Ngày thực nghiệm:** 2026-10-28T04:03:58.749061+00:00  
**Tổng số tài liệu:** 8 (6 có nhãn + 2 chưa có nhãn)  
**Tầng hệ thống đã chạy:** Tầng 1: PDF Extractor & Citation Mapper, Tầng 2: Verification Service (Replay / Live API), Tầng 3: Semantic Similarity & NLI, Tầng 4: Neuro-Symbolic Decision Engine  
**Nguồn dữ liệu:** 6 Synthetic PDFs + 2 Real arXiv papers (split=test); Verification resolved via Pre-recorded E2E Replay Records  
**Giới hạn thực nghiệm:** In offline replay mode, unrecorded papers return not found or unverified. Live mode is polite, rate-limited, and capped to avoid API exhaustion.  

---

## 1. Phân bổ Thời gian Xử lý Chi tiết qua Cả 4 Tầng (End-to-End Latency)

> [!IMPORTANT]
> Thời gian dưới đây là độ trễ thực tế qua toàn bộ 4 tầng xử lý của VeriCite.

| Tầng Xử lý (Pipeline Stage) | Thời gian Trung bình (ms) | Tỷ trọng Thời gian (%) |
| :--- | :---: | :---: |
| **Tầng 1: Parser & Citation Mapper (PyMuPDF/Regex)** | 28.53 ms | 1.4% |
| **Tầng 2: Provider Lookup (VerificationService)** | 8.47 ms | 0.4% |
| **Tầng 3: Neuro Similarity & NLI (Sentence-Transformer)** | 2018.17 ms | 98.1% |
| **Tầng 4: Neuro-Symbolic Decision & XAI Report** | 1.65 ms | 0.1% |
| **Tổng độ trễ End-to-End trung bình mỗi file** | **2056.82 ms (2.057s)** | **100.0%** |
| **Độ trễ trung vị (Median)** | 111.21 ms | — |
| **Phân vị P95** | 15150.21 ms | — |

---

## 2. Kết quả Phân loại Đánh giá trên Citations có Nhãn Ground Truth

| Chỉ số Đánh giá | Giá trị Thực nghiệm | Ghi chú |
| :--- | :---: | :--- |
| **Số citations có nhãn được đánh giá** | **30** | Mẫu citation từ 6 bài synthetic (split=`test`) |
| **Overall Accuracy** | **93.3%** | Tỷ lệ dự đoán đúng qua cả 4 tầng |
| **Multi-Class Macro F1-Score** | **90.8%** | Trung bình F1 các lớp nhãn |
| **Binary Defect Detection F1-Score** | **96.0%** | Phân loại Lỗi vs. Hợp lệ |
| **2 bài Real arXiv Papers** | *N/A* | Chưa có nhãn đối chứng toàn văn cho arXiv |
