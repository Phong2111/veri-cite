# VeriCite Benchmark Integrity & Provenance Validation Report

- **Trạng thái thẩm định**: `PASSED`
- **Thời điểm kiểm tra**: `2026-10-28 11:02:35`
- **File dataset**: `C:\Project\DACNTT\veri-cite\benchmarks\data\verified_citations_benchmark.json`
- **Tổng số mẫu đã kiểm chứng (Ground Truth)**: **300**
- **Hàng đợi kiểm duyệt (Review Queue)**: **40** mẫu đang chờ

---

## 1. Phân bố Lớp & Subtypes

### Phân bố Nhãn chính (Primary Labels):
| Nhãn (Primary Label) | Số lượng | Tỷ lệ (%) |
| :--- | :--- | :--- |
| `VERIFIED` | 100 | 33.3% |
| `HALLUCINATED` | 80 | 26.7% |
| `SUSPICIOUS` | 80 | 26.7% |
| `METADATA_MISMATCH` | 40 | 13.3% |

### Phân bố Chi tiết Subtypes (Đặc biệt phân tách Ghost vs Orphan):
| Phân loại phụ (Subtype) | Định nghĩa nghiệp vụ | Số lượng | Tỷ lệ (%) |
| :--- | :--- | :--- | :--- |
| `valid_citation` | Trích dẫn hợp lệ, tồn tại thật, claim đúng | 100 | 33.3% |
| `fabricated_source` | Nguồn bịa đặt hoàn toàn (Type 1) | 40 | 13.3% |
| `metadata_mismatch` | Nguồn thật nhưng sai tên/năm/tác giả (Type 2) | 40 | 13.3% |
| `context_mismatch` | Nguồn thật nhưng claim sai ngữ cảnh (Type 3) | 40 | 13.3% |
| `ghost_in_text` | Có marker trong bài nhưng **thiếu References** | 40 | 13.3% |
| `orphan_reference` | Có References nhưng **không dẫn trong bài** | 40 | 13.3% |

### Bản chất mẫu (Sample Origin):
- **Trích dẫn thực nghiệm thật (Real literature)**: 60 mẫu (20.0%)
- **Trích dẫn tạo dựng có kiểm soát (Synthetic/Adversarial)**: 240 mẫu (80.0%)

---

## 2. Tiến độ Quy mô Benchmark (Target: 100–300 citations)

- **Mục tiêu khởi đầu tối thiểu**: 100 trích dẫn.
- **Số mẫu kiểm chứng hiện có**: **300** trích dẫn (Đạt **100.0%** mốc tối thiểu).
- **Mục tiêu quy mô luận văn**: 300 trích dẫn.
- **Khoảng cách cần bổ sung thêm**: **0** mẫu.
- **Quy trình bổ sung**: Sử dụng `benchmarks/data/annotation_review_queue.json` (40 mẫu) để gán nhãn thủ công từng đợt theo protocol khoa học, **tuyệt đối không dùng LLM sinh nhãn bừa bãi** để ép số lượng.

---

## 3. Lỗi và Cảnh báo Thẩm định

- **Tổng số lỗi vi phạm (Errors)**: **0**
- **Tổng số cảnh báo (Warnings)**: **0**

✅ Bộ dữ liệu hoàn hảo, không có bất kỳ lỗi vi phạm provenance hay cảnh báo cấu trúc nào.