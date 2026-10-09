# Báo cáo Thực nghiệm: Parser & Extraction Benchmark (Tầng 1)

**Chế độ Benchmark:** `Mode 1: Extraction & Parsing`  
**Ngày thực nghiệm:** 2026-10-05T09:54:01.827800+00:00  
**Tổng số tài liệu:** 45 files (15 Synthetic có nhãn + 30 arXiv thực tế)  
**Tầng hệ thống đã chạy:** Tầng 1 (Layout, RefParser, InTextParser, CitationMapper)  
**Nguồn dữ liệu:** 15 Synthetic Controlled PDFs (ground-truth annotated) + 30 Real arXiv Research Papers (unlabeled baseline)  
**Giới hạn thực nghiệm:** Accuracy/Recall/F1 metrics are evaluated strictly on annotated synthetic cohort (15 documents). arXiv papers lack manual ground truth references, so their extraction accuracy is reported as N/A.  

---

## 1. Kết quả Bóc tách Đối chứng với Ground Truth (Trên tập có nhãn)

> [!NOTE]
> Các chỉ số dưới đây được tính toán động (dynamically evaluated) trên tập 15 synthetic essays đã được gắn nhãn ground truth đầy đủ. 30 bài arXiv thực tế không có nhãn ground truth ở cấp reference list nên chỉ số accuracy đối chứng được trả về **N/A**.

| Hạng mục Bóc tách | Precision | Recall | F1-Score | Đối tượng đánh giá |
| :--- | :---: | :---: | :---: | :--- |
| **Reference List Parsing** | **100.0%** | **50.0%** | **66.7%** | 15 annotated synthetic essays |
| **In-Text Claims Parsing** | **100.0%** | **100.0%** | **100.0%** | 15 annotated synthetic essays |
| **Ghost Citation Detection (Type 4)** | **100.0%** | **100.0%** | **100.0%** | 15 annotated synthetic essays |
| **30 bài Real arXiv Papers** | *N/A* | *N/A* | *N/A* | Missing ground truth reference and citation annotations in dataset for 30 arXiv files. |

---

## 2. Thống kê Độ trễ Bóc tách (Parser Latency Breakdown)

> [!WARNING]
> Bảng độ trễ dưới đây **CHỈ ĐO TẦNG 1 (Bóc tách Layout, Regex và Ghép cặp lưỡng phân)**. Không gọi đây là độ trễ End-to-End vì chưa thực hiện tra cứu API đa CSDL và so sánh Neuro Similarity/NLI.

| Phân đoạn Tầng 1 | Thời gian Trung bình (ms) |
| :--- | :---: |
| **Trích xuất Layout PDF (PyMuPDF)** | 56.08 ms |
| **Parse danh mục References (Regex)** | 4.01 ms |
| **Parse In-Text Citations & Claims** | 1.35 ms |
| **Ghép cặp Lưỡng phân (CitationMapper)** | 1.35 ms |
| **Độ trễ Parser trung bình mỗi file** | **62.79 ms** |
| **Độ trễ trung vị (Median)** | 46.67 ms |
| **Phân vị P95** | 194.46 ms |
