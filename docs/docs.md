# ĐỀ CƯƠNG CHI TIẾT HƯỚNG ĐỀ TÀI DỰ ÁN CÔNG NGHỆ THÔNG TIN

**Tên đề tài (Tiếng Việt):** Hệ thống chấm điểm tự động và phát hiện "Ảo giác nguồn tài liệu" trong tiểu luận sinh viên

**Tên đề tài (Tiếng Anh):** Automated Essay Grading and Source Hallucination Detection via Neuro-Symbolic Logic Checkers

**Sinh viên thực hiện:** [Võ Thanh Phong] – [52300050] & [Lê Văn Triều An] – [52300002]

**Giảng viên hướng dẫn:** [Võ Thị Kim Anh]

---

## 1. Đặt vấn đề & Lý do chọn đề tài

Sự phổ biến của các mô hình ngôn ngữ lớn (LLM) như ChatGPT, Gemini, Claude... khiến sinh viên có xu hướng sử dụng AI để hỗ trợ viết tiểu luận, báo cáo. Một vấn đề nổi cộm là **hiện tượng "ảo giác" (hallucination)**: AI có thể bịa ra các trích dẫn, tên bài báo, tác giả, hoặc DOI/link không tồn tại nhưng trình bày rất "thật". Giảng viên hiện phải kiểm tra thủ công từng trích dẫn — tốn thời gian và dễ bỏ sót.

Đề tài hướng đến xây dựng một **công cụ hỗ trợ giảng viên** tự động:

1. Bóc tách toàn bộ danh mục tài liệu tham khảo trong một bài tiểu luận (PDF).
2. Kiểm tra từng trích dẫn có tồn tại thật trong thực tế hay không (thông qua các cơ sở dữ liệu khoa học mở, có link kiểm chứng được).
3. Đánh giá sơ bộ mức độ tương đồng giữa nội dung trích dẫn trong bài và nội dung thật của nguồn (tránh trường hợp trích dẫn đúng nguồn nhưng diễn giải sai ý).
4. Xuất báo cáo trực quan, đánh dấu đỏ/vàng/xanh cho từng nguồn.

Đây là hướng đề tài **vừa có tính ứng dụng thực tế cao** (giải quyết đúng "nỗi đau" của giảng viên trong thời đại AI), **vừa đủ thử thách kỹ thuật** (kết hợp NLP, symbolic rule-based reasoning, API tích hợp), nhưng **hoàn toàn khả thi với công cụ miễn phí** trong khuôn khổ thời gian làm Dự án (thường 12–16 tuần).

---

## 2. Mục tiêu nghiên cứu

| #  | Mục tiêu                                                                                                                                                                                     |
| -- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| O1 | Xây dựng bộ**Symbolic Logic Checker**: tập luật (rule-based) để bóc tách citation từ văn bản tiểu luận (APA, IEEE, MLA...) bằng Regex nâng cao + parser.                 |
| O2 | Xây dựng**Neuro Layer**: dùng NLP similarity (sentence-embedding) để so khớp nội dung trích dẫn trong bài với abstract/nội dung thật của nguồn.                           |
| O3 | Xây dựng**Link/Existence Validator**: kiểm tra một trích dẫn có tồn tại thật hay không bằng cách truy vấn các API học thuật mở (arXiv, Semantic Scholar, CrossRef...). |
| O4 | Kết hợp 3 thành phần trên thành pipeline**Neuro-Symbolic** thống nhất, đưa ra nhãn phân loại: `Xác thực` / `Nghi ngờ` / `Bịa đặt (hallucinated)`.               |
| O5 | Xây dựng Web App demo cho phép giảng viên tải PDF lên và xem báo cáo trực quan.                                                                                                     |
| O6 | Đánh giá độ chính xác hệ thống trên tập dữ liệu tiểu luận có trộn citation thật/giả do nhóm tự tạo.                                                                      |

---

