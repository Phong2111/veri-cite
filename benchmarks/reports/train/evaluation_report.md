# Báo cáo Thực nghiệm & Đánh giá Hiệu năng VeriCite (Phiên bản Minh bạch)

**Ngày thực nghiệm:** 2026-11-25 03:39:15 UTC  
**Phân tập Đánh giá (Split):** `TRAIN` (210 verified benchmark citations / 6 anti-leakage groups)  
**Các chế độ đã thực thi:**
- Mode 1: Extraction & Parsing (ĐÃ CHẠY)
- Mode 2: Decision Engine Fixtures (ĐÃ CHẠY)
- Mode 3: End-to-End Pipeline (ĐÃ CHẠY (e2e_replay))


> [!NOTE]
> **LỊCH SỬ & TÍNH MINH BẠCH (TRANSPARENCY AUDIT)**
> Báo cáo này thay thế toàn diện cho báo cáo cũ (ngày 2026-10-02) vốn có các chỉ số bóc tách bị gán cứng 100% và đầu vào decision engine bị dựng giả lập.
> Báo cáo cũ đã được lưu trữ làm đối sánh tại: [superseded_evaluation_report_v1.md](file:///c:/Project/DACNTT/veri-cite/benchmarks/reports/superseded_evaluation_report_v1.md).


---

## 1. Bảng Tổng hợp Kết quả theo 3 Phân tầng Độc lập (Split: `TRAIN`)

| Phân tầng Đánh giá | Trạng thái Thực thi | Chỉ số Chính Đạt được | Ghi chú & Giới hạn |
| :--- | :--- | :--- | :--- |
| **Mode 1: Extraction (Tầng 1)** | Đã chạy (40 files) | Ref F1: **100.0%** &#124; Intext F1: **100.0%** &#124; Ghost F1: **100.0%** | Tính động trên 28 synthetic essays; 12 arXiv không có nhãn -> N/A |
| **Mode 2: Decision Engine (Tầng 4)** | Đã chạy (63 fixtures) | Macro F1: **100.0%** &#124; Accuracy: **100.0%** &#124; Binary F1: **100.0%** | Đánh giá trên fixture có provenance, không rò rỉ nhãn |
| **Mode 3: End-to-End (Cả 4 Tầng)** | Đã chạy (140 citations) | E2E Latency: **374.71 ms** &#124; Accuracy: **100.0%** &#124; Macro F1: **100.0%** | Đo đủ 4 tầng (Parser, Provider, Sim, Decision) |

---

## 2. Báo cáo Chi tiết từng Chế độ

Vui lòng tham khảo các báo cáo chuyên sâu tương ứng:
- [extraction_benchmark_report.md](file:///c:/Project/DACNTT/veri-cite/benchmarks/reports/extraction_benchmark_report.md)
- [decision_benchmark_report.md](file:///c:/Project/DACNTT/veri-cite/benchmarks/reports/decision_benchmark_report.md)
- [e2e_benchmark_report.md](file:///c:/Project/DACNTT/veri-cite/benchmarks/reports/e2e_benchmark_report.md)

## 3. Danh mục Biểu đồ Phân tích Đính kèm

1. `confusion_matrix.png`: Heatmap Ma trận nhầm lẫn của Decision Engine.
2. `precision_recall_f1.png`: Biểu đồ cột Precision, Recall và F1 giữa các lớp nhãn.
3. `latency_breakdown.png`: Biểu đồ phân bổ độ trễ từng tầng xử lý.
4. `error_type_performance.png`: Biểu đồ độ chính xác theo 4 loại ảo giác học thuật.
