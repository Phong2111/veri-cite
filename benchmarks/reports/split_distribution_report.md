# Báo Cáo Phân Chia Dataset VeriCite (Group-Level Anti-Leakage Split)

- **Dataset SHA-256**: `15eb80a72a1f4f9b2ba0bcc074128ec0454300ad9f82cbbe5bc62bc05bbd988a`
- **Random Seed**: `42`
- **Chính sách phân chia**: `group_level_anti_leakage`
- **Quy tắc Test Set**: **Test set is strictly FROZEN. Threshold calibration, prompt optimization, and rule engineering MUST be performed on Train/Dev only. Never calibrate on Test.**

---

## 1. Tóm Tắt Quy Mô & Tỷ Lệ Các Split

| Split | Số mẫu (Citations) | Tỷ lệ thực tế | Tỷ lệ mục tiêu | Số Group | Số Document | Số Unique DOI |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Train** | 78 | 70.91% | 70.0% | 6 | 14 | 25 |
| **Dev (Validation)** | 16 | 14.55% | 15.0% | 2 | 3 | 7 |
| **Test (Frozen)** | 16 | 14.55% | 15.0% | 3 | 3 | 7 |
| **Tổng cộng** | **110** | **100.0%** | **100.0%** | **11** | **20** | **39** |

> [!NOTE]
> **Lý giải về tỷ lệ rời rạc (70.9% / 14.5% / 14.5%)**:
> Với 110 mẫu trích dẫn nằm trong 11 cụm quan hệ không thể phân cắt (indivisible group clusters), > mục tiêu liên tục 70.0% / 15.0% / 15.0% (tương ứng 77.0 / 16.5 / 16.5 mẫu) là không khả thi về mặt số nguyên > nếu không phá vỡ ràng buộc group-level anti-leakage. Phân bổ **78 / 16 / 16** là lời giải tối ưu toán học > đạt độ lệch cực tiểu so với mục tiêu và bảo toàn tuyệt đối không rò rỉ dữ liệu.

---

## 2. Phân Bố Nhãn & Subtype Theo Từng Split

### Phân bố Nhãn Chính (Primary Label):
| Nhãn (Primary Label) | Train (78) | Dev (16) | Test (16) | Tổng (110) | Tỷ lệ chung (%) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `VERIFIED` | 23 (29.5%) | 6 (37.5%) | 6 (37.5%) | 35 | 31.8% |
| `HALLUCINATED` | 22 (28.2%) | 4 (25.0%) | 4 (25.0%) | 30 | 27.3% |
| `SUSPICIOUS` | 22 (28.2%) | 4 (25.0%) | 4 (25.0%) | 30 | 27.3% |
| `METADATA_MISMATCH` | 11 (14.1%) | 2 (12.5%) | 2 (12.5%) | 15 | 13.6% |

### Phân bố Phân loại phụ (Subtype - Đầy đủ 6 nhóm):
| Subtype | Train (78) | Dev (16) | Test (16) | Phân bố tỷ lệ (Train : Dev : Test) |
| :--- | :--- | :--- | :--- | :--- |
| `valid_citation` (Trích dẫn hợp lệ) | 23 | 6 | 6 | 23:6:6 (Cân bằng) |
| `fabricated_source` (Nguồn hoàn toàn bịa đặt) | 11 | 2 | 2 | 11:2:2 (Cân bằng) |
| `metadata_mismatch` (Nguồn thật, sai metadata) | 11 | 2 | 2 | 11:2:2 (Cân bằng) |
| `context_mismatch` (Nguồn thật, claim sai) | 11 | 2 | 2 | 11:2:2 (Cân bằng) |
| `ghost_in_text` (Ghost In-Text Citation) | 11 | 2 | 2 | 11:2:2 (Cân bằng) |
| `orphan_reference` (Orphan Reference) | 11 | 2 | 2 | 11:2:2 (Cân bằng) |

---

## 3. Xác Thực Chống Rò Rỉ Dữ Liệu (Anti-Leakage Verification)

- **Giao thoa Document giữa các tập**: `Train ∩ Dev = ∅`, `Train ∩ Test = ∅`, `Dev ∩ Test = ∅` (Đạt)
- **Giao thoa DOI giữa các tập**: `Train ∩ Dev = ∅`, `Train ∩ Test = ∅`, `Dev ∩ Test = ∅` (Đạt)
- **Co-location của các biến thể đối kháng**: Toàn bộ các biến thể hợp lệ, sai metadata, sai claim của cùng một bài báo gốc đều được cô lập trong cùng một split duy nhất (Đạt).

---

## 4. Danh Sách Chi Tiết Các Group & Phân Bổ

| Group ID | Split | Số Citations | Số Docs | Số DOIs | Danh sách Tài Liệu (Documents) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `GRP_01` | **TRAIN** | 26 | 5 | 10 | arxiv_2302.01107v3_A_Survey_on_Efficient_Training_of_Transformers.pdf<br>arxiv_2411.18583v1_Automated_Literature_Review_Using_NLP_Techniques_and_LLM-Based_Retrieval-Augmented_Generation.pdf<br>synthetic_essay_01.pdf<br>synthetic_essay_02.pdf<br>synthetic_essay_12.pdf |
| `GRP_02` | **TRAIN** | 22 | 4 | 7 | arxiv_2407.01505v1_Self-Cognition_in_Large_Language_Models_An_Exploratory_Study.pdf<br>synthetic_essay_13.pdf<br>synthetic_essay_14.pdf<br>synthetic_essay_15.pdf |
| `GRP_03` | **TRAIN** | 12 | 2 | 3 | synthetic_essay_08.pdf<br>synthetic_essay_10.pdf |
| `GRP_04` | **DEV** | 10 | 2 | 5 | arxiv_2309.02144v1_Making_Large_Language_Models_Better_Reasoners_with_Alignment.pdf<br>synthetic_essay_11.pdf |
| `GRP_05` | **TRAIN** | 6 | 1 | 2 | synthetic_essay_05.pdf |
| `GRP_06` | **DEV** | 6 | 1 | 2 | synthetic_essay_06.pdf |
| `GRP_07` | **TRAIN** | 6 | 1 | 2 | synthetic_essay_03.pdf |
| `GRP_08` | **TEST** | 6 | 1 | 2 | synthetic_essay_07.pdf |
| `GRP_09` | **TRAIN** | 6 | 1 | 1 | synthetic_essay_09.pdf |
| `GRP_10` | **TEST** | 6 | 1 | 1 | synthetic_essay_04.pdf |
| `GRP_11` | **TEST** | 4 | 1 | 4 | arxiv_2502.01113v3_GFM-RAG_Graph_Foundation_Model_for_Retrieval_Augmented_Generation.pdf |

---
*Báo cáo được sinh tự động bởi `benchmarks/scripts/split_benchmark.py`.*