## 3. Phạm vi & Đối tượng nghiên cứu

- **Phạm vi:** Tiểu luận/báo cáo dạng PDF, có danh mục tài liệu tham khảo theo chuẩn phổ biến (APA 7, IEEE). Không xử lý ảnh chụp scan (out of scope), không xử lý citation viết tay.
- **Đối tượng:** Sinh viên đại học sử dụng AI hỗ trợ viết bài; Giảng viên cần công cụ rà soát.
- **Giới hạn (để nhóm chủ động khoanh vùng, tránh ôm đồm):**
  - Chỉ hỗ trợ tiếng Anh cho phần đối chiếu với arXiv/Semantic Scholar (nguồn tiếng Việt hạn chế do các API học thuật mở chủ yếu index bài báo tiếng Anh). Có thể mở rộng thêm nguồn tiếng Việt (ví dụ tạp chí VJOL) như một *stretch goal*.
  - Không "chấm điểm nội dung học thuật" toàn diện (không đánh giá lập luận, văn phong) — trọng tâm là **citation & source integrity**, đúng như tên đề tài.

---

## 4. Phương pháp luận: Kiến trúc Neuro-Symbolic Logic Checker

Đây là phần "linh hồn" kỹ thuật của đề tài, gồm 3 tầng xử lý nối tiếp:

```
 [PDF Tiểu luận]
        │
        ▼
 ┌─────────────────────────────┐
 │ TẦNG 1 – SYMBOLIC PARSER     │   Trích xuất & chuẩn hóa citation
 │ (Regex nâng cao + luật)      │   In-text: (Nguyen, 2023) / [12]
 │                              │   Reference list: tên tác giả, năm,
 │                              │   tiêu đề, DOI/URL, tạp chí...
 └─────────────┬───────────────┘
               ▼
 ┌─────────────────────────────┐
 │ TẦNG 2 – LINK/EXISTENCE      │   Query arXiv API, Semantic Scholar
 │ VALIDATOR                    │   API, CrossRef API bằng tiêu đề +
 │                              │   tác giả → tìm record khớp
 │                              │   → Không tìm thấy = nghi ngờ bịa đặt
 └─────────────┬───────────────┘
               ▼
 ┌─────────────────────────────┐
 │ TẦNG 3 – NEURO SIMILARITY    │   Nếu tìm thấy nguồn thật: so sánh
 │ CHECKER (embeddings)         │   câu trích dẫn trong bài với
 │                              │   abstract nguồn gốc (cosine
 │                              │   similarity) → phát hiện "trích
 │                              │   dẫn đúng nguồn nhưng sai ý"
 └─────────────┬───────────────┘
               ▼
     [Bộ luật quyết định cuối]
   IF not_found → "HALLUCINATED" (đỏ)
   IF found AND sim < ngưỡng → "NGHI NGỜ / SAI NGỮ CẢNH" (vàng)
   IF found AND sim ≥ ngưỡng → "HỢP LỆ" (xanh)
               ▼
        [Báo cáo Web App]
```

**Vì sao gọi là "Neuro-Symbolic"?**

- **Symbolic (Tầng 1 + luật quyết định):** dùng quy tắc tường minh (regex, if-else, rule engine) — dễ giải thích, dễ debug, đúng tinh thần "logic checker".
- **Neuro (Tầng 3):** dùng mô hình embedding (mạng neural đã huấn luyện sẵn) để đo độ tương đồng ngữ nghĩa — phần này mang tính "học máy".
- Sự kết hợp 2 tầng giúp hệ thống vừa có độ chính xác cao, vừa **giải thích được lý do** một citation bị gắn cờ (điều mà LLM đơn thuần không làm tốt) — đây chính là điểm nhấn để "ghi điểm" với GVHD.

---

## 5. Dữ liệu

