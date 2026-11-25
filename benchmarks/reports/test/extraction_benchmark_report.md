# Báo cáo Thực nghiệm: Parser & Extraction Benchmark (Tầng 1)

**Chế độ Benchmark:** `Mode 1: Extraction & Parsing`  
**Phân tập Đánh giá (Split):** `TEST` (45 verified benchmark samples)  
**Ngày thực nghiệm:** 2026-11-25T03:39:29.954049+00:00  
**Tổng số tài liệu:** 8 files (6 Synthetic có nhãn + 2 arXiv thực tế)  
**Tầng hệ thống đã chạy:** Tầng 1 (Layout, RefParser, InTextParser, CitationMapper)  
**Nguồn dữ liệu:** 6 Synthetic Controlled PDFs (ground-truth annotated) + 2 Real arXiv Research Papers (split=test)  
**Giới hạn thực nghiệm:** Accuracy/Recall/F1 metrics are evaluated strictly on annotated synthetic cohort (6 documents in split=test). arXiv papers lack full reference-list ground truth, so their extraction accuracy is reported as N/A.  

---

## 1. Kết quả Bóc tách Đối chứng với Ground Truth (Trên tập có nhãn)

> [!NOTE]
> Các chỉ số dưới đây được tính toán động (dynamically evaluated) trên tập 6 synthetic essays đã được gắn nhãn ground truth đầy đủ (split=`test`). 2 bài arXiv thực tế không có nhãn ground truth ở cấp toàn bộ reference list nên chỉ số accuracy đối chứng được trả về **N/A**.

| Hạng mục Bóc tách | Precision | Recall | F1-Score | Đối tượng đánh giá |
| :--- | :---: | :---: | :---: | :--- |
| **Reference List Parsing** | **100.0%** | **100.0%** | **100.0%** | 6 annotated synthetic essays (split=test) |
| **In-Text Claims Parsing** | **100.0%** | **100.0%** | **100.0%** | 6 annotated synthetic essays (split=test) |
| **Ghost Citation Detection (Type 4)** | **100.0%** | **100.0%** | **100.0%** | 6 annotated synthetic essays (split=test) |
| **2 bài Real arXiv Papers** | *N/A* | *N/A* | *N/A* | Missing full reference-list ground truth annotations for 2 arXiv files. |

---

## 2. Thống kê Độ trễ Bóc tách (Parser Latency Breakdown)

> [!WARNING]
> Bảng độ trễ dưới đây **CHỈ ĐO TẦNG 1 (Bóc tách Layout, Regex và Ghép cặp lưỡng phân)**. Không gọi đây là độ trễ End-to-End vì chưa thực hiện tra cứu API đa CSDL và so sánh Neuro Similarity/NLI.

| Phân đoạn Tầng 1 | Thời gian Trung bình (ms) |
| :--- | :---: |
| **Trích xuất Layout PDF (PyMuPDF)** | 15.05 ms |
| **Parse danh mục References (Regex)** | 4.71 ms |
| **Parse In-Text Citations & Claims** | 1.05 ms |
| **Ghép cặp Lưỡng phân (CitationMapper)** | 12.97 ms |
| **Độ trễ Parser trung bình mỗi file** | **33.77 ms** |
| **Độ trễ trung vị (Median)** | 3.07 ms |
| **Phân vị P95** | 129.38 ms |
