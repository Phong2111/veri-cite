# Báo cáo Kiểm tra Thực nghiệm Parser Hiện tại (10 Essays)

## 1. Tổng hợp Toàn cục

- **Số bài kiểm tra:** 10 essays (7 crafted đa phong cách + 3 real PDFs)
- **Reference List Parsing:** Precision = **100.0%**, Recall = **100.0%**, F1 = **100.0%** (TP=111, FP thừa=0, FN thiếu=0)
- **Field Accuracy (trên 111 refs đã khớp):** Title = **100.0%**, Year = **100.0%**, Author = **100.0%**, DOI/URL = **100.0%**, Venue = **100.0%**
- **In-Text Citation Parsing:** Precision = **100.0%**, Recall = **100.0%**, F1 = **100.0%** (TP=237, FP thừa=0, FN thiếu=0)
- **Lỗi Mapping Dây chuyền:** False Ghosts = **0**, False Orphans = **0**

## 2. Bảng So sánh Từng Essay (Thực tế vs Parser)

| Essay | Style (GT / Detected) | Refs (GT / Parsed / TP / FP thừa / FN thiếu) | Field Acc (A / Y / T) | In-Text (GT / Parsed / TP / FP / FN) | Traps Hit | False Ghost / Orphan | Noise Leak |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `01_standard_apa7_en` | APA / APA | 8 / 8 / 8 / 0 / 0 | 100% / 100% / 100% | 10 / 10 / 10 / 0 / 0 | 0 | 0 / 0 | No |
| `02_standard_ieee_2col` | IEEE / IEEE | 8 / 8 / 8 / 0 / 0 | 100% / 100% / 100% | 10 / 10 / 10 / 0 / 0 | 0 | 0 / 0 | No |
| `03_harvard_chicago_mla_en` | APA / APA | 7 / 7 / 7 / 0 / 0 | 100% / 100% / 100% | 8 / 8 / 8 / 0 / 0 | 0 | 0 / 0 | No |
| `04_vancouver_numbered_variants` | IEEE / IEEE | 7 / 7 / 7 / 0 / 0 | 100% / 100% / 100% | 8 / 8 / 8 / 0 / 0 | 0 | 0 / 0 | No |
| `05_vietnamese_bgddt_tcvn` | APA / APA | 8 / 8 / 8 / 0 / 0 | 100% / 100% / 100% | 9 / 9 / 9 / 0 / 0 | 0 | 0 / 0 | No |
| `06_adhoc_messy_student_en` | MIXED / APA | 7 / 7 / 7 / 0 / 0 | 100% / 100% / 100% | 6 / 6 / 6 / 0 / 0 | 0 | 0 / 0 | No |
| `07_adhoc_messy_student_vi` | MIXED / APA | 7 / 7 / 7 / 0 / 0 | 100% / 100% / 100% | 6 / 6 / 6 / 0 / 0 | 0 | 0 / 0 | No |
| `08_real_vn_essay` | APA / APA | 8 / 8 / 8 / 0 / 0 | 100% / 100% / 100% | 8 / 8 / 8 / 0 / 0 | 0 | 0 / 0 | No |
| `09_real_arxiv_hybrid_messy` | IEEE / IEEE | 23 / 23 / 23 / 0 / 0 | 100% / 100% / 100% | 84 / 84 / 84 / 0 / 0 | 0 | 0 / 0 | No |
| `10_real_arxiv_aaai_2col` | APA / APA | 28 / 28 / 28 / 0 / 0 | 100% / 100% / 100% | 88 / 88 / 88 / 0 / 0 | 0 | 0 / 0 | No |

## 3. Chi tiết Lỗi Thực tế theo Từng Essay

### `01_standard_apa7_en` — Standard APA 7 (English, hanging indent, corporate author, year suffixes)
- **has_references:** `True`, **detected_style:** `APA`, **effective_style:** `APA`, **mapping_rate:** `0.9`

### `02_standard_ieee_2col` — Standard IEEE (2-Column, [4]-[6] ranges, math bracket traps, Appendix A)
- **has_references:** `True`, **detected_style:** `IEEE`, **effective_style:** `IEEE`, **mapping_rate:** `0.9`

### `03_harvard_chicago_mla_en` — Harvard / Chicago Author-Date / MLA ('Works Cited', single quotes, space-separated)
- **has_references:** `True`, **detected_style:** `APA`, **effective_style:** `APA`, **mapping_rate:** `0.875`

### `04_vancouver_numbered_variants` — Vancouver / Numbered Variants (1) refs + (1), (2,3), (4-6) in-text + Supplementary
- **has_references:** `True`, **detected_style:** `IEEE`, **effective_style:** `IEEE`, **mapping_rate:** `0.875`

### `05_vietnamese_bgddt_tcvn` — Vietnamese BGDĐT/TCVN (comma-separated, subgroups I/II/III, Phụ lục A, VN legal traps)
- **has_references:** `True`, **detected_style:** `APA`, **effective_style:** `APA`, **mapping_rate:** `0.8889`

### `06_adhoc_messy_student_en` — Ad-hoc / Chaotic English Student Essay ('Sources', bullets/dashes/URL-only, mixed APA+IEEE)
- **has_references:** `True`, **detected_style:** `APA`, **effective_style:** `APA`, **mapping_rate:** `0.8333`

### `07_adhoc_messy_student_vi` — Ad-hoc / Chaotic Vietnamese Student Essay ('Nguồn tham khảo', dashes/+/1)/URL, mixed)
- **has_references:** `True`, **detected_style:** `APA`, **effective_style:** `APA`, **mapping_rate:** `0.8333`

### `08_real_vn_essay` — Real Vietnamese APA Essay (single-column, single-newline wrapped entries)
- **has_references:** `True`, **detected_style:** `APA`, **effective_style:** `APA`, **mapping_rate:** `0.875`

### `09_real_arxiv_hybrid_messy` — Real arXiv Hybrid IEEE+APA+Markdown/Bullets (arxiv_2411.04143v1)
- **has_references:** `True`, **detected_style:** `IEEE`, **effective_style:** `IEEE`, **mapping_rate:** `1.0`

### `10_real_arxiv_aaai_2col` — Real arXiv 2-Column AAAI Author-Year (arxiv_2407.08029v1, semicolon authors, LaTeX diacritics)
- **has_references:** `True`, **detected_style:** `APA`, **effective_style:** `APA`, **mapping_rate:** `1.0`
