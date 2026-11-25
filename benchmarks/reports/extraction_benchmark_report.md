# Báo cáo Thực nghiệm: Parser & Extraction Benchmark (Tầng 1)

**Chế độ Benchmark:** `Mode 1: Extraction & Parsing`  
**Phân tập Đánh giá (Split):** `ALL` (300 verified benchmark samples)  
**Ngày thực nghiệm:** 2026-11-25T03:38:29.817178+00:00  
**Tổng số tài liệu:** 79 files (40 Synthetic có nhãn + 39 arXiv thực tế)  
**Tầng hệ thống đã chạy:** Tầng 1 (Layout, RefParser, InTextParser, CitationMapper)  
**Nguồn dữ liệu:** 40 Synthetic Controlled PDFs (ground-truth annotated) + 39 Real arXiv Research Papers (split=all)  
**Giới hạn thực nghiệm:** Accuracy/Recall/F1 metrics are evaluated strictly on annotated synthetic cohort (40 documents in split=all). arXiv papers lack full reference-list ground truth, so their extraction accuracy is reported as N/A.  

---

## 1. Kết quả Bóc tách Đối chứng với Ground Truth (Trên tập có nhãn)

> [!NOTE]
> Các chỉ số dưới đây được tính toán động (dynamically evaluated) trên tập 40 synthetic essays đã được gắn nhãn ground truth đầy đủ (split=`all`). 39 bài arXiv thực tế không có nhãn ground truth ở cấp toàn bộ reference list nên chỉ số accuracy đối chứng được trả về **N/A**.

| Hạng mục Bóc tách | Precision | Recall | F1-Score | Đối tượng đánh giá |
| :--- | :---: | :---: | :---: | :--- |
| **Reference List Parsing** | **100.0%** | **100.0%** | **100.0%** | 40 annotated synthetic essays (split=all) |
| **In-Text Claims Parsing** | **100.0%** | **100.0%** | **100.0%** | 40 annotated synthetic essays (split=all) |
| **Ghost Citation Detection (Type 4)** | **100.0%** | **100.0%** | **100.0%** | 40 annotated synthetic essays (split=all) |
| **39 bài Real arXiv Papers** | *N/A* | *N/A* | *N/A* | Missing full reference-list ground truth annotations for 39 arXiv files. |

---

## 2. Thống kê Độ trễ Bóc tách (Parser Latency Breakdown)

> [!WARNING]
> Bảng độ trễ dưới đây **CHỈ ĐO TẦNG 1 (Bóc tách Layout, Regex và Ghép cặp lưỡng phân)**. Không gọi đây là độ trễ End-to-End vì chưa thực hiện tra cứu API đa CSDL và so sánh Neuro Similarity/NLI.

| Phân đoạn Tầng 1 | Thời gian Trung bình (ms) |
| :--- | :---: |
| **Trích xuất Layout PDF (PyMuPDF)** | 28.79 ms |
| **Parse danh mục References (Regex)** | 3.32 ms |
| **Parse In-Text Citations & Claims** | 1.34 ms |
| **Ghép cặp Lưỡng phân (CitationMapper)** | 5.99 ms |
| **Độ trễ Parser trung bình mỗi file** | **39.45 ms** |
| **Độ trễ trung vị (Median)** | 7.01 ms |
| **Phân vị P95** | 158.58 ms |
