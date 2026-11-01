# Báo Cáo Phân Chia Dataset VeriCite (Group-Level Anti-Leakage Split)

- **Dataset SHA-256**: `69db4167961961b23be72fc1570bb53150a5cf0daa936c8566cc3f049e6a909d`
- **Random Seed**: `42`
- **Chính sách phân chia**: `group_level_anti_leakage`
- **Quy tắc Test Set**: **Test set is strictly FROZEN. Threshold calibration, prompt optimization, and rule engineering MUST be performed on Train/Dev only. Never calibrate on Test.**

---

## 1. Tóm Tắt Quy Mô & Tỷ Lệ Các Split

| Split | Số mẫu (Citations) | Tỷ lệ thực tế | Tỷ lệ mục tiêu | Số Group | Số Document | Số Unique DOI |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Train** | 210 | 70.0% | 70.0% | 6 | 40 | 63 |
| **Dev (Validation)** | 45 | 15.0% | 15.0% | 3 | 8 | 16 |
| **Test (Frozen)** | 45 | 15.0% | 15.0% | 2 | 8 | 15 |
| **Tổng cộng** | **300** | **100.0%** | **100.0%** | **11** | **56** | **94** |

> [!NOTE]
> **Xác nhận tối ưu hóa phân chia (70.0% / 15.0% / 15.0%)**:
> Với 300 mẫu trích dẫn nằm trong 11 cụm quan hệ không thể phân cắt (indivisible group clusters), > phân bổ **210 / 45 / 45** đạt chuẩn mục tiêu 70.0% / 15.0% / 15.0% > và bảo toàn tuyệt đối không rò rỉ dữ liệu (zero document & DOI leakage).

---

## 2. Phân Bố Nhãn & Subtype Theo Từng Split

### Phân bố Nhãn Chính (Primary Label):
| Nhãn (Primary Label) | Train (210) | Dev (45) | Test (45) | Tổng (300) | Tỷ lệ chung (%) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `VERIFIED` | 70 (33.3%) | 15 (33.3%) | 15 (33.3%) | 100 | 33.3% |
| `HALLUCINATED` | 56 (26.7%) | 12 (26.7%) | 12 (26.7%) | 80 | 26.7% |
| `SUSPICIOUS` | 56 (26.7%) | 12 (26.7%) | 12 (26.7%) | 80 | 26.7% |
| `METADATA_MISMATCH` | 28 (13.3%) | 6 (13.3%) | 6 (13.3%) | 40 | 13.3% |

### Phân bố Phân loại phụ (Subtype - Đầy đủ 6 nhóm):
| Subtype | Train (210) | Dev (45) | Test (45) | Phân bố tỷ lệ (Train : Dev : Test) |
| :--- | :--- | :--- | :--- | :--- |
| `valid_citation` (Trích dẫn hợp lệ) | 70 | 15 | 15 | 70:15:15 (Cân bằng) |
| `fabricated_source` (Nguồn hoàn toàn bịa đặt) | 28 | 6 | 6 | 28:6:6 (Cân bằng) |
| `metadata_mismatch` (Nguồn thật, sai metadata) | 28 | 6 | 6 | 28:6:6 (Cân bằng) |
| `context_mismatch` (Nguồn thật, claim sai) | 28 | 6 | 6 | 28:6:6 (Cân bằng) |
| `ghost_in_text` (Ghost In-Text Citation) | 28 | 6 | 6 | 28:6:6 (Cân bằng) |
| `orphan_reference` (Orphan Reference) | 28 | 6 | 6 | 28:6:6 (Cân bằng) |

---

## 3. Xác Thực Chống Rò Rỉ Dữ Liệu (Anti-Leakage Verification)

- **Giao thoa Document giữa các tập**: `Train ∩ Dev = ∅`, `Train ∩ Test = ∅`, `Dev ∩ Test = ∅` (Đạt)
- **Giao thoa DOI giữa các tập**: `Train ∩ Dev = ∅`, `Train ∩ Test = ∅`, `Dev ∩ Test = ∅` (Đạt)
- **Co-location của các biến thể đối kháng**: Toàn bộ các biến thể hợp lệ, sai metadata, sai claim của cùng một bài báo gốc đều được cô lập trong cùng một split duy nhất (Đạt).

---

## 4. Danh Sách Chi Tiết Các Group & Phân Bổ