| Loại dữ liệu                   | Nguồn                                                                                                                                                                                                                                      | Ghi chú                                                        |
| --------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------- |
| Tiểu luận mẫu                  | Bài tiểu luận thật của sinh viên (đã xin phép, ẩn danh) hoặc nhóm tự viết + chèn thêm citation giả bằng LLM                                                                                                               | Cần tối thiểu 30–50 bài để test có ý nghĩa thống kê |
| Cơ sở dữ liệu học thuật mở | **arXiv API** (miễn phí, không cần key), **Semantic Scholar API** (miễn phí, có rate-limit, thay thế tốt cho Google Scholar vốn không có API công khai chính thức), **CrossRef API** (miễn phí, tra DOI) | Nên dùng kết hợp 2–3 nguồn để tăng độ phủ           |
| Tập citation giả (ground truth) | Tự tạo bằng cách yêu cầu LLM sinh citation "trông như thật"                                                                                                                                                                        | Dùng để đo Precision/Recall của hệ thống                 |

> ⚠️ Lưu ý quan trọng cần trao đổi sớm với GVHD: **Google Scholar không có API miễn phí chính thức** (cần dùng SerpApi trả phí hoặc scraping — vi phạm điều khoản dịch vụ). Đề xuất dùng **Semantic Scholar API + CrossRef API** làm nguồn chính, có thể đề cập Google Scholar như hướng mở rộng nếu có ngân sách.

---

## 6. Công nghệ / Công cụ (100% miễn phí)

| Thành phần              | Công cụ đề xuất                                         | Lý do                                                       |
| ------------------------- | ------------------------------------------------------------ | ------------------------------------------------------------ |
| Ngôn ngữ lập trình    | Python 3.10+                                                 | Hệ sinh thái NLP mạnh, dễ tích hợp                     |
| Trích xuất text từ PDF | `PyMuPDF (fitz)` hoặc `pdfplumber`                      | Miễn phí, giữ được layout để tách reference list    |
| Regex / Rule engine       | `re` (built-in), `regex`                                 | Bóc tách citation theo nhiều định dạng                 |
| NLP similarity            | `sentence-transformers` (model `all-MiniLM-L6-v2`)       | Nhẹ, chạy tốt trên CPU, miễn phí, tải từ HuggingFace |
| Gọi API học thuật      | `requests` + arXiv API, Semantic Scholar API, CrossRef API | Miễn phí, không cần thẻ tín dụng                      |
| Backend/Web App           | `FastAPI` + `React` (nếu muốn nâng cao)               | Dễ sử dụng, nhanh gọn lẹ                                |
| Lưu trữ dữ liệu       | `SQLite`                                                   | Không cần server riêng                                    |
| Quản lý mã nguồn      | GitHub (repo public/private miễn phí)                      | Thể hiện quy trình làm việc chuyên nghiệp với GVHD   |

---

## 7. Kế hoạch thực hiện (đề xuất x tuần)

| Tuần | Nội dung                                                                                                                                                                 |
| ----- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
|       | Khảo sát tài liệu liên quan (survey các công cụ tương tự: Turnitin, GPTZero, tools kiểm tra citation hiện có); chốt phạm vi, viết đề cương chi tiết |
|       | Thu thập & xây dựng bộ dữ liệu mẫu (tiểu luận + citation thật/giả trộn lẫn)                                                                                  |
|       | Xây dựng Tầng 1 – Symbolic Parser (bóc tách citation từ PDF)                                                                                                       |
|       | Xây dựng Tầng 2 – Link/Existence Validator (tích hợp API arXiv/Semantic Scholar/CrossRef)                                                                           |
|       | Xây dựng Tầng 3 – Neuro Similarity Checker                                                                                                                            |
|       | Ghép nối pipeline hoàn chỉnh + bộ luật quyết định cuối cùng                                                                                                    |
|       | Xây dựng Web App demo (upload PDF → xem báo cáo trực quan)                                                                                                          |
|       | Đánh giá hệ thống: đo Precision/Recall/F1 trên tập test; tinh chỉnh ngưỡng (threshold)                                                                         |
|       | Viết báo cáo Dự án, chuẩn bị slide bảo vệ, quay video demo dự phòng                                                                                            |

