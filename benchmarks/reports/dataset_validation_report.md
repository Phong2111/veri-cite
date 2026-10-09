# VeriCite Benchmark Integrity & Provenance Validation Report

- **Trạng thái thẩm định**: `PASSED`
- **Thời điểm kiểm tra**: `2026-10-05 17:16:32`
- **File dataset**: `C:\Project\DACNTT\veri-cite\benchmarks\data\verified_citations_benchmark.json`
- **Tổng số mẫu đã kiểm chứng (Ground Truth)**: **110**
- **Hàng đợi kiểm duyệt (Review Queue)**: **40** mẫu đang chờ

---

## 1. Phân bố Lớp & Subtypes

### Phân bố Nhãn chính (Primary Labels):
| Nhãn (Primary Label) | Số lượng | Tỷ lệ (%) |
| :--- | :--- | :--- |
| `VERIFIED` | 35 | 31.8% |
| `HALLUCINATED` | 30 | 27.3% |
| `SUSPICIOUS` | 30 | 27.3% |
| `METADATA_MISMATCH` | 15 | 13.6% |

### Phân bố Chi tiết Subtypes (Đặc biệt phân tách Ghost vs Orphan):
| Phân loại phụ (Subtype) | Định nghĩa nghiệp vụ | Số lượng | Tỷ lệ (%) |
| :--- | :--- | :--- | :--- |
| `valid_citation` | Trích dẫn hợp lệ, tồn tại thật, claim đúng | 35 | 31.8% |
| `fabricated_source` | Nguồn bịa đặt hoàn toàn (Type 1) | 15 | 13.6% |
| `metadata_mismatch` | Nguồn thật nhưng sai tên/năm/tác giả (Type 2) | 15 | 13.6% |
| `context_mismatch` | Nguồn thật nhưng claim sai ngữ cảnh (Type 3) | 15 | 13.6% |
| `ghost_in_text` | Có marker trong bài nhưng **thiếu References** | 15 | 13.6% |
| `orphan_reference` | Có References nhưng **không dẫn trong bài** | 15 | 13.6% |

### Bản chất mẫu (Sample Origin):
- **Trích dẫn thực nghiệm thật (Real literature)**: 20 mẫu (18.2%)
- **Trích dẫn tạo dựng có kiểm soát (Synthetic/Adversarial)**: 90 mẫu (81.8%)

---

## 2. Tiến độ Quy mô Benchmark (Target: 100–300 citations)

- **Mục tiêu khởi đầu tối thiểu**: 100 trích dẫn.
- **Số mẫu kiểm chứng hiện có**: **110** trích dẫn (Đạt **100.0%** mốc tối thiểu).
- **Mục tiêu quy mô luận văn**: 300 trích dẫn.
- **Khoảng cách cần bổ sung thêm**: **190** mẫu.
- **Quy trình bổ sung**: Sử dụng `benchmarks/data/annotation_review_queue.json` (40 mẫu) để gán nhãn thủ công từng đợt theo protocol khoa học, **tuyệt đối không dùng LLM sinh nhãn bừa bãi** để ép số lượng.

---

## 3. Lỗi và Cảnh báo Thẩm định

- **Tổng số lỗi vi phạm (Errors)**: **0**
- **Tổng số cảnh báo (Warnings)**: **7**

### Danh sách cảnh báo cần lưu ý:
- ⚠️ DOI '10.48550/arXiv.1706.03762' xuất hiện 4 lần trong dataset (cần kiểm tra xem có phải test case đa chiều có chủ đích hay trùng lặp vô ý).
- ⚠️ DOI '10.1109/CVPR.2016.90' xuất hiện 4 lần trong dataset (cần kiểm tra xem có phải test case đa chiều có chủ đích hay trùng lặp vô ý).
- ⚠️ DOI '10.48550/arXiv.1301.3781' xuất hiện 4 lần trong dataset (cần kiểm tra xem có phải test case đa chiều có chủ đích hay trùng lặp vô ý).
- ⚠️ DOI '10.1145/3065386' xuất hiện 4 lần trong dataset (cần kiểm tra xem có phải test case đa chiều có chủ đích hay trùng lặp vô ý).
- ⚠️ DOI '10.48550/arXiv.2106.09685' xuất hiện 4 lần trong dataset (cần kiểm tra xem có phải test case đa chiều có chủ đích hay trùng lặp vô ý).
- ⚠️ DOI '10.48550/arXiv.2205.14135' xuất hiện 4 lần trong dataset (cần kiểm tra xem có phải test case đa chiều có chủ đích hay trùng lặp vô ý).
- ⚠️ DOI '10.48550/arXiv.2005.14165' xuất hiện 4 lần trong dataset (cần kiểm tra xem có phải test case đa chiều có chủ đích hay trùng lặp vô ý).
