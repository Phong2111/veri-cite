# Báo cáo Thực nghiệm: Parser & Extraction Benchmark (Tầng 1)

**Chế độ Benchmark:** `Mode 1: Extraction & Parsing`  
**Phân tập Đánh giá (Split):** `TRAIN` (210 verified benchmark samples)  
**Ngày thực nghiệm:** 2026-11-25T03:39:00.734221+00:00  
**Tổng số tài liệu:** 40 files (28 Synthetic có nhãn + 12 arXiv thực tế)  
**Tầng hệ thống đã chạy:** Tầng 1 (Layout, RefParser, InTextParser, CitationMapper)  
**Nguồn dữ liệu:** 28 Synthetic Controlled PDFs (ground-truth annotated) + 12 Real arXiv Research Papers (split=train)  
**Giới hạn thực nghiệm:** Accuracy/Recall/F1 metrics are evaluated strictly on annotated synthetic cohort (28 documents in split=train). arXiv papers lack full reference-list ground truth, so their extraction accuracy is reported as N/A.  

---

## 1. Kết quả Bóc tách Đối chứng với Ground Truth (Trên tập có nhãn)

> [!NOTE]
> Các chỉ số dưới đây được tính toán động (dynamically evaluated) trên tập 28 synthetic essays đã được gắn nhãn ground truth đầy đủ (split=`train`). 12 bài arXiv thực tế không có nhãn ground truth ở cấp toàn bộ reference list nên chỉ số accuracy đối chứng được trả về **N/A**.

| Hạng mục Bóc tách | Precision | Recall | F1-Score | Đối tượng đánh giá |
| :--- | :---: | :---: | :---: | :--- |
| **Reference List Parsing** | **100.0%** | **100.0%** | **100.0%** | 28 annotated synthetic essays (split=train) |
| **In-Text Claims Parsing** | **100.0%** | **100.0%** | **100.0%** | 28 annotated synthetic essays (split=train) |
| **Ghost Citation Detection (Type 4)** | **100.0%** | **100.0%** | **100.0%** | 28 annotated synthetic essays (split=train) |
| **12 bài Real arXiv Papers** | *N/A* | *N/A* | *N/A* | Missing full reference-list ground truth annotations for 12 arXiv files. |

---

## 2. Thống kê Độ trễ Bóc tách (Parser Latency Breakdown)

> [!WARNING]
> Bảng độ trễ dưới đây **CHỈ ĐO TẦNG 1 (Bóc tách Layout, Regex và Ghép cặp lưỡng phân)**. Không gọi đây là độ trễ End-to-End vì chưa thực hiện tra cứu API đa CSDL và so sánh Neuro Similarity/NLI.

| Phân đoạn Tầng 1 | Thời gian Trung bình (ms) |
| :--- | :---: |
| **Trích xuất Layout PDF (PyMuPDF)** | 18.83 ms |
| **Parse danh mục References (Regex)** | 2.42 ms |
| **Parse In-Text Citations & Claims** | 1.02 ms |
| **Ghép cặp Lưỡng phân (CitationMapper)** | 4.26 ms |
| **Độ trễ Parser trung bình mỗi file** | **26.53 ms** |
| **Độ trễ trung vị (Median)** | 2.47 ms |
| **Phân vị P95** | 160.73 ms |