---

## 8. Tiêu chí đánh giá / KPI

1. **Độ chính xác bóc tách citation (Extraction Accuracy):** % citation được Tầng 1 nhận diện đúng so với gán nhãn thủ công.
2. **Precision / Recall / F1-score phát hiện nguồn giả:** đo trên tập test có citation thật/giả đã biết trước (ground truth).
3. **Thời gian xử lý trung bình** cho 1 bài tiểu luận (đo hiệu năng, thể hiện tính ứng dụng thực tế).
4. **Đánh giá định tính từ GVHD/người dùng thử nghiệm** (ví dụ khảo sát nhanh 5–10 câu hỏi UX).
5. Demo Web App chạy ổn định, không lỗi khi xử lý file PDF thực tế đa dạng định dạng.

---

## 9. Rủi ro dự kiến & giải pháp

| Rủi ro                                                                | Giải pháp                                                                                     |
| ---------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------- |
| API học thuật giới hạn tốc độ (rate limit)                      | Cache kết quả, thêm cơ chế retry/backoff, dùng nhiều API dự phòng                      |
| Citation tiếng Việt không có trong CSDL quốc tế                  | Giới hạn phạm vi ở tài liệu tiếng Anh, nêu rõ giới hạn này trong báo cáo          |
| Định dạng citation đa dạng (APA/IEEE/MLA) khiến regex phức tạp | Giai đoạn đầu chỉ hỗ trợ 1–2 chuẩn phổ biến nhất, mở rộng dần                    |
| PDF có layout phức tạp (2 cột, scan ảnh) khó trích xuất        | Giới hạn input là PDF dạng text-based (không phải scan), nêu rõ trong scope             |
| Threshold similarity khó chọn chính xác                            | Thử nghiệm nhiều ngưỡng trên tập validation, vẽ đường ROC để chọn điểm tối ưu |

---

## 10. Kết quả mong đợi

- Một **pipeline Neuro-Symbolic hoàn chỉnh**, có thể tái sử dụng/mở rộng (đóng gói dạng module Python rõ ràng).
- Một **Web App demo** trực quan: GVHD tải PDF lên → nhận báo cáo có đánh dấu đỏ/vàng/xanh cho từng trích dẫn kèm giải thích lý do.
- Báo cáo Dự án trình bày rõ: cơ sở lý thuyết, kiến trúc hệ thống, số liệu thực nghiệm (Precision/Recall/F1), so sánh với baseline (ví dụ so với việc chỉ dùng 1 tầng đơn lẻ).
- **Điểm nhấn tạo ấn tượng với GVHD:** hệ thống không chỉ nói "đúng/sai" như một hộp đen, mà **giải thích được lý do** (explainable AI) — rất phù hợp xu hướng nghiên cứu AI đáng tin cậy (Trustworthy AI) hiện nay.

---

## 11. Tài liệu tham khảo gợi ý (điểm khởi đầu để khảo sát)

- Tài liệu API: arXiv API documentation, Semantic Scholar API documentation, CrossRef REST API documentation.
- Các bài báo về "LLM hallucination detection", "citation verification NLP", "neuro-symbolic AI".
- Các công cụ tương tự để tham khảo & so sánh: Turnitin AI detector, GPTZero, Scite.ai (mô hình tương tự về kiểm tra citation qua trích dẫn thực tế).

---

*Lưu ý: Đây là bản đề cương gợi ý — nhóm nên trao đổi trực tiếp với GVHD để tinh chỉnh phạm vi (đặc biệt là mục 3 và mục 5) trước khi bắt tay code, tránh làm dư hoặc thiếu so với kỳ vọng của giảng viên.*
