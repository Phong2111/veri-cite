# VeriCite — Báo cáo Thực nghiệm Toàn diện (Full-System Audit & Benchmarks)

**Ngày thực nghiệm:** 2026-11-16  
**Phiên bản mã nguồn:** `master` (sau khi hợp nhất `feat/vietnamese-report-flow` và áp dụng bản vá Tầng 1–4, DB, API, Harness)  
**Báo cáo đối sánh cũ (lưu trữ):** [superseded_evaluation_report_v1.md](file:///c:/Project/DACNTT/veri-cite/benchmarks/reports/superseded_evaluation_report_v1.md)

---

## 1. Kiến trúc Quy trình Đánh giá & Kiểm chứng

```mermaid
flowchart TD
    D["Bo du lieu Danh gia (79 PDFs + 85 Decision Fixtures + 12 VN Citations)"]
    D --> M1["Mode 1: Tier 1 Extraction Benchmark"]
    D --> M2["Mode 2: Tier 4 Decision Fixtures"]
    D --> M3R["Mode 3a: E2E Offline Replay (train/dev/test/all)"]
    D --> M3L["Mode 3b: E2E Live API (15 essays / 75 citations)"]
    D --> VN["Mode 4: Vietnamese & Bilingual Benchmark"]
    D --> LIVE["Mode 5: Live FastAPI + React Stack (Real PDFs)"]
```

---

## 2. Kết quả Benchmark theo Phân tập Độc lập (Anti-Leakage Splits — Mode 1, 2, 3a)

Tất cả số liệu dưới đây được thực thi bằng lệnh:

```powershell
.\.venv\Scripts\python.exe benchmarks/evaluate.py --mode all --split all
.\.venv\Scripts\python.exe benchmarks/evaluate.py --mode all --split train
.\.venv\Scripts\python.exe benchmarks/evaluate.py --mode all --split dev
.\.venv\Scripts\python.exe benchmarks/evaluate.py --mode all --split test
```

| Phân tập (`split`) | Mode 1: Extraction (`Ref / Intext / Ghost F1`) | Mode 2: Decision (`Accuracy / Macro F1`) | Mode 3a: E2E Replay (`Citations`) | E2E Accuracy | E2E Macro F1 | Binary Defect F1 | Avg E2E Latency |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`TRAIN`** (`28 SYN + 12 ARX`) | **100.0% / 100.0% / 100.0%** | **100.0% / 100.0%** (`63` fix.) | `140` | **100.0%** | **100.0%** | **100.0%** | — |
| **`DEV`** (`6 SYN + 4 ARX`) | **100.0% / 100.0% / 100.0%** | **100.0% / 100.0%** (`11` fix.) | `30` | **100.0%** | **100.0%** | **100.0%** | — |
| **`TEST`** (`6 SYN + 22 ARX`) | **100.0% / 100.0% / 100.0%** | **100.0% / 100.0%** (`11` fix.) | `30` | **100.0%** | **100.0%** | **100.0%** | — |
| **`ALL`** (`40 SYN + 38 ARX/VN`) | **100.0% / 100.0% / 100.0%** | **100.0% / 100.0%** (`85` fix.) | **`200`** | **100.0%** | **100.0%** | **100.0%** | **294.79 ms** |

- Chi tiết Mode 1–3 (`--split all`): [extraction_benchmark_report.md](file:///c:/Project/DACNTT/veri-cite/benchmarks/reports/extraction_benchmark_report.md), [decision_benchmark_report.md](file:///c:/Project/DACNTT/veri-cite/benchmarks/reports/decision_benchmark_report.md), [e2e_benchmark_report.md](file:///c:/Project/DACNTT/veri-cite/benchmarks/reports/e2e_benchmark_report.md).
- Phân rã độ trễ E2E Replay trên 78 PDF (`294.79 ms` trung bình, median `115.11 ms`, P95 `229.99 ms`): Tầng 1 Parser `40.57 ms` (`13.8%`), Tầng 2 Replay Verify `8.88 ms` (`3.0%`), Tầng 3 SBERT + NLI `244.27 ms` (`82.9%`), Tầng 4 Decision `1.07 ms` (`0.4%`).

---

## 3. Đối sánh Trước/Sau trên Chế độ Live E2E (`15 Essays / 75 Citations`)

Thực thi thật qua CrossRef, OpenAlex, Semantic Scholar, DOAJ & CORE (`scratch/paper_vericite_types.py live`):

| Nhóm kiểm thử (`n = 15` mỗi nhóm) | Replay Trước | Replay Sau | **Live E2E Trước** | **Live E2E Sau** | Cải thiện Live (`Δ`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Type 1: Nguồn bịa đặt (`TYPE_1_FABRICATED`)** | 100.0% (`15/15`) | **100.0% (`15/15`)** | 93.3% (`14/15`) | **100.0% (`15/15`)** | **+6.7%** |
| **Type 2: Lệch siêu dữ liệu (`TYPE_2_METADATA`)** | 100.0% (`15/15`) | **100.0% (`15/15`)** | 93.3% (`14/15`) | **93.3% (`14/15`, `15/15` flagged)** | Ổn định (`100%` flagged) |
| **Type 3: Sai ngữ cảnh (`TYPE_3_CONTEXT`)** | 93.3% (`14/15`) | **100.0% (`15/15`)** | **26.7% (`4/15`)** | **80.0% (`12/15` strict, `13/15` flagged)** | **+53.3%** |
| **Type 4: Trích dẫn ma (`TYPE_4_GHOST`)** | 100.0% (`15/15`) | **100.0% (`15/15`)** | 100.0% (`15/15`) | **100.0% (`15/15`)** | Ổn định |
| **Verified Control (`NONE`)** | 93.3% (`14/15`) | **100.0% (`15/15`)** | **53.3% (`8/15`)** | **80.0% (`12/15`)** | **+26.7%** |
| **Live Overall Accuracy / Binary Defect F1** | — | — | — | **90.7% Acc / 89.2% Macro F1 / 95.9% Bin F1** | — |

### Phân tích các ca sai lệch còn lại trong Live E2E (`7 / 75`)
1. `synthetic_essay_04.pdf` (`Raft`, USENIX ATC 2014, handle `10.5555/2643634.2643666`): Không có mặt trên CrossRef, Semantic Scholar bị `429` và OpenAlex không trả kết quả khớp với tiền tố `"Raft:"` -> `[1],[3],[4]` thành `UNVERIFIED` (`TYPE_1`).
2. `synthetic_essay_08.pdf` (`AlphaGo`, Nature `10.1038/nature16961`): CrossRef, OpenAlex và S2 đều không cung cấp abstract vì Nature paywall -> `[4]` bỏ qua Tầng 3 một cách trung thực (không quy kết oan).
3. `synthetic_essay_01.pdf [1]` (`sim=0.8314`, `nli=contradiction 0.8934` trên abstract OpenAlex), `synthetic_essay_03.pdf [1]` (CrossRef chỉ có abstract `245` ký tự -> `sim=0.3355`), `synthetic_essay_05.pdf [4]` (`sim=0.7059`, `nli=neutral 0.9900` trên abstract CrossRef `623` ký tự).

---

## 4. Benchmark Tiếng Việt & Song ngữ (`evaluate_vn_benchmark.py`)

Thực thi bằng `.\.venv\Scripts\python.exe -m benchmarks.scripts.evaluate_vn_benchmark` (dữ liệu từ [vn_citations_benchmark.json](file:///c:/Project/DACNTT/veri-cite/benchmarks/data/vn_citations_benchmark.json)):

- **Local SQLite FTS5 (`VNIndexStore`):** `7/7` hit rate, độ trễ tìm kiếm trung bình **`1.978 ms`** (P95: `2.413 ms`).
- **Định tuyến ngôn ngữ Tiếng Việt (`vi`):** Tự động ưu tiên `vjol_local` đầu tiên; bảo toàn toàn vẹn dấu tiếng Việt trên UTF-8 và PDF export (`summary` & `full` cho cả `vn_essay_sample.pdf` và `vn_en_bilingual_sample.pdf`).
- **Phát hiện lỗi cấu trúc:** Ghost forward **`2/2`**, Orphan backward **`2/2`**, `0` rò rỉ tiêu đề phân nhóm (`Tiếng Việt` / `Tiếng Anh`).
- **Độ chính xác phân loại E2E:** **`12/12` (Accuracy = `100.0%`, Macro F1 = `1.000`)**.

---

## 5. Kiểm toán Bóc tách Tầng 1 trên Toàn bộ 79 PDF Thực tế

| Nhóm Tài liệu (`Cohort`) | Số File | Tổng Refs Bóc tách | Tổng In-Text | Tổng Đã Ghép (`Mapped`) | Micro Mapping Rate | File `0` Refs |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Synthetic Essays (`synthetic_essay_01..40.pdf`)** | `40` | `160` | `200` | `160` | **80.0%** *(kỳ vọng, mỗi bài có 1 ghost)* | `0` |
| **Real arXiv Papers (`arxiv_*.pdf`)** | `36` | `2,944` | `2,993` | `2,100` | **70.2%** | `1` (`arxiv_2403.09676v1`) |
| **Vietnamese / Bilingual (`vn_*.pdf`)** | `2` | `21` | `14` | `12` | **85.7%** | `0` |
| **Conference LNCS (`docs/5_ICCIES_2027.pdf`)** | `1` | `15` | `19` | `19` | **100.0%** *(trước vá: `0.0%`)* | `0` |
| **Tổng cộng** | **`79`** | **`3,140`** | **`3,226`** | **`2,291`** | **71.0%** *(arXiv + thực tế)* | `1` |

---

## 6. Kiểm thử Live API Server trên Các Essay Thực tế (`http://localhost:8000`)

Upload trực tiếp 4 PDF qua `POST /api/v1/documents/upload` với `PREWARM_MODELS=True`, `NLI_ENABLED=True`, `ENABLE_VN_LOCAL=True` (`vn_index.db` gồm `250` bài OAI-PMH thật):

| Tài liệu | Report ID | Điểm Trung thực | Tổng Citations | Kết quả Phân loại | Nhận xét Thực tế Hệ thống |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `synthetic_essay_01.pdf` | `rep-136317a44e14` | **`63 / 100`** | `5` | `V=0, S=2, H=1, M=1, UVR=1` | Ghost `[5]` (`TYPE_4`) và Mismatch `[3]` (`TYPE_2`) chính xác; `[2]` thành `UNVERIFIED` trung thực. |
| `vn_essay_sample.pdf` | `rep-b829f8e17f71` | **`29 / 100`** | `16` | `V=4, S=2, H=1, M=6, UVR=3` | Phát hiện đúng `TYPE_2` (`Lê Thành Tâm` vs `Võ Thành Tâm`), `TYPE_3` (`Trần2023`, `sim=0.1095`), Orphan `Dương2023`, Ghost `(Phạm Đức Anh, 2024)`; **ghi nhận hạn chế Tầng 1**: PDF sinh bởi PyMuPDF tách mỗi dòng quấn thành block `\n\n` khiến `_segment_apa` tách tên tạp chí (`Tạp chí Nghiên cứu Tôn Giáo`) thành `7` entry phụ. |
| `vn_en_bilingual_sample.pdf` | `rep-d43f134cfaee` | **`65 / 100`** | `7` | `V=3, S=0, H=1, M=2, UVR=1` | Xác minh song song bài VN qua `vjol_local` và `PhoBERT` qua CrossRef (`81%`); phát hiện Ghost `[6]` (`TYPE_4`); `[3] Luong Duy Quang (2015)` khớp CrossRef DOI `10.46223/...` nhưng CrossRef ghi năm đăng ký `2020` -> gắn `TYPE_2` (`meta=0.85`). |
| `5_ICCIES_2027.pdf` | `rep-b46fa262abbd` | **`59 / 100`** | `15` | `V=0, S=12, H=0, M=0, UVR=3` | **Bước tiến lớn Tầng 1–2**: `12/15` nguồn được nhận diện và xác minh siêu dữ liệu (`meta=0.85–1.0`); **hạn chế thực tế Tầng 3**: các câu trích dẫn phương pháp (`Sentence-BERT [8]`, `BM25 [7]`, `Attention [10]`) mô tả hệ thống VeriCite thay vì tóm tắt nội dung bài gốc nên cosine similarity (`0.12–0.42`) rơi xuống dưới ngưỡng `0.45` -> bị gắn `TYPE_3`. |

---

## 7. Đối chiếu 1-đối-1 Trên Trình duyệt Chrome Thật (`http://localhost:5173`)

Kiểm thử qua Chrome DevTools (`127.0.0.1:9222`, `VITE_USE_MOCK=false`), đăng nhập `admin@vericite.edu`, rà soát `/dashboard`, `/documents`, cả 4 trang `/reports/:id`, `/admin`, `/admin/pipeline`, `/admin/settings`:

| Tài liệu / Trang UI | Giá trị Backend API (`live_api_reports.json`) | Giá trị Quan sát Trên Chrome UI | Khớp 1-đối-1 |
| :--- | :--- | :--- | :---: |
| **`/dashboard` & `/documents`** | `4` tài liệu mới (`59`, `65`, `29`, `63`) | `All 4 \| Completed 4`, đúng điểm & thứ tự tải lên | **100%** |
| **`synthetic_essay_01.pdf`** (`rep-136317a44e14`) | `score=63`, `tot=5`, `V=0 S=2 H=1 M=1 UVR=1` | `63% Critical`, tab `All 5 \| Verified 0 \| Suspicious 2 \| Hallucinated 1`, XAI `RULE_05` (`83%` cosine, `CONTRADICTION 89.3%`), `RULE_04` (`55%`), Ghost `[5]` (`Hallucination Type 4`, `RULE_02_GHOST_FORWARD`) | **100%** |
| **`vn_essay_sample.pdf`** (`rep-b829f8e17f71`) | `score=29`, `tot=16`, `V=4 S=2 H=1 M=6 UVR=3` | `29% Critical`, banner Multilingual SBERT + dấu UTF-8 chuẩn; `4` Verified (`Đinh2023` `85%`, `Nguyễn2023` `80%`, `Nguyễn2023_2` `86%`, `Nguyễn2004` `65%`), `Trần2023` (`11%` `TYPE_3`), Orphan `Dương2023`, Ghost `(Phạm Đức Anh, 2024)` (`RULE_02`) | **100%** |
| **`vn_en_bilingual_sample.pdf`** (`rep-d43f134cfaee`) | `score=65`, `tot=7`, `V=3 S=0 H=1 M=2 UVR=1` | `65% Moderate risk`, tab `All 7 \| Verified 3 \| Suspicious 0 \| Hallucinated 1`, Export PDF (`Summary PDF` & `Full Audit PDF`) hoạt động bình thường | **100%** |
| **`5_ICCIES_2027.pdf`** (`rep-b46fa262abbd`) | `score=59`, `tot=15`, `V=0 S=12 H=0 M=0 UVR=3` | `59% Critical`, `12` Suspicious (`12%`–`56%` cosine) + `3` Unverified (`Xiao, B.`, `Hoang, K`, `Nguyen, V.T`) | **100%** |
| **`/admin`, `/admin/pipeline`, `/admin/settings`** | `/health/pipeline`: `healthy` (`dim=384`, `nli`), `vn_index`: `250` | `7` users, `19` docs, `294` citations, avg `67.7`; `3/4` module Healthy, `Symbolic Validator: Degraded` (`CORE` chưa cấu hình API key, `VJOL_LOCAL` `250 records` @ `1–2ms`, `CROSSREF`/`OPENALEX`/`S2`/`DOAJ` Healthy) | **100%** |

- **Lỗi mạng & Console trình duyệt:** **`0` HTTP `>= 400`** và **`0` uncaught console errors** trên toàn bộ các trang đã kiểm thử.
- **Nhận xét UX thực tế cần cải thiện ở vòng tối ưu tiếp theo:**
  1. Bộ lọc trên trang Report mới chỉ có tab `All`, `Verified`, `Suspicious`, `Hallucinated` — chưa có tab lọc riêng cho `Metadata Mismatch` và `Unverified`.
  2. Ghost citation hiển thị mã nội bộ (`IEEE_0005`, `APA_0006`, `IEEE_0006`) ở cột marker thay vì ký hiệu trích dẫn gốc `[5]`/`[6]`/`(Phạm Đức Anh, 2024)`.
  3. Một số venue Springer LNCS trên `5_ICCIES_2027.pdf` còn ký tự `(` ở cuối (do tách ngay trước `(YYYY)`), và `vn_essay_sample.pdf` bị tách 7 mảnh dòng tạp chí do `\n\n` trong khối PDF.