| Group ID | Split | Số Citations | Số Docs | Số DOIs | Danh sách Tài Liệu (Documents) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `GRP_01` | **TRAIN** | 38 | 7 | 11 | arxiv_2407.01505v1_Self-Cognition_in_Large_Language_Models_An_Exploratory_Study.pdf<br>arxiv_2601.05264v1_Engineering_the_RAG_Stack_A_Comprehensive_Review_of_the_Architecture_and_Trust_Frameworks_for_Retrie.pdf<br>synthetic_essay_09.pdf<br>synthetic_essay_10.pdf<br>synthetic_essay_12.pdf<br>synthetic_essay_13.pdf<br>synthetic_essay_14.pdf |
| `GRP_02` | **TRAIN** | 38 | 7 | 12 | arxiv_2302.01107v3_A_Survey_on_Efficient_Training_of_Transformers.pdf<br>arxiv_2411.18583v1_Automated_Literature_Review_Using_NLP_Techniques_and_LLM-Based_Retrieval-Augmented_Generation.pdf<br>synthetic_essay_01.pdf<br>synthetic_essay_02.pdf<br>synthetic_essay_03.pdf<br>synthetic_essay_05.pdf<br>synthetic_essay_08.pdf |
| `GRP_03` | **TRAIN** | 37 | 7 | 11 | arxiv_2502.00306v2_Riddle_Me_This!_Stealthy_Membership_Inference_for_Retrieval-Augmented_Generation.pdf<br>arxiv_2510.22344v1_FAIR-RAG_Faithful_Adaptive_Iterative_Refinement_for_Retrieval-Augmented_Generation.pdf<br>synthetic_essay_15.pdf<br>synthetic_essay_24.pdf<br>synthetic_essay_25.pdf<br>synthetic_essay_26.pdf<br>synthetic_essay_27.pdf |
| `GRP_04` | **TRAIN** | 37 | 7 | 11 | arxiv_2405.11357v3_Large_Language_Models_Lack_Understanding_of_Character_Composition_of_Words.pdf<br>arxiv_2407.08029v1_A_Critical_Review_of_Causal_Reasoning_Benchmarks_for_Large_Language_Models.pdf<br>synthetic_essay_28.pdf<br>synthetic_essay_29.pdf<br>synthetic_essay_30.pdf<br>synthetic_essay_31.pdf<br>synthetic_essay_32.pdf |
| `GRP_05` | **TRAIN** | 30 | 6 | 9 | arxiv_2506.09886v2_Probabilistic_distances-based_hallucination_detection_in_LLMs_with_RAG.pdf<br>arxiv_2606.06959v1_OpenHalDet_A_Unified_Benchmark_for_Hallucination_Detection_across_Diverse_Generation_Scenarios.pdf<br>synthetic_essay_37.pdf<br>synthetic_essay_38.pdf<br>synthetic_essay_39.pdf<br>synthetic_essay_40.pdf |
| `GRP_06` | **TRAIN** | 30 | 6 | 9 | arxiv_2309.03796v1_Systematic_Mapping_of_Monolithic_Applications_to_Microservices_Architecture.pdf<br>arxiv_2309.06238v1_Evaluating_the_Risk_of_Changes_in_a_Microservices_Architecture.pdf<br>synthetic_essay_33.pdf<br>synthetic_essay_34.pdf<br>synthetic_essay_35.pdf<br>synthetic_essay_36.pdf |
| `GRP_07` | **TEST** | 23 | 4 | 8 | arxiv_2309.02144v1_Making_Large_Language_Models_Better_Reasoners_with_Alignment.pdf<br>synthetic_essay_11.pdf<br>synthetic_essay_16.pdf<br>synthetic_essay_17.pdf |
| `GRP_08` | **TEST** | 22 | 4 | 7 | arxiv_2402.14679v2_Is_Self-knowledge_and_Action_Consistent_or_Not_Investigating_Large_Language_Model's_Personality.pdf<br>synthetic_essay_06.pdf<br>synthetic_essay_18.pdf<br>synthetic_essay_19.pdf |
| `GRP_09` | **DEV** | 17 | 3 | 7 | arxiv_2403.09676v1_Unmasking_the_Shadows_of_AI_Investigating_Deceptive_Capabilities_in_Large_Language_Models.pdf<br>synthetic_essay_07.pdf<br>synthetic_essay_20.pdf |
| `GRP_10` | **DEV** | 16 | 3 | 6 | arxiv_2502.01113v3_GFM-RAG_Graph_Foundation_Model_for_Retrieval_Augmented_Generation.pdf<br>synthetic_essay_22.pdf<br>synthetic_essay_23.pdf |
| `GRP_11` | **DEV** | 12 | 2 | 3 | synthetic_essay_04.pdf<br>synthetic_essay_21.pdf |

---
*Báo cáo được sinh tự động bởi `benchmarks/scripts/split_benchmark.py`.*