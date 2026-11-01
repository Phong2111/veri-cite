# Báo cáo Thực nghiệm: Decision Engine Benchmark (Tầng 4)

**Chế độ Benchmark:** `Mode 2: Decision Rule Engine`  
**Phân tập Đánh giá (Split):** `ALL`  
**Ngày thực nghiệm:** 2026-10-28T04:05:53.738134+00:00  
**Tổng số mẫu kiểm thử:** 85 fixtures  
**Nguồn gốc dữ liệu (Provenance):** 85 Pre-recorded & Frozen Fixtures (split=all; Control, Fabricated 404, Mutated Metadata, Contradictory Claims, Ghosts, Orphans, Unverifiable)  
**Giới hạn thực nghiệm:** Evaluates symbolic rule reasoning against pre-recorded evidence fixtures without calling external APIs at runtime.  

---

## 1. Bảng Chỉ số Phân loại Tổng thể

| Chỉ số Đánh giá | Giá trị Thực nghiệm | Ghi chú |
| :--- | :---: | :--- |
| **Overall Accuracy** | **100.0%** | Tỷ lệ dự đoán đúng chính xác nhãn |
| **Multi-Class Macro F1-Score** | **100.0%** | Trung bình F1 của 4 lớp nhãn |
| **Weighted Average F1-Score** | **100.0%** | F1 có trọng số theo support |
| **Binary Defect Detection F1-Score** | **100.0%** | Phát hiện sai phạm học thuật (SUSPICIOUS + HALLUCINATED) |
| **Độ trễ trung bình mỗi phán quyết** | **0.004 ms** | Quyết định dựa trên luật biểu tượng |

---

## 2. Ma trận Nhầm lẫn (Confusion Matrix)

| Ground Truth \ Predicted | VERIFIED | SUSPICIOUS | HALLUCINATED | UNVERIFIABLE | Support |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **VERIFIED (Thực tế)** | **15** | 0 | 0 | 0 | 15 |
| **SUSPICIOUS (Thực tế)** | 0 | **35** | 0 | 0 | 35 |
| **HALLUCINATED (Thực tế)** | 0 | 0 | **30** | 0 | 30 |
| **UNVERIFIABLE (Thực tế)** | 0 | 0 | 0 | **5** | 5 |

---

## 3. Độ Chính xác theo từng Loại Sai phạm Học thuật

| Loại Sai phạm (Hallucination Type) | Số mẫu | Đoán đúng | Độ chính xác (%) |
| :--- | :---: | :---: | :---: |
| **Control (Nguồn chuẩn xác)** | 25 | 20 | **80.0%** |
| **Type 1: Nguồn Bịa đặt (Fabricated)** | 15 | 15 | **100.0%** |
| **Type 2: Lệch Siêu dữ liệu (Metadata Mismatch)** | 15 | 15 | **100.0%** |
| **Type 3: Sai Ngữ cảnh (Context Mismatch)** | 15 | 15 | **100.0%** |
| **Type 4: Trích dẫn Ma (Ghost Citation)** | 15 | 15 | **100.0%** |
