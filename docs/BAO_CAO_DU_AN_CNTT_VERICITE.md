<div align="center">

---

<div align="center">

---

## LỜI CẢM ƠN

Lời đầu tiên, nhóm thực hiện dự án chúng em xin bày tỏ lòng biết ơn sâu sắc và chân thành nhất đến giảng viên hướng dẫn – **Cô Võ Thị Kim Anh**. Trong suốt quá trình nghiên cứu, phân tích, thiết kế và hiện thực hóa đề tài thuộc học phần *"Dự án Công nghệ thông tin"*, cô đã luôn tận tình định hướng phương pháp luận khoa học, góp ý chuyên môn sâu sắc về kiến trúc hệ thống, quy chuẩn học thuật cũng như giải đáp kịp thời những vướng mắc kỹ thuật mà nhóm gặp phải. Nhờ sự dìu dắt nghiêm túc và tận tâm của cô, nhóm chúng em mới có thể hoàn thành trọn vẹn dự án **“Xây dựng hệ thống kiểm chứng trích dẫn học thuật và phát hiện 'Ảo giác nguồn tài liệu' áp dụng kiến trúc Neuro-Symbolic trên nền tảng FastAPI và ReactJS (Veri-Cite)”**.

Tiếp theo, chúng em xin gửi lời cảm ơn chân thành đến Ban Chủ nhiệm Khoa cùng toàn thể quý Thầy, Cô giảng viên **Khoa Công nghệ Thông tin – Trường Đại học Tôn Đức Thắng** đã trang bị cho chúng em nền tảng kiến thức vững chắc về Kỹ thuật Phần mềm, Trí tuệ Nhân tạo, Xử lý Ngôn ngữ Tự nhiên (NLP), Cơ sở dữ liệu và Phát triển ứng dụng Web hiện đại trong suốt những năm học tập tại trường. Học phần Dự án Công nghệ thông tin là cơ hội vô cùng quý báu giúp chúng em kết nối lý thuyết học thuật với bài toán thực tiễn cấp thiết của giáo dục đại học trong kỷ nguyên Trí tuệ Nhân tạo tạo sinh (Generative AI).

Chúng em cũng xin cảm ơn các tổ chức cung cấp cơ sở dữ liệu khoa học mở quốc tế bao gồm **CrossRef**, **Viện Trí tuệ Nhân tạo Allen (AI2 – Semantic Scholar)** và **OurResearch (OpenAlex)** vì đã duy trì các giao diện lập trình ứng dụng (API) mở, tạo điều kiện thuận lợi cho cộng đồng nghiên cứu xây dựng các công cụ bảo vệ tính liêm chính học thuật.

Mặc dù nhóm đã nỗ lực hết mình trong việc nghiên cứu lý thuyết, thiết kế kiến trúc, lập trình thực thi và xây dựng bộ dữ liệu thực nghiệm đối chuẩn, song do kiến thức chuyên ngành rộng lớn và thời gian thực hiện có hạn nên báo cáo khó tránh khỏi những thiếu sót nhất định. Nhóm chúng em rất mong nhận được những ý kiến đóng góp, nhận xét quý báu từ Cô hướng dẫn và Hội đồng chấm bảo vệ để hệ thống **Veri-Cite** ngày càng hoàn thiện hơn.

Chúng em xin chân thành cảm ơn!

*TP. Hồ Chí Minh, ngày ... tháng ... năm 2026*
**Nhóm tác giả thực hiện**
*(Ký tên và ghi rõ họ tên)*

**Lê Văn Triều An (52300002)** — **Võ Thanh Phong (52300050)**

---

## CÔNG TRÌNH ĐƯỢC HOÀN THÀNH TẠI TRƯỜNG ĐẠI HỌC TÔN ĐỨC THẮNG

Chúng tôi xin cam đoan đây là công trình nghiên cứu và phát triển phần mềm của riêng nhóm chúng tôi, được thực hiện dưới sự hướng dẫn khoa học của giảng viên **Võ Thị Kim Anh**. Các nội dung thiết kế kiến trúc, mã nguồn hệ thống, thuật toán kết hợp Neuro-Symbolic, bộ dữ liệu kiểm thử đối chuẩn và các kết quả thực nghiệm trình bày trong báo cáo này là hoàn toàn trung thực, do chính nhóm tác giả tự xây dựng, thực thi và chưa từng được công bố dưới bất kỳ hình thức nào trước đây.

Những số liệu thống kê, kết quả đo lường độ chính xác (Precision, Recall, F1-Score), độ trễ xử lý (Latency) và ma trận nhầm lẫn (Confusion Matrix) trong các bảng biểu phục vụ cho việc phân tích, nhận xét, đánh giá được chính nhóm tác giả thu thập từ quá trình thực nghiệm thực tế trên hệ thống Veri-Cite và có ghi rõ nguồn gốc xuất xứ trong phần tài liệu tham khảo cũng như thẻ dữ liệu (Dataset Card).

Ngoài ra, trong báo cáo có sử dụng một số khái niệm lý thuyết, mô hình ngôn ngữ tiền huấn luyện mã nguồn mở (Sentence-BERT, Cross-Encoder NLI), chuẩn trích dẫn quốc tế (APA 7th Edition, IEEE) và tài liệu kỹ thuật của các tác giả, tổ chức nghiên cứu khác đều được trích dẫn và chú thích nguồn gốc đầy đủ theo đúng quy định về liêm chính học thuật.

**Nếu phát hiện có bất kỳ sự gian lận, sao chép mã nguồn trái phép hoặc bịa đặt số liệu nào, chúng tôi xin hoàn toàn chịu trách nhiệm về nội dung báo cáo của mình.** Trường Đại học Tôn Đức Thắng không liên quan đến những vi phạm tác quyền, bản quyền do chúng tôi gây ra trong quá trình thực hiện (nếu có).

*TP. Hồ Chí Minh, ngày ... tháng ... năm 2026*
**Nhóm tác giả thực hiện**
*(Ký tên và ghi rõ họ tên)*

**Lê Văn Triều An (52300002)**
**Võ Thanh Phong (52300050)**

---

## XÂY DỰNG HỆ THỐNG KIỂM CHỨNG TRÍCH DẪN HỌC THUẬT VÀ PHÁT HIỆN "ẢO GIÁC NGUỒN TÀI LIỆU" ÁP DỤNG KIẾN TRÚC NEURO-SYMBOLIC TRÊN NỀN TẢNG FASTAPI VÀ REACTJS (VERI-CITE)

### TÓM TẮT

Báo cáo này trình bày toàn bộ quá trình khảo sát nghiệp vụ, nghiên cứu cơ sở lý thuyết, phân tích yêu cầu, thiết kế kiến trúc, thực thi phần mềm, triển khai container hóa và đánh giá thực nghiệm cho dự án **Veri-Cite** – hệ thống tự động kiểm chứng trích dẫn học thuật và phát hiện hiện tượng *"Ảo giác nguồn tài liệu" (Citation & Source Hallucination)* trong tiểu luận, báo cáo nghiên cứu của sinh viên dựa trên kiến trúc lai **Neuro-Symbolic AI**.

Trong bối cảnh các Mô hình Ngôn ngữ Lớn (Large Language Models – LLMs) như ChatGPT, Gemini, Claude ngày càng được sinh viên sử dụng rộng rãi để hỗ trợ viết báo cáo học thuật, hiện tượng LLM tự động sinh ra các trích dẫn giả mạo (bài báo không tồn tại, ghép sai tên tác giả/năm xuất bản, viện dẫn sai lệch ngữ cảnh khoa học của bài báo gốc, hoặc chèn trích dẫn ma không có trong danh mục tham khảo) đã trở thành một thách thức nghiêm trọng đối với giảng viên và các cơ sở giáo dục đại học. Việc rà soát thủ công từng trích dẫn trên hàng chục bài tiểu luận tiêu tốn rất nhiều thời gian và dễ bỏ sót các sai phạm tinh vi về mặt ngữ nghĩa.

Để giải quyết triệt để bài toán trên mà không phụ thuộc vào các hộp đen LLM đắt đỏ và thiếu tính giải thích, nhóm nghiên cứu thiết kế và xây dựng **Veri-Cite** theo kiến trúc **Neuro-Symbolic 4 tầng (4-Tier Pipeline)**:

1. **Tầng 1 – Symbolic Parser & Citation Mapper:** Sử dụng thư viện `PyMuPDF` kết hợp hệ thống biểu thức chính quy (Regex) nâng cao và thuật toán chuẩn hóa dấu Unicode Tiếng Việt/Tiếng Anh để bóc tách cấu trúc PDF, phân tách thân bài và danh mục tài liệu tham khảo theo chuẩn **IEEE** và **APA 7**, đồng thời thực hiện ghép cặp lưỡng phân hai chiều (Bidirectional Bipartite Mapping) nhằm phát hiện tức thời lỗi *Trích dẫn ma (Forward Ghost Citations)* và *Tài liệu tham khảo mồ côi (Backward Orphan References)*.
2. **Tầng 2 – Multi-Source Link & Existence Validator:** Thiết lập cơ chế truy vấn thác đổ (Cascading Lookup) kết hợp đa luồng (`ThreadPoolExecutor`) qua 3 cơ sở dữ liệu khoa học mở uy tín nhất thế giới (**CrossRef REST API**, **Semantic Scholar Graph API**, **OpenAlex API**) cùng bộ nhớ đệm bền vững SQLite (`api_cache` với cơ chế kiểm toán nguồn gốc và TTL) và thuật toán so khớp mờ đa chiều (`FuzzyMatcher` dùng khoảng cách Levenshtein/Jaro-Winkler và Token Jaccard) để phát hiện lỗi *Nguồn bịa đặt hoàn toàn (Type 1 Fabricated)* và *Sai lệch siêu dữ liệu (Type 2 Metadata Mismatch)*.
3. **Tầng 3 – Neuro Semantic Similarity & NLI Checker:** Triển khai cơ chế nạp lười kép (*Dual-Model Lazy Loading*) kết hợp mô hình `all-MiniLM-L6-v2` (tiếng Anh) và `paraphrase-multilingual-MiniLM-L12-v2` (đa ngôn ngữ, hỗ trợ đối sánh đơn ngữ Việt – Việt và xuyên ngôn ngữ Việt – Anh) cùng mô hình suy diễn ngôn ngữ tự nhiên `cross-encoder/nli-MiniLM2-L6-H768` để đánh giá độ tương đồng ngữ nghĩa phân đoạn (*Chunked Cosine Similarity*) và quan hệ kéo theo/mâu thuẫn (*Entailment/Contradiction*) giữa câu khẳng định trong thân bài với tóm tắt (Abstract) của công trình gốc, giúp phát hiện chính xác lỗi *Bóp méo ngữ cảnh trích dẫn (Type 3 Context Mismatch)*.
4. **Tầng 4 – Neuro-Symbolic Decision Engine & Explainable AI (XAI):** Hợp nhất toàn bộ bằng chứng định lượng và biểu tượng thông qua ma trận 8 quy tắc quyết định ưu tiên tường minh, tính toán **Điểm Liêm chính Học thuật (Academic Integrity Score: 0–100)** và tự động sinh lời giải thích XAI bằng ngôn ngữ tự nhiên kèm khuyến nghị hành động cụ thể cho từng trích dẫn.

Về mặt công nghệ thực thi, phần **Backend** được xây dựng bằng ngôn ngữ **Python 3.11+** trên nền tảng **FastAPI**, sử dụng **SQLite (chế độ WAL)** để lưu trữ bền vững tài liệu, báo cáo, người dùng, cấu hình hệ thống và nhật ký kiểm toán, hỗ trợ truyền phát tiến độ phân tích thời gian thực qua giao thức **Server-Sent Events (SSE)** và xuất báo cáo kiểm toán định dạng PDF chuyên nghiệp. Phần **Frontend** được xây dựng bằng **ReactJS (React 19), TypeScript, Vite và Tailwind CSS** theo ngôn ngữ thiết kế *Editorial SaaS* tối giản, hỗ trợ giao diện Sáng/Tối (Light/Dark Mode), cung cấp đầy đủ phân hệ cho Người dùng (Giảng viên/Sinh viên) và bảng điều khiển Quản trị viên (Admin Panel 9 phân hệ: Dashboard KPI, Quản lý người dùng RBAC, Quản lý tài liệu, Rà soát & Ghi đè trích dẫn, Giám sát Pipeline & Jobs, Cấu hình hệ thống, Nhật ký kiểm toán Audit Logs và Phân tích thống kê).

Hệ thống đã được đóng gói hoàn chỉnh bằng **Docker & Docker Compose**, kiểm thử tự động theo phương pháp phát triển hướng kiểm thử (TDD) với **346 hàm kiểm thử tự động (`362` ca kiểm thử thực thi trên 17 bộ kịch bản, mở rộng từ 311 tests ở giai đoạn giữa kỳ)** đạt tỷ lệ vượt qua 100%, và đánh giá thực nghiệm trên bộ dữ liệu đối chuẩn **VeriCite Ground Truth Benchmark** (nâng cấp từ 45 tài liệu ở giữa kỳ lên **76 tài liệu PDF**, 300 mẫu kiểm chứng chia theo thuật toán chống rò rỉ 11 cụm thực thể độc lập). Kết quả thực nghiệm cuối kỳ ghi nhận sự bứt phá vượt bậc so với mốc giữa kỳ: Tầng 1 nâng Recall bóc tách References từ 50.0% lên **100.0% (F1-Score đạt 100.0%)**, Tầng 4 Decision Engine đạt **100.0% Macro F1 (0.004 ms/quyết định)**, và toàn bộ Pipeline End-to-End nâng điểm F1 phát hiện sai phạm nhị phân (Binary Defect F1) từ 81.5% lên **97.9% trên tập `ALL` (`Precision: 95.8%`, `Recall: 100.0%`, `Overall Accuracy: 96.5%`, `Macro F1: 95.4%`; trên tập `Frozen Test`: `Binary Defect F1: 96.0%`, `Accuracy: 93.3%`)**, đồng thời rút ngắn thời gian xử lý trung bình mỗi tài liệu khi vận hành với bộ nhớ đệm (`e2e_replay`) xuống **`229.36 ms/tài liệu`** (Trung vị **`63.37 ms`**).

---

## AUTOMATED ACADEMIC CITATION VERIFICATION AND SOURCE HALLUCINATION DETECTION SYSTEM IN STUDENT ESSAYS VIA NEURO-SYMBOLIC LOGIC CHECKERS (VERI-CITE)

### ABSTRACT

This report presents the comprehensive process of business domain analysis, theoretical research, system requirements specification, architectural design, software implementation, containerized deployment, and empirical evaluation for the **Veri-Cite** project—an automated academic citation verification and *"Source Hallucination"* detection system designed for student essays and research manuscripts using a hybrid **Neuro-Symbolic AI** architecture.

With the rapid proliferation of Large Language Models (LLMs) such as ChatGPT, Gemini, and Claude in higher education, students increasingly rely on generative AI to draft essays and literature reviews. A critical vulnerability of these models is **citation hallucination**: LLMs frequently fabricate non-existent papers, invent plausible-looking DOIs, conflate author names and publication years, cite real papers to support claims that contradict the source's actual findings, or insert in-text citation markers without corresponding bibliography entries. Manual verification by instructors is prohibitively time-consuming and prone to overlooking subtle semantic distortions.

To address this challenge with high precision, zero external claim leakage, and full explainability, our team designed and implemented **Veri-Cite** around a **4-Tier Neuro-Symbolic Pipeline**:

1. **Tier 1 – Symbolic Parser & Citation Mapper:** Leverages `PyMuPDF` alongside advanced regular expressions and Unicode diacritic normalization (supporting both English and Vietnamese academic conventions) to extract document layout, segment body text from reference lists in **IEEE** and **APA 7** formats, and perform bidirectional bipartite matching between in-text markers and bibliography entries to detect *Forward Ghost Citations* and *Backward Orphan References* (Type 4 errors).
2. **Tier 2 – Multi-Source Link & Existence Validator:** Implements a concurrent, polite-pool cascading lookup engine across three authoritative open scholarly registries (**CrossRef REST API**, **Semantic Scholar Academic Graph API**, and **OpenAlex REST API**), backed by a persistent SQLite provenance-audited cache (`api_cache` with configurable TTL) and a multi-dimensional fuzzy matcher (combining Jaro-Winkler/Levenshtein ratios, Token Jaccard similarity, author name permutation hypotheses, and ±1 year preprint tolerance) to distinguish *Completely Fabricated Sources (Type 1)* from *Metadata Discrepancies (Type 2)*.
3. **Tier 3 – Neuro Semantic Similarity & NLI Checker:** Employs a dual-model lazy-loading architecture pairing `sentence-transformers/all-MiniLM-L6-v2` (monolingual English) and `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (supporting Vietnamese and cross-lingual Vietnamese–English semantic alignment), combined with a Cross-Encoder Natural Language Inference model (`cross-encoder/nli-MiniLM2-L6-H768`). By computing chunked max-pooled cosine similarity and 3-way NLI probabilities (*entailment, neutral, contradiction*) entirely on-premise, Tier 3 accurately identifies *Contextual Distortions / Out-of-Context Citations (Type 3)*.
4. **Tier 4 – Neuro-Symbolic Decision Engine & Explainable AI (XAI):** Synthesizes symbolic and neural evidence through an 8-rule priority decision matrix, computes a quantitative **Academic Integrity Score (0–100)** with capped penalty breakdowns, and generates human-readable XAI explanations and actionable remediation guidance for every citation.

The **Backend** is engineered in **Python 3.11+** using **FastAPI**, **Pydantic v2**, and **SQLite (WAL mode)**, featuring real-time progress streaming via **Server-Sent Events (SSE)**, JWT-based Role-Based Access Control (`admin`, `lecturer`, `student`), and automated PDF audit report generation. The **Frontend** is built with **React 19, TypeScript, Vite, and Tailwind CSS** featuring an editorial Zinc-based design system with adaptive Dark/Light themes, interactive citation drawers, and a comprehensive 9-module **Admin Panel**.

The entire platform is containerized via **Docker and Docker Compose**, verified by **346 automated Pytest test functions (362 executed test cases across 17 test suites**, expanded from 311 tests at midterm), and benchmarked against the **VeriCite Ground Truth Dataset** (76 PDFs, 300 benchmark citations) using a strict 11-cluster Union-Find Anti-Leakage split. Empirical evaluations demonstrate **100.0% F1** on Tier 1 controlled extraction (improving reference extraction recall from 50.0% at midterm to 100.0%), **100.0% Macro F1** on Tier 4 symbolic decision fixtures (85 fixtures), and **96.5% overall accuracy (95.4% Multi-Class Macro F1; 97.9% Binary Defect F1 with 100.0% Defect Recall on the full `ALL` split, and 93.3% accuracy / 96.0% Binary Defect F1 on the isolated `Frozen Test` split, up from 81.5% at midterm)** across the end-to-end pipeline with an average cached replay latency of **229.36 ms/document** (median **63.37 ms**).

---

## MỤC LỤC

- [LỜI CẢM ƠN](#lời-cảm-ơn)
- [CÔNG TRÌNH ĐƯỢC HOÀN THÀNH TẠI TRƯỜNG ĐẠI HỌC TÔN ĐỨC THẮNG](#công-trình-được-hoàn-thành-tại-trường-đại-học-tôn-đức-thắng)
- [TÓM TẮT](#tóm-tắt)
- [ABSTRACT](#abstract)
- [DANH MỤC HÌNH VẼ](#danh-mục-hình-vẽ)
- [DANH MỤC BẢNG BIỂU](#danh-mục-bảng-biểu)
- [DANH MỤC CÁC CHỮ VIẾT TẮT](#danh-mục-các-chữ-viết-tắt)
- [CHƯƠNG 1. MỞ ĐẦU](#chương-1-mở-đầu)
  - [1.1 Lý do chọn đề tài](#11-lý-do-chọn-đề-tài)
  - [1.2 Mục tiêu thực hiện đề tài](#12-mục-tiêu-thực-hiện-đề-tài)
  - [1.3 Đối tượng và phạm vi nghiên cứu](#13-đối-tượng-và-phạm-vi-nghiên-cứu)
    - [1.3.1 Đối tượng nghiên cứu](#131-đối-tượng-nghiên-cứu)
    - [1.3.2 Phạm vi nghiên cứu](#132-phạm-vi-nghiên-cứu)
  - [1.4 Phương pháp nghiên cứu](#14-phương-pháp-nghiên-cứu)
    - [1.4.1 Nghiên cứu lý thuyết](#141-nghiên-cứu-lý-thuyết)
    - [1.4.2 Nghiên cứu thực nghiệm](#142-nghiên-cứu-thực-nghiệm)
    - [1.4.3 Phương pháp đánh giá](#143-phương-pháp-đánh-giả)
  - [1.5 Ý nghĩa nghiên cứu](#15-ý-nghĩa-nghiên-cứu)
  - [1.6 Bố cục báo cáo](#16-bố-cục-báo-cáo)
  - [1.7 Quá trình hình thành ý tưởng và Tiến hóa Kiến trúc Giải pháp](#17-quá-trình-hình-thành-ý-tưởng-và-tiến-hóa-kiến-trúc-giải-pháp)
- [CHƯƠNG 2. TỔNG QUAN](#chương-2-tổng-quan)
  - [2.1 Khảo sát thực trạng kiểm tra trích dẫn học thuật và vấn đề &#34;Ảo giác nguồn tài liệu&#34; hiện nay](#21-khảo-sát-thực-trạng-kiểm-tra-trích-dẫn-học-thuật-và-vấn-đề-ảo-giác-nguồn-tài-liệu-hiện-nay)
    - [2.1.1 Tổng quan về trích dẫn học thuật và tác động của AI tạo sinh](#211-tổng-quan-về-trích-dẫn-học-thuật-và-tác-động-của-ai-tạo-sinh)
    - [2.1.2 Phân loại 4 dạng &#34;Ảo giác trích dẫn&#34; (Taxonomy of Citation Hallucinations)](#212-phân-loại-4-dạng-ảo-giác-trích-dẫn-taxonomy-of-citation-hallucinations)
    - [2.1.3 Khảo sát các hệ thống và công cụ liên quan trên thế giới](#213-khảo-sát-các-hệ-thống-và-công-cụ-liên-quan-trên-thế-giới)
    - [2.1.4 Những thách thức đặt ra trong thực tế](#214-những-thách-thức-đặt-ra-trong-thực-tế)
  - [2.2 Giải pháp đề xuất: Kiến trúc Neuro-Symbolic Veri-Cite](#22-giải-pháp-đề-xuất-kiến-trúc-neuro-symbolic-veri-cite)
  - [2.3 Quy trình lập kế hoạch thực hiện dự án](#23-quy-trình-lập-kế-hoạch-thực-hiện-dự-án)
  - [2.4 Chức năng nghiệp vụ và Yêu cầu hệ thống](#24-chức-năng-nghiệp-vụ-và-yêu-cầu-hệ-thống)
    - [2.4.1 Chức năng người dùng (Giảng viên &amp; Sinh viên)](#241-chức-năng-người-dùng-giảng-viên--sinh-viên)
    - [2.4.2 Chức năng người quản trị (System Administrator)](#242-chức-năng-người-quản-trị-system-administrator)
    - [2.4.3 Yêu cầu hệ thống](#243-yêu-cầu-hệ-thống)
    - [2.4.4 Lựa chọn giải pháp và công nghệ](#244-lựa-chọn-giải-pháp-và-công-nghệ)
  - [2.5 Kết quả mong muốn đạt được](#25-kết-quả-mong-muốn-đạt-được)
- [CHƯƠNG 3. TÌM HIỂU CÔNG NGHỆ THỰC HIỆN](#chương-3-tìm-hiểu-công-nghệ-thực-hiện)
  - [3.1 Công nghệ Front-end](#31-công-nghệ-front-end)
    - [3.1.1 ReactJS (React 19) và TypeScript](#311-reactjs-react-19-và-typescript)
    - [3.1.2 Ưu điểm và nhược điểm của ReactJS kết hợp TypeScript](#312-ưu-điểm-và-nhược-điểm-của-reactjs-kết-hợp-typescript)
    - [3.1.3 Công cụ xây dựng Vite và Tailwind CSS](#313-công-cụ-xây-dựng-vite-và-tailwind-css)
    - [3.1.4 Giao thức Server-Sent Events (SSE) trong theo dõi tiến độ thời gian thực](#314-giao-thức-server-sent-events-sse-trong-theo-dõi-tiến-độ-thời-gian-thực)
  - [3.2 Công nghệ Back-end](#32-công-nghệ-back-end)
    - [3.2.1 Ngôn ngữ Python và nền tảng FastAPI](#321-ngôn-ngữ-python-và-nền-tảng-fastapi)
    - [3.2.2 Ưu điểm và nhược điểm của FastAPI](#322-ưu-điểm-và-nhược-điểm-của-fastapi)
    - [3.2.3 Pydantic v2 và Uvicorn ASGI Server](#323-pydantic-v2-và-uvicorn-asgi-server)
    - [3.2.4 Cơ chế xác thực JWT (JSON Web Token) và mã hóa mật khẩu Bcrypt](#324-cơ-chế-xác-thực-jwt-json-web-token-và-mã-hóa-mật-khẩu-bcrypt)
  - [3.3 Công nghệ Xử lý văn bản và Trí tuệ nhân tạo Neuro-Symbolic](#33-công-nghệ-xử-lý-văn-bản-và-trí-tuệ-nhân-tạo-neuro-symbolic)
    - [3.3.1 PyMuPDF (fitz) và kỹ thuật bóc tách bố cục tài liệu PDF](#331-pymupdf-fitz-và-kỹ-thuật-bóc-tách-bố-cục-tài-liệu-pdf)
    - [3.3.2 Biểu thức chính quy (Regex), Chuẩn hóa Unicode NFD và Thuật toán so khớp mờ (Fuzzy Matching)](#332-biểu-thức-chính-quy-regex-chuẩn-hóa-unicode-nfd-và-thuật-toán-so-khớp-mờ-fuzzy-matching)
    - [3.3.3 Mô hình Sentence-BERT (Đơn ngữ &amp; Đa ngôn ngữ Việt - Anh) và Độ đo Cosine Similarity](#333-mô-hình-sentence-bert-đơn-ngữ--đa-ngôn-ngữ-việt---anh-và-độ-đo-cosine-similarity)
    - [3.3.4 Mô hình Suy luận Ngôn ngữ Tự nhiên Cross-Encoder NLI](#334-mô-hình-suy-luận-ngôn-ngữ-tự-nhiên-cross-encoder-nli)
    - [3.3.5 Kiến trúc Neuro-Symbolic AI và Trí tuệ nhân tạo khả giải (Explainable AI - XAI)](#335-kiến-trúc-neuro-symbolic-ai-và-trí-tuệ-nhân-tạo-khả-giải-explainable-ai---xai)
  - [3.4 Cơ sở dữ liệu](#34-cơ-sở-dữ-liệu)
    - [3.4.1 Hệ quản trị cơ sở dữ liệu SQLite (Chế độ Write-Ahead Logging - WAL)](#341-hệ-quản-trị-cơ-sở-dữ-liệu-sqlite-chế-độ-write-ahead-logging---wal)
    - [3.4.2 Ưu điểm và nhược điểm của SQLite trong kiến trúc Veri-Cite](#342-ưu-điểm-và-nhược-điểm-của-sqlite-trong-kiến-trúc-veri-cite)
  - [3.5 Hệ sinh thái API Học thuật Mở và Công cụ Tài liệu hóa API](#35-hệ-sinh-thái-api-học-thuật-mở-và-công-cụ-tài-liệu-hóa-api)
    - [3.5.1 CrossRef REST API, Semantic Scholar Graph API và OpenAlex REST API](#351-crossref-rest-api-semantic-scholar-graph-api-và-openalex-rest-api)
    - [3.5.2 Google AI Studio (Gemini API) cho tự động hóa dữ liệu kiểm thử](#352-google-ai-studio-gemini-api-cho-tự-động-hóa-dữ-liệu-kiểm-thử)
    - [3.5.3 Swagger và Swagger UI (OpenAPI 3.1)](#353-swagger-và-swagger-ui-openapi-31)
    - [3.5.4 Ưu điểm và nhược điểm của Swagger và Swagger UI](#354-ưu-điểm-và-nhược-điểm-của-swagger-và-swagger-ui)
- [CHƯƠNG 4. THIẾT KẾ HỆ THỐNG](#chương-4-thiết-kế-hệ-thống)
  - [4.1 Cấu trúc của hệ thống](#41-cấu-trúc-của-hệ-thống)
  - [4.2 Sơ đồ cấu trúc của hệ thống](#42-sơ-đồ-cấu-trúc-của-hệ-thống)
  - [4.3 Mô tả nghiệp vụ](#43-mô-tả-nghiệp-vụ)
    - [4.3.1 Quản trị viên hệ thống (Admin)](#431-quản-trị-viên-hệ-thống-admin)
    - [4.3.2 Giảng viên / Người kiểm duyệt (Lecturer)](#432-giảng-viên--người-kiểm-duyệt-lecturer)
    - [4.3.3 Sinh viên / Nhà nghiên cứu (Student)](#433-sinh-viên--nhà-nghiên-cứu-student)
    - [4.3.4 Quy trình tải lên và kiểm chứng tiểu luận PDF bất đồng bộ](#434-quy-trình-tải-lên-và-kiểm-chứng-tiểu-luận-pdf-bất-đồng-bộ)
    - [4.3.5 Quy trình phân tích liên thông 4 tầng Neuro-Symbolic](#435-quy-trình-phân-tích-liên-thông-4-tầng-neuro-symbolic)
    - [4.3.6 Quy trình rà soát và ghi đè phán quyết trích dẫn (Admin Citation Override)](#436-quy-trình-rà-soát-và-ghi-đè-phán-quyết-trích-dẫn-admin-citation-override)
  - [4.4 Sơ đồ Use Case](#44-sơ-đồ-use-case)
    - [4.4.1 Xác định các Use Case](#441-xác-định-các-use-case)
    - [4.4.2 Sơ đồ Use Case tổng quát](#442-sơ-đồ-use-case-tổng-quát)
  - [4.5 Đặc tả các Use Case](#45-đặc-tả-các-use-case)
    - [4.5.1 Use case Đăng nhập hệ thống (UC01)](#451-use-case-đăng-nhập-hệ-thống-uc01)
    - [4.5.2 Use case Đăng ký tài khoản mới (UC02)](#452-use-case-đăng-ký-tài-khoản-mới-uc02)
    - [4.5.3 Use case Tải lên tiểu luận PDF và phân tích bất đồng bộ qua SSE (UC05)](#453-use-case-tải-lên-tiểu-luận-pdf-và-phân-tích-bất-đồng-bộ-qua-sse-uc05)
    - [4.5.4 Use case Xem báo cáo kiểm chứng và giải thích XAI chi tiết (UC07)](#454-use-case-xem-báo-cáo-kiểm-chứng-và-giải-thích-xai-chi-tiết-uc07)
    - [4.5.5 Use case Lọc và tìm kiếm trích dẫn theo trạng thái/từ khóa (UC08)](#455-use-case-lọc-và-tìm-kiếm-trích-dẫn-theo-trạng-thái-từ-khóa-uc08)
    - [4.5.6 Use case Xuất báo cáo kiểm toán ra tệp PDF (UC09)](#456-use-case-xuất-báo-cáo-kiểm-toán-ra-tệp-pdf-uc09)
    - [4.5.7 Use case Quản lý người dùng: Thêm mới, Phân quyền và Khóa tài khoản (UC14)](#457-use-case-quản-lý-người-dùng-thêm-mới-phân-quyền-và-khóa-tài-khoản-uc14)
    - [4.5.8 Use case Xóa người dùng và Chuyển giao quyền sở hữu tài liệu (UC16)](#458-use-case-xóa-người-dùng-và-chuyển-giao-quyền-sở-hữu-tài-liệu-uc16)
    - [4.5.9 Use case Quản lý tài liệu toàn hệ thống và Xóa hàng loạt (UC17)](#459-use-case-quản-lý-tài-liệu-toàn-hệ-thống-và-xóa-hàng-loạt-uc17)
    - [4.5.10 Use case Ghi đè kết quả đánh giá trích dẫn (Citation Override) (UC19)](#4510-use-case-ghi-đè-kết-quả-đánh-giá-trích-dẫn-citation-override-uc19)
    - [4.5.11 Use case Giám sát Pipeline, Hủy Background Job và Xóa Cache (UC21)](#4511-use-case-giám-sát-pipeline-hủy-background-job-và-xóa-cache-uc21)
    - [4.5.12 Use case Cấu hình tham số hệ thống thời gian thực (UC23)](#4512-use-case-cấu-hình-tham-số-hệ-thống-thời-gian-thực-uc23)
  - [4.6 Thiết kế chi tiết các thuật toán lõi trong Pipeline Neuro-Symbolic](#46-thiết-kế-chi-tiết-các-thuật-toán-lõi-trong-pipeline-neuro-symbolic)
  - [4.7 Thiết kế cơ sở dữ liệu](#47-thiết-kế-cơ-sở-dữ-liệu)
    - [4.7.1 Sơ đồ thực thể liên kết (ERD) của cơ sở dữ liệu ứng dụng (`documents.db`)](#471-sơ-đồ-thực-thể-liên-kết-erd-của-cơ-sở-dữ-liệu-ứng-dụng-documentsdb)
    - [4.7.2 Sơ đồ cơ sở dữ liệu bộ nhớ đệm học thuật (`api_cache.db`)](#472-sơ-đồ-cơ-sở-dữ-liệu-bộ-nhớ-đệm-học-thuật-api_cachedb)
    - [4.7.3 Đặc tả chi tiết các bảng dữ liệu](#473-đặc-tả-chi-tiết-các-bảng-dữ-liệu)
- [CHƯƠNG 5. THỰC THI HỆ THỐNG](#chương-5-thực-thi-hệ-thống)
  - [5.1 Phần giao diện (Frontend)](#51-phần-giao-diện-frontend)
    - [5.1.1 Hệ thống Design System và Giao diện Đăng nhập / Đăng ký](#511-hệ-thống-design-system-và-giao-diện-đăng-nhập--đăng-ký)
    - [5.1.2 Giao diện Tổng quan (Dashboard) và Tải lên tiểu luận PDF](#512-giao-diện-tổng-quan-dashboard-và-tải-lên-tiểu-luận-pdf)
    - [5.1.3 Giao diện Tiến trình Phân tích Thời gian thực (Analysis Progress Modal)](#513-giao-diện-tiến-trình-phân-tích-thời-gian-thực-analysis-progress-modal)
    - [5.1.4 Giao diện Báo cáo Kiểm chứng Trích dẫn và Ngăn kéo Giải thích XAI](#514-giao-diện-báo-cáo-kiểm-chứng-trích-dẫn-và-ngăn-kéo-giải-thích-xai)
    - [5.1.5 Giao diện Quản lý Tài liệu, Lịch sử và Cài đặt Phân tích](#515-giao-diện-quản-lý-tài-liệu-lịch-sử-và-cài-đặt-phân-tích)
    - [5.1.6 Giao diện Quản trị viên Hệ thống (Admin Panel)](#516-giao-diện-quản-trị-viên-hệ-thống-admin-panel)
  - [5.2 Phần hệ thống (Backend &amp; Core Engine Services)](#52-phần-hệ-thống-backend--core-engine-services)
    - [5.2.1 Phân hệ Xác thực và Quản lý Phiên (Auth &amp; Security Service)](#521-phân-hệ-xác-thực-và-quản-lý-phiên-auth--security-service)
    - [5.2.2 Phân hệ Tầng 1 – Symbolic Parser &amp; Citation Mapper Service](#522-phân-hệ-tầng-1--symbolic-parser--citation-mapper-service)
    - [5.2.3 Phân hệ Tầng 2 – Link &amp; Existence Validator Service](#523-phân-hệ-tầng-2--link--existence-validator-service)
    - [5.2.4 Phân hệ Tầng 3 – Neuro Similarity &amp; NLI Checker Service](#524-phân-hệ-tầng-3--neuro-similarity--nli-checker-service)
    - [5.2.5 Phân hệ Tầng 4 – Decision Engine, Score Calculator &amp; PDF Report Service](#525-phân-hệ-tầng-4--decision-engine-score-calculator--pdf-report-service)
    - [5.2.6 Phân hệ Quản lý Tác vụ Bất đồng bộ (Job Manager &amp; SSE Service)](#526-phân-hệ-quản-lý-tác-vụ-bất-đồng-bộ-job-manager--sse-service)
    - [5.2.7 Phân hệ Quản trị Hệ thống (Admin Service &amp; Runtime Config)](#527-phân-hệ-quản-trị-hệ-thống-admin-service--runtime-config)
    - [5.2.8 Trích đoạn Mã nguồn Lõi và Phân tích Sự cố Kỹ thuật thực tế (Post-Mortem)](#528-trích-đoạn-mã-nguồn-lõi-và-phân-tích-sự-cố-kỹ-thuật-thực-tế-post-mortem)
- [CHƯƠNG 6. TRIỂN KHAI VÀ KIỂM THỬ HỆ THỐNG](#chương-6-triển-khai-và-kiểm-thử-hệ-thống)
  - [6.1 Triển khai hệ thống trên Docker và Docker Compose](#61-triển-khai-hệ-thống-trên-docker-và-docker-compose)
  - [6.2 Triển khai đường hầm Ngrok và Kết nối Front-end với Back-end API](#62-triển-khai-đường-hầm-ngrok-và-kết-nối-front-end-với-back-end-api)
  - [6.3 Quy trình Tích hợp Liên tục (CI/CD Pipeline)](#63-quy-trình-tích-hợp-liên-tục-cicd-pipeline)
  - [6.4 Kiểm thử phần mềm (Unit, Integration &amp; System Testing)](#64-kiểm-thử-phần-mềm-unit-integration--system-testing)
  - [6.5 Thực nghiệm và Đánh giá hiệu năng trên tập dữ liệu Benchmark](#65-thực-nghiệm-và-đánh-giá-hiệu-năng-trên-tập-dữ-liệu-benchmark)
    - [6.5.5 Đối chiếu sự bứt phá hiệu năng từ Báo cáo Giữa kỳ đến Báo cáo Cuối kỳ](#655-đối-chiếu-sự-bứt-phá-hiệu-năng-từ-báo-cáo-giữa-kỳ-đến-báo-cáo-cuối-kỳ)
- [CHƯƠNG 7. KẾT LUẬN](#chương-7-kết-luận)
  - [7.1 Kết luận](#71-kết-luận)
    - [7.1.1 Những vấn đề đạt được](#711-những-vấn-đề-đạt-được)
    - [7.1.2 Những vấn đề chưa đạt được](#712-những-vấn-đề-chưa-đạt-được)
    - [7.1.3 Thuận lợi và khó khăn](#713-thuận-lợi-và-khó-khăn)
  - [7.2 Hướng phát triển trong tương lai](#72-hướng-phát-triển-trong-tương-lai)
- [TÀI LIỆU THAM KHẢO](#tài-liệu-tham-khảo)
- [PHỤ LỤC](#phụ-lục)

---

## DANH MỤC HÌNH VẼ

- **Hình 2.1:** Sơ đồ phân loại 4 nhóm lỗi "Ảo giác trích dẫn" (Citation Hallucination Taxonomy) trong văn bản học thuật.
- **Hình 2.2:** Sơ đồ luồng tư duy phương pháp luận Neuro-Symbolic của hệ thống Veri-Cite.
- **Hình 3.1:** Cơ chế hoạt động của Virtual DOM và kiến trúc Component trong React 19.
- **Hình 3.2:** Mô hình truyền phát sự kiện một chiều qua giao thức Server-Sent Events (SSE).
- **Hình 3.3:** Kiến trúc Bi-Encoder (Sentence-BERT) kết hợp định tuyến đa ngôn ngữ và Cross-Encoder (NLI) tại Tầng 3.
- **Hình 3.4:** Giao diện tài liệu hóa tự động OpenAPI 3.1 trên Swagger UI của Veri-Cite.
- **Hình 4.1:** Sơ đồ kiến trúc tổng thể của hệ thống Veri-Cite (System Architecture Diagram).
- **Hình 4.2:** Sơ đồ luồng dữ liệu qua 4 tầng xử lý Neuro-Symbolic (4-Tier Pipeline Data Flow).
- **Hình 4.3:** Sơ đồ mô tả quy trình nghiệp vụ tải lên và phân tích tiểu luận PDF bất đồng bộ.
- **Hình 4.4:** Sơ đồ mô tả quy trình nghiệp vụ kiểm chứng thác đổ đa CSDL và đối sánh ngữ nghĩa.
- **Hình 4.5:** Sơ đồ mô tả quy trình nghiệp vụ rà soát và ghi đè phán quyết trích dẫn của Quản trị viên.
- **Hình 4.6:** Sơ đồ Use Case tổng quát của hệ thống Veri-Cite.
- **Hình 4.7:** Sơ đồ Use Case phân rã cho tác nhân Người dùng (Giảng viên & Sinh viên).
- **Hình 4.8:** Sơ đồ Use Case phân rã cho tác nhân Quản trị viên (System Administrator).
- **Hình 4.9:** Sequence Diagram của UC01 – Đăng nhập xác thực JWT.
- **Hình 4.10:** Activity Diagram của UC01 – Đăng nhập xác thực JWT.
- **Hình 4.11:** Sequence Diagram của UC02 – Đăng ký tài khoản người dùng mới.
- **Hình 4.12:** Activity Diagram của UC02 – Đăng ký tài khoản người dùng mới.
- **Hình 4.13:** Sequence Diagram của UC05 – Tải lên tiểu luận PDF và phân tích bất đồng bộ qua SSE.
- **Hình 4.14:** Activity Diagram của UC05 – Tải lên tiểu luận PDF và phân tích bất đồng bộ qua SSE.
- **Hình 4.15:** Sequence Diagram của UC07 – Xem báo cáo kiểm chứng trích dẫn và giải thích XAI.
- **Hình 4.16:** Activity Diagram của UC07 – Xem báo cáo kiểm chứng trích dẫn và giải thích XAI.
- **Hình 4.17:** Sequence Diagram của UC08 – Lọc và tìm kiếm trích dẫn theo trạng thái/từ khóa.
- **Hình 4.18:** Activity Diagram của UC08 – Lọc và tìm kiếm trích dẫn theo trạng thái/từ khóa.
- **Hình 4.19:** Sequence Diagram của UC09 – Xuất báo cáo kiểm toán PDF (Summary / Full Audit).
- **Hình 4.20:** Activity Diagram của UC09 – Xuất báo cáo kiểm toán PDF (Summary / Full Audit).
- **Hình 4.21:** Sequence Diagram của UC14 – Quản lý người dùng (Tạo mới, Phân quyền, Khóa tài khoản).
- **Hình 4.22:** Activity Diagram của UC14 – Quản lý người dùng (Tạo mới, Phân quyền, Khóa tài khoản).
- **Hình 4.23:** Sequence Diagram của UC16 – Xóa người dùng và chuyển quyền sở hữu tài liệu.
- **Hình 4.24:** Activity Diagram của UC16 – Xóa người dùng và chuyển quyền sở hữu tài liệu.
- **Hình 4.25:** Sequence Diagram của UC17 – Quản lý tài liệu toàn hệ thống và xóa hàng loạt.
- **Hình 4.26:** Activity Diagram của UC17 – Quản lý tài liệu toàn hệ thống và xóa hàng loạt.
- **Hình 4.27:** Sequence Diagram của UC19 – Ghi đè kết quả đánh giá trích dẫn (Citation Override).
- **Hình 4.28:** Activity Diagram của UC19 – Ghi đè kết quả đánh giá trích dẫn (Citation Override).
- **Hình 4.29:** Sequence Diagram của UC21 – Giám sát Pipeline, hủy Background Job và xóa Cache.
- **Hình 4.30:** Activity Diagram của UC21 – Giám sát Pipeline, hủy Background Job và xóa Cache.
- **Hình 4.31:** Sequence Diagram của UC23 – Cấu hình tham số hệ thống thời gian thực.
- **Hình 4.32:** Activity Diagram của UC23 – Cấu hình tham số hệ thống thời gian thực.
- **Hình 4.33:** Sơ đồ Thực thể Liên kết (ERD) của cơ sở dữ liệu trung tâm `documents.db`.
- **Hình 4.34:** Sơ đồ Thực thể Liên kết (ERD) của cơ sở dữ liệu bộ nhớ đệm `api_cache.db`.
- **Hình 5.1:** Giao diện Đăng nhập và Đăng ký theo phong cách Editorial Split-Screen.
- **Hình 5.2:** Giao diện Bảng điều khiển người dùng (Dashboard) và Vùng kéo thả tải lên PDF.
- **Hình 5.3:** Giao diện Modal theo dõi tiến độ phân tích 4 bước thời gian thực qua SSE.
- **Hình 5.4:** Giao diện Báo cáo Kiểm chứng Trích dẫn (Analysis Report) và Vòng tròn Điểm Liêm chính (`IntegrityRing`).
- **Hình 5.5:** Giao diện Ngăn kéo Chi tiết Trích dẫn và Giải thích XAI (`CitationDetailDrawer`).
- **Hình 5.6:** Giao diện Quản trị viên – Bảng điều khiển toàn hệ thống (`/admin`) và Quản lý người dùng (`/admin/users`).
- **Hình 5.7:** Giao diện Quản trị viên – Giám sát Pipeline (`/admin/pipeline`), Ghi đè trích dẫn (`/admin/reports`) và Nhật ký kiểm toán (`/admin/audit-logs`).
- **Hình 5.8:** Danh sách các nhóm RESTful API trên Swagger UI của hệ thống Veri-Cite.
- **Hình 6.1:** Kiến trúc triển khai đa container với Docker Compose và Persistent Volumes.
- **Hình 6.2:** Sơ đồ thuật toán phân cụm chống rò rỉ dữ liệu (Group-Level Anti-Leakage Split) trên tập Benchmark.

---

## DANH MỤC BẢNG BIỂU

- **Bảng 1.1:** Bảng ánh xạ các mục tiêu nghiên cứu cụ thể (O1 – O6) của đề tài Veri-Cite.
- **Bảng 2.1:** Bảng phân loại chi tiết 4 nhóm lỗi ảo giác trích dẫn (Hallucination Types 1–4) và 6 phân lớp phụ (Subtypes).
- **Bảng 2.2:** Bảng so sánh đối chiếu tính năng giữa Veri-Cite và các công cụ hiện có trên thị trường (Turnitin, GPTZero, Scite.ai, Google Scholar).
- **Bảng 2.3:** Bảng tóm tắt quy trình lập kế hoạch thực hiện dự án qua 8 giai đoạn.
- **Bảng 2.4:** Bảng phân công công việc chi tiết giữa hai thành viên thực hiện dự án.
- **Bảng 2.5:** Bảng tóm tắt yêu cầu về phần mềm và môi trường thực thi của hệ thống.
- **Bảng 3.1:** Bảng hệ thống biến màu sắc ngữ nghĩa (Semantic Status Color Tokens) cho chế độ Dark Mode và Light Mode.
- **Bảng 3.2:** Bảng so sánh đặc tả kỹ thuật và chính sách cấp phép của 3 nguồn CSDL học thuật mở (CrossRef, Semantic Scholar, OpenAlex).
- **Bảng 4.1:** Bảng tổng hợp danh sách 26 Use Cases trong hệ thống Veri-Cite.
- **Bảng 4.2:** Đặc tả Use Case UC01 – Đăng nhập hệ thống.
- **Bảng 4.3:** Đặc tả Use Case UC02 – Đăng ký tài khoản mới.
- **Bảng 4.4:** Đặc tả Use Case UC05 – Tải lên tiểu luận PDF và phân tích bất đồng bộ qua SSE.
- **Bảng 4.5:** Đặc tả Use Case UC07 – Xem báo cáo kiểm chứng và giải thích XAI chi tiết.
- **Bảng 4.6:** Đặc tả Use Case UC08 – Lọc và tìm kiếm trích dẫn theo trạng thái/từ khóa.
- **Bảng 4.7:** Đặc tả Use Case UC09 – Xuất báo cáo kiểm toán ra tệp PDF.
- **Bảng 4.8:** Đặc tả Use Case UC14 – Quản lý người dùng (Tạo mới, Phân quyền, Khóa/Mở khóa).
- **Bảng 4.9:** Đặc tả Use Case UC16 – Xóa người dùng và chuyển giao quyền sở hữu tài liệu.
- **Bảng 4.10:** Đặc tả Use Case UC17 – Quản lý tài liệu toàn hệ thống và thao tác hàng loạt.
- **Bảng 4.11:** Đặc tả Use Case UC19 – Ghi đè kết quả đánh giá trích dẫn (Citation Override).
- **Bảng 4.12:** Đặc tả Use Case UC21 – Giám sát Pipeline, hủy Background Job và xóa Cache.
- **Bảng 4.13:** Đặc tả Use Case UC23 – Cấu hình tham số hệ thống thời gian thực.
- **Bảng 4.14:** Bảng ma trận 8 quy tắc quyết định ưu tiên trong `NeuroSymbolicRuleEngine`.
- **Bảng 4.15:** Bảng trọng số phạt và trần giới hạn khấu trừ trong `ScoreCalculator`.
- **Bảng 4.16 – 4.24:** Bảng đặc tả cấu trúc vật lý của 9 bảng cơ sở dữ liệu (`users`, `documents`, `reports`, `jobs`, `notifications`, `citation_overrides`, `system_settings`, `audit_logs`, `api_cache`).
- **Bảng 5.1:** Bảng tổng hợp toàn bộ RESTful API Endpoints của hệ thống Veri-Cite.
- **Bảng 6.1:** Ma trận truy xuất nguồn gốc yêu cầu kiểm thử (RTM) và kết quả chạy bộ Test Suite tự động.
- **Bảng 6.2:** Bảng thống kê phân phối mẫu của tập dữ liệu VeriCite Ground Truth Benchmark theo nhãn và phân tập Train/Dev/Test.
- **Bảng 6.3:** Bảng kết quả thực nghiệm Mode 1 – Đánh giá độ chính xác và độ trễ bóc tách Tầng 1.
- **Bảng 6.4:** Bảng kết quả thực nghiệm Mode 2 – Ma trận nhầm lẫn (Confusion Matrix) và độ chính xác của Decision Engine.
- **Bảng 6.5:** Bảng kết quả thực nghiệm Mode 3 – Hiệu năng End-to-End Pipeline và phân rã độ trễ qua 4 tầng xử lý.
- **Bảng 6.6:** Bảng đối chiếu sự tiến hóa và bứt phá hiệu năng của hệ thống Veri-Cite từ mốc Báo cáo Giữa kỳ đến Báo cáo Cuối kỳ.

---

## DANH MỤC CÁC CHỮ VIẾT TẮT

| Chữ viết tắt | Thuật ngữ Tiếng Anh                                  | Giải thích nghĩa Tiếng Việt                                                         |
| :-------------- | :------------------------------------------------------ | :--------------------------------------------------------------------------------------- |
| **ACID**  | Atomicity, Consistency, Isolation, Durability           | Các thuộc tính đảm bảo tính toàn vẹn giao dịch cơ sở dữ liệu               |
| **AI**    | Artificial Intelligence                                 | Trí tuệ nhân tạo                                                                     |
| **AI2**   | Allen Institute for Artificial Intelligence             | Viện Nghiên cứu Trí tuệ Nhân tạo Allen                                            |
| **APA**   | American Psychological Association                      | Chuẩn trích dẫn của Hiệp hội Tâm lý học Hoa Kỳ                                 |
| **API**   | Application Programming Interface                       | Giao diện lập trình ứng dụng                                                        |
| **ASGI**  | Asynchronous Server Gateway Interface                   | Giao diện cổng máy chủ bất đồng bộ cho Python                                    |
| **BE**    | Back-end                                                | Phân hệ xử lý phía máy chủ                                                        |
| **BERT**  | Bidirectional Encoder Representations from Transformers | Mô hình biểu diễn mã hóa hai chiều từ kiến trúc Transformer                    |
| **CC0**   | Creative Commons Zero (Public Domain)                   | Giấy phép hiến tặng tài sản thuộc phạm vi công cộng                            |
| **CI/CD** | Continuous Integration / Continuous Delivery            | Tích hợp liên tục và Chuyển giao liên tục                                        |
| **CORS**  | Cross-Origin Resource Sharing                           | Cơ chế chia sẻ tài nguyên giữa các nguồn khác nhau                              |
| **CPU**   | Central Processing Unit                                 | Bộ xử lý trung tâm                                                                   |
| **CRUD**  | Create, Read, Update, Delete                            | Các thao tác Tạo, Đọc, Cập nhật, Xóa dữ liệu                                   |
| **CSDL**  | Database                                                | Cơ sở dữ liệu                                                                        |
| **CSV**   | Comma-Separated Values                                  | Định dạng tệp văn bản phân cách bằng dấu phẩy                                 |
| **DDL**   | Data Definition Language                                | Ngôn ngữ định nghĩa dữ liệu SQL                                                   |
| **DOI**   | Digital Object Identifier                               | Mã định danh đối tượng số dùng cho ấn phẩm khoa học                          |
| **DOM**   | Document Object Model                                   | Mô hình đối tượng tài liệu trong trình duyệt web                               |
| **DTO**   | Data Transfer Object                                    | Đối tượng truyền tải dữ liệu                                                     |
| **E2E**   | End-to-End                                              | Kiểm thử / Xử lý xuyên suốt từ đầu đến cuối                                  |
| **ERD**   | Entity-Relationship Diagram                             | Sơ đồ thực thể - liên kết                                                         |
| **FE**    | Front-end                                               | Phân hệ giao diện phía người dùng                                                 |
| **GVHD**  | Academic Advisor / Supervisor                           | Giảng viên hướng dẫn                                                                |
| **HMR**   | Hot Module Replacement                                  | Cơ chế cập nhật mô-đun nóng không cần tải lại trang                           |
| **HTML**  | HyperText Markup Language                               | Ngôn ngữ đánh dấu siêu văn bản                                                   |
| **HTTP**  | HyperText Transfer Protocol                             | Giao thức truyền tải siêu văn bản                                                  |
| **IEEE**  | Institute of Electrical and Electronics Engineers       | Chuẩn trích dẫn của Viện Kỹ sư Điện và Điện tử                              |
| **JSON**  | JavaScript Object Notation                              | Định dạng trao đổi dữ liệu nhẹ dựa trên văn bản                              |
| **JWT**   | JSON Web Token                                          | Chuẩn mở truyền thông tin xác thực an toàn dưới dạng JSON                      |
| **KPI**   | Key Performance Indicator                               | Chỉ số đánh giá hiệu quả công việc / hệ thống                                 |
| **LLM**   | Large Language Model                                    | Mô hình ngôn ngữ lớn (như GPT-4, Gemini, Claude)                                   |
| **LRU**   | Least Recently Used                                     | Thuật toán thay thế bộ nhớ đệm ít được sử dụng gần nhất                   |
| **NFD**   | Normalization Form Canonical Decomposition              | Chuẩn phân rã chính tắc Unicode (tách ký tự gốc và dấu)                       |
| **NLI**   | Natural Language Inference                              | Bài toán Suy luận Ngôn ngữ Tự nhiên (Kéo theo / Trung lập / Mâu thuẫn)        |
| **NLP**   | Natural Language Processing                             | Xử lý ngôn ngữ tự nhiên                                                            |
| **ORM**   | Object-Relational Mapping                               | Kỹ thuật ánh xạ đối tượng - quan hệ                                             |
| **PDF**   | Portable Document Format                                | Định dạng tài liệu di động của Adobe                                             |
| **RBAC**  | Role-Based Access Control                               | Cơ chế kiểm soát truy cập dựa trên vai trò                                       |
| **REST**  | Representational State Transfer                         | Kiến trúc thiết kế dịch vụ Web phân tán                                          |
| **RTM**   | Requirements Traceability Matrix                        | Ma trận truy xuất nguồn gốc yêu cầu                                                |
| **SBERT** | Sentence-BERT                                           | Mạng nơ-ron Siamese/Triplet BERT dùng để sinh câu nhúng (Sentence Embeddings)     |
| **SPA**   | Single-Page Application                                 | Ứng dụng web đơn trang                                                               |
| **SQL**   | Structured Query Language                               | Ngôn ngữ truy vấn có cấu trúc                                                      |
| **SSE**   | Server-Sent Events                                      | Công nghệ truyền phát sự kiện thời gian thực từ máy chủ xuống trình duyệt  |
| **TTL**   | Time-To-Live                                            | Thời gian sống (hiệu lực) của bản ghi trong bộ nhớ đệm                         |
| **UI/UX** | User Interface / User Experience                        | Giao diện người dùng / Trải nghiệm người dùng                                   |
| **URL**   | Uniform Resource Locator                                | Đường dẫn định vị tài nguyên thống nhất                                       |
| **UUID**  | Universally Unique Identifier                           | Chuẩn định danh duy nhất toàn cầu 128-bit                                          |
| **WAL**   | Write-Ahead Logging                                     | Cơ chế ghi nhật ký trước giúp tăng khả năng đọc/ghi đồng thời của SQLite |
| **XAI**   | Explainable Artificial Intelligence                     | Trí tuệ nhân tạo có khả năng giải thích                                         |

---

# CHƯƠNG 1. MỞ ĐẦU

## 1.1 Lý do chọn đề tài

Trong những năm gần đây, sự phát triển đột phá của Trí tuệ Nhân tạo tạo sinh (*Generative Artificial Intelligence – GenAI*) và các Mô hình Ngôn ngữ Lớn (*Large Language Models – LLMs*) như OpenAI ChatGPT (GPT-4/GPT-4o), Google Gemini, Anthropic Claude hay Meta LLaMA đã tạo ra một cuộc cách mạng sâu rộng trong mọi lĩnh vực của đời sống xã hội, đặc biệt là trong môi trường giáo dục đại học và nghiên cứu khoa học. Sinh viên, học viên cao học và các nhà nghiên cứu trẻ ngày càng có xu hướng sử dụng các công cụ trợ lý AI để tìm kiếm ý tưởng, tổng hợp tài liệu liên quan (*Literature Review*), diễn giải khái niệm chuyên ngành và hỗ trợ soạn thảo các bài tiểu luận, đồ án môn học cũng như khóa luận tốt nghiệp.

Tuy nhiên, bên cạnh những lợi ích không thể phủ nhận về mặt hiệu suất làm việc, bản chất toán học của các mô hình ngôn ngữ lớn là dự đoán xác suất của từ tiếp theo (*next-token prediction*) dựa trên phân phối thống kê của tập dữ liệu huấn luyện khổng lồ, thay vì truy xuất trực tiếp từ một cơ sở dữ liệu tri thức có kiểm chứng sự thật (*fact-grounded knowledge base*). Chính đặc trưng kiến trúc này đã dẫn đến một hiện tượng nghiêm trọng và phổ biến bậc nhất trong kỷ nguyên AI: **hiện tượng "Ảo giác" (Hallucination)**, mà cụ thể trong văn bản khoa học là **"Ảo giác nguồn tài liệu và trích dẫn học thuật" (Citation and Source Hallucination)**.

Khi được yêu cầu viết một đoạn văn học thuật kèm theo trích dẫn chuẩn APA hoặc IEEE, các mô hình LLM thường xuyên tạo ra những danh mục tài liệu tham khảo có vẻ ngoài cực kỳ thuyết phục, tuân thủ hoàn hảo ngữ pháp học thuật, ghép nối tên của các nhà khoa học nổi tiếng có thật trong ngành với những tiêu đề bài báo nghe rất hợp lý, tên tạp chí uy tín (như *IEEE Transactions*, *Nature*, *NeurIPS*, *Springer*) và thậm chí tự sinh ra các dãy số định danh DOI (`10.1109/...`, `10.1016/...`) đúng định dạng cú pháp nhưng **hoàn toàn không tồn tại trong thực tế**. Nguy hiểm hơn, ngay cả khi sinh viên hoặc AI trích dẫn một bài báo có thật, hiện tượng ảo giác vẫn diễn ra ở tầng ngữ nghĩa tinh vi hơn:

1. **Sai lệch siêu dữ liệu (Metadata Mismatch):** Bài báo được viện dẫn có tồn tại nhưng bị sửa đổi năm xuất bản, gán nhầm tên tác giả của bài báo khác, hoặc dẫn sai đường link DOI.
2. **Trích dẫn sai ngữ cảnh hoặc bóp méo kết luận khoa học (Contextual Distortion / Out-of-Context Citation):** Nguồn tài liệu tham khảo hoàn toàn có thật và đúng tác giả, nhưng câu khẳng định (*in-text claim*) trong bài tiểu luận lại phóng đại số liệu, suy diễn vô căn cứ, hoặc thậm chí mâu thuẫn trực tiếp với nội dung tóm tắt (*Abstract*) của bài báo gốc.
3. **Trích dẫn ma và Tài liệu tham khảo mồ côi (Ghost Citations & Orphan References):** Trong thân bài xuất hiện ký hiệu trích dẫn như `[12]` hoặc `(Nguyễn và cs., 2023)` nhưng cuối bài hoàn toàn không có mục tương ứng trong danh mục tài liệu tham khảo; hoặc ngược lại, sinh viên sao chép hàng chục tài liệu vào phần *References* để làm đẹp hồ sơ nhưng không hề viện dẫn bất kỳ lần nào trong nội dung bài viết.

Trước thực trạng này, công tác đánh giá và chấm điểm tiểu luận của giảng viên đại học đang phải đối mặt với một áp lực chưa từng có:

- **Kiểm tra thủ công (Manual Verification) không còn khả thi ở quy mô lớn:** Để kiểm tra một bài tiểu luận có 20–30 tài liệu tham khảo, giảng viên phải lần lượt sao chép từng tiêu đề hoặc mã DOI lên Google Scholar, CrossRef, đọc lại phần Abstract của bài báo gốc rồi đối chiếu ngược lại câu văn trong bài làm của sinh viên. Với một lớp học phần từ 50 đến 100 sinh viên, quy trình thủ công này đòi hỏi hàng chục giờ làm việc căng thẳng, dẫn đến việc chỉ có thể kiểm tra xác suất và dễ dàng bỏ lọt các trích dẫn giả mạo tinh vi.
- **Các công cụ kiểm tra đạo văn truyền thống (như Turnitin) không giải quyết được bài toán ảo giác nguồn:** Turnitin được thiết kế để so khớp trùng lặp chuỗi văn bản (*text-overlap plagiarism detection*). Đối với văn bản do LLM sinh ra mới hoàn toàn kèm theo các trích dẫn bịa đặt (vốn không trùng với bất kỳ tài liệu nào đã xuất bản), Turnitin thường trả về tỷ lệ trùng lặp rất thấp (thậm chí 0% – 5%), vô tình tạo cảm giác an toàn giả tạo.
- **Các bộ phát hiện văn bản AI (như GPTZero, Turnitin AI Detector) thiếu tính minh bạch và tỷ lệ báo động giả cao:** Các công cụ phân loại nhị phân "văn bản do AI viết hay người viết" dựa trên độ hỗn loạn từ vựng (*perplexity* và *burstiness*) thường xuyên gắn cờ nhầm các sinh viên viết tiếng Anh học thuật chuẩn mực, đồng thời hoàn toàn là một "hộp đen" (*black-box*) — không thể chỉ ra bằng chứng cụ thể tài liệu tham khảo nào là giả hay câu trích dẫn nào sai ngữ cảnh để làm căn cứ học thuật thuyết phục khi chấm bài.

Từ những khoảng trống cấp thiết về cả mặt học thuật lẫn thực tiễn giảng dạy nêu trên, nhóm chúng em quyết định lựa chọn đề tài: **“Xây dựng hệ thống kiểm chứng trích dẫn học thuật và phát hiện 'Ảo giác nguồn tài liệu' áp dụng kiến trúc Neuro-Symbolic trên nền tảng FastAPI và ReactJS (Veri-Cite)”** cho học phần Dự án Công nghệ thông tin.

Điểm đột phá cốt lõi của đề tài là việc áp dụng **kiến trúc lai Neuro-Symbolic AI (Trí tuệ nhân tạo Nơ-ron – Biểu tượng)** kết hợp với **Trí tuệ nhân tạo khả giải (Explainable AI – XAI)**. Thay vì dùng một mô hình ngôn ngữ lớn khác để "đoán" xem trích dẫn đúng hay sai (dẫn đến nguy cơ ảo giác chồng lên ảo giác), **Veri-Cite** kết hợp sức mạnh của:

- **Tư duy Biểu tượng (Symbolic Reasoning):** Sử dụng tập luật cú pháp tường minh, biểu thức chính quy đa chuẩn (APA 7, IEEE cho cả Tiếng Anh và Tiếng Việt), thuật toán ánh xạ đồ thị hai phía và truy vấn trực tiếp các cơ sở dữ liệu khoa học mở chính thống (CrossRef, Semantic Scholar, OpenAlex) để xác lập bằng chứng tồn tại khách quan 100%.
- **Tư duy Nơ-ron (Neural Semantic & Logical Inference):** Sử dụng mô hình mạng nơ-ron học sâu Sentence-BERT (hỗ trợ cả đơn ngữ Tiếng Anh và đa ngôn ngữ Tiếng Việt – Tiếng Anh) kết hợp mô hình suy luận ngôn ngữ tự nhiên Cross-Encoder NLI chạy hoàn toàn cục bộ trên máy chủ để đo lường độ tương đồng ngữ nghĩa và phát hiện mâu thuẫn logic giữa câu trích dẫn với tóm tắt bài báo gốc.

Sự giao thoa giữa hai trường phái này giúp **Veri-Cite** vừa đạt độ chính xác vượt trội, vừa cung cấp **bằng chứng giải thích minh bạch tuyệt đối** (hiển thị rõ điểm khớp tiêu đề, tác giả, năm, đường link bài báo gốc, điểm Cosine Similarity, xác suất NLI và quy tắc logic đã kích hoạt), trở thành một trợ lý kiểm toán học thuật đáng tin cậy cho giảng viên và sinh viên.

---

## 1.2 Mục tiêu thực hiện đề tài

Đề tài **“Xây dựng hệ thống kiểm chứng trích dẫn học thuật và phát hiện 'Ảo giác nguồn tài liệu' áp dụng kiến trúc Neuro-Symbolic trên nền tảng FastAPI và ReactJS (Veri-Cite)”** hướng tới mục tiêu tổng quát là nghiên cứu, thiết kế và xây dựng hoàn chỉnh một nền tảng ứng dụng Web thông minh có khả năng tự động hóa toàn diện quy trình bóc tách, tra cứu xác thực, đối sánh ngữ nghĩa và chấm điểm độ liêm chính trích dẫn cho các bài tiểu luận, báo cáo khoa học định dạng PDF.

Để hiện thực hóa mục tiêu tổng quát trên, nhóm đặt ra **6 mục tiêu kỹ thuật và nghiên cứu cụ thể (Objectives O1 – O6)** được tổng hợp trong Bảng 1.1 dưới đây:

*Bảng 1.1: Bảng ánh xạ các mục tiêu nghiên cứu và phát triển cụ thể của đề tài Veri-Cite*

|    Mã MT    | Tên mục tiêu                                                                                           | Nội dung chi tiết cần đạt được                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| :----------: | :-------------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **O1** | **Xây dựng Tầng 1 – Symbolic Parser & Citation Mapper**                                         | - Thiết kế bộ trích xuất văn bản PDF bảo toàn cấu trúc bố cục bằng `PyMuPDF`, tự động phân tách vùng thân bài (*Body text*) và vùng danh mục tài liệu tham khảo (*References section*).- Xây dựng hệ thống biểu thức chính quy (Regex) và heuristic nâng cao để bóc tách trích dẫn theo 2 chuẩn phổ biến nhất là **IEEE** và **APA 7th Edition**.- Mở rộng hỗ trợ văn bản học thuật **Tiếng Việt** (nhận diện dấu Tiếng Việt, các cụm *"và cs."*, *"và cộng sự"*, bảo vệ từ viết tắt học hàm/học vị *PGS., TS., GS., ThS.* khi tách câu).- Xây dựng thuật toán ánh xạ hai chiều (*Bipartite Mapping*) hỗ trợ đối sánh bất biến dấu (*Diacritic Folding*) để phát hiện lỗi **Type 4**: *Trích dẫn ma (Forward Ghost Citations)* và *Tài liệu mồ côi (Backward Orphan References)*.                                                                      |
| **O2** | **Xây dựng Tầng 2 – Multi-Source Link & Existence Validator**                                   | - Tích hợp 3 API cơ sở dữ liệu học thuật mở lớn nhất thế giới: **CrossRef REST API**, **Semantic Scholar Graph API** và **OpenAlex REST API** theo cơ chế truy vấn thác đổ (*Cascading Fallback*) và xử lý song song đa luồng (`ThreadPoolExecutor`).- Xây dựng bộ so khớp mờ siêu dữ liệu (`FuzzyMatcher`) kết hợp độ đo Jaro-Winkler/Levenshtein, Token Jaccard và dung sai năm xuất bản ($\pm 1$ năm cho bản preprint) để phân biệt rạch ròi giữa **Type 1 (Nguồn bịa đặt hoàn toàn)** và **Type 2 (Sai lệch siêu dữ liệu tác giả/năm/tạp chí)**.- Thiết kế bộ nhớ đệm bền vững trên SQLite (`api_cache.db`) có thời hạn sống (TTL), tuân thủ nghiêm ngặt quy tắc *Polite Pool*, *Rate Limiting (HTTP 429 Exponential Backoff)* và chính sách *Data Provenance & Attribution*.                                                                                        |
| **O3** | **Xây dựng Tầng 3 – Multilingual Neuro Similarity & NLI Checker**                               | - Thiết kế cơ chế nạp lười hai mô hình nhúng câu (*Dual-Model Lazy Loading TextEmbedder*): sử dụng `all-MiniLM-L6-v2` cho văn bản thuần tiếng Anh và tự động định tuyến sang `paraphrase-multilingual-MiniLM-L12-v2` khi phát hiện văn bản Tiếng Việt hoặc đối sánh xuyên ngôn ngữ (Claim Tiếng Việt ↔ Abstract Tiếng Anh).- Xây dựng thuật toán tính độ tương đồng phân đoạn (*Chunked Cosine Similarity* với *Max Pooling*) để xử lý các đoạn Abstract dài mà không làm loãng ngữ nghĩa.- Tích hợp mô hình suy diễn ngôn ngữ tự nhiên `cross-encoder/nli-MiniLM2-L6-H768` để kiểm tra quan hệ *Entailment / Neutral / Contradiction*, giúp phát hiện chính xác lỗi **Type 3 (Trích dẫn sai ngữ cảnh / Bóp méo sự thật)**.                                                                                                                                                               |
| **O4** | **Xây dựng Tầng 4 – Neuro-Symbolic Decision Engine, XAI & Score Calculator**                    | - Thiết kế bộ luật quyết định 8 mức ưu tiên (`NeuroSymbolicRuleEngine`) kết hợp bằng chứng từ cả 3 tầng để đưa ra nhãn phân loại cuối cùng: `VERIFIED` (Xanh), `SUSPICIOUS` (Vàng), `METADATA_MISMATCH` (Cam), `HALLUCINATED` (Đỏ), và `UNVERIFIABLE` / `UNVERIFIED` (Xám).- Xây dựng mô-đun tính toán **Điểm Liêm chính Học thuật (`ScoreCalculator`)** trên thang điểm 0–100 kèm cơ chế giới hạn trần điểm phạt (*Penalty Cap*) và xếp hạng mức độ rủi ro (`EXCELLENT`, `GOOD`, `NEEDS_REVIEW`, `HIGH_RISK`).- Xây dựng bộ sinh giải thích **Explainable AI (`ExplanationGenerator`)** cung cấp lý do tường minh, bằng chứng chi tiết từng tầng và khuyến nghị khắc phục cụ thể cho người dùng.                                                                                                                                                                               |
| **O5** | **Xây dựng Ứng dụng Web Full-Stack (FastAPI + ReactJS) và Phân hệ Quản trị (Admin Panel)** | - Phát triển Backend RESTful API bất đồng bộ với **FastAPI**, hỗ trợ theo dõi tiến độ phân tích trực tiếp qua **Server-Sent Events (SSE)**, xác thực **JWT & Bcrypt**, phân quyền RBAC (`admin`, `lecturer`, `student`) và xuất báo cáo kiểm toán ra tệp **PDF**.- Phát triển giao diện người dùng bằng **React 19 + TypeScript + Tailwind CSS** theo phong cách *Editorial SaaS* hỗ trợ chuyển đổi **Dark/Light Mode**, trực quan hóa kết quả và ngăn kéo xem bằng chứng chi tiết.- Xây dựng trọn vẹn **Admin Panel (9 phân hệ)**: Bảng điều khiển toàn cục, Quản lý người dùng, Hồ sơ chi tiết người dùng, Quản lý tài liệu, Rà soát & Ghi đè trích dẫn (*Citation Override*), Giám sát Pipeline & Background Jobs, Cấu hình hệ thống động (*Runtime Reconfiguration*), Nhật ký kiểm toán (*Audit Logs*) và Phân tích thống kê (*Analytics*). |
| **O6** | **Đóng gói Triển khai, Kiểm thử Tự động và Đánh giá Thực nghiệm (Benchmark)**        | - Đóng gói toàn bộ hệ thống bằng **Docker & Docker Compose** với Persistent Volumes cho cơ sở dữ liệu và trọng số mô hình học sâu.- Xây dựng bộ kiểm thử tự động gồm **346 hàm kiểm thử (`362` ca kiểm thử thực thi trên 17 bộ kịch bản `TS-01` đến `TS-17`)** bằng `pytest` và thiết lập quy trình CI/CD.- Xây dựng bộ dữ liệu đối chuẩn **VeriCite Ground Truth Benchmark** (kết hợp bài báo thực tế từ arXiv/SciCite và tiểu luận kiểm soát sinh qua Google AI Studio Gemini API), áp dụng thuật toán chia tập chống rò rỉ (*Group-Level Anti-Leakage Split*) và đo lường đầy đủ Precision, Recall, F1-Score, Confusion Matrix và Latency qua cả 4 tầng.                                                                                                                                                                                                                                   |

---

## 1.3 Đối tượng và phạm vi nghiên cứu

### 1.3.1 Đối tượng nghiên cứu

Đối tượng nghiên cứu chính của đề tài bao gồm bốn khía cạnh cốt lõi sau:

1. **Cấu trúc văn bản học thuật và quy chuẩn trích dẫn khoa học:**

   - Cấu trúc hình thức và bố cục của các bài tiểu luận đại học, báo cáo đồ án, khóa luận tốt nghiệp và bài báo khoa học định dạng tệp **PDF** (bao gồm phần thân bài – *Body Text*, các câu khẳng định chứa chỉ mục viện dẫn – *In-Text Claims*, và phần danh mục tài liệu tham khảo cuối bài – *References / Bibliography / Tài liệu tham khảo*).
   - Quy tắc cú pháp của hai chuẩn trích dẫn phổ biến nhất trong khối ngành Kỹ thuật – Công nghệ và Khoa học Xã hội – Kinh tế là **chuẩn IEEE** (trích dẫn theo chỉ mục số trong ngoặc vuông `[1]`, `[2–5]`) và **chuẩn APA 7th Edition** (trích dẫn theo Họ tác giả – Năm xuất bản dạng trong ngoặc `(Vaswani et al., 2017)` hoặc dạng tự sự `Nguyễn và cs. (2023)`).
2. **Bản chất và hình thái của hiện tượng "Ảo giác trích dẫn" (Citation Hallucinations):**

   - Nghiên cứu cơ chế phát sinh và đặc điểm nhận diện của 4 nhóm sai phạm trích dẫn học thuật điển hình khi sinh viên sử dụng LLM hoặc sao chép nguồn thiếu kiểm chứng:
     - *Nhóm 1 (Type 1 – Fabricated Source):* Nguồn tài liệu bịa đặt hoàn toàn (tên bài báo hoặc mã DOI không tồn tại).
     - *Nhóm 2 (Type 2 – Metadata Mismatch):* Nguồn tài liệu có thật nhưng thông tin thư mục (tác giả, năm xuất bản, nơi công bố) bị bóp méo hoặc râu ông nọ cắm cằm bà kia.
     - *Nhóm 3 (Type 3 – Context Mismatch):* Nguồn tài liệu có thật và đúng metadata, nhưng nội dung câu khẳng định trong bài viết không liên quan hoặc mâu thuẫn với kết quả nghiên cứu thực sự trong phần tóm tắt (Abstract) của bài báo gốc.
     - *Nhóm 4 (Type 4 – Ghost & Orphan Citations):* Sự bất nhất về mặt cấu trúc tham chiếu giữa thân bài và danh mục cuối bài.
3. **Kiến trúc Trí tuệ Nhân tạo Lai Neuro-Symbolic (Neuro-Symbolic AI) và Xử lý Ngôn ngữ Tự nhiên (NLP):**

   - Nghiên cứu sự kết hợp giữa các thuật toán xử lý biểu tượng xác định (*Deterministic Symbolic Algorithms*: Regex state machines, Unicode normalization, Levenshtein/Jaro-Winkler edit distance, Jaccard token overlap, Bipartite matching, Rule-based inference engine) với các mô hình mạng nơ-ron học sâu dựa trên kiến trúc Transformer (*Neural Models*: Bi-Encoder Sentence-BERT đơn ngữ & đa ngôn ngữ, Cross-Encoder Natural Language Inference).
   - Nghiên cứu kỹ thuật **Explainable AI (XAI)** để chuyển hóa các đầu ra số học của mạng nơ-ron và các cờ trạng thái API thành những lời giải thích có cấu trúc, dễ hiểu đối với giảng viên và sinh viên.
4. **Kiến trúc phần mềm Web hiện đại và Tích hợp Hệ thống Phân tán Dữ liệu Mở:**

   - Nghiên cứu nền tảng **FastAPI** bất đồng bộ, cơ chế quản lý tác vụ nền (*Background Jobs*), truyền phát sự kiện thời gian thực **SSE**, thiết kế giao diện **ReactJS + TypeScript**, cơ chế kiểm soát truy cập dựa trên vai trò (**RBAC**), nhật ký kiểm toán (**Audit Trail**) và các giao thức tích hợp an toàn, tuân thủ bản quyền với **CrossRef API**, **Semantic Scholar API**, **OpenAlex API**.

### 1.3.2 Phạm vi nghiên cứu

Để đảm bảo tính khả thi, chiều sâu kỹ thuật và độ tin cậy cao nhất trong khuôn khổ học phần Dự án Công nghệ thông tin, nhóm xác định rõ phạm vi nghiên cứu và giới hạn của hệ thống như sau:

- **Phạm vi về định dạng tài liệu đầu vào:**

  - Hệ thống xử lý các tệp tài liệu định dạng **PDF có lớp văn bản số (Digital / Text-based PDF)** được xuất từ Microsoft Word, Google Docs, LaTeX hoặc các trình soạn thảo văn bản học thuật, với dung lượng mặc định tối đa lên đến **50 MB/file** (có thể cấu hình động bởi Admin).
  - Các tệp PDF dạng ảnh quét (*Scanned Image PDF*) không có lớp văn bản ẩn (đòi hỏi OCR quang học toàn trang) hoặc tài liệu viết tay không nằm trong phạm vi xử lý chính của phiên bản hiện tại (hệ thống sẽ chủ động phát hiện và thông báo rõ cho người dùng).
- **Phạm vi về chuẩn trích dẫn và ngôn ngữ hỗ trợ:**

  - Hỗ trợ tự động nhận diện và bóc tách chuyên sâu hai chuẩn trích dẫn thông dụng nhất là **IEEE** và **APA 7th Edition** (kèm cơ chế fallback heuristic cho các biến thể gần giống).
  - Hỗ trợ đầy đủ cả **văn bản học thuật Tiếng Anh** và **văn bản học thuật Tiếng Việt** (bao gồm bài viết Tiếng Việt trích dẫn tài liệu Tiếng Việt và bài viết Tiếng Việt trích dẫn các bài báo quốc tế Tiếng Anh thông qua cơ chế định tuyến tự động sang mô hình *Multilingual Sentence-BERT* `paraphrase-multilingual-MiniLM-L12-v2`).
- **Phạm vi về nguồn cơ sở dữ liệu tra cứu xác thực:**

  - Hệ thống tích hợp trực tiếp với 3 cơ sở dữ liệu học thuật mở quy mô toàn cầu: **CrossRef** (>150 triệu bản ghi DOI), **Semantic Scholar** (>214 triệu bài báo khoa học) và **OpenAlex** (>250 triệu công trình nghiên cứu).
  - Hệ thống **không** thực hiện cào dữ liệu trái phép (*web scraping*) từ Google Scholar hay các trang web nhà xuất bản đóng (như IEEE Xplore, ScienceDirect) để tuân thủ tuyệt đối điều khoản dịch vụ và pháp lý quốc tế.
  - Đối với các nguồn tài liệu đặc thù không được lập chỉ mục trên các CSDL khoa học quốc tế (như sách giáo trình nội bộ, văn bản pháp luật, báo cáo chính phủ hoặc đường link trang web tin tức thông thường), hệ thống được thiết kế theo nguyên tắc **Thận trọng Bằng chứng (Epistemic Caution)**: phân loại vào nhóm `UNVERIFIED` / `UNVERIFIABLE` (Chưa thể xác minh) thay vì quy kết oan là `HALLUCINATED` (Bịa đặt), giúp loại bỏ triệt để hiện tượng báo động giả (*False Positives*).
- **Phạm vi về đánh giá nội dung học thuật:**

  - Hệ thống tập trung chuyên sâu vào **kiểm chứng tính toàn vẹn và độ trung thực của nguồn trích dẫn (Citation & Source Integrity)**, dựa trên việc đối sánh giữa câu khẳng định trong thân bài (*In-text Claim*) và bản tóm tắt công bố (*Published Abstract*) của bài báo gốc.
  - Hệ thống không thay thế giảng viên trong việc chấm điểm văn phong, bố cục lập luận toàn bài hay đánh giá giá trị sáng tạo chuyên môn của toàn bộ tiểu luận.

---

## 1.4 Phương pháp nghiên cứu

Để giải quyết bài toán đặt ra một cách khoa học và bài bản, nhóm áp dụng kết hợp ba nhóm phương pháp nghiên cứu chính: **Nghiên cứu lý thuyết**, **Nghiên cứu thực nghiệm (Kỹ thuật phần mềm & AI)** và **Phương pháp đánh giá định lượng – định tính**.

### 1.4.1 Nghiên cứu lý thuyết

Nhóm tiến hành thu thập, tổng hợp và phân tích các tài liệu khoa học, tiêu chuẩn kỹ thuật và công trình nghiên cứu trong và ngoài nước thuộc các lĩnh vực:

- **Lý thuyết về Hallucination trong LLM và Liêm chính học thuật:** Nghiên cứu các công trình khảo sát về hiện tượng ảo giác trong các mô hình ngôn ngữ lớn (Ji et al., 2023; Zhang et al., 2023; Walters & Wilder, 2023) để xây dựng khung phân loại chuẩn xác 4 dạng lỗi ảo giác trích dẫn (Type 1 đến Type 4).
- **Lý thuyết Xử lý Ngôn ngữ Tự nhiên (NLP) và Biểu diễn câu (Sentence Embeddings):** Tìm hiểu kiến trúc mạng Siamese/Triplet BERT trong công trình **Sentence-BERT** (Reimers & Gurevych, 2019), kỹ thuật chưng cất tri thức đa ngôn ngữ (*Multilingual Knowledge Distillation* – Reimers & Gurevych, 2020) cho cặp ngôn ngữ Việt – Anh, và bài toán Suy luận Ngôn ngữ Tự nhiên (**Natural Language Inference – NLI**) sử dụng kiến trúc Cross-Encoder.
- **Lý thuyết Trí tuệ nhân tạo Neuro-Symbolic và Explainable AI (XAI):** Nghiên cứu phương pháp kết hợp suy diễn dựa trên luật biểu tượng (*Symbolic Rule Engine*) với đầu ra xác suất của mạng nơ-ron nhằm khắc phục tính hộp đen của học sâu.
- **Tài liệu kỹ thuật và Giao thức tích hợp:** Nghiên cứu tài liệu đặc tả chính thức của FastAPI, React 19, TypeScript, PyMuPDF, SQLite WAL, chuẩn OpenAPI 3.1, giao thức truyền phát thời gian thực W3C Server-Sent Events (SSE), cùng quy định cấp phép và Rate-Limit của CrossRef REST API, Semantic Scholar Graph API và OpenAlex REST API.

### 1.4.2 Nghiên cứu thực nghiệm

Dựa trên nền tảng lý thuyết đã khảo sát, nhóm tiến hành thiết kế và hiện thực hóa hệ thống phần mềm thực nghiệm theo quy trình phát triển phần mềm lặp và tăng trưởng (*Iterative & Incremental Development*):

- **Thiết kế và thực nghiệm thuật toán Tầng 1 (Symbolic Parser):** Thử nghiệm bóc tách trên hàng chục bài báo khoa học arXiv có bố cục 1 cột và 2 cột phức tạp, tinh chỉnh các mẫu Regex để xử lý hiện tượng gãy dòng (*line-wrapping*), ký tự ngoặc kép cong Unicode (`“ ”`), công thức toán học xen kẽ và họ tên tác giả Tiếng Việt có dấu.
- **Thiết kế và thực nghiệm Tầng 2 (Existence Validator):** Xây dựng các HTTP Client hướng đối tượng kế thừa từ lớp cơ sở trừu tượng (`BaseAcademicClient`), cài đặt cơ chế giải mã cấu trúc chỉ mục ngược (`abstract_inverted_index`) của OpenAlex, cơ chế tự động thử lại theo cấp số nhân (*Exponential Backoff*) khi gặp mã lỗi HTTP 429, và lưu trữ đệm SQLite có kiểm toán nguồn gốc.
- **Thiết kế và thực nghiệm Tầng 3 (Neuro Checker):** Thực nghiệm so sánh hiệu năng giữa việc tính Cosine Similarity trên toàn bộ Abstract so với phương pháp chia nhỏ Abstract thành các cụm câu (*Chunked Similarity*) và lấy giá trị cực đại (*Max Pooling*). Tích hợp cơ chế tự động nhận diện dấu Tiếng Việt để chuyển đổi mượt mà giữa mô hình đơn ngữ và mô hình đa ngôn ngữ mà không làm tăng bộ nhớ khởi động nhờ cơ chế *Lazy Loading*.
- **Xây dựng ứng dụng Web và Admin Panel hoàn chỉnh:** Hiện thực hóa toàn bộ các RESTful API, cơ chế truyền thông điệp qua `EventBus` và `JobManager`, giao diện người dùng tương tác, chức năng xuất báo cáo kiểm toán PDF bằng `ReportLab` / `FPDF2` với phông chữ Unicode `DejaVuSans` hỗ trợ hoàn hảo Tiếng Việt, và đóng gói toàn bộ hệ thống trên nền tảng Docker.

### 1.4.3 Phương pháp đánh giá

Nhằm đảm bảo tính khách quan, minh bạch và chuẩn mực khoa học cho kết quả của dự án, nhóm áp dụng phương pháp đánh giá toàn diện trên cả hai phương diện **Kỹ thuật Phần mềm** và **Khoa học Dữ liệu / Học máy**:

1. **Kiểm thử phần mềm theo chuẩn ISO/IEC/IEEE 29119:**
   - Xây dựng ma trận truy xuất nguồn gốc yêu cầu (**RTM – Requirements Traceability Matrix**) ánh xạ từ mục tiêu đề tài đến từng bộ kiểm thử.
   - Thực thi **346 hàm kiểm thử tự động (`362` ca kiểm thử Unit & Integration Tests trên 17 bộ kịch bản, mở rộng từ 311 tests ở giai đoạn giữa kỳ)** bằng `pytest`, cô lập hoàn toàn các dịch vụ mạng bên ngoài bằng `unittest.mock` để kiểm tra mọi trường hợp biên (*Edge Cases*), đồng thời kiểm thử phân quyền bảo mật RBAC và chống rò rỉ dữ liệu.
2. **Đánh giá định lượng trên bộ dữ liệu đối chuẩn (Quantitative Benchmark Evaluation):**
   - Xây dựng bộ dữ liệu **VeriCite Ground Truth Benchmark** gồm **76 tài liệu PDF** (40 bài tiểu luận tổng hợp có gán nhãn kiểm soát chặt chẽ + 36 bài báo nghiên cứu thực tế từ arXiv) với **300 mẫu trích dẫn** thuộc đầy đủ 6 phân lớp (`valid_citation`, `fabricated_source`, `metadata_mismatch`, `context_mismatch`, `ghost_in_text`, `orphan_reference`).
   - Áp dụng thuật toán **Phân chia tập dữ liệu chống rò rỉ cấp độ cụm (Group-Level Anti-Leakage Split)** dựa trên cấu trúc dữ liệu *Disjoint-Set / Union-Find* theo tỷ lệ 70% Train / 15% Dev / 15% Test (đóng băng hoàn toàn tập Test) để đảm bảo không có bất kỳ tài liệu hay bài báo gốc nào xuất hiện đồng thời ở cả hai tập.
   - Đo lường độc lập qua 3 chế độ thực nghiệm (**Mode 1: Extraction Benchmark**, **Mode 2: Decision Engine Benchmark**, **Mode 3: End-to-End Pipeline Benchmark**) với các chỉ số chuẩn: **Precision, Recall, Multi-class Macro F1-Score, Weighted F1-Score, Binary Defect Detection F1-Score, Confusion Matrix** và **Thời gian phản hồi trung bình / Trung vị / Phân vị P95 (Latency Breakdown)**.

---

## 1.5 Ý nghĩa nghiên cứu

Đề tài mang lại những giá trị thiết thực cả về mặt học thuật lẫn ứng dụng thực tiễn:

- **Ý nghĩa khoa học và công nghệ:**

  1. **Minh chứng thực nghiệm cho kiến trúc Neuro-Symbolic AI trong lĩnh vực Giáo dục (EdTech):** Đề tài chứng minh rằng việc kết hợp các quy tắc biểu tượng tường minh với các mô hình ngôn ngữ nhỏ chuyên biệt (*Small Specialized Language Models* như MiniLM ~80MB) và truy xuất dữ liệu mở có thể giải quyết bài toán kiểm chứng ảo giác trích dẫn với độ chính xác rất cao (**96.5% End-to-End Accuracy**), chi phí vận hành bằng không (100% chạy cục bộ trên CPU kết hợp API miễn phí) và không gặp rủi ro "ảo giác chồng ảo giác" như khi dùng LLM thương mại.
  2. **Đóng góp giải pháp kiểm chứng trích dẫn xuyên ngôn ngữ Việt – Anh:** Việc tích hợp cơ chế chuẩn hóa bất biến dấu Tiếng Việt tại Tầng 1 và định tuyến tự động sang không gian nhúng đa ngôn ngữ tại Tầng 3 mở ra hướng giải quyết hiệu quả cho đặc thù của sinh viên và học giả Việt Nam — những người thường viết tiểu luận bằng Tiếng Việt nhưng trích dẫn tài liệu tham khảo quốc tế bằng Tiếng Anh.
  3. **Xây dựng bộ dữ liệu và quy trình đánh giá chống rò rỉ chuẩn mực:** Quy trình xây dựng bộ dữ liệu *VeriCite Ground Truth Benchmark* kèm kiểm toán nguồn gốc (*Provenance Audit*) và thuật toán chia cụm chống rò rỉ có giá trị tham khảo tốt cho các nghiên cứu tiếp theo về phát hiện gian lận học thuật.
- **Ý nghĩa thực tiễn:**

  1. **Đối với Giảng viên và Nhà trường:** Cung cấp một công cụ rà soát tự động, trực quan và có tính giải thích cao (XAI), giúp rút ngắn thời gian kiểm tra danh mục tài liệu tham khảo của một bài tiểu luận từ 30–45 phút xuống chỉ còn vài giây, đồng thời cung cấp báo cáo PDF kiểm toán chi tiết làm căn cứ khách quan khi đánh giá điểm liêm chính học thuật.
  2. **Đối với Sinh viên và Nhà nghiên cứu:** Đóng vai trò như một công cụ tự rà soát (*Self-Audit Tool*) trước khi nộp bài, giúp sinh viên kịp thời phát hiện các lỗi quên liệt kê tài liệu tham khảo (Ghost Citation), thừa tài liệu không trích dẫn (Orphan Reference), sai năm xuất bản hoặc diễn giải lệch ý tác giả gốc, từ đó nâng cao ý thức và kỹ năng viết học thuật chuẩn mực.
  3. **Đối với Nhóm thực hiện dự án:** Giúp hai sinh viên thực hiện rèn luyện toàn diện kỹ năng làm việc nhóm, phân tích thiết kế hệ thống hướng đối tượng, làm chủ quy trình phát triển phần mềm Full-Stack hiện đại (FastAPI, React 19, TypeScript, SQLite WAL, Docker), tích hợp mô hình học sâu NLP vào môi trường sản phẩm thực tế và phương pháp viết báo cáo khoa học nghiêm túc.

---

## 1.6 Bố cục báo cáo

Ngoài phần Mở đầu, Mục lục, Danh mục hình vẽ, Danh mục bảng biểu, Danh mục từ viết tắt, Tài liệu tham khảo và Phụ lục, nội dung chính của báo cáo Dự án Công nghệ thông tin được tổ chức thành **7 chương** theo đúng quy chuẩn của Khoa Công nghệ Thông tin – Trường Đại học Tôn Đức Thắng:

- **Chương 1 – Mở đầu:** Trình bày bối cảnh thực tiễn và lý do chọn đề tài, xác định 6 mục tiêu nghiên cứu cụ thể, đối tượng và phạm vi nghiên cứu, phương pháp nghiên cứu (lý thuyết, thực nghiệm, đánh giá), ý nghĩa khoa học – thực tiễn và bố cục của báo cáo.
- **Chương 2 – Tổng quan:** Khảo sát thực trạng kiểm tra trích dẫn học thuật trong kỷ nguyên AI tạo sinh, xây dựng khung phân loại 4 dạng "Ảo giác trích dẫn" (Type 1–4), so sánh với các công cụ hiện có, đề xuất giải pháp kiến trúc Neuro-Symbolic Veri-Cite, trình bày kế hoạch thực hiện dự án, phân tích chi tiết chức năng nghiệp vụ của từng nhóm người dùng (User & Admin), yêu cầu phi chức năng và lựa chọn công nghệ.
- **Chương 3 – Tìm hiểu công nghệ thực hiện:** Nghiên cứu chuyên sâu cơ sở lý thuyết, kiến trúc hoạt động cùng ưu – nhược điểm của toàn bộ các công nghệ được áp dụng trong dự án, bao gồm: Công nghệ Front-end (React 19, TypeScript, Vite, Tailwind CSS, SSE), Công nghệ Back-end (Python, FastAPI, Pydantic v2, JWT, Bcrypt), Công nghệ lõi NLP & Neuro-Symbolic (PyMuPDF, Regex Unicode, Fuzzy Matching, Sentence-BERT đơn ngữ & đa ngôn ngữ, Cross-Encoder NLI, XAI), Cơ sở dữ liệu (SQLite WAL) và các API học thuật mở (CrossRef, Semantic Scholar, OpenAlex, Gemini API, Swagger OpenAPI).
- **Chương 4 – Thiết kế hệ thống:** Trình bày cấu trúc tổng thể của hệ thống Veri-Cite, sơ đồ kiến trúc và luồng dữ liệu 4 tầng, mô tả chi tiết các tác nhân (Admin, Lecturer, Student) và quy trình nghiệp vụ cốt lõi; xác định danh sách 26 Use Cases, vẽ sơ đồ Use Case tổng quát và phân rã; đặc tả chi tiết 12 Use Cases trọng tâm kèm theo đầy đủ **Bảng đặc tả, Sequence Diagram và Activity Diagram**; thiết kế chi tiết các thuật toán lõi ở cả 4 tầng và thiết kế cơ sở dữ liệu (ERD cùng bảng mô tả vật lý cho 9 bảng dữ liệu).
- **Chương 5 – Thực thi hệ thống:** Trình bày chi tiết kết quả hiện thực hóa phần mềm ở cả hai phía: Phần giao diện người dùng và quản trị viên (Frontend ReactJS với hệ thống Design Token Sáng/Tối) và Phần hệ thống xử lý phía máy chủ (Backend FastAPI, các dịch vụ thuộc 4 tầng Core Engine, trình xuất báo cáo PDF, cùng đặc tả chi tiết các RESTful API kèm cấu trúc JSON Request/Response và luồng xử lý thực tế).
- **Chương 6 – Triển khai và Kiểm thử hệ thống:** Trình bày quy trình đóng gói và triển khai hệ thống trên Docker & Docker Compose, cấu hình đường hầm Ngrok và kết nối Frontend – Backend API, thiết lập CI/CD GitHub Actions, báo cáo kết quả thực thi **346 hàm kiểm thử tự động (`362` ca kiểm thử trên 17 bộ kịch bản)** và phân tích chuyên sâu số liệu thực nghiệm trên bộ dữ liệu **VeriCite Ground Truth Benchmark** (Mode 1, Mode 2, Mode 3 trên các phân tập `ALL`, `TRAIN`, `DEV` và `FROZEN TEST`).
- **Chương 7 – Kết luận:** Tổng kết những kết quả đã đạt được của dự án so với mục tiêu đề ra, phân tích thẳng thắn những hạn chế còn tồn tại, đúc kết những thuận lợi và khó khăn trong quá trình phát triển, đồng thời đề xuất các hướng nghiên cứu mở rộng hệ thống trong tương lai.

---

## 1.7 Quá trình hình thành ý tưởng và Tiến hóa Kiến trúc Giải pháp

Để đi đến kiến trúc **Neuro-Symbolic 4 tầng** hoàn chỉnh như hiện tại, trong suốt quá trình nghiên cứu từ đầu học kỳ qua cột mốc Báo cáo Giữa kỳ đến giai đoạn hoàn thiện Cuối kỳ, nhóm nghiên cứu đã trải qua **3 giai đoạn thử nghiệm và chuyển dịch hướng tiếp cận kỹ thuật (Architectural Pivoting)** rất thực tế:

1. **Giai đoạn 1 – Ý tưởng dùng chính LLM để kiểm tra ảo giác (Pure LLM Checking) và Bài học về "Ảo giác bậc hai":**
   - *Ý tưởng ban đầu:* Sử dụng kỹ thuật Prompt Engineering để đưa câu trích dẫn và danh mục tài liệu tham khảo của sinh viên vào một mô hình ngôn ngữ lớn thương mại (như GPT-4) nhằm hỏi xem bài báo đó có tồn tại trên thực tế hay không và nội dung có khớp không.
   - *Vấn đề nảy sinh trong thực nghiệm:* Nhóm phát hiện ra hiện tượng **"Ảo giác bậc hai" (Meta-Hallucination)**. Khi được hỏi về một bài báo bịa đặt có tiêu đề nghe rất hợp lý, bản thân mô hình LLM lại tiếp tục tự tưởng tượng ra phần tóm tắt nội dung của bài báo không có thật đó và khẳng định chắc chắn là bài báo có tồn tại. Hơn nữa, chi phí gọi API thương mại cho từng trích dẫn rất lớn, độ trễ cao và hoàn toàn là một hộp đen không thể đưa ra bằng chứng đối soát nguồn gốc minh bạch. Nhóm quyết định loại bỏ hoàn toàn hướng đi này.
2. **Giai đoạn 2 – Ý tưởng cào dữ liệu tự động từ Google Scholar (Automated Web Scraping):**
   - *Ý tưởng thử nghiệm:* Xây dựng kịch bản bot tự động gửi truy vấn tìm kiếm tiêu đề bài báo trực tiếp lên trang tìm kiếm Google Scholar và phân tích cú pháp trang HTML trả về.
   - *Vấn đề nảy sinh trong thực nghiệm:* Google Scholar không cung cấp API công khai miễn phí và áp dụng cơ chế tường lửa chống bot tự động (Cloudflare / reCAPTCHA) cực kỳ nghiêm ngặt. Chỉ sau khi chạy thử nghiệm kiểm tra khoảng 15 bài báo liên tiếp, địa chỉ IP của máy chủ phát triển lập tức bị chặn hoàn toàn với mã lỗi `HTTP 403 Forbidden` / `HTTP 429 Too Many Requests`. Hướng tiếp cận này vi phạm điều khoản dịch vụ và hoàn toàn không khả thi cho một hệ thống phần mềm hoạt động ổn định lâu dài.
3. **Giai đoạn 3 – Hội tụ về Kiến trúc Lai Neuro-Symbolic dựa trên Hệ sinh thái CSDL Học thuật Mở và Bứt phá Đa ngôn ngữ Cuối kỳ:**
   - *Giải pháp kiến trúc cốt lõi (Mốc Giữa kỳ):* Nhóm chuyển hướng sang kết hợp hài hòa giữa **3 Cổng API Học thuật Mở chính thống** (**CrossRef REST API**, **Semantic Scholar Graph API**, **OpenAlex API** kết hợp bộ nhớ đệm bền vững SQLite), **Các quy tắc biểu tượng tất định (Symbolic Rules)** để bóc tách cấu trúc PDF và suy luận phán quyết không ảo giác, cùng **Mạng nơ-ron học sâu chuyên biệt (Sentence-BERT & Cross-Encoder NLI)** chỉ tập trung vào mắt xích đối sánh ngữ nghĩa giữa câu khẳng định và Abstract bài báo gốc.
   - *Nâng cấp hoàn thiện (Mốc Cuối kỳ):* Từ nền tảng vững chắc của giai đoạn giữa kỳ, nhóm tiếp tục giải quyết triệt để hai bài toán lớn trong nửa sau học kỳ: (a) Nâng cấp bộ phân tích Tầng 1 (`ReferenceListParser` & `InTextParser`) để xử lý các cấu trúc ngắt dòng dị thường trong PDF, đưa chỉ số Recall bóc tách tài liệu tham khảo từ `50.0%` ở giữa kỳ lên tuyệt đối **`100.0%`**; và (b) Tích hợp cơ chế định tuyến tự động sang mô hình đa ngôn ngữ `paraphrase-multilingual-MiniLM-L12-v2` cùng bộ chuẩn hóa tiếng Việt (`và cs.`, `và cộng sự`, học hàm `PGS., TS.`), giúp hệ thống thẩm định chính xác cả các tiểu luận viết bằng tiếng Việt trích dẫn tài liệu quốc tế.

---

# CHƯƠNG 2. TỔNG QUAN

## 2.1 Khảo sát thực trạng kiểm tra trích dẫn học thuật và vấn đề "Ảo giác nguồn tài liệu" hiện nay

### 2.1.1 Tổng quan về trích dẫn học thuật và tác động của AI tạo sinh

Trong hoạt động nghiên cứu khoa học và đào tạo bậc đại học, **trích dẫn học thuật (Academic Citation)** đóng vai trò là nền tảng cốt lõi đảm bảo tính kế thừa tri thức, tính minh bạch của lập luận và chuẩn mực **Liêm chính học thuật (Academic Integrity)**. Một bài tiểu luận, báo cáo đồ án hay công trình nghiên cứu đạt chuẩn luôn bao gồm sự liên kết chặt chẽ giữa các thành phần chính trong chuỗi tri thức khoa học:

- **Tác giả và Công trình nguồn (Primary Authors & Source Literature):** Các nhà nghiên cứu, nhóm tác giả đã thực hiện các thí nghiệm, chứng minh lý thuyết và công bố kết quả trên các tạp chí khoa học hoặc kỷ yếu hội nghị được bình duyệt (*Peer-reviewed Journals & Conferences*).
- **Các Tổ chức Đăng ký và Lập chỉ mục Học thuật (Scholarly Registries & Indexing Databases):** Các cơ quan quốc tế như **CrossRef** (cơ quan cấp phát mã định danh số DOI toàn cầu), **Semantic Scholar** (thuộc Viện Nghiên cứu Trí tuệ Nhân tạo Allen – AI2), **OpenAlex** (danh mục học thuật mở toàn cầu của OurResearch), **arXiv**, **IEEE Xplore**, **ACM Digital Library**... chịu trách nhiệm lưu trữ siêu dữ liệu thư mục (*Bibliographic Metadata*: Tiêu đề, Tác giả, Năm xuất bản, Tạp chí, Số tập, Số trang, DOI, URL) và bản tóm tắt nội dung (*Abstract*).
- **Người viết học thuật (Sinh viên / Học viên / Nhà nghiên cứu):** Người đọc, tổng hợp các công trình đi trước và đưa vào bài viết của mình dưới hai hình thức song hành bắt buộc:
  1. *Trích dẫn trong thân bài (In-text Citation):* Đặt ký hiệu tham chiếu ngay tại câu khẳng định (*Claim sentence*), ví dụ `[1]`, `[2, 5]` theo chuẩn IEEE hoặc `(Vaswani et al., 2017)`, `Nguyễn và cs. (2023)` theo chuẩn APA 7.
  2. *Danh mục tài liệu tham khảo (Reference List / Bibliography):* Liệt kê đầy đủ thông tin chi tiết của từng tài liệu ở cuối bài viết để người đọc và giảng viên có thể truy xuất ngược lại nguồn gốc.
- **Giảng viên hướng dẫn và Hội đồng đánh giá (Instructors & Reviewers):** Những người chịu trách nhiệm thẩm định tính xác thực của các nguồn tài liệu được viện dẫn, kiểm tra xem sinh viên có thực sự đọc và hiểu đúng nội dung tài liệu gốc hay không, từ đó đưa ra điểm số đánh giá công bằng.

Tuy nhiên, kể từ khi các Mô hình Ngôn ngữ Lớn (LLMs) ra đời và phổ biến rộng rãi, quy trình viết và trích dẫn truyền thống này đã bị xáo trộn mạnh mẽ. Thay vì tìm kiếm bài báo thật trên các thư viện số, đọc phần Abstract và tự viết lại câu trích dẫn, nhiều sinh viên sử dụng câu lệnh (*prompt*) yêu cầu ChatGPT, Gemini hoặc Claude *"Hãy viết cho tôi một bài tiểu luận 3.000 từ về chủ đề X kèm theo 15 trích dẫn chuẩn APA/IEEE mới nhất giai đoạn 2020–2026"*.

Do LLM không phải là một hệ quản trị cơ sở dữ liệu truy vấn chính xác mà là một mô hình sinh văn bản dựa trên xác suất thống kê của các chuỗi token, mô hình sẽ ghép nối các mảnh thông tin rời rạc trong không gian tham số (*parametric memory*) để tạo ra những tài liệu tham khảo "nghe có vẻ rất hợp lý" nhưng sai lệch hoàn toàn so với thực tế. Các nghiên cứu thực nghiệm quốc tế (như Walters & Wilder, 2023; Agrawal et al., 2024) đã chỉ ra rằng từ **30% đến hơn 55%** các trích dẫn do các mô hình LLM phổ thông tự sinh ra mà không có công cụ tìm kiếm hỗ trợ đều mắc ít nhất một dạng lỗi ảo giác (*hallucination*).

### 2.1.2 Phân loại 4 dạng "Ảo giác trích dẫn" (Taxonomy of Citation Hallucinations)

Qua quá trình khảo sát thực tế hàng trăm mẫu trích dẫn lỗi trong tiểu luận sinh viên và các văn bản do LLM sinh ra, nhóm nghiên cứu hệ thống hóa và phân định rạch ròi các sai phạm trích dẫn thành **4 nhóm lỗi chính (Type 1 – Type 4)** tương ứng với **6 phân lớp phụ (Subtypes)**. Sơ đồ phân loại tổng quát được minh họa tại **Hình 2.1** và đặc tả chi tiết tại **Bảng 2.1**.

```mermaid
flowchart TD
    Root["Hệ thống Phân loại Trích dẫn Học thuật<br/>(Veri-Cite Citation Taxonomy)"]
  
    Root --> Valid["HỢP LỆ (VERIFIED - Nhãn Xanh)<br/>Subtype: valid_citation<br/>Nguồn tồn tại thật + Đúng Metadata + Đúng Ngữ cảnh"]
    Root --> Defect["SAI PHẠM & ẢO GIÁC TRÍCH DẪN<br/>(Academic Citation Defects)"]
    Root --> Unver["CHƯA THỂ XÁC MINH (UNVERIFIABLE / UNVERIFIED - Nhãn Xám)<br/>Thiếu thông tin tối thiểu hoặc nguồn ngoài phạm vi CSDL"]

    Defect --> T1["LOẠI 1: NGUỒN BỊA ĐẶT HOÀN TOÀN<br/>(Type 1: Fabricated Source - Nhãn Đỏ)<br/>Subtype: fabricated_source<br/>Bài báo và DOI hoàn toàn không tồn tại"]
    Defect --> T2["LOẠI 2: SAI LỆCH SIÊU DỮ LIỆU<br/>(Type 2: Metadata Mismatch - Nhãn Cam)<br/>Subtype: metadata_mismatch<br/>Bài báo có thật nhưng sai tác giả / năm / tạp chí"]
    Defect --> T3["LOẠI 3: BÓP MÉO NGỮ CẢNH<br/>(Type 3: Context Mismatch - Nhãn Vàng)<br/>Subtype: context_mismatch<br/>Nguồn thật nhưng câu claim lệch / mâu thuẫn với Abstract"]
    Defect --> T4["LOẠI 4: BẤT NHẤT CẤU TRÚC THAM CHIẾU<br/>(Type 4: Structural Mapping Defect)"]

    T4 --> T4A["Trích dẫn Ma (Forward Ghost - Nhãn Đỏ)<br/>Subtype: ghost_in_text<br/>Có [k] hoặc (Author, Year) trong bài nhưng thiếu trong References"]
    T4 --> T4B["Tài liệu Mồ côi (Backward Orphan - Nhãn Vàng)<br/>Subtype: orphan_reference<br/>Có trong danh mục References nhưng không bao giờ được trích dẫn"]
```

*Hình 2.1: Sơ đồ phân loại 4 nhóm lỗi "Ảo giác trích dẫn" (Citation Hallucination Taxonomy) trong hệ thống Veri-Cite*

Đặc điểm nhận diện, nguyên nhân phát sinh và mức độ nghiêm trọng của từng phân lớp được trình bày chi tiết trong **Bảng 2.1**:

*Bảng 2.1: Bảng phân loại chi tiết 4 nhóm lỗi ảo giác trích dẫn và 6 phân lớp phụ trong Veri-Cite*

| Mã loại lỗi                               | Nhãn chính (Primary Verdict) | Phân lớp phụ (Subtype) | Mô tả bản chất nghiệp vụ & Ví dụ điển hình                                                                                                                                                                                                                                                                                                            |                Tầng phát hiện chủ lực                |
| :------------------------------------------- | :-----------------------------: | :-----------------------: | :--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :--------------------------------------------------------: |
| **Hợp lệ (Control)**                 |   `VERIFIED` *(Xanh lá)*   |    `valid_citation`    | Bài báo tồn tại thực tế trên CSDL khoa học, họ tác giả và năm xuất bản khớp chính xác (dung sai $\pm 1$ năm preprint), có marker viện dẫn trong bài và câu khẳng định phản ánh đúng nội dung Abstract.                                                                                                                        |           Cả 4 Tầng (Tier 1 $\rightarrow$ 4)           |
| **Type 1: Fabricated Source**          |   `HALLUCINATED` *(Đỏ)*   |   `fabricated_source`   | **Nguồn tài liệu bịa đặt 100%:** Bài báo hoàn toàn không tồn tại trên CrossRef, Semantic Scholar và OpenAlex; hoặc mã DOI được LLM tự chế biến (trả về HTTP 404 hoặc trỏ sang một bài báo y sinh học hoàn toàn khác với tiêu đề khoa học máy tính trong bài).                                                    |        **Tầng 2** (`VerificationService`)        |
| **Type 2: Metadata Discrepancy**       | `METADATA_MISMATCH` *(Cam)* |   `metadata_mismatch`   | **Chắp vá siêu dữ liệu (Chimera Citation):** Tiêu đề bài báo hoặc DOI là có thật, nhưng LLM ghép nhầm tên tác giả của bài khác, hoặc tự ý dịch chuyển năm xuất bản lệch quá xa (ví dụ bài báo gốc năm 2016 nhưng ghi năm 2023 để giả làm tài liệu mới).                                                    |            **Tầng 2** (`FuzzyMatcher`)            |
| **Type 3: Contextual Distortion**      |   `SUSPICIOUS` *(Vàng)*   |   `context_mismatch`   | **Trích dẫn sai ngữ cảnh / Bóp méo sự thật:** Sinh viên viện dẫn một bài báo thật, đúng tác giả và năm, nhưng câu khẳng định trong bài viết không liên quan đến chủ đề của bài báo (Cosine Similarity $< 0.45$) hoặc mâu thuẫn trực tiếp với kết luận trong Abstract (NLI `contradiction` $\ge 0.60$). | **Tầng 3** (`SimilarityChecker` & `NLIChecker`) |
| **Type 4A: Forward Ghost Citation**    |   `HALLUCINATED` *(Đỏ)*   |     `ghost_in_text`     | **Trích dẫn ma chiều thuận:** Trong thân bài viết xuất hiện chỉ mục trích dẫn như `[15]` hoặc `(Lê và cs., 2024)` để tạo vẻ ngoài có căn cứ khoa học, nhưng trong phần *References* cuối bài hoàn toàn không có mục tương ứng.                                                                                 |           **Tầng 1** (`CitationMapper`)           |
| **Type 4B: Backward Orphan Reference** |   `SUSPICIOUS` *(Vàng)*   |   `orphan_reference`   | **Tài liệu tham khảo mồ côi chiều nghịch:** Sinh viên sao chép hàng loạt bài báo thật đưa vào danh mục *References* cuối bài nhằm tăng số lượng tài liệu tham khảo, nhưng hoàn toàn không trích dẫn bất kỳ lần nào trong thân bài.                                                                               |           **Tầng 1** (`CitationMapper`)           |

### 2.1.3 Khảo sát các hệ thống và công cụ liên quan trên thế giới

Để định vị rõ giá trị đóng góp của dự án **Veri-Cite**, nhóm đã tiến hành khảo sát các giải pháp phần mềm và nền tảng kiểm tra học thuật phổ biến hiện nay trên thế giới:

1. **Turnitin (Feedback Studio & Turnitin AI Writing Indicator):**
   - *Cơ chế hoạt động:* So sánh chuỗi văn bản của bài nộp với kho dữ liệu văn bản trên Internet và kho bài nộp sinh viên để tính tỷ lệ trùng lặp (*Similarity Index*), kết hợp bộ phân loại thống kê để ước lượng phần trăm văn bản do AI sinh ra.
   - *Hạn chế đối với bài toán ảo giác trích dẫn:* Turnitin không truy vấn trực tiếp API của CrossRef/Semantic Scholar để xác minh từng mục trong danh mục tài liệu tham khảo có tồn tại thật hay không, cũng không đối chiếu câu khẳng định trong bài với Abstract của bài báo gốc. Một trích dẫn bịa đặt 100% bởi ChatGPT sẽ không trùng với tài liệu nào trước đó và dễ dàng vượt qua kiểm tra đạo văn của Turnitin.
2. **GPTZero / Originality.ai / ZeroGPT:**
   - *Cơ chế hoạt động:* Đo lường độ ngạc nhiên (*Perplexity*) và biến thiên độ dài câu (*Burstiness*) của văn bản để dự đoán xác suất văn bản được viết bởi AI.
   - *Hạn chế:* Hoạt động như một hộp đen dự đoán phong cách viết, tỷ lệ dương tính giả (*False Positive*) cao đối với người viết không phải bản xứ (*non-native English speakers*), không có khả năng bóc tách cấu trúc APA/IEEE hay kiểm chứng sự thật của nguồn trích dẫn.
3. **Scite.ai (Smart Citations & Scite Assistant):**
   - *Cơ chế hoạt động:* Phân loại các trích dẫn giữa các bài báo đã xuất bản thành ba nhóm: *Supporting* (Ủng hộ), *Mentioning* (Đề cập) và *Contrasting* (Phản박).
   - *Hạn chế:* Là nền tảng thương mại thu phí thuê bao đắt đỏ, tập trung vào việc tra cứu mạng lưới giữa các bài báo đã xuất bản hơn là công cụ chấm điểm tiểu luận PDF đầu-cuối hỗ trợ phát hiện đồng thời 4 loại lỗi (Type 1–4) và hỗ trợ văn bản Tiếng Việt cho các trường đại học tại Việt Nam.
4. **Tra cứu thủ công qua Google Scholar / CrossRef Web UI:**
   - *Hạn chế:* Đòi hỏi giảng viên phải cắt dán thủ công từng tiêu đề và tự đọc hiểu từng Abstract, hoàn toàn không tự động hóa được cho cả tệp PDF hàng chục trang.

Bảng 2.2 dưới đây tổng hợp kết quả so sánh đối chiếu giữa **Veri-Cite** và các công cụ hiện có:

*Bảng 2.2: Bảng so sánh đối chiếu tính năng giữa hệ thống Veri-Cite và các công cụ hiện có*

| Tiêu chí so sánh                                                        |          Turnitin          |           GPTZero           |          Scite.ai          | Tra cứu thủ công (Google Scholar) |          Hệ thống **Veri-Cite** (Đề xuất)          |
| :------------------------------------------------------------------------- | :-------------------------: | :--------------------------: | :-------------------------: | :----------------------------------: | :------------------------------------------------------------: |
| **Tự động bóc tách PDF tiểu luận (Body & References)**        |             Có             | Không (chỉ văn bản thô) |          Hạn chế          |                Không                |            **Có (PyMuPDF + Regex APA/IEEE)**            |
| **Phát hiện nguồn bịa đặt hoàn toàn (Type 1)**               |           Không           |            Không            |      Có (Một phần)      |           Có (Thủ công)           |           **Có (Tự động qua 3 CSDL mở)**           |
| **Phát hiện sai lệch Tác giả / Năm / Tạp chí (Type 2)**      |           Không           |            Không            |          Hạn chế          |           Có (Thủ công)           |          **Có (`FuzzyMatcher` đa chiều)**          |
| **Phát hiện trích dẫn sai ngữ cảnh với Abstract (Type 3)**    |           Không           |            Không            |    Có (Chỉ Tiếng Anh)    |        Có (Đọc thủ công)        |           **Có (SBERT + Cross-Encoder NLI)**           |
| **Phát hiện Trích dẫn ma & Tài liệu mồ côi (Type 4)**        |           Không           |            Không            |           Không           |           Rất tốn công           |         **Có (`CitationMapper` hai chiều)**         |
| **Hỗ trợ văn bản Tiếng Việt & Xuyên ngôn ngữ Việt – Anh** |          Hạn chế          |          Rất kém          |           Không           |              Thủ công              |     **Có (Multilingual SBERT + Diacritic Folding)**     |
| **Giải thích lý do minh bạch (Explainable AI - XAI)**            |    Không (Hộp đen %)    |     Không (Hộp đen %)     |         Trung bình         |            Tự suy luận            | **Có (8 luật tường minh + Bằng chứng chi tiết)** |
| **Bảo mật câu văn bài luận (Zero External Claim Leak)**        | Lưu lên Cloud bên thứ 3 | Gửi lên Cloud bên thứ 3 | Gửi lên Cloud bên thứ 3 |               An toàn               |      **100% chạy Neuro/NLI cục bộ tại Server**      |
| **Chi phí bản quyền vận hành**                                  |  Rất cao (Thuê bao năm)  |      Thu phí theo từ      |    Thu phí ($20/tháng)    |        Miễn phí (Tốn sức)        | **Hoàn toàn miễn phí (100% Open Source & Open API)** |

### 2.1.4 Những thách thức đặt ra trong thực tế

Quá trình xây dựng một hệ thống kiểm chứng trích dẫn tự động từ tệp PDF thực tế đòi hỏi phải giải quyết nhiều thách thức kỹ thuật phức tạp:

1. **Sự đa dạng và dị thường của bố cục tệp PDF:** Các bài tiểu luận và bài báo khoa học có thể được trình bày dạng 1 cột hoặc 2 cột (*two-column academic layout*), chứa tiêu đề đầu trang/chân trang (*headers/footers*), số trang, bảng biểu, công thức toán học và đặc biệt là hiện tượng một mục tài liệu tham khảo bị ngắt làm nhiều dòng (*line-wrapping*) hoặc một từ bị gạch nối ở cuối dòng (*hyphenation*). Nếu không tái tạo đúng luồng văn bản, bộ parser sẽ cắt cụt tiêu đề bài báo dẫn đến tra cứu sai.
2. **Độ nhiễu của định dạng trích dẫn và đặc thù Tiếng Việt:** Sinh viên thường viết lẫn lộn dấu ngoặc kép thẳng (`" "`) và ngoặc kép cong (`“ ”`), dùng các biến thể gạch ngang khác nhau (`-`, `–`, `—`) trong dải số IEEE `[1–3]`, hoặc trong văn bản Tiếng Việt sử dụng các từ viết tắt học thuật như `PGS. TS.`, `và cs.`, `tr. 45` dễ làm các bộ tách câu thông thường hiểu nhầm dấu chấm viết tắt là kết thúc câu. Hơn nữa, khi viết tiểu luận Tiếng Việt, sinh viên thường viết tên tác giả có dấu `(Đặng và Lê, 2022)` nhưng trong mục *References* bài báo quốc tế lại ghi không dấu `Dang, Q. H., & Le, M. T. (2022)`.
3. **Giới hạn tốc độ truy vấn (Rate Limiting) và sự không đồng nhất của các API học thuật:** Mỗi cơ sở dữ liệu mở có cấu trúc JSON trả về và chính sách giới hạn tốc độ rất khác nhau (ví dụ Semantic Scholar công cộng chỉ cho phép ~1 request/giây, OpenAlex lưu Abstract dưới dạng bảng băm chỉ mục ngược `abstract_inverted_index` thay vì chuỗi văn bản). Nếu gọi tuần tự và không có bộ nhớ đệm, việc kiểm tra một bài tiểu luận 30 trích dẫn có thể mất hàng phút hoặc bị chặn bởi lỗi `HTTP 429 Too Many Requests`.
4. **Khoảng cách ngôn ngữ và giới hạn độ dài khi so sánh ngữ nghĩa:** Câu khẳng định trong thân bài thường chỉ dài 1–2 câu (20–40 từ) và có thể được viết bằng Tiếng Việt, trong khi đoạn Abstract của bài báo gốc dài 150–300 từ bằng Tiếng Anh bao quát cả bối cảnh, phương pháp và kết quả. Nếu chỉ lấy trung bình vector của toàn bộ Abstract bằng một mô hình đơn ngữ tiếng Anh, điểm Cosine Similarity sẽ bị pha loãng nghiêm trọng.

---

## 2.2 Giải pháp đề xuất: Kiến trúc Neuro-Symbolic Veri-Cite

Đối mặt với các thách thức nêu trên, nhóm nghiên cứu đề xuất giải pháp xây dựng hệ thống **Veri-Cite** dựa trên **kiến trúc lai Neuro-Symbolic 4 tầng xử lý nối tiếp (4-Tier Neuro-Symbolic Pipeline)** kết hợp cơ chế xử lý bất đồng bộ thời gian thực. Sơ đồ luồng tư duy phương pháp luận của giải pháp được thể hiện tại **Hình 2.2**:

```mermaid
flowchart TD
    Input(["📄 Tệp PDF Tiểu luận Sinh viên<br/>(Digital PDF - Tiếng Anh / Tiếng Việt)"])
  
    subgraph Tier1 ["TẦNG 1: SYMBOLIC PARSER & CITATION MAPPER (Tư duy Biểu tượng)"]
        T1_1["1.1. PDFExtractor (PyMuPDF)<br/>Khôi phục bố cục đa cột, tách Body Text & References"]
        T1_2["1.2. ReferenceListParser & InTextParser<br/>Bóc tách chuẩn IEEE & APA 7 (Hỗ trợ Unicode Tiếng Việt)"]
        T1_3["1.3. CitationMapper (Bipartite Graph)<br/>Ghép cặp hai chiều + Chuẩn hóa không dấu NFD<br/>➜ Phát hiện sớm Lỗi Type 4 (Ghost & Orphan)"]
        T1_1 --> T1_2 --> T1_3
    end

    subgraph Tier2 ["TẦNG 2: MULTI-SOURCE EXISTENCE VALIDATOR (Truy xuất Tri thức Mở)"]
        T2_1["2.1. SQLite Provenance Cache (api_cache.db)<br/>Kiểm tra Cache Hit theo SHA-256 Key & TTL 30 ngày"]
        T2_2["2.2. Cascading API Lookup (ThreadPoolExecutor)<br/>CrossRef API ➔ Semantic Scholar API ➔ OpenAlex API"]
        T2_3["2.3. FuzzyMatcher (Levenshtein + Jaccard + Year ±1)<br/>Đối sánh Tiêu đề, Tác giả, Năm xuất bản<br/>➜ Phân định Lỗi Type 1 (Bịa đặt) & Type 2 (Sai Metadata)"]
        T2_1 --> T2_2 --> T2_3
    end

    subgraph Tier3 ["TẦNG 3: MULTILINGUAL NEURO & NLI CHECKER (Tư duy Nơ-ron Học sâu)"]
        T3_1["3.1. Language Detector & Dual-Model Router<br/>Thuần Anh ➔ all-MiniLM-L6-v2<br/>Có Tiếng Việt (Việt-Việt / Việt-Anh) ➔ paraphrase-multilingual-MiniLM-L12-v2"]
        T3_2["3.2. Chunked Cosine Similarity (Max Pooling)<br/>Tách câu bảo vệ từ viết tắt học thuật, chia cửa sổ trượt Abstract"]
        T3_3["3.3. Cross-Encoder NLI (nli-MiniLM2-L6-H768)<br/>Đánh giá xác suất Entailment / Neutral / Contradiction<br/>➜ Phát hiện Lỗi Type 3 (Trích dẫn sai ngữ cảnh)"]
        T3_1 --> T3_2 --> T3_3
    end

    subgraph Tier4 ["TẦNG 4: NEURO-SYMBOLIC DECISION ENGINE & XAI"]
        T4_1["4.1. NeuroSymbolicRuleEngine<br/>Ma trận 8 quy tắc ưu tiên xác định"]
        T4_2["4.2. ScoreCalculator & ExplanationGenerator<br/>Tính điểm Integrity Score (0-100) + Sinh giải thích XAI Tiếng Việt"]
        T4_1 --> T4_2
    end

    Output(["📊 Báo cáo Kiểm chứng Trực quan (Web UI & PDF Audit Report)<br/>Nhãn Xanh (Verified) | Vàng (Suspicious) | Cam (Mismatch) | Đỏ (Hallucinated)"])

    Input --> Tier1
    Tier1 --> Tier2
    Tier2 --> Tier3
    Tier3 --> Tier4
    Tier4 --> Output
```

*Hình 2.2: Sơ đồ luồng tư duy phương pháp luận Neuro-Symbolic 4 tầng của hệ thống Veri-Cite*

Những ưu điểm cốt lõi trong giải pháp đề xuất của nhóm bao gồm:

1. **Giải quyết triệt để bài toán đa cột và Tiếng Việt ở Tầng 1:** Sử dụng `PyMuPDF` kết hợp bộ lọc khoảng trắng, nối từ gạch ngang cuối dòng và mở rộng toàn bộ biểu thức chính quy sang bảng mã Unicode Tiếng Việt (`\u00C0-\u024F\u1E00-\u1EFF`), kết hợp hàm khử dấu `_fold_diacritics()` theo chuẩn NFD giúp ánh xạ chính xác tuyệt đối cả trong trường hợp tên tác giả trong bài viết có dấu nhưng danh mục tài liệu tham khảo viết không dấu.
2. **Tối ưu tốc độ và khả năng chịu lỗi ở Tầng 2:** Áp dụng kiến trúc truy vấn thác đổ (*Cascading Query*) qua 3 nguồn độc lập (CrossRef $\rightarrow$ Semantic Scholar $\rightarrow$ OpenAlex) chạy song song trên `ThreadPoolExecutor` (mặc định 4 luồng đồng thời) kết hợp bộ nhớ đệm SQLite bền vững. Ngay khi nguồn đứng trước tìm thấy đầy đủ cả siêu dữ liệu chuẩn và đoạn Abstract, hệ thống dừng ngay việc gọi các nguồn tiếp theo để tiết kiệm băng thông; nếu nguồn đầu thiếu Abstract, hệ thống tự động gọi bổ sung (*Abstract Enrichment*) từ nguồn kế tiếp.
3. **Định tuyến ngữ nghĩa đa ngôn ngữ thông minh ở Tầng 3:** Thay vì dùng một mô hình duy nhất, `TextEmbedder` được thiết kế theo mẫu *Singleton Dual-Model Lazy Loading*: mặc định dùng `all-MiniLM-L6-v2` siêu nhẹ cho tiếng Anh, và tự động nạp `paraphrase-multilingual-MiniLM-L12-v2` ngay khi phát hiện ký tự Tiếng Việt trong câu khẳng định hoặc Abstract. Đoạn Abstract dài được chia thành các phân đoạn câu chồng lấp (*Sentence Chunking*) để tính điểm tương đồng cực đại (*Max Chunk Similarity*), sau đó đưa phân đoạn khớp nhất vào mô hình Cross-Encoder NLI để kiểm tra mâu thuẫn logic.
4. **Tính minh bạch và tôn trọng bằng chứng ở Tầng 4:** Bộ luật quyết định `NeuroSymbolicRuleEngine` không bao giờ quy kết oan một tài liệu là bịa đặt (`HALLUCINATED`) nếu nguyên nhân không tìm thấy là do lỗi mạng hoặc tài liệu không có thông tin tra cứu (khi đó được gán nhãn `UNVERIFIED` / `UNVERIFIABLE`). Đồng thời, mọi phán quyết của AI đều có thể được Quản trị viên rà soát và ghi đè có kiểm toán (*Audited Citation Override*) mà vẫn bảo toàn nguyên vẹn dữ liệu gốc.

---

## 2.3 Quy trình lập kế hoạch thực hiện dự án

Dự án được thực hiện bởi nhóm 2 sinh viên **Lê Văn Triều An (52300002)** và **Võ Thanh Phong (52300050)** dưới sự hướng dẫn trực tiếp của giảng viên **ThS. Võ Thị Kim Anh** trong thời gian 15 tuần, chia thành 8 giai đoạn chuẩn mực theo quy trình kỹ thuật phần mềm. Bảng tóm tắt quy trình lập kế hoạch thực hiện dự án được trình bày tại **Bảng 2.3** và phân công nhiệm vụ chi tiết giữa các thành viên được trình bày tại **Bảng 2.4**.

*Bảng 2.3: Bảng tóm tắt quy trình lập kế hoạch thực hiện dự án Veri-Cite*

| Giai đoạn                                                                           | Công việc chính                                                      | Công việc chi tiết                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| :------------------------------------------------------------------------------------ | :---------------------------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **1. Xác định yêu cầu và phạm vi của dự án** *(Tuần 1 – Tuần 2)* | 1.1 Khảo sát thực trạng và thu thập yêu cầu                     | - Tìm hiểu tài liệu khoa học về hiện tượng *Citation Hallucination* trong các mô hình ngôn ngữ lớn (LLM).- Khảo sát các chuẩn trích dẫn học thuật phổ biến (APA 7th Edition, IEEE) trong tiểu luận tiếng Anh và tiếng Việt.- Thảo luận với giảng viên hướng dẫn (Cô Võ Thị Kim Anh) để xác định rõ nhu cầu thực tế của giảng viên khi chấm tiểu luận.- Lập tài liệu đề cương chi tiết (`docs/docs.md`).                                                                                                                                                  |
|                                                                                       | 1.2 Phân tích và xác định phạm vi dự án                        | - Phân loại 4 nhóm lỗi ảo giác trích dẫn (Type 1, Type 2, Type 3, Type 4) và 6 phân lớp phụ.- Xác định danh sách các chức năng chính dành cho Người dùng (Giảng viên/Sinh viên) và Quản trị viên (Admin Panel).- Xác định chính sách nguồn gốc dữ liệu, tuân thủ bản quyền API học thuật (`DATA_PROVENANCE_AND_RETENTION.md`).                                                                                                                                                                                                                                                |
| **2. Lập kế hoạch dự án** *(Tuần 2 – Tuần 3)*                         | 2.1 Tổ chức nhóm dự án và công cụ làm việc                    | - Phân công vai trò cụ thể cho 2 thành viên trong nhóm.- Thiết lập kho lưu trữ mã nguồn trên GitHub, quy ước nhánh (Git Flow) và quy chuẩn commit.- Thiết lập kênh giao tiếp nhóm và lịch báo cáo tiến độ định kỳ hàng tuần với GVHD.                                                                                                                                                                                                                                                                                                                                                   |
|                                                                                       | 2.2 Lập kế hoạch thời gian thực hiện                              | - Chia nhỏ khối lượng công việc thành các mốc bàn giao (Milestones) theo từng tầng của kiến trúc Neuro-Symbolic.- Xác định các chỉ số KPI đánh giá chất lượng phần mềm và mô hình AI.                                                                                                                                                                                                                                                                                                                                                                                                         |
| **3. Thiết kế kiến trúc hệ thống** *(Tuần 3 – Tuần 5)*               | 3.1 Thiết kế kiến trúc tổng thể và Pipeline 4 tầng              | - Thiết kế kiến trúc phân tầng kết hợp RESTful API, Background Job Manager, SSE Event Bus và 4-Tier Core Engine.- Thiết kế sơ đồ Use Case, đặc tả chi tiết Use Case, vẽ Sequence Diagram và Activity Diagram cho từng chức năng.- Thiết kế ma trận 8 quy tắc quyết định (`NeuroSymbolicRuleEngine`) và công thức tính điểm `ScoreCalculator`.                                                                                                                                                                                                                                         |
|                                                                                       | 3.2 Thiết kế cơ sở dữ liệu                                        | - Thiết kế sơ đồ thực thể liên kết (ERD) và cấu trúc vật lý cho 2 cơ sở dữ liệu SQLite (`documents.db` gồm 8 bảng nghiệp vụ và `api_cache.db` lưu bộ nhớ đệm học thuật).- Thiết kế các chỉ mục (Indexes) tối ưu hóa truy vấn phân trang, lọc và kiểm toán.                                                                                                                                                                                                                                                                                                                    |
|                                                                                       | 3.3 Thiết kế giao diện người dùng (UI/UX)                         | - Xây dựng hệ thống Design System theo phong cách *Editorial SaaS* (phông chữ DM Sans & JetBrains Mono, bảng màu Zinc, hỗ trợ Dark/Light Mode).- Thiết kế cấu trúc màn hình cho phân hệ Người dùng và 9 màn hình của phân hệ Quản trị viên (`ADMIN_DESIGN.md`, `ui_documentation.md`).                                                                                                                                                                                                                                                                                                   |
| **4. Phát triển hệ thống (Implementation)** *(Tuần 5 – Tuần 11)*       | 4.1 Thiết lập môi trường phát triển                              | - Cài đặt môi trường ảo Python 3.11+, FastAPI, PyMuPDF, Sentence-Transformers, PyTorch (CPU) cho Backend.- Khởi tạo dự án Frontend với Vite, React 19, TypeScript và Tailwind CSS.                                                                                                                                                                                                                                                                                                                                                                                                                               |
|                                                                                       | 4.2 Phát triển Core Engine & Backend API                              | - Xây dựng Tầng 1 (`PDFExtractor`, `ReferenceListParser`, `InTextParser`, `CitationMapper` hỗ trợ cả Tiếng Anh & Tiếng Việt).- Xây dựng Tầng 2 (`CrossRefClient`, `SemanticScholarClient`, `OpenAlexClient`, `FuzzyMatcher`, `VerificationService`, `CacheManager`).- Xây dựng Tầng 3 (`TextEmbedder` Dual-Model Lazy Loading, `SimilarityChecker`, `NLIChecker`).- Xây dựng Tầng 4 (`NeuroSymbolicRuleEngine`, `ExplanationGenerator`, `ScoreCalculator`, `PDFReportGenerator`).- Xây dựng hệ thống RESTful API, xác thực JWT, SSE Streaming và Admin Panel APIs. |
|                                                                                       | 4.3 Phát triển Frontend Web App                                       | - Xây dựng bộ UI Components dùng chung (`Button`, `Input`, `Card`, `Badge`, `Modal`, `StatCard`, `ProgressBar`).- Xây dựng các thành phần chuyên biệt (`IntegrityRing`, `FileUpload`, `AnalysisProgressModal`, `CitationTable`, `CitationDetailDrawer`).- Tích hợp toàn bộ các trang người dùng và 9 trang quản trị viên kết nối với Backend API.                                                                                                                                                                                                                           |
| **5. Kiểm thử và Đánh giá thực nghiệm** *(Tuần 11 – Tuần 13)*      | 5.1 Kiểm thử đơn vị (Unit Testing)                                 | - Viết và thực thi **346 hàm kiểm thử tự động (`362` test cases trên 17 bộ kịch bản)** bằng `pytest` cho từng module (`test_parser.py`, `test_intext_mapper.py`, `test_multilingual_vietnamese.py`, `test_validator.py`, `test_neuro.py`, `test_decision_engine.py`, v.v.).                                                                                                                                                                                                                                                                                                              |
|                                                                                       | 5.2 Kiểm thử tích hợp và hệ thống (Integration & System Testing) | - Kiểm thử luồng khép kín End-to-End (`test_pipeline.py`), kiểm thử bảo mật phân quyền Admin/User và kiểm thử giao diện qua Swagger UI & trình duyệt.                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
|                                                                                       | 5.3 Xây dựng Benchmark & Đánh giá mô hình                        | - Xây dựng công cụ sinh dữ liệu đối sánh với Google AI Studio Gemini API (`make_ground_truth.py`) và thu thập bài báo thực tế từ arXiv.- Thiết kế thuật toán chia tập chống rò rỉ (`split_benchmark.py`) và chạy script đánh giá `evaluate.py` đo Precision, Recall, F1, Latency.                                                                                                                                                                                                                                                                                                        |
| **6. Triển khai và Vận hành** *(Tuần 13 – Tuần 14)*                    | 6.1 Đóng gói và triển khai hệ thống                              | - Viết `Dockerfile` cho Backend và Frontend, cấu hình `docker-compose.yml` với Persistent Volumes và Healthcheck.- Thiết lập đường hầm Ngrok phục vụ demo trực tuyến và cấu hình GitHub Actions CI.                                                                                                                                                                                                                                                                                                                                                                                                    |
|                                                                                       | 6.2 Giám sát và tối ưu hiệu năng                                 | - Kiểm tra trạng thái sức khỏe từng mô-đun qua `/api/v1/health/pipeline` và giao diện Pipeline Monitor.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| **7. Bảo trì và Nâng cấp** *(Tuần 14)*                                  | 7.1 Tinh chỉnh và mở rộng tính năng                               | - Khắc phục các lỗi biên phát hiện qua kiểm toán hệ thống (`docs/system-audit`).- Nâng cấp hỗ trợ toàn diện văn bản Tiếng Việt và định tuyến đa ngôn ngữ Việt – Anh.                                                                                                                                                                                                                                                                                                                                                                                                                          |
| **8. Quản lý dự án và Viết báo cáo** *(Tuần 14 – Tuần 15)*         | 8.1 Tổng hợp tài liệu và viết báo cáo                           | - Hoàn thiện toàn bộ tài liệu kỹ thuật, đặc tả kiểm thử và viết cuốn Báo cáo Dự án Công nghệ thông tin hoàn chỉnh.- Chuẩn bị slide thuyết trình và kịch bản demo bảo vệ trước Hội đồng.                                                                                                                                                                                                                                                                                                                                                                                                |

*Bảng 2.4: Bảng phân công nhiệm vụ chi tiết giữa hai thành viên thực hiện dự án*

| Họ và tên sinh viên      | Mã số sinh viên | Vai trò chính                                                                                                          | Các hạng mục công việc phụ trách chi tiết                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| :--------------------------- | :----------------: | :----------------------------------------------------------------------------------------------------------------------- | :----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Lê Văn Triều An** | **52300002** | **Co-Lead Developer***(Symbolic Parser, Frontend Architecture, UI/UX Redesign, Admin Panel UI & System Testing)* | - Nghiên cứu và xây dựng Tầng 1 – Symbolic Parser (`pdf_extractor.py`, `intext_parser.py`, `ref_list_parser.py`, `citation_mapper.py`).- Thiết kế và hiện thực hóa toàn bộ hệ thống giao diện Frontend React 19 + TypeScript + Tailwind CSS (`ThemeContext`, Design System Dark/Light Mode, `Dashboard`, `AnalysisReport`, `CitationDetailDrawer`).- Xây dựng giao diện cho 9 phân hệ Quản trị viên (Admin Panel UI) và kết nối RESTful API / SSE.- Viết bộ Unit Test cho Tầng 1 (`test_parser.py`, `test_intext_mapper.py`) và thực hiện kiểm thử giao diện người dùng (UAT).- Biên soạn tài liệu thiết kế giao diện (`ui_documentation.md`) và các chương Thiết kế, Thực thi giao diện trong báo cáo.                                                                                                                                                                            |
| **Võ Thanh Phong**    | **52300050** | **Co-Lead Developer***(Validator, Neuro-Symbolic Engine, Backend FastAPI, Benchmark Evaluation & DevOps)*        | - Nghiên cứu và xây dựng Tầng 2 – Existence Validator (`crossref_client.py`, `semantic_scholar.py`, `openalex_client.py`, `fuzzy_matcher.py`, `verification_service.py`) và bộ đệm SQLite `api_cache.db`.- Nghiên cứu và xây dựng Tầng 3 – Neuro Checker (`embedder.py` Dual-Model Tiếng Anh & Tiếng Việt, `similarity.py`, `nli_checker.py`) và Tầng 4 – Decision Engine (`rules.py`, `explainability.py`, `score_calculator.py`).- Phát triển hệ thống Backend FastAPI, SQLite `DocumentStore`, xác thực JWT, `JobManager` SSE, `PDFReportGenerator` và các Admin Endpoints.- Xây dựng bộ dữ liệu **VeriCite Ground Truth Benchmark**, tích hợp Gemini API (`make_ground_truth.py`), thiết kế Docker Compose và viết bộ kiểm thử Backend/Benchmark.- Biên soạn tài liệu kiểm thử (`test_documentation.md`), chính sách dữ liệu và đồng biên soạn báo cáo. |

---

## 2.4 Chức năng nghiệp vụ và Yêu cầu hệ thống

### 2.4.1 Chức năng người dùng (Giảng viên & Sinh viên)

Người dùng thông thường của hệ thống bao gồm **Giảng viên (`lecturer`)** và **Sinh viên / Nhà nghiên cứu (`student`)**. Sau khi truy cập vào ứng dụng Web Veri-Cite, người dùng có thể thực hiện đầy đủ các chức năng nghiệp vụ sau:

- **Đăng ký và Đăng nhập xác thực:** Người dùng tạo tài khoản mới (nếu Admin bật cho phép đăng ký công khai) hoặc đăng nhập vào hệ thống bằng địa chỉ Email và Mật khẩu. Hệ thống xác thực bằng thuật toán băm `bcrypt` và cấp phát chuỗi mã thông báo **JWT (JSON Web Token)** để duy trì phiên làm việc an toàn.
- **Quản lý hồ sơ và tùy chỉnh giao diện:** Người dùng xem thông tin tài khoản cá nhân (họ tên, email, khoa trực thuộc, vai trò), chuyển đổi tức thời giữa chế độ giao diện **Tối (Dark Mode)** và **Sáng (Light Mode)**, cũng như nhận các thông báo trong ứng dụng (*In-app Notifications*) khi tác vụ phân tích hoàn tất.
- **Xem bảng điều khiển tổng quan cá nhân (Personal Dashboard):** Xem các thẻ chỉ số thống kê (KPI Cards) tổng hợp trên các tài liệu của chính mình, bao gồm: Tổng số tài liệu đã phân tích, Tổng số trích dẫn đã kiểm tra, Số lượng trích dẫn Xác thực (`Verified`), Đáng ngờ (`Suspicious`), Bịa đặt (`Hallucinated`) và Điểm Liêm chính trung bình.
- **Tải lên tiểu luận PDF và theo dõi tiến độ thời gian thực:** Người dùng kéo thả hoặc chọn tệp PDF từ máy tính để tải lên. Hệ thống kiểm tra tính hợp lệ của tệp (định dạng `.pdf`, chữ ký nhị phân `%PDF-`, dung lượng $\le 50$ MB), khởi chạy tác vụ phân tích ngầm và hiển thị cửa sổ `AnalysisProgressModal` cập nhật trực tiếp phần trăm tiến độ qua 4 bước (*Extract $\rightarrow$ Verify $\rightarrow$ Compare $\rightarrow$ Report*) bằng giao thức **SSE (Server-Sent Events)**.
- **Xem báo cáo kiểm chứng trích dẫn trực quan (Analysis Report):**
  - Quan sát **Vòng tròn Điểm Liêm chính (`IntegrityRing`)** hiển thị điểm số từ 0 đến 100, xếp hạng mức độ rủi ro (`EXCELLENT`, `GOOD`, `NEEDS_REVIEW`, `HIGH_RISK`) và phán quyết tổng thể (`PASS`, `CONDITIONAL_PASS`, `REVIEW_REQUIRED`, `REJECT`).
  - Xem bảng phân rã chi tiết các khoản điểm bị khấu trừ theo từng loại lỗi (`IntegrityScoreBreakdown`).
  - Duyệt danh sách toàn bộ các trích dẫn trong bài thông qua bảng `CitationTable`, hỗ trợ lọc nhanh theo từng nhãn trạng thái (`All`, `Verified`, `Suspicious`, `Hallucinated`, `Metadata Mismatch`, `Unverifiable`) và tìm kiếm theo từ khóa tên tác giả, tiêu đề hoặc câu trích dẫn.
- **Khám phá giải thích XAI chuyên sâu cho từng trích dẫn (`CitationDetailDrawer`):** Khi nhấp vào một trích dẫn bất kỳ, một ngăn kéo trượt ra hiển thị toàn bộ hồ sơ pháp y học thuật (*Forensic Audit Trail*) của trích dẫn đó:
  - Chuỗi tài liệu tham khảo gốc trong bài so với siêu dữ liệu chuẩn tìm thấy trên CrossRef / Semantic Scholar / OpenAlex (kèm điểm khớp Tiêu đề, Tác giả, Năm và nút liên kết mở trực tiếp bài báo gốc).
  - Câu khẳng định trong thân bài (*In-text Claim*) đặt cạnh đoạn văn bản khớp nhất trong *Abstract* của bài báo gốc (`best_matching_chunk`), kèm theo thanh đo điểm **Cosine Similarity**, trạng thái định tuyến đa ngôn ngữ (`Multilingual Routed`) và kết quả suy diễn logic **NLI** (`Entailment`, `Neutral`, `Contradiction`).
  - Lời giải thích **Explainable AI (XAI)** bằng ngôn ngữ tự nhiên chỉ rõ mã quy tắc đã kích hoạt (`RULE_01` đến `RULE_07`) và danh sách các khuyến nghị khắc phục cụ thể.
- **Xuất báo cáo kiểm toán ra tệp PDF chuyên nghiệp (Export PDF Audit Report):** Người dùng có thể tải xuống bản báo cáo kiểm chứng dưới định dạng tệp PDF theo 2 chế độ:
  - *Chế độ Tóm tắt (`Summary Mode`):* Tổng hợp điểm số, bảng phân bố lỗi và danh sách các trích dẫn vi phạm nghiêm trọng nhất phục vụ đính kèm phiếu chấm bài.
  - *Chế độ Toàn diện (`Full Audit Mode`):* Xuất đầy đủ hồ sơ kiểm chứng, bằng chứng đối sánh và lời giải thích XAI của tất cả mọi trích dẫn trong tài liệu.
- **Quản lý kho tài liệu, lịch sử và cài đặt phân tích:** Duyệt lại toàn bộ lịch sử các bài tiểu luận đã tải lên (`Documents` & `History`), xóa tài liệu cá nhân, hoặc điều chỉnh cấu hình phân tích ưu tiên (`Settings`: chuẩn trích dẫn mặc định APA/IEEE/Auto, ngưỡng nhạy cảm Cosine Similarity, bật/tắt thông báo).

### 2.4.2 Chức năng người quản trị (System Administrator)

Người quản trị hệ thống là người dùng có vai trò `admin`. Bên cạnh toàn bộ các chức năng phân tích tài liệu như người dùng thông thường, Quản trị viên sở hữu quyền truy cập độc quyền vào **Phân hệ Quản trị (Admin Panel)** gồm **9 mô-đun chuyên biệt** để vận hành, giám sát và kiểm toán toàn bộ nền tảng Veri-Cite:

1. **Bảng điều khiển toàn hệ thống (Admin Dashboard – `/admin`):** Theo dõi các chỉ số KPI toàn cục (tổng số người dùng, tổng số tài liệu toàn trường, tổng số trích dẫn đã xử lý, điểm liêm chính trung bình toàn hệ thống), biểu đồ phân bổ chất lượng trích dẫn, biểu đồ xu hướng tải lên theo ngày, danh sách các tài liệu có nguy cơ gian lận cao cần chú ý và trạng thái sức khỏe của Pipeline.
2. **Quản lý người dùng (User Management – `/admin/users`):** Xem danh sách toàn bộ tài khoản với bộ lọc theo vai trò (`admin`, `lecturer`, `student`) và trạng thái (`active`, `locked`); tạo tài khoản mới; cập nhật thông tin khoa/bộ môn và phân quyền; khóa hoặc mở khóa tài khoản vi phạm; cấp lại mật khẩu tạm (*Reset Password*); xóa tài khoản kèm tùy chọn xóa vĩnh viễn tài liệu hoặc **chuyển giao quyền sở hữu tài liệu (*Transfer Ownership*)** sang giảng viên khác. Hệ thống áp dụng ràng buộc an toàn cứng: Admin không thể tự khóa hoặc tự hạ quyền của chính mình.
3. **Xem hồ sơ chi tiết người dùng (User Profile Detail – `/admin/users/:id`):** Kiểm tra thống kê riêng biệt của một cá nhân, danh sách toàn bộ tài liệu người đó đã tải lên và lịch sử thao tác trích xuất từ Nhật ký kiểm toán.
4. **Quản lý tài liệu toàn hệ thống (Document Management – `/admin/documents`):** Quản lý tập trung tất cả tài liệu không phân biệt chủ sở hữu; lọc theo người tải lên, trạng thái, khoảng điểm liêm chính; gán lại chủ sở hữu cho các tài liệu mồ côi (`user_id IS NULL`); thực hiện thao tác hàng loạt (*Bulk Delete / Bulk Export PDF*).
5. **Giám sát và Ghi đè kết quả trích dẫn (Citation Reports & Override – `/admin/reports`):** Rà soát tập trung toàn bộ các trích dẫn bị gắn nhãn `SUSPICIOUS` hoặc `HALLUCINATED` trên toàn hệ thống. Trong trường hợp phát hiện cảnh báo giả (*False Positive* do tài liệu chuyên ngành hiếm), Admin có quyền thực hiện **Ghi đè phán quyết (`Citation Override`)**, nhập lý do chuyên môn để chuyển trạng thái trích dẫn mà không làm hỏng dữ liệu JSON gốc của AI (lưu tách biệt trong bảng `citation_overrides` và tự động tính toán lại điểm số hiển thị).
6. **Giám sát Pipeline & Tác vụ nền (Pipeline Monitor – `/admin/pipeline`):** Theo dõi trực tiếp danh sách các Background Jobs đang chạy, hoàn tất hoặc gặp lỗi; chủ động hủy (*Cancel*) các tác vụ bị treo; kiểm tra trạng thái sức khỏe (`Operational / Degraded`) của 4 mô-đun lõi (`PyMuPDF`, `SQLite Cache`, `Sentence-BERT Embedder`, `Cross-Encoder NLI`), trạng thái kết nối tới 3 nguồn ngoại (CrossRef, Semantic Scholar, OpenAlex) và dung lượng bộ đệm `api_cache` (hỗ trợ nút xóa sạch bộ đệm quá hạn).
7. **Cấu hình hệ thống thời gian thực (System Settings – `/admin/settings`):** Thiết lập chính sách tải lên (dung lượng tối đa MB, định dạng cho phép), ngưỡng tương đồng mặc định, bật/tắt đăng ký tài khoản tự do, cấu hình thời gian sống của JWT Token và cập nhật API Keys / Email định danh Polite Pool cho các nguồn học thuật (tự động che khuất chuỗi khóa nhạy cảm và áp dụng ngay lập tức thông qua cơ chế `pipeline.reconfigure()` mà không cần khởi động lại máy chủ).
8. **Nhật ký kiểm toán bảo mật (Audit Logs – `/admin/audit-logs`):** Ghi vết bất biến mọi sự kiện quan trọng (`LOGIN_SUCCESS`, `LOGIN_FAIL`, `REGISTER`, `UPLOAD_DOCUMENT`, `DELETE_DOCUMENT`, `CREATE_USER`, `LOCK_USER`, `CHANGE_ROLE`, `OVERRIDE_CITATION`, `UPDATE_SETTINGS`) kèm địa chỉ IP, thời gian và đối tượng tác động; hỗ trợ bộ lọc đa tiêu chí và xuất báo cáo kiểm toán ra tệp **CSV**.
9. **Phân tích thống kê chuyên sâu (System Analytics – `/admin/analytics`):** Cung cấp biểu đồ xu hướng tỷ lệ ảo giác theo thời gian, thống kê theo từng Khoa/Bộ môn, bảng xếp hạng người dùng tích cực nhất (*Top Users*) và biểu đồ phân phối điểm số liêm chính toàn trường.

### 2.4.3 Yêu cầu hệ thống

#### 2.4.3.1 Yêu cầu về phần cứng

Nhờ việc lựa chọn các mô hình ngôn ngữ thu gọn tối ưu hóa cao (`MiniLM` ~80MB – 130MB) và cơ chế nạp lười (*Lazy Loading*), hệ thống Veri-Cite có thể vận hành mượt mà hoàn toàn trên CPU tiêu chuẩn mà không bắt buộc phải có card đồ họa rời (GPU) đắt tiền:

- **Máy chủ triển khai (Server):**
  - **CPU:** Intel Xeon / AMD EPYC hoặc Intel Core i5/i7 (tối thiểu 4 nhân vCPU trở lên để tối ưu hóa đa luồng `ThreadPoolExecutor` và suy luận PyTorch trên CPU).
  - **RAM:** Tối thiểu 8 GB (Khuyến nghị **16 GB RAM** trở lên để lưu giữ đồng thời hai mô hình Sentence-BERT đơn ngữ & đa ngôn ngữ cùng mô hình Cross-Encoder NLI trong bộ nhớ RAM).
  - **Ổ cứng:** SSD dung lượng trống tối thiểu **20 GB** (lưu trữ Docker images, khoảng 1.2 GB trọng số mô hình HuggingFace trong volume `vericite_hf_cache`, và các tệp cơ sở dữ liệu SQLite).
  - **Kết nối mạng:** Đường truyền Internet ổn định để truy vấn thời gian thực tới các máy chủ API của CrossRef, Semantic Scholar và OpenAlex.
- **Máy trạm người dùng (Client):**
  - **CPU:** Intel Core i3 / Apple M1 hoặc tương đương trở lên.
  - **RAM:** 4 GB trở lên (Khuyến nghị 8 GB).
  - **Thiết bị hiển thị & Trình duyệt:** Màn hình độ phân giải từ HD/Full HD trở lên, sử dụng trình duyệt web hiện đại hỗ trợ chuẩn ES2022 và `EventSource` (Google Chrome 100+, Microsoft Edge, Mozilla Firefox, Safari).

#### 2.4.3.2 Yêu cầu về phần mềm

Toàn bộ các thành phần phần mềm, thư viện và công cụ sử dụng để phát triển và vận hành hệ thống được tổng hợp tại **Bảng 2.5**:

*Bảng 2.5: Bảng tóm tắt yêu cầu về phần mềm của hệ thống Veri-Cite*

| Thành phần                                    | Công nghệ / Phần mềm yêu cầu                                                                                    | Phiên bản & Vai trò trong hệ thống                                                                                       |
| :---------------------------------------------- | :-------------------------------------------------------------------------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------------------- |
| **Hệ điều hành máy chủ**            | Linux (Ubuntu 22.04/24.04 LTS, Debian) hoặc Windows Server / Docker Desktop (WSL2)                                   | Môi trường lưu trữ và vận hành các Docker containers                                                                 |
| **Hệ điều hành máy trạm**           | Windows 10/11, macOS hoặc Linux                                                                                      | Môi trường phát triển và truy cập giao diện Web                                                                       |
| **Ngôn ngữ & Framework Backend**        | **Python 3.11+ / 3.14** & **FastAPI** (`>= 0.110.0`)                                                    | Xây dựng RESTful API bất đồng bộ, quản lý Background Jobs và SSE                                                     |
| **ASGI Web Server**                       | **Uvicorn** (`uvicorn[standard]`)                                                                             | Máy chủ thực thi ứng dụng FastAPI hiệu năng cao                                                                        |
| **Xử lý PDF & Xuất báo cáo**         | **PyMuPDF (`fitz`)**, **FPDF2 / ReportLab**, Font **DejaVuSans Unicode**                          | Bóc tách bố cục PDF đầu vào và kết xuất báo cáo kiểm toán PDF Tiếng Việt                                      |
| **Mô hình Học sâu & NLP (Tầng 3)**   | **PyTorch** (CPU/CUDA), **Sentence-Transformers** (`>= 2.6.0`), **Transformers**, **NumPy** | Thực thi mô hình `all-MiniLM-L6-v2`, `paraphrase-multilingual-MiniLM-L12-v2` và `cross-encoder/nli-MiniLM2-L6-H768` |
| **Cơ sở dữ liệu & Bộ nhớ đệm**    | **SQLite 3** (Chế độ `PRAGMA journal_mode=WAL`)                                                            | Lưu trữ bền vững `documents.db` (8 bảng nghiệp vụ) và `api_cache.db` (Cache API có TTL)                          |
| **Bảo mật & Xác thực**                | **PyJWT**, **Passlib / Bcrypt**, **Pydantic v2**                                                    | Mã hóa mật khẩu một chiều, cấp phát/xác thực JWT Bearer Token và kiểm tra kiểu dữ liệu                         |
| **Công nghệ Frontend**                  | **React 19**, **TypeScript 5.x**, **Vite 6.x**, **Tailwind CSS 3.4**, **Lucide React**  | Xây dựng giao diện người dùng SPA hiện đại, hỗ trợ Dark/Light Mode                                                 |
| **Công cụ Kiểm thử & Tài liệu API** | **Pytest**, **Unittest.mock**, **Swagger UI / OpenAPI 3.1**                                         | Kiểm thử tự động 346 hàm test (362 test cases trên 17 bộ kịch bản) và tài liệu hóa API tương tác             |
| **Đóng gói & Triển khai**             | **Docker Engine**, **Docker Compose v2**, **Ngrok**                                                 | Container hóa ứng dụng và xuất bản đường hầm truy cập công khai                                                   |

#### 2.4.3.3 Yêu cầu về kết nối và tuân thủ API học thuật

- Hệ thống phải tuân thủ nghiêm ngặt quy tắc **Polite Pool** của CrossRef và OpenAlex bằng cách đính kèm định danh liên hệ hợp lệ trong tiêu đề HTTP `User-Agent` (`VeriCite/1.0 (mailto:research@vericite.org)`).
- Phải cài đặt bộ điều tiết tốc độ (*Rate Limiter*) và cơ chế tự động chờ theo header `Retry-After` kết hợp thuật toán **Exponential Backoff** khi nhận phản hồi `HTTP 429` từ Semantic Scholar hoặc CrossRef.
- Mọi dữ liệu hiển thị từ nguồn ngoại phải kèm theo thông tin ghi nhận tác quyền chuẩn mực (*Attribution*: `Crossref (Metadata CC0)`, `Powered by Semantic Scholar (AI2)` kèm tham số `utm_source=api`, và `OpenAlex (Catalog Data CC0)`).

#### 2.4.3.4 Vấn đề bảo mật và quyền riêng tư dữ liệu

- **Nguyên tắc Tối thiểu hóa Dữ liệu (Zero Claim Leakage):** Tuyệt đối không gửi toàn văn bài tiểu luận hay các câu khẳng định (*in-text claims*) của sinh viên ra bất kỳ máy chủ bên thứ ba hay dịch vụ LLM đám mây nào. Chỉ gửi mã DOI hoặc cặp `(Tiêu đề bài báo tham khảo, Họ tác giả)` để tra cứu danh mục công cộng; toàn bộ quá trình so sánh ngữ nghĩa diễn ra **100% nội bộ** trên máy chủ Veri-Cite.
- **Bảo vệ chống tấn công tải tệp độc hại:** Kiểm tra nghiêm ngặt phần mở rộng `.pdf`, giới hạn dung lượng đọc luồng (`Content-Length` và `file.read(max_bytes + 1)`) để chống tràn bộ nhớ RAM (DoS), và xác thực chữ ký 5 byte đầu tiên của tệp phải là `%PDF-` (*Magic Bytes Verification*).
- **Xác thực, Phân quyền và Kiểm toán:** Mật khẩu người dùng bắt buộc băm bằng `bcrypt` (có muối ngẫu nhiên); mọi endpoint nhạy cảm đều được bảo vệ bởi Dependency `get_current_user` và `get_current_admin_user`; mọi hành vi đăng nhập sai, khóa tài khoản hay sửa cấu hình đều bị ghi nhận kèm địa chỉ IP vào bảng `audit_logs`.

#### 2.4.3.5 Khả năng mở rộng (Scalability & Maintainability)

- Kiến trúc hướng đối tượng và tách biệt hoàn toàn giữa 4 tầng xử lý cho phép dễ dàng bổ sung thêm nguồn cơ sở dữ liệu học thuật mới (ví dụ: PubMed, IEEE Xplore, VJOL) chỉ bằng cách kế thừa lớp cơ sở trừu tượng `BaseAcademicClient` mà không cần sửa đổi logic của các tầng khác.
- Hỗ trợ cấu hình nóng (*Hot Runtime Reconfiguration*) cho phép thay đổi ngưỡng tương đồng ngữ nghĩa, bật/tắt từng nhà cung cấp API hoặc thay đổi mô hình nhúng thông qua biến môi trường và giao diện Admin.

#### 2.4.3.6 Yêu cầu về hiệu năng

- Thời gian bóc tách cấu trúc PDF và ánh xạ trích dẫn tại Tầng 1 phải đạt trung bình **dưới 100 ms** cho một bài tiểu luận thông thường (10–20 trang).
- Thời gian xử lý toàn trình (End-to-End) cho một bài tiểu luận có 15–20 tài liệu tham khảo phải hoàn tất trong khoảng **dưới 1 giây** khi các tài liệu đã có trong bộ nhớ đệm (`Cache Hit`) và từ **5 – 15 giây** khi phải truy vấn mạng mới hoàn toàn nhờ cơ chế xử lý song song đa luồng.
- Giao diện người dùng không bị đơ (*non-blocking*) trong suốt quá trình phân tích nhờ cơ chế tác vụ bất đồng bộ HTTP 202 kết hợp dòng sự kiện thời gian thực SSE.

### 2.4.4 Lựa chọn giải pháp và công nghệ

Từ các yêu cầu chức năng và phi chức năng khắt khe nêu trên, nhóm đã cân nhắc kỹ lưỡng và quyết định lựa chọn bộ công nghệ (**Tech Stack**) tối ưu nhất cho dự án Veri-Cite:

- **Kiến trúc tổng thể:** Kiến trúc Modular Monolith kết hợp **4-Tier Neuro-Symbolic Pipeline** và xử lý tác vụ bất đồng bộ qua Event-Driven SSE.
- **Ngôn ngữ & Nền tảng Backend:** **Python 3.11+** kết hợp **FastAPI** và **Pydantic v2** — tận dụng tối đa hệ sinh thái Trí tuệ Nhân tạo / NLP hàng đầu của Python đồng thời đạt hiệu suất xử lý I/O bất đồng bộ ngang ngửa NodeJS và Go.
- **Công nghệ AI & Xử lý ngôn ngữ tự nhiên:** Thư viện **PyMuPDF** để bóc tách PDF tốc độ cao (viết bằng C); bộ đôi mô hình **Sentence-BERT** (`all-MiniLM-L6-v2` & `paraphrase-multilingual-MiniLM-L12-v2`) cho đối sánh ngữ nghĩa đơn ngữ & đa ngôn ngữ Việt – Anh; và mô hình **Cross-Encoder NLI** (`nli-MiniLM2-L6-H768`) cho suy diễn logic.
- **Công nghệ Frontend:** **React 19**, **TypeScript**, **Vite** và **Tailwind CSS** với hệ thống biến CSS ngữ nghĩa hỗ trợ giao diện Sáng/Tối chuyên nghiệp.
- **Lưu trữ dữ liệu:** **SQLite (chế độ WAL)** cho cả cơ sở dữ liệu ứng dụng (`documents.db`) và cơ sở dữ liệu bộ nhớ đệm (`api_cache.db`), giúp hệ thống gọn nhẹ, không tốn tài nguyên vận hành máy chủ DB rời nhưng vẫn đảm bảo đầy đủ tính chất ACID và đọc/ghi đồng thời tốc độ cao.
- **Đóng gói và triển khai:** **Docker** và **Docker Compose** kết hợp **Ngrok** và **Swagger UI (OpenAPI 3.1)**.

---

## 2.5 Kết quả mong muốn đạt được

Việc nghiên cứu, thiết kế và xây dựng hệ thống **Veri-Cite** theo kiến trúc Neuro-Symbolic trên nền tảng FastAPI và ReactJS hướng tới việc đạt được các kết quả toàn diện sau:

1. **Hoàn thiện sản phẩm phần mềm Web App Full-Stack ổn định và thẩm mỹ cao:** Cho phép giảng viên và sinh viên tải lên các bài tiểu luận PDF thực tế (bằng cả Tiếng Anh và Tiếng Việt), theo dõi tiến trình phân tích trực tiếp theo thời gian thực và nhận báo cáo kiểm chứng đầy đủ với các nhãn màu trực quan (**Xanh – Verified**, **Vàng – Suspicious**, **Cam – Metadata Mismatch**, **Đỏ – Hallucinated**, **Xám – Unverifiable**) cùng khả năng xuất báo cáo kiểm toán PDF chuyên nghiệp.
2. **Đạt độ chính xác phát hiện ảo giác vượt trội kèm khả năng giải thích tường minh (Explainable AI):** Phát hiện chính xác cả 4 loại lỗi ảo giác trích dẫn (Type 1, Type 2, Type 3, Type 4), đạt điểm F1-Score tổng thể trên tập dữ liệu đối chuẩn **vượt mốc 95%**, đồng thời cung cấp lời giải thích rõ ràng vì sao một trích dẫn bị gắn cờ kèm theo đường dẫn đối chứng tới bài báo thật.
3. **Xây dựng hoàn chỉnh hệ thống Quản trị viên (Admin Panel) cấp độ doanh nghiệp/trường đại học:** Đáp ứng trọn vẹn nhu cầu quản lý người dùng đa vai trò, quản lý kho tài liệu, rà soát và ghi đè kết quả AI có kiểm toán, giám sát sức khỏe Pipeline, điều chỉnh cấu hình hệ thống động và tra cứu nhật ký bảo mật Audit Logs.
4. **Đóng gói tự động hóa và sẵn sàng mở rộng:** Toàn bộ hệ thống được container hóa bằng Docker Compose, đi kèm bộ kiểm thử tự động gồm 346 hàm kiểm thử (`362` test cases trên 17 bộ kịch bản) và bộ dữ liệu chuẩn **VeriCite Ground Truth Benchmark** có tính tái lập khoa học cao, tạo tiền đề vững chắc để triển khai thực tế tại Khoa Công nghệ Thông tin – Trường Đại học Tôn Đức Thắng cũng như mở rộng trong tương lai.

---

# CHƯƠNG 3. TÌM HIỂU CÔNG NGHỆ THỰC HIỆN

Chương này trình bày chi tiết cơ sở lý thuyết, kiến trúc kỹ thuật và lý do lựa chọn các công nghệ nền tảng được sử dụng để xây dựng hệ thống **Veri-Cite**. Các công nghệ được phân chia thành năm nhóm chính: (1) Công nghệ phát triển giao diện người dùng (Front-end); (2) Công nghệ xây dựng dịch vụ máy chủ và điều phối bất đồng bộ (Back-end); (3) Công nghệ xử lý ngôn ngữ tự nhiên và Trí tuệ nhân tạo kết hợp thần kinh – biểu tượng (Neuro-Symbolic AI); (4) Hệ quản trị cơ sở dữ liệu nhúng; và (5) Hệ sinh thái các cổng dữ liệu học thuật mở cùng công cụ tài liệu hóa giao diện lập trình ứng dụng (API).

---

## 3.1 Công nghệ Front-end

### 3.1.1 ReactJS 19 và TypeScript

**ReactJS** (phiên bản 19.2) là một thư viện JavaScript mã nguồn mở do Meta (trước đây là Facebook) phát triển và duy trì, chuyên dùng để xây dựng các giao diện người dùng (User Interface – UI) có tính tương tác cao theo mô hình **Ứng dụng trang đơn (Single Page Application – SPA)**. Trong dự án Veri-Cite, toàn bộ tầng giao diện (`frontend/src/`) được phát triển trên nền tảng ReactJS kết hợp chặt chẽ với **TypeScript** (phiên bản 5.x) nhằm đảm bảo an toàn kiểu dữ liệu tĩnh (Static Type Safety) trong suốt quá trình biên dịch.

Cơ chế hoạt động cốt lõi của ReactJS dựa trên hai nguyên lý kiến trúc quan trọng:

1. **Kiến trúc hướng thành phần (Component-Based Architecture):** Giao diện phức tạp của Veri-Cite được phân rã thành các thành phần độc lập, có khả năng tái sử dụng cao và tự quản lý trạng thái riêng biệt. Ví dụ: thành phần vòng tròn điểm số liêm chính học thuật (`IntegrityRing.tsx`), bảng danh sách trích dẫn có tích hợp bộ lọc đa chiều (`CitationsTable.tsx`), ngăn kéo giải thích chi tiết từng trích dẫn (`CitationDetailDrawer.tsx`), hay hộp thoại theo dõi tiến trình phân tích thời gian thực (`AnalysisProgressModal.tsx`). Mỗi Component nhận dữ liệu đầu vào thông qua đối tượng `props` (được định kiểu chặt chẽ bằng `interface` của TypeScript) và quản lý trạng thái nội tại thông qua các React Hooks (`useState`, `useEffect`, `useMemo`, `useCallback`, `useRef`).
2. **Cơ chế DOM Ảo (Virtual DOM) và Thuật toán đối sánh (Reconciliation):** Khi người dùng thực hiện các thao tác lọc danh sách hàng trăm trích dẫn theo trạng thái (`VERIFIED`, `SUSPICIOUS`, `HALLUCINATED`, `UNVERIFIABLE`) hoặc khi luồng dữ liệu tiến trình từ máy chủ gửi về liên tục, việc thao tác trực tiếp lên cây DOM thật (Real DOM) của trình duyệt sẽ gây tốn kém tài nguyên và làm giật khung hình. ReactJS giải quyết bài toán này bằng cách duy trì một bản sao nhẹ của DOM trong bộ nhớ gọi là **Virtual DOM**. Mỗi khi trạng thái (`state`) thay đổi, React tạo ra một cây Virtual DOM mới, sử dụng thuật toán *Diffing* để so sánh sự khác biệt giữa cây mới và cây cũ, sau đó chỉ cập nhật (patch) đúng những nút DOM thật có sự thay đổi.

```mermaid
flowchart LR
    StateChange["Thay đổi State / Props<br/>(Ví dụ: SSE Event / Lọc bảng)"] --> NewVDOM["Tạo cây Virtual DOM mới<br/>(Trong bộ nhớ RAM)"]
    NewVDOM --> Diffing["Thuật toán Diffing<br/>(So sánh với Virtual DOM cũ)"]
    Diffing --> MinimalPatch["Xác định tập thay đổi tối thiểu<br/>(Minimal DOM Operations)"]
    MinimalPatch --> RealDOM["Cập nhật Real DOM<br/>(Vẽ lại giao diện mượt mà)"]
```

*Hình 3.1: Cơ chế hoạt động của Virtual DOM trong ReactJS*

Việc tích hợp **TypeScript** đóng vai trò đặc biệt quan trọng đối với Veri-Cite do cấu trúc dữ liệu trả về từ bộ máy kiểm chứng 4 tầng rất phức tạp. Thông qua tệp định nghĩa kiểu `frontend/src/types/citation.ts` và `frontend/src/services/api.ts`, mọi phản hồi JSON từ Back-end (chứa thông tin văn cảnh câu trích dẫn, siêu dữ liệu CrossRef/OpenAlex, điểm tương đồng ngữ nghĩa SBERT, xác suất NLI và mảng chuỗi lý luận giải thích XAI) đều được kiểm tra kiểu nghiêm ngặt ngay tại thời điểm viết mã, loại bỏ hoàn toàn các lỗi truy cập thuộc tính `undefined` tại thời điểm chạy (Runtime Errors).

### 3.1.2 Ưu điểm và nhược điểm của ReactJS

**Ưu điểm:**

- **Hiệu năng hiển thị vượt trội:** Nhờ cơ chế Virtual DOM và khả năng tối ưu hóa kết xuất thông qua `useMemo` / `useCallback`, giao diện Veri-Cite có thể hiển thị và lọc tức thời báo cáo của các bài báo khoa học dài có chứa từ 50 đến trên 150 mục trích dẫn mà không xảy ra độ trễ.
- **Tính mô-đun hóa và khả năng bảo trì cao:** Việc tách biệt rõ ràng giữa các trang nghiệp vụ người dùng (`DashboardPage`, `AnalysisReport`, `DocumentsPage`, `HistoryPage`, `SettingsPage`) và 9 phân hệ quản trị (`AdminOverview`, `AdminUsers`, `AdminDocuments`, `AdminCitations`, `AdminJobs`, `AdminCache`, `AdminAIModels`, `AdminSettings`, `AdminAuditLog`) giúp hai thành viên trong nhóm phát triển có thể làm việc song song trên các nhánh tính năng độc lập mà không gây xung đột mã nguồn.
- **Hệ sinh thái phong phú:** Dễ dàng tích hợp với bộ định tuyến `react-router-dom` (v7), bộ biểu tượng vector chuyên nghiệp `lucide-react` và các tiện ích quản lý giao diện Sáng/Tối (Dark/Light Mode).

**Nhược điểm:**

- **Độ phức tạp trong quản lý trạng thái bất đồng bộ:** Khi kết hợp nhiều luồng sự kiện như tải tệp tin, lắng nghe luồng Server-Sent Events (SSE) và tự động chuyển hướng khi hoàn tất, lập trình viên phải kiểm soát cẩn thận vòng đời của Component (`useEffect` cleanup) để tránh rò rỉ bộ nhớ (Memory Leaks).
- **Chỉ đảm nhiệm tầng View:** ReactJS không cung cấp sẵn cấu trúc định tuyến hay gọi mạng chuẩn hóa; nhóm phát triển phải tự thiết kế tầng dịch vụ kết nối API (`api.ts`) và quản lý trạng thái xác thực người dùng (`AuthContext.tsx`).

### 3.1.3 Công cụ đóng gói Vite và Hệ thống thiết kế Tailwind CSS

Để khắc phục tình trạng khởi động chậm của các công cụ đóng gói truyền thống dựa trên Webpack, dự án sử dụng **Vite** (phiên bản 7.x) làm công cụ xây dựng (Build Tool) và máy chủ phát triển (Dev Server). Vite tận dụng cơ chế **Native ES Modules (ESM)** sẵn có trên các trình duyệt hiện đại kết hợp với trình biên dịch `esbuild` (được viết bằng ngôn ngữ Go), giúp thời gian khởi chạy máy chủ phát triển ở cổng `5173` giảm xuống dưới 500 mili-giây và hỗ trợ cập nhật mô-đun nóng (**Hot Module Replacement – HMR**) gần như tức thời.

Về mặt thẩm mỹ giao diện, Veri-Cite áp dụng triết lý thiết kế **"Editorial Academic Precision"** (Sự chính xác học thuật mang phong cách biên tập xuất bản), lấy cảm hứng từ các công cụ năng suất hiện đại như *Linear*, *Vercel* và *Semantic Scholar*. Hệ thống sử dụng **Tailwind CSS** kết hợp với hệ thống biến CSS tùy chỉnh (`CSS Custom Properties`) để hỗ trợ chuyển đổi mượt mà giữa hai chế độ **Dark Mode (Mặc định – Nền tảng Zinc `#09090B`)** và **Light Mode (Nền giấy sáng `#FAFAFA`)**. Các phông chữ được tuyển chọn kỹ lưỡng gồm:

- **DM Sans:** Phông chữ không chân (Sans-serif) hiện đại, rõ nét cho toàn bộ tiêu đề và văn bản giao diện.
- **JetBrains Mono:** Phông chữ đơn cách (Monospace) chuyên dụng để hiển thị mã định danh DOI, arXiv ID, số thứ tự trích dẫn `[1]`, điểm số tương đồng ngữ nghĩa (`0.842`), thời gian xử lý (`ms`) và nhật ký hệ thống.

Đặc biệt, để giúp người dùng nhận diện nhanh mức độ tin cậy của từng trích dẫn, hệ thống định nghĩa bộ **Mã màu Trạng thái Ngữ nghĩa (Semantic Status Color Tokens)** nhất quán trên toàn bộ ứng dụng như trình bày tại **Bảng 3.1**.

**Bảng 3.1: Hệ thống mã màu trạng thái ngữ nghĩa (Semantic Status Color Tokens) trên giao diện Veri-Cite**

| Trạng thái trích dẫn   | Nhãn hiển thị       | Màu chữ / Biểu tượng (Foreground) | Màu nền huy hiệu (Background) | Màu viền (Border)           | Ý nghĩa học thuật                                                                                                                                                                                        |
| :------------------------- | :--------------------- | :------------------------------------- | :------------------------------- | :---------------------------- | :----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **`VERIFIED`**     | Đã xác thực        | `#10B981` (Emerald 500)              | `rgba(16, 185, 129, 0.12)`     | `rgba(16, 185, 129, 0.30)`  | Trích dẫn tồn tại thật, siêu dữ liệu khớp và ngữ cảnh trích dẫn tương đồng cao với Abstract gốc.                                                                                         |
| **`SUSPICIOUS`**   | Đáng ngờ            | `#F59E0B` (Amber 500)                | `rgba(245, 158, 11, 0.12)`     | `rgba(245, 158, 11, 0.30)`  | Bài báo gốc có tồn tại nhưng sai lệch năm/tác giả, hoặc ngữ cảnh trích dẫn không khớp với nội dung gốc (Cross-context / NLI Contradiction), hoặc là tài liệu mồ côi (`Orphan`). |
| **`HALLUCINATED`** | Ảo giác / Bịa đặt | `#F43F5E` (Rose 500)                 | `rgba(244, 63, 94, 0.12)`      | `rgba(244, 63, 94, 0.30)`   | Trích dẫn hoàn toàn không tồn tại trên mọi cơ sở dữ liệu học thuật (`Fabricated`) hoặc trích dẫn bóng ma (`Ghost Citation`) trong bài không có ở mục Tài liệu tham khảo.      |
| **`UNVERIFIABLE`** | Không đủ dữ liệu  | `#71717A` (Zinc 500)                 | `rgba(113, 113, 122, 0.12)`    | `rgba(113, 113, 122, 0.30)` | Nguồn tài liệu là trang web chung (URL), sách in cũ, báo cáo kỹ thuật nội bộ hoặc API học thuật không cung cấp bản tóm tắt (Abstract) để đối chiếu ngữ nghĩa.                     |

### 3.1.4 Giao thức truyền tải sự kiện thời gian thực Server-Sent Events (SSE)

Quá trình phân tích một bài báo khoa học trải qua 4 tầng xử lý tuần tự (bóc tách PDF, truy vấn các cổng API học thuật bên ngoài, nhúng vector ngữ nghĩa bằng mô hình học sâu và suy diễn luật). Tùy thuộc vào độ dài tài liệu và độ trễ mạng khi gọi CrossRef/Semantic Scholar/OpenAlex, một tác vụ phân tích có thể kéo dài từ vài giây đến vài chục giây. Nếu sử dụng mô hình HTTP Request-Response đồng bộ truyền thống, kết nối dễ bị ngắt do quá thời gian chờ (Timeout) và người dùng chỉ nhìn thấy một biểu tượng xoay vô định mà không biết hệ thống đang thực hiện ở bước nào.

Để giải quyết triệt để vấn đề này, Veri-Cite sử dụng giao thức **Server-Sent Events (SSE)** thông qua chuẩn `text/event-stream` của HTML5 kết hợp với `fetch` API đọc luồng nhị phân (`ReadableStreamDefaultReader`) tại phía trình duyệt. Khác với cơ chế **Short Polling** (trình duyệt phải gửi request hỏi thăm máy chủ liên tục mỗi 1–2 giây gây lãng phí băng thông) hay **WebSockets** (đòi hỏi bắt tay hai chiều phức tạp và khó cấu hình qua các tầng Proxy), SSE thiết lập một kênh truyền HTTP một chiều (Unidirectional) bền vững từ máy chủ xuống trình duyệt.

```mermaid
sequenceDiagram
    autonumber
    actor User as Người dùng (Trình duyệt)
    participant FE as ReactJS Front-end<br/>(AnalysisProgressModal)
    participant BE as FastAPI Back-end<br/>(JobManager & SSE Endpoint)
    participant Worker as ThreadPool Worker<br/>(4-Tier Pipeline)

    User->>FE: Chọn tệp PDF & Nhấn "Start Verification"
    FE->>BE: POST /api/v1/upload (Multipart PDF + Citation Style)
    BE->>BE: Tạo bản ghi Job (job_id, status="pending")
    BE->>Worker: Đưa tác vụ phân tích vào hàng đợi bất đồng bộ
    BE-->>FE: Trả về ngay HTTP 200 OK { "job_id": "uuid-..." }
  
    FE->>BE: Mở kết nối GET /api/v1/jobs/{job_id}/stream (Accept: text/event-stream)
    activate BE
    Worker->>BE: Cập nhật tiến độ Tầng 1 (20% - Đang bóc tách PDF & Regex)
    BE-->>FE: SSE Event: data: {"status": "running", "progress": 20, "stage": "tier1_extraction"}
    FE-->>User: Hiển thị thanh tiến trình 20% & Hoạt ảnh Tầng 1
  
    Worker->>BE: Cập nhật tiến độ Tầng 2 (50% - Đang truy vấn CrossRef/OpenAlex)
    BE-->>FE: SSE Event: data: {"status": "running", "progress": 50, "stage": "tier2_validation"}
    FE-->>User: Hiển thị thanh tiến trình 50% & Hoạt ảnh Tầng 2
  
    Worker->>BE: Cập nhật tiến độ Tầng 3 (80% - Đang chạy Sentence-BERT & NLI)
    BE-->>FE: SSE Event: data: {"status": "running", "progress": 80, "stage": "tier3_neuro"}
    FE-->>User: Hiển thị thanh tiến trình 80% & Hoạt ảnh Tầng 3
  
    Worker->>BE: Hoàn tất Tầng 4 (100% - Lưu báo cáo vào SQLite)
    BE-->>FE: SSE Event: data: {"status": "completed", "progress": 100, "doc_id": "doc-..."}
    deactivate BE
    FE-->>User: Đóng kết nối SSE & Tự động chuyển sang trang Báo cáo chi tiết
```

*Hình 3.2: Cơ chế truyền tải tiến trình phân tích thời gian thực qua giao thức Server-Sent Events (SSE)*

---

## 3.2 Công nghệ Back-end

### 3.2.1 Ngôn ngữ Python và Framework FastAPI

Toàn bộ hệ thống máy chủ và bộ máy kiểm chứng lõi của Veri-Cite (`backend/app/`) được phát triển bằng ngôn ngữ **Python** (phiên bản 3.10+) trên nền tảng **FastAPI** (phiên bản 0.115.6).

Lý do cốt lõi để nhóm thực hiện lựa chọn Python thay vì Node.js, Java hay C# là vì Python nắm giữ vị thế độc tôn trong hệ sinh thái Khoa học dữ liệu, Xử lý ngôn ngữ tự nhiên (NLP) và Trí tuệ nhân tạo. Việc sử dụng Python cho phép tầng Web API giao tiếp trực tiếp trong cùng một không gian bộ nhớ (In-process) với các thư viện bóc tách tài liệu (`PyMuPDF`) và các mô hình mạng nơ-ron học sâu (`PyTorch`, `sentence-transformers`, `huggingface-hub`) mà không cần phải xây dựng thêm các cầu nối liên tiến trình (IPC) phức tạp.

**FastAPI** là một Web Framework hiện đại, hiệu năng cao dùng để xây dựng các RESTful API trong Python dựa trên các gợi ý kiểu dữ liệu chuẩn (Standard Python Type Hints). Kiến trúc của FastAPI được xây dựng trên hai trụ cột vững chắc:

- **Starlette:** Một bộ công cụ ASGI (Asynchronous Server Gateway Interface) siêu nhẹ, cung cấp khả năng xử lý bất đồng bộ (`async` / `await`), quản lý Middleware CORS, định tuyến URL tốc độ cao và hỗ trợ truyền phát luồng dữ liệu trực tiếp (`StreamingResponse` phục vụ giao thức SSE).
- **Pydantic (v2):** Thư viện kiểm tra tính hợp lệ dữ liệu (Data Validation) và tuần tự hóa (Serialization) có lõi được viết bằng ngôn ngữ Rust (`pydantic-core`), giúp tốc độ phân tích cú pháp JSON và ép kiểu dữ liệu nhanh gấp 5 đến 50 lần so với các thư viện thuần Python truyền thống.

Trong Veri-Cite, kiến trúc Back-end được tổ chức phân tầng rõ ràng theo nguyên lý **Separation of Concerns (Phân tách mối quan tâm)**:

- **Tầng Giao diện API (`backend/app/api/v1/endpoints/`):** Chứa các bộ định tuyến (`upload.py`, `reports.py`, `analysis.py`, `jobs.py`, `admin.py`, `auth.py`) chịu trách nhiệm tiếp nhận HTTP Request, kiểm tra quyền truy cập (RBAC) và trả về HTTP Response chuẩn hóa.
- **Tầng Dịch vụ Điều phối (`backend/app/services/`):** Chứa `DocumentPipelineService` (`pipeline_service.py`) và `JobManager` (`job_manager.py`), đóng vai trò nhạc trưởng điều phối luồng dữ liệu đi qua 4 tầng kiểm chứng và quản lý vòng đời các tác vụ chạy ngầm trên `ThreadPoolExecutor`.
- **Tầng Mô-đun Nghiệp vụ Lõi (`backend/app/modules/`):** Chứa 4 mô-đun độc lập tương ứng với 4 tầng của kiến trúc Neuro-Symbolic: `parser/`, `validator/`, `neuro_checker/` và `decision_engine/`.
- **Tầng Lưu trữ Dữ liệu (`backend/app/db/`):** Chứa `DocumentStore` (`document_store.py`) quản lý toàn bộ truy vấn SQL an toàn xuống cơ sở dữ liệu SQLite.

### 3.2.2 Ưu điểm và nhược điểm của FastAPI

**Ưu điểm:**

- **Hiệu năng tiệm cận NodeJS và Go:** Nhờ kiến trúc bất đồng bộ ASGI, FastAPI xử lý hàng trăm yêu cầu truy vấn báo cáo, lọc danh sách và luồng SSE đồng thời với mức tiêu thụ tài nguyên CPU và RAM rất thấp.
- **Tự động sinh tài liệu đặc tả OpenAPI:** Mọi đường dẫn API, tham số truy vấn (`Query`), thân yêu cầu (`Body`) và mô hình phản hồi (`response_model`) đều được FastAPI tự động tổng hợp thành giao diện tài liệu tương tác **Swagger UI** (`/docs`) và **ReDoc** (`/redoc`), giúp đồng bộ hóa tuyệt đối giữa quá trình phát triển Back-end và Front-end.
- **Giảm thiểu lỗi lập trình:** Hệ thống Dependency Injection (`Depends`) tích hợp sẵn của FastAPI giúp việc kiểm tra mã thông báo JWT (`get_current_user`, `require_admin`) trở nên ngắn gọn, nhất quán và tái sử dụng dễ dàng trên hơn 40 endpoints.

**Nhược điểm:**

- **Sự xung đột giữa tác vụ nặng về CPU (CPU-bound) và vòng lặp sự kiện bất đồng bộ (Async Event Loop):** Các thao tác suy luận mô hình học sâu (Sentence-BERT và Cross-Encoder NLI) là các tác vụ tính toán ma trận nặng về CPU và mang tính đồng bộ (Blocking). Nếu gọi trực tiếp trong một hàm `async def`, chúng sẽ làm đóng băng toàn bộ vòng lặp sự kiện của máy chủ. Nhóm phát triển đã khắc phục triệt để nhược điểm này bằng cách thiết kế cơ chế đưa toàn bộ tiến trình phân tích 4 tầng vào các luồng thực thi nền (`concurrent.futures.ThreadPoolExecutor`) do `JobManager` quản lý.

### 3.2.3 Pydantic v2 và Máy chủ Uvicorn ASGI

Trong toàn bộ dự án Veri-Cite, các cấu trúc dữ liệu trao đổi giữa các tầng — từ một mục tài liệu tham khảo thô (`ReferenceEntry`), một câu trích dẫn trong bài (`InTextCitation`), kết quả đối sánh siêu dữ liệu (`ValidationResult`), kết quả kiểm tra ngữ nghĩa (`SimilarityResult`), cho đến phán quyết cuối cùng (`CitationDecision`) — đều được định nghĩa bằng các lớp kế thừa từ `pydantic.BaseModel` (trong tệp `backend/app/models/schemas.py`). Khi dữ liệu di chuyển từ Tầng 1 đến Tầng 4 và cuối cùng được lưu trữ dưới dạng chuỗi JSON vào cột `report_json` của cơ sở dữ liệu, Pydantic đảm bảo tính toàn vẹn cấu trúc tuyệt đối.

Để vận hành ứng dụng FastAPI, hệ thống sử dụng **Uvicorn** làm máy chủ ứng dụng ASGI. Uvicorn đóng vai trò lắng nghe các kết nối TCP/HTTP tại cổng `8000`, chuyển đổi các gói tin HTTP thô thành các thông điệp theo chuẩn giao thức ASGI để chuyển giao cho FastAPI xử lý, đồng thời hỗ trợ cơ chế tự động tải lại mã nguồn (`--reload`) trong môi trường phát triển.

### 3.2.4 Cơ chế xác thực JWT và Mã hóa mật khẩu Bcrypt

Để bảo vệ tài nguyên hệ thống và phân권 rõ ràng giữa người dùng thông thường (`student`, `lecturer`) với quản trị viên hệ thống (`admin`), Veri-Cite triển khai cơ chế xác thực không trạng thái (**Stateless Authentication**) dựa trên chuẩn **JSON Web Token (JWT – RFC 7519)** kết hợp với thuật toán băm mật khẩu một chiều **Bcrypt**:

1. **Bảo mật mật khẩu với Bcrypt:** Hệ thống tuyệt đối không lưu trữ mật khẩu dưới dạng văn bản thuần (Plaintext). Khi người dùng đăng ký tài khoản hoặc khi Quản trị viên đặt lại mật khẩu, mật khẩu được đưa qua hàm băm `bcrypt` có kèm chuỗi muối ngẫu nhiên (Random Salt) trước khi lưu vào cột `password_hash` của bảng `users`. Nhờ tính chất tiêu tốn chi phí tính toán có chủ đích (Key Stretching) của Bcrypt, kẻ tấn công không thể sử dụng bảng cầu vồng (Rainbow Tables) hay vét cạn tốc độ cao ngay cả khi tiếp cận được tệp cơ sở dữ liệu.
2. **Cấp phát và xác thực JWT:** Khi đăng nhập thành công tại endpoint `POST /api/v1/auth/login`, máy chủ tạo ra một chuỗi mã thông báo JWT được ký số bằng thuật toán **HMAC-SHA256 (`HS256`)** với khóa bí mật của máy chủ (`JWT_SECRET_KEY`). Phần tải dữ liệu (`Payload`) của JWT chứa định danh người dùng (`sub: user_id`), địa chỉ email, vai trò (`role`) và thời điểm hết hạn (`exp`). Trong các yêu cầu tiếp theo, trình duyệt đính kèm chuỗi này vào tiêu đề HTTP `Authorization: Bearer <token>`. Middleware bảo mật của FastAPI sẽ giải mã, kiểm tra chữ ký số, kiểm tra thời hạn hiệu lực và đối chiếu trạng thái hoạt động (`is_active = 1`) của tài khoản trong cơ sở dữ liệu trước khi cho phép thực thi nghiệp vụ.

---

## 3.3 Công nghệ Xử lý văn bản và Trí tuệ nhân tạo Neuro-Symbolic

Điểm khác biệt cốt lõi tạo nên giá trị khoa học của dự án **Veri-Cite** nằm ở việc kết hợp hài hòa giữa **Kỹ thuật xử lý biểu tượng chính xác (Symbolic Processing)** và **Mạng nơ-ron học sâu biểu diễn ngữ nghĩa (Neural Representation)**. Mục này trình bày chi tiết cơ sở toán học và thuật toán của các công nghệ được sử dụng trong 4 tầng xử lý.

### 3.3.1 Thư viện xử lý tài liệu PyMuPDF (`fitz`)

Các bài báo khoa học thường được xuất bản dưới định dạng PDF với bố cục trình bày rất phức tạp: văn bản chia làm 2 cột (như chuẩn IEEE), chứa tiêu đề đầu trang (Header), chân trang (Footer), số trang, công thức toán học, bảng biểu và các từ bị ngắt dòng bằng dấu gạch ngang (`hyphen-ation`). Nếu sử dụng các thư viện đọc PDF đơn giản như `PyPDF2`, thứ tự các dòng văn bản giữa hai cột thường bị trộn lẫn vào nhau, làm hỏng hoàn toàn cấu trúc câu trích dẫn và danh mục tài liệu tham khảo.

Veri-Cite sử dụng **PyMuPDF** (tên mô-đun trong Python là `fitz`), một thư viện Python hiệu năng cực cao được xây dựng dựa trên bộ máy kết xuất đồ họa **MuPDF** viết bằng ngôn ngữ C. Trong mô-đun `PDFExtractor` (`backend/app/modules/parser/pdf_extractor.py`), PyMuPDF được khai thác với các kỹ thuật chuyên sâu sau:

- **Trích xuất theo khối cấu trúc (Block-level Extraction):** Thay vì đọc từng dòng thô, PyMuPDF phân tích trang tài liệu thành các khối hình chữ nhật (`blocks`) có tọa độ khung bao $(x_0, y_0, x_1, y_1)$, giúp giữ nguyên tính liên kết của từng đoạn văn trong bố cục đa cột.
- **Khử nhiễu và nối từ ngắt dòng (De-hyphenation & Normalization):** Hệ thống tự động loại bỏ các khối văn bản nằm ở vùng lề trên/dưới (số trang, tên hội nghị lặp lại), nối lại các từ tiếng Anh/tiếng Việt bị ngắt dòng ở cuối cột, chuẩn hóa các ký tự khoảng trắng đặc biệt của Unicode và sửa lỗi đứt gãy chuỗi URL/DOI khi xuống dòng.
- **Phân tách thông minh Thân bài và Tài liệu tham khảo:** Tự động định vị tiêu đề mục tài liệu tham khảo ở cuối bài (hỗ trợ cả tiếng Anh như `References`, `Bibliography`, `Works Cited` và tiếng Việt như `Tài liệu tham khảo`, `Danh mục tài liệu tham khảo`) để tách văn bản thành hai vùng độc lập: `body_text` (phục vụ bóc tách trích dẫn trong bài) và `references_raw_text` (phục vụ bóc tách danh sách nguồn).

### 3.3.2 Biểu thức chính quy (Regex), Chuẩn hóa Unicode NFD và Đối sánh mờ (Fuzzy String Matching)

Sau khi thu được văn bản sạch từ PyMuPDF, hệ thống áp dụng các kỹ thuật xử lý chuỗi biểu tượng tại Tầng 1 và Tầng 2:

**1. Biểu thức chính quy (Regular Expressions – Regex) đa chuẩn và đa ngôn ngữ:**
Hệ thống xây dựng các mẫu Regex chuyên biệt trong `ref_list_parser.py` và `intext_parser.py` để nhận diện:

- **Chuẩn IEEE:** Nhận diện các ký hiệu đánh số trong ngoặc vuông đơn lẻ `[1]`, liệt kê `[1, 4, 7]` và chuỗi dải số `[1-3]` hoặc `[1–5]` (tự động khai triển thành mảng các số nguyên `[1, 2, 3, 4, 5]`).
- **Chuẩn APA 7 (Tiếng Anh & Tiếng Việt):** Nhận diện trích dẫn trong ngoặc đơn `(Vaswani et al., 2017; Devlin et al., 2019)` và trích dẫn tường thuật trong câu `Vaswani et al. (2017)`. Đặc biệt, hệ thống hỗ trợ đầy đủ bảng mã Unicode tiếng Việt mở rộng (`\u00C0-\u024F\u1E00-\u1EFF`), nhận diện chính xác các cụm từ nối học thuật tiếng Việt như `(Nguyễn và cs., 2023)`, `Đặng và cộng sự (2021)`, loại bỏ các tiền tố dẫn nhập (`xem thêm`, `theo`, `ví dụ:`) và lọc bỏ các học hàm/học vị (`GS.`, `PGS.`, `TS.`, `ThS.`, `CN.`, `KS.`) để không nhận diện nhầm làm tên tác giả.

**2. Chuẩn hóa Unicode NFD và Gấp dấu tiếng Việt (Diacritic Folding):**
Trong thực tế, một bài báo tiếng Việt có thể được trích dẫn trong bài có dấu đầy đủ (`Nguyễn Văn A, 2022`) nhưng trong cơ sở dữ liệu quốc tế lại lưu dưới dạng không dấu (`Nguyen Van A, 2022`). Mô-đun `CitationMapper` sử dụng chuẩn phân rã tương đương chính tắc **Unicode Normalization Form D (NFD)** để tách các ký tự gốc và dấu thanh rời nhau, loại bỏ toàn bộ các ký tự thuộc phân lớp dấu kết hợp (`Mn - Nonspacing_Mark`) và chuyển đổi riêng ký tự `đ/Đ` thành `d/D`. Nhờ đó, hệ thống đối sánh chính xác tên tác giả và tiêu đề bất chấp sự khác biệt về kiểu gõ dấu.

**3. Cơ sở toán học của thuật toán Đối sánh mờ (Fuzzy String Matching):**
Khi xác thực một mục tài liệu tham khảo với kết quả trả về từ các cổng API học thuật (Tầng 2), tiêu đề bài báo do người dùng viết có thể bị sai chính tả nhẹ, thiếu phụ đề hoặc khác biệt dấu câu. Mô-đun `FuzzyMatcher` (`backend/app/modules/validator/fuzzy_matcher.py`) kết hợp hai độ đo toán học:

- **Tỷ lệ tương đồng Levenshtein / Jaro-Winkler ($S_{\text{edit}}$):** Đo lường khoảng cách chỉnh sửa ký tự tối thiểu (thêm, xóa, thay thế ký tự) giữa chuỗi tiêu đề trích xuất $A$ và chuỗi tiêu đề chuẩn từ API $B$, được chuẩn hóa về đoạn $[0, 1]$:

$$
S_{\text{edit}}(A, B) = 1 - \frac{d_{\text{Levenshtein}}(A, B)}{\max(|A|, |B|)}
$$

- **Hệ số tương đồng tập từ Jaccard ($S_{\text{token}}$):** Biểu diễn hai tiêu đề thành hai tập hợp các từ khóa đã loại bỏ từ dừng (Stop-words) là $T_A$ và $T_B$. Độ tương đồng Jaccard đo lường tỷ lệ giao trên hợp của hai tập từ, giúp thuật toán không bị ảnh hưởng khi thứ tự từ bị đảo lộn:

$$
S_{\text{token}}(T_A, T_B) = \frac{|T_A \cap T_B|}{|T_A \cup T_B|}
$$

- **Điểm khớp tổng hợp có trọng số ($S_{\text{meta}}$):** Kết hợp độ tương đồng tiêu đề, độ khớp họ tác giả đầu tiên ($S_{\text{author}} \in [0, 1]$) và độ khớp năm xuất bản ($S_{\text{year}} \in \{0, 0.5, 1.0\}$ với dung sai $\pm 1$ năm để tính đến sự chênh lệch giữa bản Preprint/Online First và bản Journal chính thức):

$$
S_{\text{meta}} = w_{\text{title}} \cdot \max\left(S_{\text{edit}}, S_{\text{token}}\right) + w_{\text{author}} \cdot S_{\text{author}} + w_{\text{year}} \cdot S_{\text{year}}
$$

Trong đó bộ trọng số chuẩn của hệ thống được thiết lập là $w_{\text{title}} = 0.65$, $w_{\text{author}} = 0.20$ và $w_{\text{year}} = 0.15$.

### 3.3.3 Mô hình ngôn ngữ Sentence-BERT (Đơn ngữ & Đa ngôn ngữ)

Tại Tầng 3 của Veri-Cite, nhiệm vụ cốt lõi là giải quyết bài toán: *"Bài báo được trích dẫn có tồn tại thật, nhưng liệu nội dung mà tác giả đang khẳng định trong câu văn (Claim) có thực sự nằm trong nội dung của bài báo gốc (Abstract) hay không?"*. Các phương pháp khớp từ khóa truyền thống (như TF-IDF hay BM25) thất bại hoàn toàn trong bài toán này vì người viết luận văn luôn **diễn giải lại (Paraphrase)** ý của tác giả gốc bằng từ vựng khác hoặc **dịch sang tiếng Việt** khi trích dẫn một bài báo gốc bằng tiếng Anh.

Để giải quyết bài toán đối sánh ngữ nghĩa sâu này với tốc độ cao, Veri-Cite ứng dụng kiến trúc **Sentence-BERT (SBERT – Bi-Encoder)** do Reimers và Gurevych đề xuất. Thay vì đưa cặp câu vào cùng một mạng BERT (đòi hỏi chi phí tính toán bậc hai $O(N^2)$), SBERT sử dụng cấu trúc mạng Siamese/Triplet với tầng gộp trung bình (**Mean Pooling**) phía trên đầu ra của mạng Transformer để ánh xạ mỗi đoạn văn bản độc lập thành một vector dày đặc (Dense Vector) có số chiều cố định $d = 384$ trong không gian ngữ nghĩa liên tục $\mathbb{R}^{384}$.

Đặc biệt, mô-đun `TextEmbedder` (`backend/app/modules/neuro_checker/embedder.py`) được thiết kế với **Kiến trúc Hai Mô hình Tải lười (Dual-Model Lazy Loading Architecture)** nhằm hỗ trợ cả tài liệu thuần tiếng Anh và tài liệu đa ngôn ngữ (Việt – Anh):

1. **Mô hình Đơn ngữ Tiếng Anh (`sentence-transformers/all-MiniLM-L6-v2`):** Gồm 6 tầng Transformer, kích thước gọn nhẹ (~80 MB), tốc độ suy luận trên CPU cực nhanh, tối ưu hóa cho các bài báo khoa học viết hoàn toàn bằng tiếng Anh.
2. **Mô hình Đa ngôn ngữ & Xuyên ngôn ngữ (`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`):** Gồm 12 tầng Transformer được huấn luyện trên hơn 50 ngôn ngữ (bao gồm tiếng Việt và tiếng Anh). Mô hình này có khả năng ánh xạ một câu khẳng định viết bằng **Tiếng Việt** trong luận văn và bản Abstract viết bằng **Tiếng Anh** từ CrossRef/Semantic Scholar về cùng một vùng không gian vector 384 chiều.

Khi mô-đun `SimilarityChecker` phát hiện câu trích dẫn hoặc bản tóm tắt có chứa ký tự dấu tiếng Việt (`_detect_language() == "vi"`) và cờ cấu hình `MULTILINGUAL_AUTO_ROUTING = True`, hệ thống sẽ tự động định tuyến cả hai văn bản sang mô hình đa ngôn ngữ để đảm bảo tính đồng nhất của không gian vector.

Hơn nữa, do một bản Abstract thường dài từ 150 đến 300 từ (chứa nhiều ý khác nhau như bối cảnh, phương pháp, kết quả), trong khi câu trích dẫn trong bài chỉ nhắc đến một ý cụ thể, việc so sánh toàn bộ Abstract với một câu đơn lẻ sẽ làm loãng vector ngữ nghĩa (Vector Dilution). Do đó, Veri-Cite cài đặt thuật toán **So sánh Ngữ nghĩa Phân mảnh theo Câu (Chunked Sentence-level Cosine Similarity)**: bản Abstract $A$ được tách thành tập các câu đơn $\{s_1, s_2, \dots, s_m\}$ (có bảo vệ các từ viết tắt học thuật như `et al.`, `Fig.`, `PGS.`, `TS.`, `tr.`). Với vector câu trích dẫn $\mathbf{u} = \text{SBERT}(C) \in \mathbb{R}^{384}$ và các vector câu trong Abstract $\mathbf{v}_i = \text{SBERT}(s_i) \in \mathbb{R}^{384}$, điểm tương đồng ngữ nghĩa cuối cùng được tính bằng giá trị cực đại của độ đo **Cosine Similarity**:

$$
\text{Sim}_{\text{max}}(C, A) = \max_{i \in \{1, \dots, m\}} \frac{\mathbf{u} \cdot \mathbf{v}_i}{\|\mathbf{u}\|_2 \|\mathbf{v}_i\|_2} = \max_{i \in \{1, \dots, m\}} \frac{\sum_{k=1}^{384} u_k v_{i,k}}{\sqrt{\sum_{k=1}^{384} u_k^2} \sqrt{\sum_{k=1}^{384} v_{i,k}^2}}
$$

```mermaid
flowchart TD
    subgraph Input["Đầu vào Tầng 3 (Neuro-Semantic Checker)"]
        Claim["Câu khẳng định trong bài (Claim C)<br/>VD: 'Mô hình Transformer loại bỏ hoàn toàn RNN...'"]
        Abstract["Bản tóm tắt bài báo gốc (Abstract A)<br/>Gồm m câu đơn: s₁, s₂, ..., sₘ"]
    end

    subgraph Router["Bộ định tuyến Ngôn ngữ Tự động (_detect_language)"]
        LangCheck{"Phát hiện Tiếng Việt<br/>hoặc Đa ngôn ngữ?"}
        ModelEN["all-MiniLM-L6-v2<br/>(6 Layers, 384-dim English)"]
        ModelMulti["paraphrase-multilingual-MiniLM-L12-v2<br/>(12 Layers, 384-dim Cross-Lingual)"]
    end

    subgraph Pooling["Không gian Vector Ngữ nghĩa R³⁸⁴ & Chunked Cosine"]
        VecU["Vector Claim u ∈ R³⁸⁴"]
        VecV["Tập Vector Abstract {v₁, v₂, ..., vₘ} ∈ R³⁸⁴"]
        CosineMax["Tính Cosine Similarity từng cặp (u, vᵢ)<br/>Lấy giá trị cực đại Sim_max(C, A)"]
    end

    Claim & Abstract --> LangCheck
    LangCheck -- "Thuần Tiếng Anh (en)" --> ModelEN
    LangCheck -- "Có Tiếng Việt (vi) / Khác" --> ModelMulti
    ModelEN & ModelMulti --> VecU & VecV
    VecU & VecV --> CosineMax
```

*Hình 3.3: Kiến trúc mạng Bi-Encoder Sentence-BERT và cơ chế tính độ tương đồng Cosine phân mảnh*

### 3.3.4 Mô hình suy diễn ngôn ngữ tự nhiên Cross-Encoder NLI

Mặc dù mạng Bi-Encoder Sentence-BERT có tốc độ rất nhanh và đo lường tốt mức độ liên quan về chủ đề (Topical Similarity), nó vẫn có một hạn chế cố hữu của phép đo khoảng cách Cosine: hai câu văn có cùng tập từ vựng chuyên ngành nhưng mang **ý nghĩa khẳng định – phủ định trái ngược nhau** (ví dụ: *"Thuật toán X đạt độ chính xác cao hơn thuật toán Y"* và *"Thuật toán X có độ chính xác thấp hơn đáng kể so với thuật toán Y"*) vẫn tạo ra hai vector nằm rất gần nhau trong không gian $\mathbb{R}^{384}$ (điểm Cosine Similarity vẫn cao trên `0.70`).

Để lấp đầy khoảng trống này, Veri-Cite tích hợp thêm mô hình **Suy diễn Ngôn ngữ Tự nhiên (Natural Language Inference – NLI)** sử dụng kiến trúc **Cross-Encoder** (`cross-encoder/nli-MiniLM2-L6-H768`) trong mô-đun `NLIChecker` (`backend/app/modules/neuro_checker/nli_checker.py`). Khác với Bi-Encoder xử lý hai văn bản riêng rẽ, Cross-Encoder nối trực tiếp câu có độ tương đồng cao nhất trong Abstract (đóng vai trò **Tiền đề – Premise $P$**) và câu trích dẫn trong bài (đóng vai trò **Giả thuyết – Hypothesis $H$**) thành một chuỗi duy nhất `[CLS] P [SEP] H [SEP]` rồi đưa qua toàn bộ các tầng **Multi-Head Self-Attention** của mạng Transformer. Nhờ cơ chế Cross-Attention giữa mọi từ của $P$ và mọi từ của $H$, mô hình nhận diện chính xác các từ phủ định, đảo chiều quan hệ nhân quả hoặc phóng đại số liệu.

Đầu ra của tầng phân loại tuyến tính cuối cùng là vector logits $\mathbf{z} = [z_{\text{contradiction}}, z_{\text{entailment}}, z_{\text{neutral}}]^T \in \mathbb{R}^3$, được chuyển đổi thành phân phối xác suất thông qua hàm **Softmax**:

$$
P(\text{label}_c \mid P, H) = \frac{\exp(z_c)}{\sum_{j \in \{\text{contra}, \text{entail}, \text{neutral}\}} \exp(z_j)}
$$

Dựa trên ba giá trị xác suất này, hệ thống xác định nhãn quan hệ logic giữa bài báo gốc và câu trích dẫn:

- **`ENTAILMENT` (Kéo theo / Ủng hộ):** Nội dung trong Abstract chứng minh hoặc hàm ý trực tiếp cho câu khẳng định của tác giả.
- **`NEUTRAL` (Trung lập / Mở rộng hợp lệ):** Câu trích dẫn đề cập đến bối cảnh chung mà không mâu thuẫn với Abstract.
- **`CONTRADICTION` (Mâu thuẫn logic):** Câu trích dẫn xuyên tạc hoặc phát biểu ngược lại kết luận của bài báo gốc — kích hoạt cảnh báo `SUSPICIOUS` ngay cả khi điểm Cosine Similarity cao.

### 3.3.5 Kiến trúc kết hợp Neuro-Symbolic AI và Trí tuệ nhân tạo có thể giải thích (XAI)

Trong lĩnh vực kiểm định liêm chính học thuật, việc một hệ thống AI chỉ đưa ra một nhãn phán quyết *"Đáng ngờ"* hoặc một con số xác suất từ hộp đen (Black-box) là không đủ tính thuyết phục đối với giảng viên chấm bài hay hội đồng phản biện. Do đó, Tầng 4 của Veri-Cite được thiết kế theo mô hình **Trí tuệ nhân tạo kết hợp Thần kinh – Biểu tượng (Neuro-Symbolic AI)**:

- **Thành phần Neural (Tầng 3):** Cung cấp khả năng cảm nhận ngữ nghĩa mềm dẻo thông qua các chỉ số liên tục ($\text{Sim}_{\text{max}} \in [0, 1]$ và phân phối xác suất NLI $P(\text{label})$).
- **Thành phần Symbolic (Tầng 1, Tầng 2 và Tầng 4):** Cung cấp các tín hiệu logic rời rạc, tất định (cờ `is_ghost`, `is_orphan`, trạng thái tồn tại DOI, độ lệch năm xuất bản) và tập hợp **8 luật suy diễn ưu tiên (`RULE_01` đến `RULE_07`)** trong `NeuroSymbolicRuleEngine` (`backend/app/modules/decision_engine/rules.py`).

Mỗi khi một luật biểu tượng được kích hoạt, mô-đun `ExplanationGenerator` (`explainability.py`) sẽ kết hợp mã luật, các bằng chứng siêu dữ liệu từ Tầng 2 và bằng chứng câu đối sánh tốt nhất từ Tầng 3 để sinh ra một **Chuỗi lý luận minh bạch (Human-readable Reasoning Chain)** kèm theo hướng dẫn khắc phục cụ thể cho người dùng, đáp ứng trọn vẹn tiêu chuẩn **Explainable AI (XAI)**.

---

## 3.4 Cơ sở dữ liệu

### 3.4.1 Hệ quản trị cơ sở dữ liệu nhúng SQLite với chế độ WAL

Thay vì sử dụng các hệ quản trị cơ sở dữ liệu khách – chủ (Client-Server RDBMS) cồng kềnh đòi hỏi phải cài đặt và vận hành một tiến trình dịch vụ riêng biệt như MySQL hay PostgreSQL, Veri-Cite lựa chọn **SQLite 3** làm hệ quản trị cơ sở dữ liệu quan hệ cho cả hai kho lưu trữ của hệ thống:

1. **`documents.db` (`backend/data/documents.db`):** Lưu trữ 8 bảng dữ liệu nghiệp vụ chính của ứng dụng (`users`, `documents`, `reports`, `jobs`, `citation_overrides`, `system_settings`, `audit_logs`, `notifications`).
2. **`api_cache.db` (`backend/data/api_cache.db`):** Lưu trữ bảng bộ nhớ đệm `api_cache` phục vụ Tầng 2, lưu lại kết quả truy vấn siêu dữ liệu từ CrossRef, Semantic Scholar và OpenAlex theo khóa băm SHA-256 với thời gian sống mặc định `CACHE_TTL_DAYS = 30`.

Để khắc phục hạn chế khóa toàn bộ tệp cơ sở dữ liệu khi ghi (Database Locked) của SQLite truyền thống trong môi trường đa luồng (khi các luồng `ThreadPoolExecutor` ghi tiến độ Job đồng thời với việc người dùng truy vấn báo cáo), Veri-Cite kích hoạt chế độ **Write-Ahead Logging (`PRAGMA journal_mode=WAL;`)** cùng với bộ đếm thời gian chờ bận (`PRAGMA busy_timeout=5000;`). Trong chế độ WAL, các thao tác ghi dữ liệu mới được nối trực tiếp vào một tệp nhật ký riêng (`-wal`), cho phép **nhiều luồng đọc (Readers) và luồng ghi (Writer) hoạt động song song** mà không chặn lẫn nhau.

### 3.4.2 Ưu điểm và nhược điểm của SQLite (Chế độ WAL)

**Ưu điểm:**

- **Triển khai không cấu hình (Zero-Configuration) và Tính di động tuyệt đối:** Toàn bộ cơ sở dữ liệu nằm gọn trong các tệp tin đĩa đơn lẻ, giúp việc đóng gói vào Docker Volume (`vericite_data`), sao lưu định kỳ hoặc di chuyển hệ thống giữa các máy chủ diễn ra tức thời.
- **Tốc độ truy vấn cục bộ cực nhanh:** Do dữ liệu được đọc trực tiếp từ bộ nhớ đệm tệp tin của hệ điều hành ngay trong tiến trình Python mà không phải đi qua giao thức mạng TCP/IP, các truy vấn tra cứu bộ nhớ đệm `api_cache` hay tải báo cáo JSON có độ trễ dưới `1 ms`.
- **Hỗ trợ đầy đủ chuẩn SQL và JSON:** Đáp ứng trọn vẹn các ràng buộc khóa ngoại (`FOREIGN KEY`), chỉ mục (`INDEX`) tăng tốc tìm kiếm và lưu trữ linh hoạt các cấu trúc báo cáo phân cấp phức tạp.

**Nhược điểm:**

- **Giới hạn mở rộng theo chiều ngang (Horizontal Scaling):** Do dựa trên tệp tin chia sẻ trên ổ đĩa cục bộ, SQLite không phù hợp nếu muốn triển khai hàng chục máy chủ Back-end phân tán trên nhiều máy vật lý khác nhau cùng ghi vào một cơ sở dữ liệu. Tuy nhiên, đối với quy mô hệ thống cấp khoa/trường đại học hoặc triển khai bộ chứa Docker độc lập của dự án hiện tại, SQLite ở chế độ WAL hoàn toàn đáp ứng xuất sắc yêu cầu hiệu năng.

---

## 3.5 Hệ sinh thái API Học thuật Mở và Công cụ Tài liệu hóa API

### 3.5.1 CrossRef REST API, Semantic Scholar Graph API và OpenAlex API

Để xác thực tính tồn tại thực tế của các tài liệu tham khảo mà không phụ thuộc vào các cơ sở dữ liệu thương mại đóng phí đắt đỏ (như Scopus hay Web of Science API), Tầng 2 của Veri-Cite tích hợp **3 cổng dữ liệu học thuật mở lớn nhất thế giới** theo cơ chế **Tra cứu Thác nước (Cascading Fallback Lookup)**. Đặc điểm kỹ thuật của 3 nguồn dữ liệu này được tổng hợp tại **Bảng 3.2**.

**Bảng 3.2: So sánh đặc điểm kỹ thuật và vai trò của 3 cổng API học thuật mở trong Veri-Cite**

| Tiêu chí                                        | CrossRef REST API (Ưu tiên 1)                                                                                                                  | Semantic Scholar Graph API (Ưu tiên 2)                                                                                             | OpenAlex API (Ưu tiên 3)                                                                                                                                                      |
| :------------------------------------------------ | :----------------------------------------------------------------------------------------------------------------------------------------------- | :----------------------------------------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Đơn vị vận hành**                    | Tổ chức đăng ký DOI quốc tế CrossRef                                                                                                      | Viện Trí tuệ Nhân tạo Allen (AI2)                                                                                               | Tổ chức phi lợi nhuận OurResearch                                                                                                                                           |
| **Quy mô dữ liệu**                       | Hơn 150 triệu bản ghi siêu dữ liệu có gắn mã định danh DOI chính thức.                                                              | Hơn 214 triệu bài báo khoa học, cực mạnh về Khoa học Máy tính, AI và Y sinh.                                             | Hơn 250 triệu công trình khoa học đa ngành (kế thừa Microsoft Academic Graph).                                                                                         |
| **Điểm mạnh cốt lõi trong Veri-Cite**  | Nguồn chân lý (Ground Truth) chuẩn xác nhất để xác thực mã DOI, tên tạp chí, nhà xuất bản và năm ấn hành.                   | Cung cấp văn bản tóm tắt (**Abstract**) đầy đủ và sạch nhất cho các bài báo arXiv, IEEE, ACM phục vụ Tầng 3. | Độ phủ đa ngành rộng; lưu trữ Abstract dưới dạng **Chỉ mục đảo (`abstract_inverted_index`)** giúp khôi phục tóm tắt khi 2 nguồn đầu bị khuyết. |
| **Cơ chế tối ưu hóa trong hệ thống** | Sử dụng **Polite Pool** (đính kèm tham số `mailto` trong Header `User-Agent`) để được phân luồng máy chủ tốc độ cao. | Truy vấn chính xác các trường `title,authors,year,abstract,externalIds` để giảm kích thước gói tin phản hồi.        | Thuật toán tái tạo văn bản tuần tự từ cấu trúc từ điển `{word: [positions]}` của `abstract_inverted_index`.                                                  |

### 3.5.2 Google AI Studio Gemini API

Bên cạnh các mô hình chạy cục bộ trên CPU (`Sentence-BERT` và `Cross-Encoder NLI`), hệ thống Veri-Cite còn tích hợp khả năng kết nối mở rộng với dịch vụ **Google Gemini API** (thông qua khóa cấu hình `GEMINI_API_KEY` trong tệp `.env` hoặc bảng điều khiển Admin). Việc chuyển đổi sang kiến trúc hỗ trợ Gemini API giúp hệ thống có thêm tùy chọn suy luận ngữ nghĩa nâng cao cho các ngữ cảnh học thuật phức tạp hoặc đa ngôn ngữ dài, đồng thời quản trị viên có thể giám sát trạng thái kết nối và cấu hình khóa API trực tiếp trên giao diện `AdminSettings` mà không cần khởi động lại máy chủ.

### 3.5.3 Swagger và Giao diện tài liệu tương tác Swagger UI

Trong quá trình phát triển song song giữa hai thành viên phụ trách Back-end Engine và Front-end UI/Admin, việc thống nhất hợp đồng giao tiếp dữ liệu (API Contract) là yếu tố sống còn. Dự án sử dụng bộ công cụ **Swagger (OpenAPI Specification v3.1)** được tích hợp tự động bên trong FastAPI.

Khi máy chủ Back-end khởi chạy tại địa chỉ `http://localhost:8000/docs`, **Swagger UI** đọc tệp cấu hình `/openapi.json` do FastAPI sinh ra từ các mô hình Pydantic để dựng lên một cổng tài liệu trực quan trên trình duyệt. Tại đây, lập trình viên có thể xem danh sách toàn bộ các nhóm API (`upload`, `analysis`, `reports`, `jobs`, `auth`, `admin`), kiểm tra cấu trúc JSON mẫu của từng Request/Response và thực thi thử nghiệm (Try it out) các lời gọi API có đính kèm JWT Bearer Token ngay trên giao diện web.

```mermaid
flowchart LR
    Code["Mã nguồn FastAPI & Pydantic Schemas<br/>(backend/app/api/v1/ & models/schemas.py)"] --> OpenAPIGen["Bộ sinh đặc tả tự động của FastAPI<br/>(Tạo tệp /openapi.json chuẩn v3.1)"]
    OpenAPIGen --> SwaggerUI["Giao diện tương tác Swagger UI<br/>(http://localhost:8000/docs)"]
    OpenAPIGen --> ReDoc["Tài liệu tra cứu ReDoc<br/>(http://localhost:8000/redoc)"]
    SwaggerUI --> DevTest["Kiểm thử trực tiếp API, Xác thực JWT<br/>& Đồng bộ kiểu dữ liệu với TypeScript"]
```

*Hình 3.4: Quy trình tự động hóa tài liệu đặc tả OpenAPI và giao diện Swagger UI trong Veri-Cite*

### 3.5.4 Ưu điểm và nhược điểm của Swagger

**Ưu điểm:**

- **Tài liệu luôn đồng bộ 100% với mã nguồn (Living Documentation):** Khác với việc viết tài liệu API thủ công trên Word hay Postman dễ bị lỗi thời khi mã nguồn thay đổi, mọi chỉnh sửa trong lớp `BaseModel` của Pydantic đều được cập nhật tức thì lên Swagger UI.
- **Tăng tốc độ kiểm thử tích hợp:** Cho phép kiểm thử độc lập từng tầng của Pipeline (ví dụ: chỉ gọi riêng endpoint kiểm thử Tầng 1 `/api/v1/analysis/parse` hoặc Tầng 2 `/api/v1/analysis/validate`) ngay cả khi giao diện Front-end chưa hoàn thiện.

**Nhược điểm:**

- **Hạn chế khi biểu diễn luồng sự kiện liên tục:** Swagger UI được thiết kế tối ưu cho các lời gọi RESTful Request/Response tiêu chuẩn, nhưng chưa hỗ trợ tốt việc hiển thị trực quan từng gói sự kiện thời gian thực trả về qua giao thức `text/event-stream` (SSE) của endpoint `/api/v1/jobs/{job_id}/stream`.

---

# CHƯƠNG 4. THIẾT KẾ HỆ THỐNG

Chương này trình bày chi tiết bản thiết kế kỹ thuật toàn diện của hệ thống **Veri-Cite**, bao gồm kiến trúc phân tầng tổng thể, mô tả quy trình nghiệp vụ theo từng nhóm tác nhân, sơ đồ Use Case tổng quát và phân rã, đặc tả chi tiết từng Use Case trọng tâm kèm theo sơ đồ tuần tự (Sequence Diagram) và sơ đồ hoạt động (Activity Diagram), thiết kế thuật toán lõi của 4 tầng Neuro-Symbolic, cũng như thiết kế sơ đồ thực thể liên kết (ERD) và cấu trúc vật lý của cơ sở dữ liệu.

---

## 4.1 Cấu trúc của hệ thống

Hệ thống **Veri-Cite** được thiết kế theo mô hình kiến trúc **Client – Server đa tầng kết hợp Đường ống xử lý bất đồng bộ hướng sự kiện (Asynchronous Event-Driven Pipeline Architecture)**. Toàn bộ hệ thống được chia thành 4 khối thành phần độc lập nhưng giao tiếp chặt chẽ thông qua các hợp đồng dữ liệu chuẩn hóa:

1. **Khối Giao diện Người dùng và Quản trị (Presentation Layer – ReactJS 19 SPA):**
   Chạy trên trình duyệt web của người dùng, được chia thành hai không gian làm việc tách biệt theo quyền hạn:
   - *Không gian Người dùng Học thuật (`Student` / `Lecturer`):* Cung cấp bảng điều khiển tải tệp PDF, hộp thoại theo dõi tiến trình phân tích thời gian thực qua giao thức SSE (`AnalysisProgressModal`), giao diện báo cáo kiểm định tương tác (`AnalysisReport`, `IntegrityRing`, `CitationsTable`, `CitationDetailDrawer`), kho quản lý tài liệu cá nhân (`DocumentsPage`), lịch sử kiểm chứng (`HistoryPage`) và trang thiết lập cấu hình cá nhân (`SettingsPage`).
   - *Không gian Quản trị Hệ thống (`Admin Panel` gồm 9 phân hệ):* Cung cấp trung tâm giám sát toàn diện từ thống kê tổng quan (`AdminOverview`), quản lý tài khoản & RBAC (`AdminUsers`), kiểm duyệt tài liệu (`AdminDocuments`), ghi đè phán quyết trích dẫn (`AdminCitations`), giám sát tiến trình & hàng đợi (`AdminJobs`), quản lý bộ nhớ đệm API (`AdminCache`), kiểm tra sức khỏe mô hình AI (`AdminAIModels`), cấu hình ngưỡng hệ thống thời gian thực (`AdminSettings`) cho đến tra cứu nhật ký kiểm toán (`AdminAuditLog`).
2. **Khối Cổng Giao tiếp API và Điều phối Tác vụ (API Gateway & Orchestration Layer – FastAPI):**
   Đóng vai trò điểm tiếp nhận duy nhất tại cổng `8000`. Khối này bao gồm Middleware kiểm soát CORS, bộ xác thực JWT (`get_current_user`, `require_admin`), các nhóm RESTful API v1 và bộ quản lý tác vụ ngầm `JobManager` vận hành trên `ThreadPoolExecutor` kết hợp bộ phát luồng sự kiện `StreamingResponse` (SSE).
3. **Khối Lõi Kiểm chứng 4 Tầng Neuro-Symbolic (Core 4-Tier Verification Engine):**
   Do dịch vụ `DocumentPipelineService` điều phối, thực thi tuần tự qua 4 tầng chuyên biệt:
   - **Tầng 1 – Parser & Structural Mapper (`parser/`):** Bóc tách văn bản PDF bằng PyMuPDF, phân tích danh mục tài liệu tham khảo (`ReferenceListParser`), bóc tách câu trích dẫn trong bài (`InTextParser`) và ánh xạ song phương (`CitationMapper`).
   - **Tầng 2 – Multi-Source Metadata Validator (`validator/`):** Truy vấn thác nước đa luồng tới CrossRef, Semantic Scholar và OpenAlex thông qua `VerificationService`, đối sánh mờ siêu dữ liệu bằng `FuzzyMatcher` và lưu vết bộ nhớ đệm qua `CacheManager`.
   - **Tầng 3 – Neuro-Semantic & NLI Checker (`neuro_checker/`):** Định tuyến ngôn ngữ tự động (Việt/Anh), nhúng vector ngữ nghĩa 384 chiều bằng mô hình kép `Sentence-BERT`, tính tương đồng Cosine phân mảnh câu (`SimilarityChecker`) và suy diễn quan hệ logic 3 lớp bằng `Cross-Encoder NLI` (`NLIChecker`).
   - **Tầng 4 – Neuro-Symbolic Decision & XAI Engine (`decision_engine/`):** Áp dụng tập 8 luật ưu tiên (`NeuroSymbolicRuleEngine`), tính toán điểm liêm chính học thuật có trần phạt (`ScoreCalculator`), sinh chuỗi giải thích minh bạch (`ExplanationGenerator`) và kết xuất tệp báo cáo PDF tiếng Việt (`pdf_report_generator`).
4. **Khối Lưu trữ Bền vững và Tích hợp Dịch vụ Ngoài (Persistence & External Integration Layer):**
   Bao gồm cơ sở dữ liệu nghiệp vụ `documents.db` (SQLite WAL), cơ sở dữ liệu đệm siêu dữ liệu `api_cache.db`, kho lưu trữ trọng số mô hình cục bộ HuggingFace Cache và kết nối HTTPS ra 3 cổng dữ liệu học thuật mở quốc tế (CrossRef, Semantic Scholar, OpenAlex).

---

## 4.2 Sơ đồ cấu trúc của hệ thống

Kiến trúc tổng thể của hệ thống Veri-Cite và mối liên kết giữa các khối thành phần được minh họa trực quan tại **Hình 4.1**. Bên cạnh đó, luồng biến đổi dữ liệu chi tiết bên trong 4 tầng của bộ máy kiểm chứng Neuro-Symbolic được thể hiện tại **Hình 4.2**.

```mermaid
flowchart TB
    subgraph ClientLayer["TẦNG GIAO DIỆN (REACT 19 + TYPESCRIPT + VITE + TAILWIND CSS)"]
        UserUI["Giao diện Người dùng Học thuật<br/>(Dashboard, Upload, Report, XAI Drawer, PDF Export)"]
        AdminUI["Giao diện Quản trị Hệ thống (9 Phân hệ)<br/>(Users, Docs, Citations Override, Jobs, Cache, AI, Settings, Audit)"]
    end

    subgraph APILayer["TẦNG ĐIỀU PHỐI & CỔNG GIAO TIẾP (FASTAPI + UVICORN ASGI)"]
        AuthMW["JWT Auth & RBAC Middleware<br/>(Bcrypt + HS256 Token)"]
        RESTRouter["RESTful API v1 Endpoints<br/>(/auth, /upload, /reports, /analysis, /admin)"]
        SSEManager["JobManager & SSE Streamer<br/>(ThreadPoolExecutor + text/event-stream)"]
    end

    subgraph EngineLayer["TẦNG LÕI KIỂM CHỨNG 4 TẦNG NEURO-SYMBOLIC (DOCUMENT PIPELINE SERVICE)"]
        T1["Tầng 1: Parser & Mapper<br/>(PyMuPDF, Regex IEEE/APA, NFD Folding)"]
        T2["Tầng 2: Metadata Validator<br/>(Cascading Lookup + FuzzyMatcher)"]
        T3["Tầng 3: Neuro-Semantic & NLI<br/>(Dual SBERT + Cross-Encoder NLI)"]
        T4["Tầng 4: Decision & XAI Engine<br/>(8 Priority Rules + ScoreCalculator + PDF Gen)"]
        T1 --> T2 --> T3 --> T4
    end

    subgraph StorageExternal["TẦNG LƯU TRỮ SQLITE WAL & HỆ SINH THÁI API HỌC THUẬT MỞ"]
        DocDB[("SQLite: documents.db<br/>(8 Bảng nghiệp vụ & Quản trị)")]
        CacheDB[("SQLite: api_cache.db<br/>(SHA-256 Metadata Cache 30 ngày)")]
        HFModels[("HuggingFace Model Cache<br/>(MiniLM-L6, Multilingual-L12, NLI)")]
        ExtAPIs["Cổng Dữ liệu Học thuật Quốc tế<br/>(CrossRef API, Semantic Scholar, OpenAlex)"]
    end

    UserUI & AdminUI <== "REST JSON / SSE Stream" ==> AuthMW
    AuthMW --> RESTRouter & SSEManager
    RESTRouter & SSEManager --> EngineLayer
    RESTRouter <--> DocDB
    T2 <--> CacheDB
    T2 <== "HTTPS (Polite Pool)" ==> ExtAPIs
    T3 <--> HFModels
    T4 --> DocDB
```

*Hình 4.1: Sơ đồ kiến trúc tổng thể hệ thống Veri-Cite (Client – Server – 4-Tier Pipeline – External APIs)*

```mermaid
flowchart LR
    PDF["Tệp bài báo PDF đầu vào"] --> PyMuPDF["1.1 PyMuPDF Extractor<br/>(Tách Body & References)"]
    PyMuPDF --> RefParser["1.2 ReferenceListParser<br/>(Trích xuất [1]..[N] / APA)"]
    PyMuPDF --> InTextParser["1.3 InTextParser<br/>(Trích xuất câu Claim & Marker)"]
    RefParser & InTextParser --> Mapper["1.4 CitationMapper<br/>(Khớp song phương, bắt Ghost/Orphan)"]

    Mapper --> CacheCheck{"2.1 Tra cứu<br/>api_cache.db?"}
    CacheCheck -- "Cache Miss" --> CascadeAPI["2.2 Truy vấn thác nước đa luồng<br/>(CrossRef -> S2 -> OpenAlex)"]
    CascadeAPI --> Fuzzy["2.3 FuzzyMatcher<br/>(Jaro-Winkler + Jaccard + Year ±1)"]
    CacheCheck -- "Cache Hit" --> Fuzzy

    Fuzzy --> LangRoute{"3.1 Định tuyến<br/>Ngôn ngữ?"}
    LangRoute -- "Tiếng Anh" --> SBERT_EN["3.2a all-MiniLM-L6-v2"]
    LangRoute -- "Đa ngôn ngữ / Việt" --> SBERT_VI["3.2b paraphrase-multilingual-L12"]
    SBERT_EN & SBERT_VI --> ChunkSim["3.3 Chunked Cosine Similarity<br/>& Cross-Encoder NLI"]

    ChunkSim --> RuleEngine["4.1 NeuroSymbolicRuleEngine<br/>(Áp dụng 8 Luật ưu tiên RULE_01..07)"]
    RuleEngine --> Scorer["4.2 ScoreCalculator & XAI<br/>(Điểm 0-100 + Chuỗi giải thích + Báo cáo PDF)"]
```

*Hình 4.2: Sơ đồ kiến trúc chi tiết luồng dữ liệu qua 4 tầng Neuro-Symbolic*

---

## 4.3 Mô tả nghiệp vụ

Hệ thống Veri-Cite phục vụ ba nhóm tác nhân chính với các quyền hạn và quy trình nghiệp vụ được phân định rõ ràng: **Quản trị viên hệ thống (System Admin)**, **Giảng viên / Người phản biện (Lecturer / Reviewer)** và **Sinh viên / Nghiên cứu viên (Student / Researcher)**.

### 4.3.1 Nghiệp vụ của Quản trị viên hệ thống (System Admin)

Quản trị viên hệ thống là người chịu trách nhiệm cao nhất về vận hành kỹ thuật, bảo mật tài khoản, duy trì chất lượng kiểm định và tinh chỉnh các tham số trí tuệ nhân tạo của toàn bộ nền tảng Veri-Cite:

- **Quản lý vòng đời người dùng và phân quyền (RBAC):** Xem danh sách người dùng, tìm kiếm và lọc theo vai trò (`admin`, `lecturer`, `student`) hoặc trạng thái hoạt động (`Active` / `Locked`); thay đổi vai trò của người dùng (có cơ chế bảo vệ chống tự hạ quyền của tài khoản Admin cuối cùng); khóa hoặc mở khóa tài khoản vi phạm; đặt lại mật khẩu tạm thời có mã hóa Bcrypt; và xóa tài khoản kèm tùy chọn chuyển giao quyền sở hữu tài liệu sang tài khoản lưu trữ để không làm mất dữ liệu lịch sử.
- **Kiểm duyệt kho tài liệu và xử lý trích dẫn ngoại lệ (Human-in-the-loop Override):** Giám sát toàn bộ tài liệu được tải lên trên hệ thống, thực hiện xóa hàng loạt các tài liệu lỗi hoặc quá hạn, kích hoạt chạy lại tiến trình phân tích (`Re-verify`). Đặc biệt, khi phát hiện một trích dẫn bị gán nhãn chưa chính xác do đặc thù chuyên ngành hẹp hoặc do dữ liệu từ API bên ngoài bị khuyết, Admin có thể thực hiện nghiệp vụ **Ghi đè phán quyết (`Citation Override`)**, bắt buộc nhập lý do giải trình và hệ thống sẽ tự động tính toán lại Điểm Liêm chính Học thuật (`overall_score`) của bài báo đó.
- **Giám sát hàng đợi tác vụ, bộ nhớ đệm và sức khỏe mô hình AI:** Theo dõi trực tiếp các tác vụ phân tích đang chạy (`running`) hoặc đang chờ (`pending`), hủy bỏ các tác vụ bị treo; theo dõi tỷ lệ trúng bộ nhớ đệm (`Cache Hit Rate`) và dọn dẹp các bản ghi `api_cache` hết hạn; kiểm tra trạng thái nạp trong RAM và thực hiện chạy thử (Benchmark Latency) cho 3 mô hình học sâu.
- **Cấu hình tham số hệ thống thời gian thực và Kiểm toán bảo mật:** Điều chỉnh nóng (Hot-reconfigure) các ngưỡng quyết định như `SIMILARITY_THRESHOLD`, `SIMILARITY_HIGH_THRESHOLD`, `YEAR_TOLERANCE`, số luồng `MAX_WORKERS`, thời gian sống của Cache và khóa `GEMINI_API_KEY`. Mọi thao tác quản trị đều được ghi vết bất biến vào bảng `audit_logs`.

### 4.3.2 Nghiệp vụ của Giảng viên / Người phản biện (Lecturer / Reviewer)

Giảng viên hướng dẫn đồ án, thành viên hội đồng chấm khóa luận hoặc người phản biện tạp chí sử dụng Veri-Cite như một trợ lý thẩm định học thuật chuyên sâu:

- Tải lên tệp PDF báo cáo đồ án của sinh viên hoặc bản thảo bài báo khoa học cần phản biện, lựa chọn chuẩn trích dẫn tương ứng (`Auto-detect`, `IEEE` hoặc `APA 7`).
- Theo dõi tiến trình bóc tách và xác thực qua giao diện thời gian thực, nhận kết quả tổng hợp gồm Điểm Liêm chính Học thuật (`0 – 100`), xếp hạng (`EXCELLENT`, `GOOD`, `NEEDS_REVIEW`, `HIGH_RISK`) và biểu đồ phân bố 4 nhóm trạng thái trích dẫn.
- Rà soát nhanh các trích dẫn bị đánh dấu đỏ (`HALLUCINATED`) và vàng (`SUSPICIOUS`), mở ngăn kéo chi tiết (`CitationDetailDrawer`) để đọc đối chiếu trực tiếp giữa câu văn của sinh viên và câu bằng chứng tương ứng trong Abstract bài báo gốc kèm giải thích XAI.
- Xuất tệp báo cáo kiểm định định dạng PDF chuyên nghiệp (hỗ trợ đầy đủ phông chữ tiếng Việt Unicode `DejaVuSans`) ở chế độ Tóm tắt (`Summary`) hoặc Đầy đủ (`Full`) để đính kèm vào biên bản nhận xét khóa luận.

### 4.3.3 Nghiệp vụ của Sinh viên / Nghiên cứu viên (Student / Researcher)

Sinh viên và nghiên cứu viên sử dụng Veri-Cite như một công cụ tự rà soát (Self-Audit) trước khi nộp bài chính thức:

- Tự tải bản thảo báo cáo thực tập, đồ án môn học, khóa luận tốt nghiệp hoặc bài báo khoa học lên hệ thống để kiểm tra tính toàn vẹn của danh mục tài liệu tham khảo.
- Phát hiện sớm các lỗi kỹ thuật thường gặp trong quá trình biên tập văn bản như: dẫn nguồn trong bài nhưng quên liệt kê ở cuối bài (`Ghost Citation`), liệt kê tài liệu ở cuối bài nhưng không trích dẫn trong thân bài (`Orphan Reference`), gõ sai năm xuất bản hoặc dán nhầm các nguồn tài liệu không có thật do công cụ AI sinh văn bản gợi ý.
- Dựa vào hướng dẫn khắc phục cụ thể trong chuỗi giải thích XAI của từng trích dẫn để chỉnh sửa lại câu văn hoặc bổ sung nguồn tham khảo chuẩn xác, sau đó tải phiên bản mới lên kiểm tra lại và theo dõi sự cải thiện điểm số qua trang Lịch sử (`HistoryPage`).

### 4.3.4 Quy trình nghiệp vụ tải lên và kiểm chứng tài liệu PDF bất đồng bộ

Quy trình từ lúc người dùng chọn tệp PDF trên trình duyệt cho đến khi nhận được báo cáo hoàn chỉnh thông qua cơ chế bất đồng bộ và luồng SSE được mô tả tại **Hình 4.3**.

```mermaid
flowchart TD
    Start(["Bắt đầu: Người dùng chọn tệp PDF"]) --> ClientCheck{"Kiểm tra tại Trình duyệt:<br/>Định dạng .pdf & Dung lượng ≤ 20MB?"}
    ClientCheck -- "Không hợp lệ" --> ShowErr["Hiển thị thông báo lỗi tức thì trên UI"] --> End1(["Kết thúc"])
    ClientCheck -- "Hợp lệ" --> SendPost["Gửi POST /api/v1/upload<br/>(Kèm tệp PDF, citation_style, JWT Token)"]
    SendPost --> ServerSave["Máy chủ lưu tệp tạm, tạo bản ghi Document<br/>và khởi tạo Job (status = 'pending')"]
    ServerSave --> SpawnThread["Đưa tác vụ vào ThreadPoolExecutor<br/>và trả về ngay mã job_id cho Client"]
    SpawnThread --> OpenSSE["Client mở hộp thoại AnalysisProgressModal<br/>& Kết nối luồng GET /api/v1/jobs/{job_id}/stream"]
    OpenSSE --> StreamLoop{"Nhận sự kiện SSE<br/>từ Máy chủ"}
    StreamLoop -- "status = 'running'" --> UpdateBar["Cập nhật thanh tiến trình (0% -> 100%)<br/>& Hiển thị trạng thái Tầng 1, 2, 3, 4"]
    UpdateBar --> StreamLoop
    StreamLoop -- "status = 'failed'" --> ShowFail["Hiển thị thông báo lỗi xử lý<br/>& Cho phép thử lại"] --> End2(["Kết thúc"])
    StreamLoop -- "status = 'completed'" --> SaveDB["Máy chủ lưu báo cáo vào bảng reports<br/>& Cập nhật trạng thái Document"]
    SaveDB --> Redirect["Client đóng hộp thoại SSE & Tự động<br/>điều hướng tới trang Báo cáo (/report/{doc_id})"]
    Redirect --> End3(["Kết thúc thành công"])
```

*Hình 4.3: Sơ đồ quy trình nghiệp vụ tải lên và kiểm chứng tài liệu PDF bất đồng bộ*

### 4.3.5 Quy trình nghiệp vụ phân tích liên thông 4 tầng trong Pipeline Service

Bên trong luồng thực thi nền của máy chủ, lớp `DocumentPipelineService` điều phối dữ liệu đi qua 4 tầng xử lý với các nhánh kiểm tra điều kiện chặt chẽ như minh họa tại **Hình 4.4**.

```mermaid
flowchart TD
    StartPipe(["Bắt đầu Pipeline (Nhận đường dẫn PDF & Cấu hình)"]) --> T1_Extract["Tầng 1.1: PyMuPDF bóc tách văn bản,<br/>khử nhiễu bố cục 2 cột & tách vùng References"]
    T1_Extract --> T1_Parse["Tầng 1.2: Regex phân tích Danh mục TLTK (RefEntries)<br/>và các câu trích dẫn trong bài (InTextCitations)"]
    T1_Parse --> T1_Map["Tầng 1.3: CitationMapper khớp nối song phương<br/>(Đánh dấu Ghost Citations & Orphan References)"]
    T1_Map --> LoopRef["Duyệt song song các mục TLTK hợp lệ qua ThreadPool"]
  
    LoopRef --> CheckGhost{"Là Ghost Citation?"}
    CheckGhost -- "Đúng" --> SkipT2T3["Bỏ qua Tầng 2 & Tầng 3<br/>(Chuyển thẳng tới Tầng 4 - RULE_02)"]
    CheckGhost -- "Sai" --> T2_Cache{"Tra cứu SHA-256<br/>trong api_cache.db?"}
  
    T2_Cache -- "Cache Hit (Còn hạn)" --> T2_Result["Lấy siêu dữ liệu & Abstract từ bộ nhớ đệm"]
    T2_Cache -- "Cache Miss" --> T2_API["Truy vấn thác nước: CrossRef -> Semantic Scholar -> OpenAlex<br/>& Chạy FuzzyMatcher chấm điểm khớp siêu dữ liệu"]
    T2_API --> SaveCache["Lưu kết quả và nguồn gốc dữ liệu vào api_cache.db"] --> T2_Result
  
    T2_Result --> HasAbs{"Tồn tại bài báo gốc<br/>VÀ có văn bản Abstract?"}
    HasAbs -- "Không có" --> SkipT3["Bỏ qua Tầng 3<br/>(Chuyển thông tin siêu dữ liệu tới Tầng 4)"]
    HasAbs -- "Có Abstract" --> T3_Lang["Tầng 3.1: Nhận diện ngôn ngữ câu Claim & Abstract<br/>(Định tuyến sang MiniLM-L6 hoặc Multilingual-L12)"]
    T3_Lang --> T3_Sim["Tầng 3.2: Tách Abstract thành các câu đơn,<br/>nhúng vector 384 chiều & tính Max Cosine Similarity"]
    T3_Sim --> T3_NLI["Tầng 3.3: Chạy Cross-Encoder NLI giữa câu khớp nhất<br/>và câu Claim để xác định Entailment / Contradiction"]
  
    SkipT2T3 & SkipT3 & T3_NLI --> T4_Rules["Tầng 4.1: NeuroSymbolicRuleEngine đối chiếu 8 luật ưu tiên<br/>để gán nhãn (VERIFIED / SUSPICIOUS / HALLUCINATED / UNVERIFIABLE)"]
    T4_Rules --> T4_Score["Tầng 4.2: ScoreCalculator tính điểm tổng thể (0-100)<br/>& ExplanationGenerator sinh chuỗi giải thích XAI"]
    T4_Score --> EndPipe(["Hoàn tất Pipeline: Trả về đối tượng VerificationReport"])
```

*Hình 4.4: Sơ đồ quy trình nghiệp vụ phân tích liên thông 4 tầng trong Pipeline Service*

### 4.3.6 Quy trình nghiệp vụ rà soát và ghi đè phán quyết của Quản trị viên

Quy trình cho phép con người can thiệp kiểm(Human-in-the-loop) thông qua chức năng Ghi đè phán quyết (`Citation Override`) tại phân hệ Quản trị viên được trình bày tại **Hình 4.5**.

```mermaid
flowchart TD
    StartOv(["Bắt đầu: Admin truy cập phân hệ Citation Inspector"]) --> FilterCit["Lọc danh sách trích dẫn theo trạng thái<br/>(HALLUCINATED / SUSPICIOUS) hoặc theo Tài liệu"]
    FilterCit --> Inspect["Xem chi tiết câu Claim, Siêu dữ liệu thu thập được<br/>và Chuỗi lý luận gốc của hệ thống AI"]
    Inspect --> NeedOv{"Quyết định của AI<br/>cần được hiệu chỉnh?"}
    NeedOv -- "Chính xác rồi" --> EndKeep(["Giữ nguyên kết quả"])
    NeedOv -- "Cần ghi đè" --> SelectNew["Chọn trạng thái mới (VD: VERIFIED)<br/>và nhập Lý do giải trình bắt buộc (Reason)"]
    SelectNew --> SubmitOv["Gửi POST /api/v1/admin/documents/{doc_id}/citations/{idx}/override"]
    SubmitOv --> SaveOvRecord["Lưu bản ghi vào bảng citation_overrides<br/>(Lưu trạng thái gốc, trạng thái mới, admin_id, reason)"]
    SaveOvRecord --> RecalcScore["Cập nhật report_json của tài liệu & Kích hoạt<br/>ScoreCalculator tính lại overall_score mới"]
    RecalcScore --> WriteAudit["Ghi nhật ký kiểm toán vào bảng audit_logs<br/>(action = 'CITATION_OVERRIDE')"]
    WriteAudit --> NotifyUI["Cập nhật giao diện báo cáo với huy hiệu 'Overridden by Admin'"]
    NotifyUI --> EndOv(["Kết thúc quy trình ghi đè"])
```

*Hình 4.5: Sơ đồ quy trình nghiệp vụ rà soát và ghi đè phán quyết trích dẫn của Quản trị viên*

---

## 4.4 Sơ đồ Use Case

### 4.4.1 Danh sách tổng hợp các Use Case của hệ thống

Dựa trên phân tích yêu cầu nghiệp vụ của 3 nhóm tác nhân, toàn bộ chức năng của hệ thống Veri-Cite được chuẩn hóa thành **26 Use Cases** (đánh mã từ `UC01` đến `UC26`), được phân nhóm và trình bày chi tiết tại **Bảng 4.1**.

**Bảng 4.1: Danh sách tổng hợp toàn bộ các Use Case của hệ thống Veri-Cite**

| Mã UC             | Tên Use Case                                                                  | Tác nhân thực hiện   | Nhóm phân hệ chức năng          |
| :----------------- | :----------------------------------------------------------------------------- | :----------------------- | :----------------------------------- |
| **`UC01`** | Đăng nhập hệ thống (JWT Authentication)                                   | Student, Lecturer, Admin | Quản lý Xác thực & Tài khoản   |
| **`UC02`** | Đăng ký tài khoản người dùng mới                                      | Khách (Guest)           | Quản lý Xác thực & Tài khoản   |
| **`UC03`** | Xem và cập nhật hồ sơ cá nhân / Đổi mật khẩu                        | Student, Lecturer, Admin | Quản lý Xác thực & Tài khoản   |
| **`UC04`** | Xem bảng điều khiển thống kê cá nhân (User Dashboard)                  | Student, Lecturer, Admin | Không gian Kiểm chứng Học thuật |
| **`UC05`** | Tải lên tài liệu PDF và theo dõi tiến trình SSE thời gian thực       | Student, Lecturer, Admin | Không gian Kiểm chứng Học thuật |
| **`UC06`** | Kiểm tra nhanh đoạn văn bản trích dẫn trực tiếp (Raw Text Check)      | Student, Lecturer, Admin | Không gian Kiểm chứng Học thuật |
| **`UC07`** | Xem báo cáo kiểm định chi tiết và chuỗi lý luận giải thích XAI     | Student, Lecturer, Admin | Không gian Kiểm chứng Học thuật |
| **`UC08`** | Lọc và tìm kiếm trích dẫn theo trạng thái / từ khóa                  | Student, Lecturer, Admin | Không gian Kiểm chứng Học thuật |
| **`UC09`** | Xuất báo cáo kiểm định ra tệp PDF (Chế độ Summary & Full)            | Student, Lecturer, Admin | Không gian Kiểm chứng Học thuật |
| **`UC10`** | Quản lý kho tài liệu cá nhân và xóa tài liệu                         | Student, Lecturer, Admin | Quản lý Tài liệu & Lịch sử     |
| **`UC11`** | Tra cứu lịch sử kiểm chứng và xu hướng điểm số                      | Student, Lecturer, Admin | Quản lý Tài liệu & Lịch sử     |
| **`UC12`** | Cấu hình tùy chọn giao diện (Dark/Light Mode) và chuẩn trích dẫn      | Student, Lecturer, Admin | Quản lý Tài liệu & Lịch sử     |
| **`UC13`** | Xem bảng điều khiển tổng quan toàn hệ thống (Admin Overview)           | System Admin             | Phân hệ Quản trị Hệ thống      |
| **`UC14`** | Quản lý danh sách người dùng và phân quyền vai trò (RBAC)            | System Admin             | Phân hệ Quản trị Hệ thống      |
| **`UC15`** | Khóa / Mở khóa tài khoản và Đặt lại mật khẩu người dùng          | System Admin             | Phân hệ Quản trị Hệ thống      |
| **`UC16`** | Xóa người dùng kèm chuyển giao quyền sở hữu tài liệu                | System Admin             | Phân hệ Quản trị Hệ thống      |
| **`UC17`** | Quản lý toàn bộ tài liệu hệ thống và xóa hàng loạt (Bulk Delete)   | System Admin             | Phân hệ Quản trị Hệ thống      |
| **`UC18`** | Kích hoạt phân tích lại tài liệu (Re-verify Document)                   | System Admin             | Phân hệ Quản trị Hệ thống      |
| **`UC19`** | Thanh tra trích dẫn toàn cục và Ghi đè phán quyết (Citation Override) | System Admin             | Phân hệ Quản trị Hệ thống      |
| **`UC20`** | Xuất dữ liệu trích dẫn toàn hệ thống ra tệp CSV                       | System Admin             | Phân hệ Quản trị Hệ thống      |
| **`UC21`** | Giám sát hàng đợi tác vụ Pipeline và hủy tác vụ đang chạy         | System Admin             | Phân hệ Quản trị Hệ thống      |
| **`UC22`** | Giám sát và dọn dẹp bộ nhớ đệm siêu dữ liệu API (`api_cache`)    | System Admin             | Phân hệ Quản trị Hệ thống      |
| **`UC23`** | Cấu hình ngưỡng hệ thống và tham số Pipeline thời gian thực          | System Admin             | Phân hệ Quản trị Hệ thống      |
| **`UC24`** | Kiểm tra sức khỏe và đo độ trễ các mô hình AI (AI Model Health)     | System Admin             | Phân hệ Quản trị Hệ thống      |
| **`UC25`** | Tra cứu và xuất nhật ký kiểm toán bảo mật (Audit Log)                 | System Admin             | Phân hệ Quản trị Hệ thống      |
| **`UC26`** | Quản lý thông báo hệ thống (System Notifications)                        | System Admin             | Phân hệ Quản trị Hệ thống      |

### 4.4.2 Sơ đồ Use Case tổng quát và phân rã

Sơ đồ Use Case tổng quát thể hiện phạm vi hệ thống và mối quan hệ kế thừa quyền hạn giữa các tác nhân được trình bày tại **Hình 4.6**. Các sơ đồ Use Case phân rã chi tiết cho nhóm tác nhân Người dùng học thuật và nhóm tác nhân Quản trị viên hệ thống lần lượt được trình bày tại **Hình 4.7** và **Hình 4.8**.

```mermaid
flowchart LR
    Guest(["👤 Khách (Guest)"])
    User(["🎓 Người dùng Học thuật<br/>(Student / Lecturer)"])
    Admin(["🛡️ Quản trị viên Hệ thống<br/>(System Admin)"])

    Admin -. "Kế thừa quyền (Generalization)" .-> User

    subgraph VeriCiteSystem["HỆ THỐNG KIỂM CHỨNG TRÍCH DẪN KHOA HỌC VERI-CITE"]
        direction TB
        G_Auth["Nhóm UC Xác thực & Hồ sơ<br/>(UC01, UC02, UC03)"]
        G_Verify["Nhóm UC Kiểm chứng & Báo cáo XAI<br/>(UC04, UC05, UC06, UC07, UC08, UC09)"]
        G_DocHist["Nhóm UC Quản lý Tài liệu & Lịch sử<br/>(UC10, UC11, UC12)"]
        G_AdminUser["Nhóm UC Quản trị Người dùng & RBAC<br/>(UC13, UC14, UC15, UC16)"]
        G_AdminContent["Nhóm UC Kiểm duyệt Tài liệu & Trích dẫn<br/>(UC17, UC18, UC19, UC20)"]
        G_AdminOps["Nhóm UC Giám sát Vận hành, AI & Cấu hình<br/>(UC21, UC22, UC23, UC24, UC25, UC26)"]
    end

    Guest --> G_Auth
    User --> G_Auth
    User --> G_Verify
    User --> G_DocHist
    Admin --> G_AdminUser
    Admin --> G_AdminContent
    Admin --> G_AdminOps
```

*Hình 4.6: Sơ đồ Use Case tổng quát của toàn hệ thống Veri-Cite*

```mermaid
flowchart LR
    User(["🎓 Người dùng Học thuật<br/>(Student / Lecturer)"])

    subgraph UserBoundary["KHÔNG GIAN NGHIỆP VỤ NGƯỜI DÙNG HỌC THUẬT"]
        UC01(["UC01: Đăng nhập hệ thống"])
        UC02(["UC02: Đăng ký tài khoản"])
        UC03(["UC03: Cập nhật hồ sơ & Mật khẩu"])
        UC04(["UC04: Xem Dashboard cá nhân"])
        UC05(["UC05: Tải lên PDF & Theo dõi SSE"])
        UC06(["UC06: Kiểm tra đoạn văn bản thô"])
        UC07(["UC07: Xem Báo cáo & Giải thích XAI"])
        UC08(["UC08: Lọc & Tìm kiếm trích dẫn"])
        UC09(["UC09: Xuất báo cáo PDF Tiếng Việt"])
        UC10(["UC10: Quản lý & Xóa tài liệu cá nhân"])
        UC11(["UC11: Xem lịch sử & Xu hướng điểm"])
        UC12(["UC12: Cài đặt giao diện & Chuẩn trích dẫn"])

        UC05 -. "<<include>>" .-> UC01
        UC07 -. "<<extend>>" .-> UC08
        UC07 -. "<<extend>>" .-> UC09
    end

    User --> UC01 & UC02 & UC03 & UC04 & UC05 & UC06 & UC07 & UC10 & UC11 & UC12
```

*Hình 4.7: Sơ đồ Use Case phân rã của nhóm tác nhân Người dùng (Student / Lecturer)*

```mermaid
flowchart LR
    Admin(["🛡️ Quản trị viên Hệ thống<br/>(System Admin)"])

    subgraph AdminBoundary["KHÔNG GIAN QUẢN TRỊ HỆ THỐNG (9 PHÂN HỆ ADMIN PANEL)"]
        UC13(["UC13: Xem thống kê tổng quan hệ thống"])
        UC14(["UC14: Quản lý người dùng & Phân quyền RBAC"])
        UC15(["UC15: Khóa tài khoản & Đặt lại mật khẩu"])
        UC16(["UC16: Xóa người dùng & Chuyển quyền sở hữu"])
        UC17(["UC17: Quản lý tài liệu & Xóa hàng loạt"])
        UC18(["UC18: Kích hoạt phân tích lại (Re-verify)"])
        UC19(["UC19: Ghi đè phán quyết trích dẫn (Override)"])
        UC20(["UC20: Xuất dữ liệu trích dẫn ra CSV"])
        UC21(["UC21: Giám sát Pipeline & Hủy Job"])
        UC22(["UC22: Quản lý & Xóa bộ nhớ đệm API Cache"])
        UC23(["UC23: Cấu hình ngưỡng hệ thống thời gian thực"])
        UC24(["UC24: Kiểm tra sức khỏe & Benchmark AI Models"])
        UC25(["UC25: Tra cứu & Xuất nhật ký Audit Log"])
        UC26(["UC26: Quản lý thông báo hệ thống"])

        UC19 -. "<<include>>" .-> UC25
        UC16 -. "<<include>>" .-> UC25
        UC23 -. "<<include>>" .-> UC25
    end

    Admin --> UC13 & UC14 & UC15 & UC16 & UC17 & UC18 & UC19 & UC20 & UC21 & UC22 & UC23 & UC24 & UC25 & UC26
```

*Hình 4.8: Sơ đồ Use Case phân rã của tác nhân Quản trị viên hệ thống (System Admin)*

---

## 4.5 Đặc tả các Use Case

Mục này trình bày đặc tả chi tiết cho **12 Use Cases cốt lõi nhất** đại diện cho toàn bộ luồng nghiệp vụ người dùng và quản trị viên trong hệ thống Veri-Cite. Mỗi Use Case được mô tả thông qua bảng đặc tả chuẩn, sơ đồ tuần tự (Sequence Diagram) và sơ đồ hoạt động (Activity Diagram).

### 4.5.1 Đặc tả Use Case Đăng nhập hệ thống (`UC01`)

**Bảng 4.2: Đặc tả Use Case Đăng nhập hệ thống (`UC01`)**

| Thuộc tính                                                           | Nội dung mô tả chi tiết                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| :--------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Mã và Tên Use Case**                                        | `UC01` – Đăng nhập hệ thống (JWT Authentication)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| **Tác nhân chính**                                            | Sinh viên (`student`), Giảng viên (`lecturer`), Quản trị viên (`admin`)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| **Mô tả tóm tắt**                                            | Cho phép người dùng xác thực danh tính bằng địa chỉ Email và Mật khẩu để nhận mã thông báo JWT truy cập vào các chức năng tương ứng với vai trò của mình.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| **Điều kiện tiên quyết**                                    | Người dùng đã có tài khoản trong bảng `users` và trạng thái tài khoản đang hoạt động (`is_active = 1`).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| **Điều kiện sau (Post-condition)**                            | Máy chủ cấp phát chuỗi JWT hợp lệ, cập nhật thời điểm `last_login`, ghi nhận sự kiện vào `audit_logs` và trình duyệt lưu trữ phiên đăng nhập.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| **Luồng sự kiện chính (Basic Flow)**                         | 1. Người dùng truy cập trang `/login`, nhập `email` và `password`, sau đó nhấn nút **"Sign In"**.2. Giao diện kiểm tra định dạng hợp lệ của các trường và gửi yêu cầu `POST /api/v1/auth/login`.3. Máy chủ truy vấn bảng `users` theo địa chỉ `email` (không phân biệt hoa thường).4. Máy chủ kiểm tra cờ `is_active == 1` và sử dụng thư viện `bcrypt` để đối chiếu mật khẩu nhập vào với chuỗi băm `password_hash`.5. Máy chủ sinh mã thông báo JWT (`HS256`), cập nhật trường `last_login` trong bảng `users` và trả về đối tượng JSON chứa `access_token` cùng thông tin người dùng (`id`, `email`, `full_name`, `role`).6. Trình duyệt lưu Token vào `localStorage`, cập nhật trạng thái trong `AuthContext` và điều hướng người dùng tới trang chủ Dashboard (`/`). |
| **Luồng sự kiện rẽ nhánh / Ngoại lệ (Alternative Flows)** | - **4a. Email không tồn tại hoặc mật khẩu không khớp:** Máy chủ trả về mã lỗi `HTTP 401 Unauthorized` với thông điệp *"Invalid email or password"*. Giao diện hiển thị cảnh báo màu đỏ.- **4b. Tài khoản bị khóa (`is_active = 0`):** Máy chủ trả về mã lỗi `HTTP 403 Forbidden` với thông điệp *"Account has been locked by administrator"*.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |

```mermaid
sequenceDiagram
    autonumber
    actor User as Người dùng
    participant UI as LoginPage (React)
    participant API as Auth Endpoint (/api/v1/auth)
    participant DB as DocumentStore (SQLite)

    User->>UI: Nhập Email, Mật khẩu & Nhấn "Sign In"
    UI->>API: POST /api/v1/auth/login {email, password}
    API->>DB: get_user_by_email(email)
    DB-->>API: Bản ghi User (id, password_hash, role, is_active)
    alt Không tìm thấy User hoặc sai mật khẩu Bcrypt
        API-->>UI: HTTP 401 Unauthorized {"detail": "Invalid credentials"}
        UI-->>User: Hiển thị thông báo lỗi xác thực
    else Tài khoản bị khóa (is_active == 0)
        API-->>UI: HTTP 403 Forbidden {"detail": "Account is locked"}
        UI-->>User: Hiển thị cảnh báo tài khoản bị khóa
    else Xác thực hợp lệ
        API->>DB: update_last_login(user_id) & create_audit_log("USER_LOGIN")
        API->>API: Ký số JWT Token (HS256, payload: sub, role, exp)
        API-->>UI: HTTP 200 OK {access_token, user: {id, email, role, full_name}}
        UI->>UI: Lưu JWT vào localStorage & Cập nhật AuthContext
        UI-->>User: Điều hướng tới trang Dashboard (/)
    end
```

*Hình 4.9: Sơ đồ tuần tự (Sequence Diagram) cho Use Case Đăng nhập (`UC01`)*

```mermaid
flowchart TD
    Start(["Bắt đầu"]) --> Input["Người dùng nhập Email & Mật khẩu tại trang Login"]
    Input --> ValidateUI{"Kiểm tra dữ liệu<br/>rỗng tại Client?"}
    ValidateUI -- "Rỗng / Sai cú pháp" --> ShowUIErr["Hiển thị nhắc nhở nhập liệu"] --> Input
    ValidateUI -- "Đầy đủ" --> CallAPI["Gửi POST /api/v1/auth/login"]
    CallAPI --> QueryUser["Truy vấn bảng users theo email"]
    QueryUser --> CheckPass{"Tồn tại User VÀ<br/>khớp bcrypt.checkpw()?"}
    CheckPass -- "Sai" --> Ret401["Trả về HTTP 401 & Hiển thị lỗi đăng nhập"] --> EndFail(["Kết thúc"])
    CheckPass -- "Đúng" --> CheckActive{"Tài khoản đang hoạt động<br/>(is_active == 1)?"}
    CheckActive -- "Bị khóa (0)" --> Ret403["Trả về HTTP 403 & Báo tài khoản bị khóa"] --> EndFail
    CheckActive -- "Hoạt động (1)" --> GenJWT["Tạo JWT Token, cập nhật last_login & ghi Audit Log"]
    GenJWT --> SaveSession["Client lưu Token vào localStorage & Điều hướng tới Dashboard"]
    SaveSession --> EndOK(["Kết thúc thành công"])
```

*Hình 4.10: Sơ đồ hoạt động (Activity Diagram) cho Use Case Đăng nhập (`UC01`)*

---

### 4.5.2 Đặc tả Use Case Đăng ký tài khoản (`UC02`)

**Bảng 4.3: Đặc tả Use Case Đăng ký tài khoản (`UC02`)**

| Thuộc tính                                                           | Nội dung mô tả chi tiết                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| :--------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Mã và Tên Use Case**                                        | `UC02` – Đăng ký tài khoản người dùng mới                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| **Tác nhân chính**                                            | Khách chưa có tài khoản (Guest)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| **Mô tả tóm tắt**                                            | Cho phép sinh viên, học viên hoặc giảng viên tự đăng ký tài khoản mới để sử dụng các dịch vụ kiểm chứng trích dẫn của hệ thống.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| **Điều kiện tiên quyết**                                    | Địa chỉ Email đăng ký chưa từng tồn tại trong bảng `users`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| **Điều kiện sau (Post-condition)**                            | Bản ghi người dùng mới được khởi tạo trong bảng `users` với mật khẩu đã mã hóa Bcrypt, tự động cấp phát JWT để đăng nhập ngay sau khi đăng ký.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| **Luồng sự kiện chính (Basic Flow)**                         | 1. Người dùng truy cập trang `/register`, điền Họ và tên (`full_name`), Địa chỉ Email (`email`), Mật khẩu (`password`), Xác nhận mật khẩu và lựa chọn vai trò học thuật (`student` hoặc `lecturer`).2. Giao diện kiểm tra độ dài mật khẩu ($\ge 6$ ký tự) và sự trùng khớp giữa hai ô mật khẩu, sau đó gửi yêu cầu `POST /api/v1/auth/register`.3. Máy chủ kiểm tra tính duy nhất của `email` trong bảng `users`.4. Máy chủ băm mật khẩu bằng thuật toán `bcrypt.hashpw()`, sinh mã định danh `UUID` và thêm bản ghi mới vào bảng `users`.5. Máy chủ ghi nhật ký kiểm toán (`USER_REGISTER`), tạo chuỗi JWT và trả về phản hồi `HTTP 201 Created`.6. Trình duyệt tự động đăng nhập người dùng và chuyển hướng vào trang Dashboard. |
| **Luồng sự kiện rẽ nhánh / Ngoại lệ (Alternative Flows)** | - **3a. Email đã được sử dụng:** Máy chủ trả về mã lỗi `HTTP 400 Bad Request` với thông báo *"Email already registered"*. Người dùng được yêu cầu chọn email khác hoặc chuyển sang trang đăng nhập.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |

```mermaid
sequenceDiagram
    autonumber
    actor Guest as Khách (Guest)
    participant UI as RegisterPage (React)
    participant API as Auth Endpoint (/api/v1/auth)
    participant DB as DocumentStore (SQLite)

    Guest->>UI: Nhập Họ tên, Email, Mật khẩu, Vai trò & Nhấn "Create Account"
    UI->>UI: Kiểm tra khớp mật khẩu & độ dài tối thiểu
    UI->>API: POST /api/v1/auth/register {email, password, full_name, role}
    API->>DB: get_user_by_email(email)
    alt Email đã tồn tại trong CSDL
        DB-->>API: Trả về bản ghi User hiện có
        API-->>UI: HTTP 400 Bad Request {"detail": "Email already registered"}
        UI-->>Guest: Hiển thị thông báo Email đã tồn tại
    else Email hợp lệ (Chưa tồn tại)
        DB-->>API: None
        API->>API: Băm mật khẩu với bcrypt.hashpw(password, gensalt())
        API->>DB: create_user(id, email, password_hash, full_name, role)
        API->>DB: create_audit_log("USER_REGISTER")
        API->>API: Sinh mã thông báo JWT (HS256)
        API-->>UI: HTTP 201 Created {access_token, user}
        UI-->>Guest: Tự động đăng nhập & Chuyển tới trang Dashboard
    end
```

*Hình 4.11: Sơ đồ tuần tự (Sequence Diagram) cho Use Case Đăng ký tài khoản (`UC02`)*

```mermaid
flowchart TD
    Start(["Bắt đầu"]) --> FillForm["Nhập Họ tên, Email, Mật khẩu & Vai trò tại trang Register"]
    FillForm --> CheckClient{"Mật khẩu ≥ 6 ký tự<br/>VÀ khớp xác nhận?"}
    CheckClient -- "Không đạt" --> AlertUI["Hiển thị lỗi kiểm tra dữ liệu tại Form"] --> FillForm
    CheckClient -- "Đạt" --> PostReg["Gửi POST /api/v1/auth/register"]
    PostReg --> CheckDup{"Email đã tồn tại<br/>trong bảng users?"}
    CheckDup -- "Đã tồn tại" --> Ret400["Trả về HTTP 400 & Báo trùng Email"] --> EndErr(["Kết thúc"])
    CheckDup -- "Chưa tồn tại" --> HashPass["Mã hóa mật khẩu bằng Bcrypt & Sinh UUID"]
    HashPass --> InsertUser["Lưu bản ghi mới vào bảng users & Ghi Audit Log"]
    InsertUser --> IssueToken["Cấp phát JWT Token & Tự động đăng nhập vào hệ thống"]
    IssueToken --> EndSuccess(["Kết thúc thành công"])
```

*Hình 4.12: Sơ đồ hoạt động (Activity Diagram) cho Use Case Đăng ký tài khoản (`UC02`)*

---

### 4.5.3 Đặc tả Use Case Tải lên tài liệu PDF và theo dõi tiến trình SSE (`UC05`)

**Bảng 4.4: Đặc tả Use Case Tải lên tài liệu PDF và theo dõi tiến trình SSE (`UC05`)**

| Thuộc tính                                                           | Nội dung mô tả chi tiết                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| :--------------------------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Mã và Tên Use Case**                                        | `UC05` – Tải lên tài liệu PDF và theo dõi tiến trình kiểm chứng thời gian thực                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| **Tác nhân chính**                                            | Sinh viên (`student`), Giảng viên (`lecturer`), Quản trị viên (`admin`)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| **Mô tả tóm tắt**                                            | Đây là Use Case trung tâm của hệ thống: người dùng tải tệp bài báo/luận văn PDF lên máy chủ, khởi chạy tác vụ kiểm chứng 4 tầng bất đồng bộ và theo dõi trực tiếp tiến độ từng tầng qua luồng Server-Sent Events (SSE).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| **Điều kiện tiên quyết**                                    | Người dùng đã đăng nhập; tệp tải lên có định dạng `.pdf`, không bị khóa mật khẩu và có dung lượng $\le 20\text{ MB}$.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| **Điều kiện sau (Post-condition)**                            | Tệp PDF được phân tích hoàn tất qua 4 tầng; bản ghi tài liệu và báo cáo JSON chi tiết được lưu vào bảng `documents` và `reports`; người dùng được chuyển tới trang xem báo cáo.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| **Luồng sự kiện chính (Basic Flow)**                         | 1. Tại trang Dashboard, người dùng kéo thả tệp PDF vào vùng `FileUpload`, chọn chuẩn trích dẫn (`auto`, `ieee` hoặc `apa`) và nhấn **"Verify Citations"**.2. Giao diện gửi yêu cầu `POST /api/v1/upload` dưới dạng `multipart/form-data`.3. Máy chủ kiểm tra phần mở rộng tệp, lưu tệp vào thư mục tạm, tạo bản ghi trong bảng `documents` (`status = 'processing'`) và bảng `jobs` (`status = 'pending'`).4. Dịch vụ `JobManager` đưa hàm thực thi `DocumentPipelineService.process_pdf()` vào `ThreadPoolExecutor` và trả về ngay đối tượng JSON `{job_id, document_id}`.5. Giao diện mở hộp thoại `AnalysisProgressModal` và thiết lập kết nối SSE tới `GET /api/v1/jobs/{job_id}/stream`.6. Khi luồng Worker lần lượt đi qua Tầng 1 (Parser), Tầng 2 (Validator), Tầng 3 (Neuro-Semantic) và Tầng 4 (Decision Engine), trạng thái tiến độ (`progress: 10% -> 100%`) được đẩy liên tục qua luồng SSE về trình duyệt.7. Khi hoàn tất (`status = 'completed'`), máy chủ lưu báo cáo vào bảng `reports`, đóng luồng SSE và giao diện tự động mở báo cáo chi tiết. |
| **Luồng sự kiện rẽ nhánh / Ngoại lệ (Alternative Flows)** | - **3a. Tệp PDF bị hỏng hoặc chỉ chứa ảnh quét không có lớp văn bản:** Tầng 1 phát hiện văn bản rỗng, cập nhật trạng thái Job thành `failed` kèm thông báo lỗi rõ ràng và gửi sự kiện kết thúc qua SSE.- **6a. Người dùng nhấn nút Hủy trong khi đang chạy:** Giao diện gọi API hủy tác vụ, đóng kết nối SSE và quay về màn hình tải tệp.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |

```mermaid
sequenceDiagram
    autonumber
    actor User as Người dùng
    participant UI as FileUpload & ProgressModal
    participant UploadAPI as Upload Endpoint (/api/v1/upload)
    participant JobMgr as JobManager & SSE (/api/v1/jobs)
    participant Pipeline as DocumentPipelineService (4 Tiers)
    participant DB as DocumentStore (SQLite)

    User->>UI: Chọn tệp PDF, chọn chuẩn trích dẫn & Nhấn "Verify"
    UI->>UploadAPI: POST /api/v1/upload (Multipart file + style)
    UploadAPI->>DB: save_document(doc_id, status="processing")
    UploadAPI->>JobMgr: create_job(doc_id, user_id)
    JobMgr->>DB: insert_job(job_id, status="pending", progress=0)
    JobMgr->>Pipeline: Submit bất đồng bộ vào ThreadPoolExecutor
    UploadAPI-->>UI: HTTP 200 OK {job_id, document_id}

    UI->>JobMgr: GET /api/v1/jobs/{job_id}/stream (SSE Connection)
    activate JobMgr
    Pipeline->>JobMgr: update_progress(20%, "Tier 1: Parsing PDF & Regex")
    JobMgr-->>UI: SSE data: {"progress": 20, "stage": "tier1"}
    Pipeline->>JobMgr: update_progress(55%, "Tier 2: Validating Metadata APIs")
    JobMgr-->>UI: SSE data: {"progress": 55, "stage": "tier2"}
    Pipeline->>JobMgr: update_progress(85%, "Tier 3: Running SBERT & NLI")
    JobMgr-->>UI: SSE data: {"progress": 85, "stage": "tier3"}
    Pipeline->>DB: save_report(doc_id, overall_score, report_json)
    Pipeline->>JobMgr: complete_job(100%, "Completed")
    JobMgr-->>UI: SSE data: {"status": "completed", "progress": 100, "doc_id": doc_id}
    deactivate JobMgr
    UI-->>User: Đóng Modal & Hiển thị Báo cáo Kiểm định Chi tiết
```

*Hình 4.13: Sơ đồ tuần tự (Sequence Diagram) cho Use Case Tải lên tài liệu PDF và theo dõi tiến trình SSE (`UC05`)*

```mermaid
flowchart TD
    Start(["Bắt đầu"]) --> SelectFile["Người dùng chọn tệp PDF & Chuẩn trích dẫn (Auto/IEEE/APA)"]
    SelectFile --> UploadReq["Gửi POST /api/v1/upload lên Máy chủ"]
    UploadReq --> InitJob["Lưu tệp, tạo bản ghi Document & Job (pending)"]
    InitJob --> StartWorker["Kích hoạt luồng nền 4-Tier Pipeline & Trả về job_id"]
    StartWorker --> ConnectSSE["Mở hộp thoại tiến trình & Kết nối luồng SSE (/jobs/{id}/stream)"]
    ConnectSSE --> ExecT1["Thực thi Tầng 1 (PyMuPDF & Regex) -> Phát SSE 20%"]
    ExecT1 --> CheckText{"Bóc tách được<br/>văn bản hợp lệ?"}
    CheckText -- "Lỗi / File rỗng" --> EmitFail["Cập nhật Job 'failed' & Phát sự kiện lỗi qua SSE"] --> EndErr(["Kết thúc"])
    CheckText -- "Hợp lệ" --> ExecT2["Thực thi Tầng 2 (CrossRef/S2/OpenAlex) -> Phát SSE 55%"]
    ExecT2 --> ExecT3["Thực thi Tầng 3 (Dual SBERT & NLI) -> Phát SSE 85%"]
    ExecT3 --> ExecT4["Thực thi Tầng 4 (8 Rules & ScoreCalculator) -> Lưu vào bảng reports"]
    ExecT4 --> EmitDone["Cập nhật Job 'completed' (100%) & Đóng luồng SSE"]
    EmitDone --> ShowReport["Giao diện tự động mở trang Báo cáo Kiểm định"]
    ShowReport --> EndOK(["Kết thúc thành công"])
```

*Hình 4.14: Sơ đồ hoạt động (Activity Diagram) cho Use Case Tải lên tài liệu PDF và theo dõi tiến trình SSE (`UC05`)*

---

### 4.5.4 Đặc tả Use Case Xem báo cáo chi tiết và chuỗi lý luận XAI (`UC07`)

**Bảng 4.5: Đặc tả Use Case Xem báo cáo chi tiết và chuỗi lý luận XAI (`UC07`)**

| Thuộc tính                                                           | Nội dung mô tả chi tiết                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| :--------------------------------------------------------------------- | :-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Mã và Tên Use Case**                                        | `UC07` – Xem báo cáo kiểm định chi tiết và chuỗi lý luận giải thích XAI                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| **Tác nhân chính**                                            | Sinh viên (`student`), Giảng viên (`lecturer`), Quản trị viên (`admin`)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| **Mô tả tóm tắt**                                            | Hiển thị toàn bộ kết quả đánh giá độ tin cậy của một tài liệu, bao gồm vòng tròn Điểm Liêm chính Học thuật, thống kê số lượng trích dẫn theo 4 nhóm trạng thái và ngăn kéo giải thích chi tiết từng trích dẫn (XAI Drawer).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| **Điều kiện tiên quyết**                                    | Tài liệu đã hoàn tất quá trình phân tích (`status = 'completed'`) và người dùng có quyền truy cập tài liệu đó (chủ sở hữu hoặc Admin).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| **Điều kiện sau (Post-condition)**                            | Người dùng nắm bắt đầy đủ nguyên nhân vì sao một trích dẫn được xác thực hoặc bị gắn cờ cảnh báo, cùng bằng chứng đối sánh câu cụ thể.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| **Luồng sự kiện chính (Basic Flow)**                         | 1. Người dùng chọn một tài liệu từ danh sách hoặc được chuyển hướng tự động sau khi tải tệp.2. Giao diện gửi yêu cầu `GET /api/v1/reports/{doc_id}`.3. Máy chủ kiểm tra quyền sở hữu tài liệu, truy vấn cột `report_json` từ bảng `reports` và kết hợp thêm thông tin ghi đè (nếu có) từ bảng `citation_overrides`.4. Giao diện kết xuất vòng tròn điểm số `IntegrityRing`, 4 thẻ chỉ số (`Verified`, `Suspicious`, `Hallucinated`, `Unverifiable`) và bảng danh sách trích dẫn `CitationsTable`.5. Người dùng nhấp vào một dòng trích dẫn bất kỳ trong bảng.6. Ngăn kéo trượt `CitationDetailDrawer` mở ra ở cạnh phải màn hình, hiển thị: (a) Văn cảnh câu trích dẫn trong bài; (b) Siêu dữ liệu thu thập từ CrossRef/Semantic Scholar/OpenAlex; (c) Thanh điểm tương đồng ngữ nghĩa SBERT và nhãn NLI; (d) Câu bằng chứng khớp nhất trong Abstract gốc; và (e) Chuỗi các bước suy diễn của luật biểu tượng (`RULE_01`..`RULE_07`). |
| **Luồng sự kiện rẽ nhánh / Ngoại lệ (Alternative Flows)** | - **3a. Không tìm thấy báo cáo hoặc người dùng không có quyền xem:** Máy chủ trả về mã lỗi `HTTP 404 Not Found` hoặc `HTTP 403 Forbidden`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |

```mermaid
sequenceDiagram
    autonumber
    actor User as Người dùng
    participant UI as AnalysisReport & XAIDrawer
    participant API as Reports Endpoint (/api/v1/reports)
    participant DB as DocumentStore (SQLite)

    User->>UI: Chọn xem báo cáo của tài liệu (doc_id)
    UI->>API: GET /api/v1/reports/{doc_id}
    API->>DB: get_report(doc_id) & get_document_overrides(doc_id)
    alt Không tồn tại hoặc không có quyền sở hữu
        DB-->>API: None / Forbidden
        API-->>UI: HTTP 404 / 403 Error
        UI-->>User: Hiển thị thông báo không tìm thấy báo cáo
    else Hợp lệ
        DB-->>API: Dữ liệu VerificationReport JSON + Overrides
        API-->>UI: HTTP 200 OK (Full Report Payload)
        UI-->>User: Hiển thị IntegrityRing, Thẻ thống kê & Bảng CitationsTable
        User->>UI: Nhấp vào một mục trích dẫn cần kiểm tra sâu
        UI->>UI: Mở ngăn kéo CitationDetailDrawer (XAI)
        UI-->>User: Hiển thị Câu Claim, Abstract gốc, Điểm SBERT/NLI & Chuỗi luật suy diễn
    end
```

*Hình 4.15: Sơ đồ tuần tự (Sequence Diagram) cho Use Case Xem báo cáo chi tiết và chuỗi lý luận XAI (`UC07`)*

```mermaid
flowchart TD
    Start(["Bắt đầu"]) --> ReqReport["Người dùng mở báo cáo kiểm định (GET /api/v1/reports/{doc_id})"]
    ReqReport --> AuthCheck{"Tài liệu tồn tại VÀ<br/>Người dùng có quyền xem?"}
    AuthCheck -- "Không" --> Show404["Hiển thị thông báo lỗi 404 / 403"] --> EndErr(["Kết thúc"])
    AuthCheck -- "Có" --> RenderMain["Hiển thị Điểm tổng thể (IntegrityRing),<br/>4 Thẻ thống kê trạng thái & Bảng trích dẫn"]
    RenderMain --> ClickRow["Người dùng nhấp chọn một dòng trích dẫn trong bảng"]
    ClickRow --> OpenDrawer["Mở ngăn kéo trượt CitationDetailDrawer ở bên phải"]
    OpenDrawer --> ShowEvidence["Hiển thị đối sánh trực quan:<br/>1. Câu Claim trong bài vs. Câu khớp nhất trong Abstract<br/>2. Điểm Fuzzy Match, Cosine Similarity & Xác suất NLI<br/>3. Mã luật kích hoạt (RULE_01..07) & Khuyến nghị sửa lỗi"]
    ShowEvidence --> EndOK(["Kết thúc"])
```

*Hình 4.16: Sơ đồ hoạt động (Activity Diagram) cho Use Case Xem báo cáo chi tiết và chuỗi lý luận XAI (`UC07`)*

---

### 4.5.5 Đặc tả Use Case Lọc và tìm kiếm trích dẫn theo trạng thái (`UC08`)

**Bảng 4.6: Đặc tả Use Case Lọc và tìm kiếm trích dẫn theo trạng thái (`UC08`)**

| Thuộc tính                                                           | Nội dung mô tả chi tiết                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| :--------------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Mã và Tên Use Case**                                        | `UC08` – Lọc và tìm kiếm trích dẫn theo trạng thái và từ khóa                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| **Tác nhân chính**                                            | Sinh viên (`student`), Giảng viên (`lecturer`), Quản trị viên (`admin`)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| **Mô tả tóm tắt**                                            | Giúp người dùng nhanh chóng cô lập các trích dẫn có vấn đề (`HALLUCINATED`, `SUSPICIOUS`) hoặc tìm kiếm một trích dẫn cụ thể theo tên tác giả, tiêu đề, mã DOI hoặc số thứ tự `[n]` trong các tài liệu dài.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| **Điều kiện tiên quyết**                                    | Người dùng đang ở màn hình xem báo cáo chi tiết (`AnalysisReport`).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| **Điều kiện sau (Post-condition)**                            | Bảng danh sách trích dẫn (`CitationsTable`) được cập nhật tức thì trên giao diện mà không cần tải lại trang.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| **Luồng sự kiện chính (Basic Flow)**                         | 1. Người dùng nhấp vào một trong các thẻ lọc trạng thái (`All`, `Verified`, `Suspicious`, `Hallucinated`, `Unverifiable`) hoặc nhập từ khóa vào ô tìm kiếm.2. Thành phần `CitationsTable` kích hoạt hook `useMemo` để lọc mảng trích dẫn hiện có trong bộ nhớ theo điều kiện kết hợp: khớp nhãn trạng thái VÀ chứa chuỗi tìm kiếm (trong tên tác giả, tiêu đề bài báo, năm xuất bản, văn cảnh câu trích dẫn hoặc mã luật).3. Người dùng có thể chọn thêm tiêu chí sắp xếp (Sắp xếp theo số thứ tự xuất hiện, theo mức độ nghiêm trọng của lỗi hoặc theo điểm tương đồng ngữ nghĩa tăng/giảm dần).4. Giao diện kết xuất lại danh sách các dòng thỏa mãn điều kiện kèm số lượng kết quả tìm thấy. |
| **Luồng sự kiện rẽ nhánh / Ngoại lệ (Alternative Flows)** | - **4a. Không có trích dẫn nào khớp với bộ lọc:** Bảng hiển thị trạng thái trống (Empty State) với nút **"Clear Filters"** để đặt lại bộ lọc về mặc định.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |

```mermaid
sequenceDiagram
    autonumber
    actor User as Người dùng
    participant FilterBar as Thanh công cụ Lọc & Tìm kiếm
    participant TableState as CitationsTable State (useMemo)
    participant DOM as Bảng kết quả hiển thị

    User->>FilterBar: Chọn tab trạng thái (VD: "HALLUCINATED") & Nhập từ khóa
    FilterBar->>TableState: Cập nhật state (selectedStatus, searchQuery, sortBy)
    TableState->>TableState: Thực thi hàm lọc đa điều kiện & Sắp xếp trong bộ nhớ
    alt Có trích dẫn thỏa mãn điều kiện
        TableState-->>DOM: Trả về mảng trích dẫn đã lọc
        DOM-->>User: Cập nhật tức thì danh sách dòng & Hiển thị tổng số kết quả
    else Không có kết quả khớp
        TableState-->>DOM: Trả về mảng rỗng []
        DOM-->>User: Hiển thị thông báo "No matching citations" & Nút "Clear Filters"
    end
```

*Hình 4.17: Sơ đồ tuần tự (Sequence Diagram) cho Use Case Lọc và tìm kiếm trích dẫn theo trạng thái (`UC08`)*

```mermaid
flowchart TD
    Start(["Bắt đầu tại trang Báo cáo"]) --> UserInput["Người dùng chọn Tab trạng thái hoặc nhập Từ khóa tìm kiếm"]
    UserInput --> ApplyFilter["Áp dụng bộ lọc kết hợp trong useMemo:<br/>1. Khớp final_status<br/>2. Khớp từ khóa (Title / Author / Claim / DOI)<br/>3. Sắp xếp theo tiêu chí đã chọn"]
    ApplyFilter --> CheckEmpty{"Số lượng kết quả<br/>sau khi lọc > 0?"}
    CheckEmpty -- "Có kết quả" --> RenderRows["Hiển thị danh sách các trích dẫn thỏa mãn"] --> EndOK(["Kết thúc"])
    CheckEmpty -- "Bằng 0" --> ShowEmpty["Hiển thị màn hình Empty State & Nút 'Reset Filters'"] --> EndOK
```

*Hình 4.18: Sơ đồ hoạt động (Activity Diagram) cho Use Case Lọc và tìm kiếm trích dẫn theo trạng thái (`UC08`)*

---

### 4.5.6 Đặc tả Use Case Xuất báo cáo kiểm định ra tệp PDF (`UC09`)

**Bảng 4.7: Đặc tả Use Case Xuất báo cáo kiểm định ra tệp PDF (`UC09`)**

| Thuộc tính                                                           | Nội dung mô tả chi tiết                                                                                                                                                                                                                                                                                                  |
| :--------------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Mã và Tên Use Case**                                        | `UC09` – Xuất báo cáo kiểm định ra tệp PDF hỗ trợ tiếng Việt Unicode                                                                                                                                                                                                                                           |
| **Tác nhân chính**                                            | Sinh viên (`student`), Giảng viên (`lecturer`), Quản trị viên (`admin`)                                                                                                                                                                                                                                          |
| **Mô tả tóm tắt**                                            | Cho phép người dùng kết xuất và tải xuống tệp báo cáo kiểm định định dạng PDF chuyên nghiệp ở hai chế độ: **Bản tóm tắt (`summary`)** dành cho trang bìa nhận xét hoặc **Bản chi tiết đầy đủ (`full`)** chứa toàn bộ bằng chứng ngữ nghĩa và giải thích XAI. |
| **Điều kiện tiên quyết**                                    | Báo cáo kiểm định của tài liệu đã tồn tại trong cơ sở dữ liệu.                                                                                                                                                                                                                                               |
| **Điều kiện sau (Post-condition)**                            | Trình duyệt tải xuống tệp PDF (`VeriCite_Report_<doc_id>.pdf`) hiển thị chuẩn xác tiếng Việt và các bảng biểu thống kê.                                                                                                                                                                                   |
| **Luồng sự kiện chính (Basic Flow)**                         | 1. Trên thanh công cụ của trang Báo cáo, người dùng nhấn nút **"Export PDF"** và chọn chế độ kết xuất (`Summary Report` hoặc `Full Detailed Report`).2. Giao diện gửi yêu cầu `GET /api/v1/reports/{doc_id}/export-pdf?mode={summary                                                        |
| **Luồng sự kiện rẽ nhánh / Ngoại lệ (Alternative Flows)** | - **4a. Lỗi trong quá trình kết xuất tệp PDF:** Máy chủ ghi log lỗi và trả về mã `HTTP 500 Internal Server Error`, giao diện hiển thị thông báo không thể xuất tệp.                                                                                                                            |

```mermaid
sequenceDiagram
    autonumber
    actor User as Người dùng
    participant UI as AnalysisReport (React)
    participant API as Reports Endpoint (/api/v1/reports)
    participant PDFGen as PDFReportGenerator (DejaVuSans Unicode)
    participant DB as DocumentStore (SQLite)

    User->>UI: Nhấn "Export PDF" & Chọn chế độ (Summary / Full)
    UI->>API: GET /api/v1/reports/{doc_id}/export-pdf?mode=full
    API->>DB: get_report(doc_id)
    DB-->>API: Dữ liệu VerificationReport JSON
    API->>PDFGen: generate_report_pdf(report_data, mode="full")
    PDFGen->>PDFGen: Nạp font DejaVuSans.ttf, dựng bảng điểm, thống kê & chi tiết XAI
    PDFGen-->>API: Luồng byte PDF (BytesIO Buffer)
    API-->>UI: HTTP 200 OK (Content-Type: application/pdf)
    UI->>UI: Tạo Object URL tạm thời & Kích hoạt thẻ <a download>
    UI-->>User: Tải tệp VeriCite_Report_{doc_id}.pdf về máy
```

*Hình 4.19: Sơ đồ tuần tự (Sequence Diagram) cho Use Case Xuất báo cáo kiểm định ra tệp PDF (`UC09`)*

```mermaid
flowchart TD
    Start(["Bắt đầu"]) --> ChooseMode["Người dùng nhấn 'Export PDF' & Chọn chế độ (Summary / Full)"]
    ChooseMode --> RequestPDF["Gửi GET /api/v1/reports/{doc_id}/export-pdf?mode=..."]
    RequestPDF --> FetchData["Máy chủ truy vấn dữ liệu báo cáo từ bảng reports"]
    FetchData --> InitFont["Khởi tạo trình tạo PDF với bộ font Unicode DejaVuSans.ttf"]
    InitFont --> CheckMode{"Chế độ kết xuất<br/>là gì?"}
    CheckMode -- "mode = 'summary'" --> BuildSum["Dựng trang Tổng quan điểm số, Thống kê 4 nhóm<br/>& Danh sách rút gọn các trích dẫn lỗi"]
    CheckMode -- "mode = 'full'" --> BuildFull["Dựng báo cáo đầy đủ gồm Tổng quan + Toàn bộ câu Claim,<br/>Siêu dữ liệu API, Điểm SBERT/NLI & Chuỗi giải thích XAI"]
    BuildSum & BuildFull --> StreamBytes["Xuất luồng byte application/pdf về Trình duyệt"]
    StreamBytes --> DownloadFile["Trình duyệt tự động lưu tệp PDF về máy người dùng"]
    DownloadFile --> EndOK(["Kết thúc thành công"])
```

*Hình 4.20: Sơ đồ hoạt động (Activity Diagram) cho Use Case Xuất báo cáo kiểm định ra tệp PDF (`UC09`)*

---

### 4.5.7 Đặc tả Use Case Quản lý người dùng và phân quyền RBAC (`UC14`)

**Bảng 4.8: Đặc tả Use Case Quản lý người dùng và phân quyền RBAC (`UC14`)**

| Thuộc tính                                                           | Nội dung mô tả chi tiết                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| :--------------------------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Mã và Tên Use Case**                                        | `UC14` – Quản lý danh sách người dùng và phân quyền vai trò (RBAC)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| **Tác nhân chính**                                            | Quản trị viên hệ thống (`System Admin`)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| **Mô tả tóm tắt**                                            | Cho phép Admin tra cứu danh sách toàn bộ tài khoản trên hệ thống, xem thống kê hoạt động của từng người dùng và thay đổi vai trò (`student`, `lecturer`, `admin`) hoặc khóa/mở khóa tài khoản.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| **Điều kiện tiên quyết**                                    | Tác nhân đã đăng nhập với mã thông báo JWT có trường `role == "admin"`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| **Điều kiện sau (Post-condition)**                            | Vai trò hoặc trạng thái hoạt động của người dùng mục tiêu được cập nhật trong bảng `users`, đồng thời hành động được ghi vết vào bảng `audit_logs`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| **Luồng sự kiện chính (Basic Flow)**                         | 1. Admin truy cập phân hệ **User Management** (`/admin/users`). Giao diện gọi `GET /api/v1/admin/users` với các tham số lọc (`role`, `is_active`, `search`, `page`).2. Máy chủ truy vấn bảng `users` kết hợp đếm số tài liệu và điểm trung bình từ bảng `documents`, trả về danh sách phân trang.3. Admin chọn một người dùng và thay đổi vai trò trong hộp chọn (ví dụ: nâng quyền từ `student` lên `lecturer` hoặc `admin`).4. Giao diện gửi yêu cầu `PATCH /api/v1/admin/users/{user_id}/role` kèm `{ "role": "lecturer" }`.5. Máy chủ kiểm tra quy tắc an toàn: đảm bảo hệ thống luôn còn ít nhất 1 tài khoản `admin` đang hoạt động.6. Máy chủ cập nhật cột `role` trong bảng `users`, ghi bản ghi `USER_ROLE_CHANGE` vào bảng `audit_logs` và trả về kết quả thành công. |
| **Luồng sự kiện rẽ nhánh / Ngoại lệ (Alternative Flows)** | - **5a. Admin cố gắng tự hạ quyền chính mình khi đang là Admin duy nhất:** Máy chủ từ chối với mã lỗi `HTTP 400 Bad Request` (*"Cannot demote the last active administrator"*).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |

```mermaid
sequenceDiagram
    autonumber
    actor Admin as Quản trị viên (Admin)
    participant UI as AdminUsers Page (React)
    participant API as Admin Endpoint (/api/v1/admin)
    participant DB as DocumentStore (SQLite)

    Admin->>UI: Truy cập trang Quản lý Người dùng & Lọc danh sách
    UI->>API: GET /api/v1/admin/users?page=1&limit=20
    API->>DB: list_users_with_stats(filters)
    DB-->>API: Danh sách Users kèm doc_count, avg_score
    API-->>UI: HTTP 200 OK {items, total}
    Admin->>UI: Chọn thay đổi vai trò của User (VD: student -> lecturer)
    UI->>API: PATCH /api/v1/admin/users/{user_id}/role {"role": "lecturer"}
    API->>DB: count_active_admins()
    alt Tự hạ quyền của Admin cuối cùng trong hệ thống
        API-->>UI: HTTP 400 Bad Request {"detail": "Cannot remove last admin"}
        UI-->>Admin: Hiển thị cảnh báo bảo vệ tài khoản Admin cuối cùng
    else Hợp lệ
        API->>DB: update_user_role(user_id, new_role)
        API->>DB: create_audit_log(admin_id, "USER_ROLE_CHANGE", target=user_id)
        API-->>UI: HTTP 200 OK (Updated User)
        UI-->>Admin: Cập nhật huy hiệu vai trò mới trên bảng
    end
```

*Hình 4.21: Sơ đồ tuần tự (Sequence Diagram) cho Use Case Quản lý người dùng và phân quyền RBAC (`UC14`)*

```mermaid
flowchart TD
    Start(["Bắt đầu"]) --> LoadUsers["Admin mở trang Quản lý Người dùng (GET /api/v1/admin/users)"]
    LoadUsers --> SelectAction["Admin chọn thay đổi Role hoặc trạng thái Active/Lock của một User"]
    SelectAction --> SendPatch["Gửi PATCH /api/v1/admin/users/{id}/role (hoặc /status)"]
    SendPatch --> CheckLastAdmin{"Đang hạ quyền hoặc khóa<br/>Admin hoạt động cuối cùng?"}
    CheckLastAdmin -- "Đúng" --> Block400["Trả về HTTP 400 & Chặn thao tác để bảo vệ hệ thống"] --> EndFail(["Kết thúc"])
    CheckLastAdmin -- "Sai" --> UpdateDB["Cập nhật bảng users trong documents.db"]
    UpdateDB --> LogAudit["Ghi nhận hành động vào bảng audit_logs"]
    LogAudit --> RefreshUI["Cập nhật giao diện danh sách người dùng"]
    RefreshUI --> EndOK(["Kết thúc thành công"])
```

*Hình 4.22: Sơ đồ hoạt động (Activity Diagram) cho Use Case Quản lý người dùng và phân quyền RBAC (`UC14`)*

---

### 4.5.8 Đặc tả Use Case Xóa người dùng và chuyển giao quyền sở hữu tài liệu (`UC16`)

**Bảng 4.9: Đặc tả Use Case Xóa người dùng và chuyển giao quyền sở hữu tài liệu (`UC16`)**

| Thuộc tính                                                           | Nội dung mô tả chi tiết                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| :--------------------------------------------------------------------- | :-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Mã và Tên Use Case**                                        | `UC16` – Xóa người dùng và chuyển giao quyền sở hữu tài liệu                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| **Tác nhân chính**                                            | Quản trị viên hệ thống (`System Admin`)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| **Mô tả tóm tắt**                                            | Cho phép Admin xóa một tài khoản người dùng khỏi hệ thống nhưng vẫn bảo toàn kho dữ liệu báo cáo học thuật bằng tùy chọn chuyển giao quyền sở hữu tài liệu (`transfer_to`) sang tài khoản quản trị hoặc xóa toàn bộ.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| **Điều kiện tiên quyết**                                    | Tài khoản bị xóa không phải là chính tài khoản Admin đang đăng nhập.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| **Điều kiện sau (Post-condition)**                            | Bản ghi người dùng bị xóa khỏi bảng `users`; các tài liệu liên quan được chuyển sang chủ sở hữu mới hoặc được dọn dẹp sạch sẽ; sự kiện được lưu vào `audit_logs`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| **Luồng sự kiện chính (Basic Flow)**                         | 1. Tại bảng danh sách người dùng, Admin nhấn biểu tượng **Xóa (Delete)** trên dòng của một người dùng.2. Hộp thoại xác nhận hiển thị số lượng tài liệu mà người dùng đó đang sở hữu và cung cấp 2 tùy chọn: (a) Chuyển quyền sở hữu tài liệu cho Admin (`transfer_to = admin_id`); hoặc (b) Xóa vĩnh viễn cả tài liệu.3. Admin chọn phương án chuyển giao và xác nhận.4. Giao diện gửi yêu cầu `DELETE /api/v1/admin/users/{user_id}?transfer_to={admin_id}`.5. Máy chủ thực hiện giao dịch cơ sở dữ liệu: cập nhật cột `user_id = transfer_to` cho toàn bộ bản ghi trong bảng `documents` thuộc về người dùng đó, sau đó xóa bản ghi trong bảng `users`.6. Máy chủ ghi nhật ký `USER_DELETE` vào bảng `audit_logs` và trả về thông báo hoàn tất. |
| **Luồng sự kiện rẽ nhánh / Ngoại lệ (Alternative Flows)** | - **4a. Admin cố gắng tự xóa tài khoản đang đăng nhập của chính mình:** Máy chủ trả về `HTTP 400 Bad Request` (*"Cannot delete your own account"*).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |

```mermaid
sequenceDiagram
    autonumber
    actor Admin as Quản trị viên (Admin)
    participant UI as AdminUsers Modal (React)
    participant API as Admin Endpoint (/api/v1/admin)
    participant DB as DocumentStore (SQLite)

    Admin->>UI: Nhấn nút Xóa người dùng & Chọn "Transfer documents to Admin"
    UI->>API: DELETE /api/v1/admin/users/{user_id}?transfer_to={admin_id}
    alt user_id trùng với admin_id đang đăng nhập
        API-->>UI: HTTP 400 Bad Request {"detail": "Cannot self-delete"}
        UI-->>Admin: Hiển thị lỗi không thể tự xóa chính mình
    else Hợp lệ
        API->>DB: transfer_user_documents(from_user=user_id, to_user=admin_id)
        DB-->>API: Số lượng tài liệu đã chuyển giao
        API->>DB: delete_user(user_id)
        API->>DB: create_audit_log(admin_id, "USER_DELETE", details)
        API-->>UI: HTTP 200 OK {"deleted": true, "transferred_docs": count}
        UI-->>Admin: Đóng hộp thoại & Loại bỏ dòng người dùng khỏi bảng
    end
```

*Hình 4.23: Sơ đồ tuần tự (Sequence Diagram) cho Use Case Xóa người dùng và chuyển giao quyền sở hữu (`UC16`)*

```mermaid
flowchart TD
    Start(["Bắt đầu"]) --> ClickDel["Admin chọn Xóa một tài khoản người dùng"]
    ClickDel --> OpenModal["Hiển thị hộp thoại xác nhận & Tùy chọn xử lý tài liệu"]
    OpenModal --> CheckSelf{"Tài khoản bị xóa có phải<br/>chính Admin đang đăng nhập?"}
    CheckSelf -- "Đúng" --> BlockSelf["Chặn thao tác (HTTP 400 Cannot self-delete)"] --> EndErr(["Kết thúc"])
    CheckSelf -- "Sai" --> CheckTransfer{"Có chọn chuyển quyền<br/>sở hữu tài liệu (transfer_to)?"}
    CheckTransfer -- "Có chuyển giao" --> ReassignDocs["Cập nhật documents.user_id = transfer_to_id"]
    CheckTransfer -- "Không (Xóa hết)" --> DeleteDocs["Xóa các bản ghi reports và documents của User đó"]
    ReassignDocs & DeleteDocs --> DeleteUserRow["Xóa bản ghi người dùng khỏi bảng users"]
    DeleteUserRow --> WriteLog["Ghi nhật ký USER_DELETE vào bảng audit_logs"]
    WriteLog --> EndOK(["Kết thúc thành công"])
```

*Hình 4.24: Sơ đồ hoạt động (Activity Diagram) cho Use Case Xóa người dùng và chuyển giao quyền sở hữu (`UC16`)*

---

### 4.5.9 Đặc tả Use Case Quản lý tài liệu và xóa hàng loạt (`UC17`)

**Bảng 4.10: Đặc tả Use Case Quản lý tài liệu và xóa hàng loạt (`UC17`)**

| Thuộc tính                                                           | Nội dung mô tả chi tiết                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| :--------------------------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Mã và Tên Use Case**                                        | `UC17` – Quản lý toàn bộ tài liệu hệ thống và xóa hàng loạt (Bulk Delete)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| **Tác nhân chính**                                            | Quản trị viên hệ thống (`System Admin`)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| **Mô tả tóm tắt**                                            | Cung cấp quyền kiểm soát tập trung đối với toàn bộ tài liệu PDF đã được tải lên hệ thống bởi mọi người dùng, hỗ trợ lọc theo khoảng điểm số, trạng thái xử lý, ngày tải lên và thực hiện xóa hàng loạt.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| **Điều kiện tiên quyết**                                    | Quản trị viên đã đăng nhập vào phân hệ **Document Management** (`/admin/documents`).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| **Điều kiện sau (Post-condition)**                            | Các tài liệu được chọn cùng báo cáo JSON và bản ghi ghi đè liên quan bị xóa khỏi cơ sở dữ liệu; nhật ký kiểm toán được cập nhật.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| **Luồng sự kiện chính (Basic Flow)**                         | 1. Admin truy cập `/admin/documents`, hệ thống gọi `GET /api/v1/admin/documents` để hiển thị danh sách toàn bộ tài liệu kèm thông tin người tải lên, điểm số, số lượng trích dẫn lỗi và thời gian xử lý.2. Admin tích chọn hộp kiểm (Checkbox) tại nhiều tài liệu cần dọn dẹp (ví dụ: các tài liệu thử nghiệm hoặc bị lỗi định dạng) và nhấn nút **"Bulk Delete (N)"**.3. Sau khi xác nhận, giao diện gửi yêu cầu `POST /api/v1/admin/documents/bulk-delete` với thân JSON `{ "doc_ids": ["id1", "id2", ...] }`.4. Máy chủ xóa tuần tự các bản ghi tương ứng trong bảng `citation_overrides`, `reports`, `jobs` và `documents`.5. Máy chủ ghi nhận sự kiện `DOCUMENT_BULK_DELETE` vào bảng `audit_logs` và trả về số lượng tài liệu đã xóa thành công. |
| **Luồng sự kiện rẽ nhánh / Ngoại lệ (Alternative Flows)** | - **3a. Danh sách `doc_ids` rỗng:** Máy chủ trả về `HTTP 400 Bad Request`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |

```mermaid
sequenceDiagram
    autonumber
    actor Admin as Quản trị viên (Admin)
    participant UI as AdminDocuments Page (React)
    participant API as Admin Endpoint (/api/v1/admin)
    participant DB as DocumentStore (SQLite)

    Admin->>UI: Lọc danh sách tài liệu toàn hệ thống & Chọn nhiều dòng
    Admin->>UI: Nhấn nút "Bulk Delete" & Xác nhận xóa
    UI->>API: POST /api/v1/admin/documents/bulk-delete {"doc_ids": [...]}
    API->>DB: delete_documents_bulk(doc_ids)
    DB->>DB: Xóa liên hoàn trong citation_overrides, reports, jobs, documents
    DB-->>API: Số lượng bản ghi đã xóa (deleted_count)
    API->>DB: create_audit_log(admin_id, "DOCUMENT_BULK_DELETE", details)
    API-->>UI: HTTP 200 OK {"deleted_count": N}
    UI-->>Admin: Làm mới bảng tài liệu & Hiển thị thông báo thành công
```

*Hình 4.25: Sơ đồ tuần tự (Sequence Diagram) cho Use Case Quản lý tài liệu và xóa hàng loạt (`UC17`)*

```mermaid
flowchart TD
    Start(["Bắt đầu"]) --> ViewAll["Admin mở trang Quản lý Tài liệu Toàn hệ thống"]
    ViewAll --> FilterDocs["Lọc tài liệu theo Người dùng / Trạng thái / Khoảng điểm số"]
    FilterDocs --> SelectMulti["Tích chọn các tài liệu cần xóa & Nhấn 'Bulk Delete'"]
    SelectMulti --> Confirm{"Xác nhận xóa vĩnh viễn<br/>N tài liệu đã chọn?"}
    Confirm -- "Hủy bỏ" --> ViewAll
    Confirm -- "Đồng ý" --> CallBulk["Gửi POST /api/v1/admin/documents/bulk-delete"]
    CallBulk --> CascadeDel["Xóa dữ liệu liên kết trong citation_overrides, reports, jobs & documents"]
    CascadeDel --> AuditBulk["Ghi bản ghi DOCUMENT_BULK_DELETE vào audit_logs"]
    AuditBulk --> RefreshTable["Cập nhật lại bảng danh sách & Thống kê"]
    RefreshTable --> EndOK(["Kết thúc thành công"])
```

*Hình 4.26: Sơ đồ hoạt động (Activity Diagram) cho Use Case Quản lý tài liệu và xóa hàng loạt (`UC17`)*

---

### 4.5.10 Đặc tả Use Case Ghi đè phán quyết trích dẫn – Citation Override (`UC19`)

**Bảng 4.11: Đặc tả Use Case Ghi đè phán quyết trích dẫn – Citation Override (`UC19`)**

| Thuộc tính                                                           | Nội dung mô tả chi tiết                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| :--------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Mã và Tên Use Case**                                        | `UC19` – Thanh tra trích dẫn toàn cục và Ghi đè phán quyết (`Citation Override`)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| **Tác nhân chính**                                            | Quản trị viên hệ thống (`System Admin`)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| **Mô tả tóm tắt**                                            | Cho phép Admin thẩm định lại các trích dẫn bị hệ thống gắn cờ và thực hiện ghi đè trạng thái thủ công (ví dụ: chuyển từ `SUSPICIOUS` hoặc `UNVERIFIABLE` sang `VERIFIED` sau khi đã kiểm tra bản cứng), kèm theo cơ chế tự động tính toán lại Điểm Liêm chính Học thuật của tài liệu đó.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| **Điều kiện tiên quyết**                                    | Báo cáo của tài liệu đã tồn tại; Admin cung cấp trạng thái mới hợp lệ và lý do giải trình không được để trống.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| **Điều kiện sau (Post-condition)**                            | Bản ghi ghi đè được lưu vào bảng `citation_overrides`; cấu trúc `report_json` và cột `overall_score` của tài liệu được tính toán và cập nhật lại; sự kiện được lưu vào `audit_logs`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| **Luồng sự kiện chính (Basic Flow)**                         | 1. Tại phân hệ **Citation Inspector** (`/admin/citations`), Admin lọc các trích dẫn cần rà soát và nhấn nút **"Override Status"** tại một mục trích dẫn.2. Admin chọn trạng thái mới (`VERIFIED`, `SUSPICIOUS`, `HALLUCINATED`, hoặc `UNVERIFIABLE`) và nhập lý do giải trình chi tiết vào ô `reason`.3. Giao diện gửi yêu cầu `POST /api/v1/admin/documents/{doc_id}/citations/{citation_index}/override` với `{ "new_status": "VERIFIED", "reason": "Đã đối chiếu trực tiếp sách chuyên khảo tại thư viện" }`.4. Máy chủ lưu lịch sử thay đổi vào bảng `citation_overrides` (lưu giữ `original_status`, `new_status`, `reason`, `overridden_by`).5. Máy chủ cập nhật trạng thái của trích dẫn thứ `citation_index` trong `report_json`, gọi `ScoreCalculator` để tính lại `overall_score` và số lượng từng nhóm trạng thái của tài liệu.6. Máy chủ lưu báo cáo mới vào bảng `reports` và `documents`, ghi nhật ký `CITATION_OVERRIDE` vào `audit_logs` và trả về kết quả đã cập nhật. |
| **Luồng sự kiện rẽ nhánh / Ngoại lệ (Alternative Flows)** | - **3a. Không nhập lý do giải trình (`reason` rỗng):** Máy chủ trả về `HTTP 422 Unprocessable Entity` yêu cầu bắt buộc phải có lý do kiểm toán.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |

```mermaid
sequenceDiagram
    autonumber
    actor Admin as Quản trị viên (Admin)
    participant UI as AdminCitations Page (React)
    participant API as Admin Endpoint (/api/v1/admin)
    participant Scorer as ScoreCalculator (Tier 4)
    participant DB as DocumentStore (SQLite)

    Admin->>UI: Chọn trích dẫn cần hiệu chỉnh, chọn new_status & Nhập lý do
    UI->>API: POST /api/v1/admin/documents/{doc_id}/citations/{idx}/override
    API->>DB: get_report(doc_id)
    DB-->>API: Dữ liệu báo cáo hiện tại (report_json)
    API->>DB: save_citation_override(doc_id, idx, original_status, new_status, reason, admin_id)
    API->>Scorer: recalculate_report_score(updated_citations)
    Scorer-->>API: Điểm overall_score mới & Thống kê số lượng mới
    API->>DB: update_report_and_document(doc_id, new_score, updated_report_json)
    API->>DB: create_audit_log(admin_id, "CITATION_OVERRIDE", details)
    API-->>UI: HTTP 200 OK {new_overall_score, updated_citation}
    UI-->>Admin: Hiển thị điểm số mới & Nhãn "Overridden by Admin"
```

*Hình 4.27: Sơ đồ tuần tự (Sequence Diagram) cho Use Case Ghi đè phán quyết trích dẫn (`UC19`)*

```mermaid
flowchart TD
    Start(["Bắt đầu"]) --> InspectCit["Admin mở Citation Inspector & Chọn một trích dẫn cần ghi đè"]
    InspectCit --> InputOverride["Chọn trạng thái mới (new_status) & Nhập lý do giải trình (reason)"]
    InputOverride --> ValidateReason{"Lý do giải trình<br/>có hợp lệ (Không rỗng)?"}
    ValidateReason -- "Rỗng" --> ShowErr["Báo lỗi bắt buộc nhập lý do giải trình"] --> InputOverride
    ValidateReason -- "Hợp lệ" --> SaveOverride["Lưu bản ghi gốc & mới vào bảng citation_overrides"]
    SaveOverride --> UpdateJSON["Cập nhật trạng thái trích dẫn trong report_json"]
    UpdateJSON --> Recalc["Chạy ScoreCalculator tính lại overall_score và grade của tài liệu"]
    Recalc --> PersistDB["Cập nhật bảng reports, bảng documents & Ghi audit_logs"]
    PersistDB --> EndOK(["Kết thúc thành công"])
```

*Hình 4.28: Sơ đồ hoạt động (Activity Diagram) cho Use Case Ghi đè phán quyết trích dẫn (`UC19`)*

---

### 4.5.11 Đặc tả Use Case Giám sát tiến trình Pipeline và hủy tác vụ (`UC21`)

**Bảng 4.12: Đặc tả Use Case Giám sát tiến trình Pipeline và hủy tác vụ (`UC21`)**

| Thuộc tính                                                           | Nội dung mô tả chi tiết                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| :--------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Mã và Tên Use Case**                                        | `UC21` – Giám sát hàng đợi tác vụ Pipeline và hủy tác vụ đang chạy                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| **Tác nhân chính**                                            | Quản trị viên hệ thống (`System Admin`)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| **Mô tả tóm tắt**                                            | Cho phép Admin theo dõi trực tiếp các tác vụ phân tích đang thực thi hoặc đang chờ trong `JobManager`, xem thời gian xử lý trung bình của từng tầng và chủ động hủy bỏ các tác vụ bị treo.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| **Điều kiện tiên quyết**                                    | Quản trị viên truy cập phân hệ **Pipeline & Jobs Monitor** (`/admin/jobs`).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| **Điều kiện sau (Post-condition)**                            | Tác vụ bị hủy được chuyển sang trạng thái `cancelled`, giải phóng tài nguyên cho hàng đợi xử lý.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| **Luồng sự kiện chính (Basic Flow)**                         | 1. Admin mở trang `/admin/jobs`, giao diện định kỳ gọi `GET /api/v1/admin/jobs` và `GET /api/v1/admin/pipeline/metrics` để hiển thị danh sách tác vụ (`pending`, `running`, `completed`, `failed`, `cancelled`) cùng biểu đồ thời gian xử lý của 4 tầng.2. Khi phát hiện một tác vụ ở trạng thái `running` hoặc `pending` quá lâu hoặc cần dừng khẩn cấp, Admin nhấn nút **"Cancel Job"**.3. Giao diện gửi yêu cầu `POST /api/v1/admin/jobs/{job_id}/cancel`.4. Máy chủ đánh dấu cờ hủy trong `JobManager`, cập nhật trạng thái trong bảng `jobs` và `documents` thành `cancelled`, đồng thời phát sự kiện đóng luồng SSE tương ứng.5. Máy chủ ghi nhật ký `JOB_CANCEL` vào bảng `audit_logs` và cập nhật lại giao diện giám sát. |
| **Luồng sự kiện rẽ nhánh / Ngoại lệ (Alternative Flows)** | - **3a. Tác vụ đã hoàn tất ngay trước thời điểm nhấn nút Hủy:** Máy chủ trả về thông báo tác vụ đã kết thúc, không thể hủy.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |

```mermaid
sequenceDiagram
    autonumber
    actor Admin as Quản trị viên (Admin)
    participant UI as AdminJobs Page (React)
    participant API as Admin Endpoint (/api/v1/admin)
    participant JobMgr as JobManager Service
    participant DB as DocumentStore (SQLite)

    Admin->>UI: Truy cập trang Giám sát Pipeline & Jobs
    UI->>API: GET /api/v1/admin/jobs & GET /api/v1/admin/pipeline/metrics
    API->>DB: list_jobs() & get_pipeline_metrics()
    DB-->>API: Danh sách Jobs & Độ trễ trung bình 4 tầng
    API-->>UI: HTTP 200 OK (Jobs & Metrics Payload)
    Admin->>UI: Nhấn nút "Cancel" tại một Job đang chạy (running)
    UI->>API: POST /api/v1/admin/jobs/{job_id}/cancel
    API->>JobMgr: cancel_job(job_id)
    JobMgr->>DB: update_job_status(job_id, "cancelled")
    API->>DB: create_audit_log(admin_id, "JOB_CANCEL", target=job_id)
    API-->>UI: HTTP 200 OK {"status": "cancelled"}
    UI-->>Admin: Cập nhật trạng thái Job thành "Cancelled" trên giao diện
```

*Hình 4.29: Sơ đồ tuần tự (Sequence Diagram) cho Use Case Giám sát tiến trình Pipeline và hủy tác vụ (`UC21`)*

```mermaid
flowchart TD
    Start(["Bắt đầu"]) --> OpenMonitor["Admin mở phân hệ Pipeline & Jobs Monitor (/admin/jobs)"]
    OpenMonitor --> ViewMetrics["Xem danh sách Jobs (Running/Pending/Failed) & Độ trễ 4 tầng"]
    ViewMetrics --> SelectCancel["Admin nhấn nút 'Cancel' trên một Job đang chạy hoặc đang chờ"]
    SelectCancel --> CheckRunning{"Job vẫn đang ở trạng thái<br/>'running' hoặc 'pending'?"}
    CheckRunning -- "Đã xong trước đó" --> NotifyDone["Thông báo Job đã hoàn tất, không cần hủy"] --> End1(["Kết thúc"])
    CheckRunning -- "Đang chạy / Chờ" --> SignalCancel["Gửi tín hiệu hủy tới JobManager & Đóng luồng SSE"]
    SignalCancel --> UpdateJobDB["Cập nhật status = 'cancelled' trong bảng jobs và documents"]
    UpdateJobDB --> LogCancel["Ghi nhật ký JOB_CANCEL vào bảng audit_logs"]
    LogCancel --> EndOK(["Kết thúc thành công"])
```

*Hình 4.30: Sơ đồ hoạt động (Activity Diagram) cho Use Case Giám sát tiến trình Pipeline và hủy tác vụ (`UC21`)*

---

### 4.5.12 Đặc tả Use Case Cấu hình ngưỡng hệ thống thời gian thực (`UC23`)

**Bảng 4.13: Đặc tả Use Case Cấu hình ngưỡng hệ thống thời gian thực (`UC23`)**

| Thuộc tính                                                           | Nội dung mô tả chi tiết                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| :--------------------------------------------------------------------- | :----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Mã và Tên Use Case**                                        | `UC23` – Cấu hình ngưỡng hệ thống và tham số Pipeline thời gian thực                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| **Tác nhân chính**                                            | Quản trị viên hệ thống (`System Admin`)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| **Mô tả tóm tắt**                                            | Cho phép Admin tinh chỉnh trực tiếp các ngưỡng toán học của bộ máy kiểm chứng (ngưỡng tương đồng ngữ nghĩa SBERT, dung sai năm xuất bản, định tuyến đa ngôn ngữ, số luồng xử lý, thời gian sống của Cache, khóa API) và áp dụng ngay lập tức mà không cần khởi động lại máy chủ (Hot-reconfiguration).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| **Điều kiện tiên quyết**                                    | Quản trị viên truy cập phân hệ **System Configuration** (`/admin/settings`).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| **Điều kiện sau (Post-condition)**                            | Các giá trị cấu hình mới được lưu bền vững vào bảng `system_settings`, đồng thời đối tượng `settings` trong bộ nhớ và `DocumentPipelineService` được tái cấu hình nóng.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| **Luồng sự kiện chính (Basic Flow)**                         | 1. Admin mở trang `/admin/settings`. Giao diện gọi `GET /api/v1/admin/settings` để nạp các thông số hiện hành (những khóa nhạy cảm như `GEMINI_API_KEY` được che mặt nạ `****`).2. Admin điều chỉnh các thanh trượt hoặc ô nhập số (ví dụ: chỉnh `SIMILARITY_THRESHOLD` từ `0.45` lên `0.50`, bật `MULTILINGUAL_AUTO_ROUTING = true`, chỉnh `MAX_WORKERS = 6`) và nhấn **"Save Changes"**.3. Giao diện gửi yêu cầu `PUT /api/v1/admin/settings` kèm tập các cặp khóa – giá trị thay đổi.4. Máy chủ kiểm tra miền giá trị hợp lệ của từng tham số (ví dụ: $0 < \text{SIMILARITY\_THRESHOLD} < \text{SIMILARITY\_HIGH\_THRESHOLD} \le 1.0$).5. Máy chủ cập nhật bảng `system_settings`, gọi phương thức `pipeline_service.reconfigure()` để áp dụng ngay cho các luồng phân tích tiếp theo và ghi vết giá trị cũ/mới vào bảng `audit_logs`. |
| **Luồng sự kiện rẽ nhánh / Ngoại lệ (Alternative Flows)** | - **4a. Giá trị ngưỡng không hợp lệ (ví dụ: ngưỡng thấp lớn hơn ngưỡng cao):** Máy chủ trả về `HTTP 400 Bad Request` kèm thông báo giải thích ràng buộc toán học.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |

```mermaid
sequenceDiagram
    autonumber
    actor Admin as Quản trị viên (Admin)
    participant UI as AdminSettings Page (React)
    participant API as Admin Endpoint (/api/v1/admin)
    participant Pipeline as DocumentPipelineService
    participant DB as DocumentStore (SQLite)

    Admin->>UI: Truy cập trang Cấu hình Hệ thống (/admin/settings)
    UI->>API: GET /api/v1/admin/settings
    API->>DB: get_all_system_settings()
    DB-->>API: Danh sách tham số cấu hình hiện hành
    API-->>UI: HTTP 200 OK (Settings JSON, masked API keys)
    Admin->>UI: Điều chỉnh ngưỡng SIMILARITY_THRESHOLD, MAX_WORKERS... & Nhấn "Save"
    UI->>API: PUT /api/v1/admin/settings {updated_settings}
    API->>API: Kiểm tra ràng buộc miền giá trị (Validation)
    alt Giá trị nằm ngoài phạm vi cho phép
        API-->>UI: HTTP 400 Bad Request {"detail": "Invalid threshold range"}
        UI-->>Admin: Hiển thị cảnh báo ràng buộc tham số
    else Hợp lệ
        API->>DB: upsert_system_settings(updated_settings, admin_id)
        API->>Pipeline: reconfigure(updated_settings) (Áp dụng nóng trong RAM)
        API->>DB: create_audit_log(admin_id, "SETTINGS_UPDATE", old_vs_new)
        API-->>UI: HTTP 200 OK (Updated Settings)
        UI-->>Admin: Hiển thị thông báo "Configuration applied in real-time"
    end
```

*Hình 4.31: Sơ đồ tuần tự (Sequence Diagram) cho Use Case Cấu hình ngưỡng hệ thống thời gian thực (`UC23`)*

```mermaid
flowchart TD
    Start(["Bắt đầu"]) --> LoadCfg["Admin mở trang System Configuration (/admin/settings)"]
    LoadCfg --> EditParams["Điều chỉnh các ngưỡng SBERT, Year Tolerance, Max Workers, Cache TTL..."]
    EditParams --> SubmitCfg["Nhấn 'Save Configuration' (PUT /api/v1/admin/settings)"]
    SubmitCfg --> CheckRange{"Kiểm tra ràng buộc toán học:<br/>0 < Low_Threshold < High_Threshold ≤ 1?"}
    CheckRange -- "Vi phạm" --> AlertRange["Trả về HTTP 400 & Báo lỗi miền giá trị"] --> EditParams
    CheckRange -- "Hợp lệ" --> SaveSQLite["Lưu bền vững vào bảng system_settings trong documents.db"]
    SaveSQLite --> HotReload["Gọi pipeline_service.reconfigure() cập nhật nóng các mô-đun trong RAM"]
    HotReload --> AuditCfg["Ghi nhật ký SETTINGS_UPDATE (kèm giá trị cũ & mới) vào audit_logs"]
    AuditCfg --> EndOK(["Kết thúc thành công"])
```

*Hình 4.32: Sơ đồ hoạt động (Activity Diagram) cho Use Case Cấu hình ngưỡng hệ thống thời gian thực (`UC23`)*

---

## 4.6 Thiết kế chi tiết các thuật toán lõi trong Pipeline Neuro-Symbolic

Để làm rõ cách thức hệ thống xử lý văn bản học thuật và đưa ra quyết định kiểm chứng chính xác, mục này trình bày thiết kế thuật toán chi tiết cho từng tầng từ Tầng 1 đến Tầng 4.

### 4.6.1 Thiết kế thuật toán Tầng 1: Bóc tách văn bản, Chuẩn hóa tiếng Việt và Ánh xạ song phương

Tầng 1 (`backend/app/modules/parser/`) giải quyết bài toán chuyển đổi một tệp PDF phi cấu trúc thành đồ thị liên kết hai phía (Bipartite Mapping) giữa tập các câu trích dẫn trong thân bài $C = \{c_1, c_2, \dots, c_k\}$ và tập các mục tài liệu tham khảo ở cuối bài $R = \{r_1, r_2, \dots, r_n\}$.

Thuật toán ánh xạ song phương trong lớp `CitationMapper` (`citation_mapper.py`) được thiết kế qua 4 bước tuần tự:

1. **Bước 1 – Chuẩn hóa và Gấp dấu tiếng Việt (`_fold_diacritics`):**
   Mọi chuỗi tên họ tác giả và tiêu đề đều được đưa qua hàm chuẩn hóa:
   $$
   \text{Fold}(s) = \text{Lower}\left(\text{Replace}\left(\text{Filter}_{c \notin \text{Mn}}(\text{NFD}(s)), \text{'đ'} \to \text{'d'}\right)\right)
   $$

   Việc này đảm bảo trích dẫn trong bài viết là `(Nguyễn và cs., 2023)` hoàn toàn khớp với mục tài liệu tham khảo ghi bằng tiếng Anh là `Nguyen, V. A., et al. (2023)`.
2. **Bước 2 – Ánh xạ xuôi (Forward Mapping: In-text $\to$ Reference):**
   - *Đối với chuẩn IEEE:* Trích xuất số nguyên chỉ mục $idx$ từ ký hiệu `[idx]` (sau khi đã khai triển các dải như `[1-3]` thành `[1, 2, 3]`). Tìm mục $r \in R$ có `r.index == idx`.
   - *Đối với chuẩn APA 7:* Trích xuất họ tác giả đầu tiên $A_c$ và năm xuất bản $Y_c$ từ ký hiệu trích dẫn. Tìm mục $r \in R$ thỏa mãn đồng thời: năm xuất bản khớp ($|Y_c - Y_r| \le 1$, có xử lý hậu tố chữ cái `2021a`, `2021b`) và tỷ lệ tương đồng Levenshtein đã gấp dấu $\text{Sim}_{\text{Fold}}(A_c, A_r) \ge 0.80$.
3. **Bước 3 – Phát hiện Trích dẫn Bóng ma (Forward Ghost Citation Detection):**
   Nếu một trích dẫn trong bài $c_i \in C$ không tìm được bất kỳ mục tài liệu tham khảo tương ứng nào trong $R$, hệ thống lập tức gắn cờ `c_i.is_ghost = True`. Đây là lỗi cấu trúc nghiêm trọng được ưu tiên bắt ngay tại Tầng 1 mà không cần tốn tài nguyên gọi API ở Tầng 2.
4. **Bước 4 – Phát hiện Tài liệu Mồ côi (Backward Orphan Reference Detection):**
   Sau khi duyệt hết toàn bộ $C$, mọi mục tài liệu tham khảo $r_j \in R$ có danh sách câu trích dẫn trỏ tới bằng rỗng ($\text{in\_text\_citations}(r_j) = \emptyset$) sẽ được gắn cờ `r_j.is_orphan = True`.

### 4.6.2 Thiết kế thuật toán Tầng 2: Truy vấn thác nước đa luồng và Đối sánh mờ siêu dữ liệu

Tầng 2 (`backend/app/modules/validator/`) chịu trách nhiệm xác minh xem mỗi mục tài liệu tham khảo $r_j \in R$ (không phải là Ghost) có thực sự tồn tại trong thế giới học thuật hay là sản phẩm do mô hình ngôn ngữ lớn (LLM) bịa đặt ra.

Thuật toán trong `VerificationService` (`verification_service.py`) vận hành như sau:

1. **Bước 1 – Kiểm tra tính khả kiểm của nguồn (`is_unverifiable_source`):**
   Nếu mục tài liệu tham khảo chỉ là một đường dẫn trang web thông thường (URL không phải bài báo khoa học), báo cáo nội bộ hoặc thiếu hoàn toàn tiêu đề và mã DOI, hệ thống đánh dấu `metadata_status = "UNVERIFIABLE"` để chuyển thẳng sang Tầng 4.
2. **Bước 2 – Tra cứu Bộ nhớ đệm Bền vững (`CacheManager`):**
   Hệ thống tạo khóa chuẩn hóa từ DOI hoặc chuỗi tiêu đề đã làm sạch, băm bằng thuật toán **SHA-256** và truy vấn bảng `api_cache` trong `api_cache.db`. Nếu tồn tại bản ghi chưa quá `CACHE_TTL_DAYS = 30` ngày, kết quả được trả về tức thì (độ trễ $< 1\text{ ms}$).
3. **Bước 3 – Truy vấn Thác nước Đa luồng (Concurrent Cascading Lookup):**
   Khi xảy ra *Cache Miss*, các mục tài liệu tham khảo được đưa vào `ThreadPoolExecutor(max_workers=4)` để truy vấn theo thứ tự ưu tiên:
   - **Tầng thác 1 (CrossRef API):** Nếu có mã DOI, gọi trực tiếp `/works/{doi}`; nếu chỉ có tiêu đề, truy vấn `/works?query.bibliographic={title}&rows=3` (kèm Header `mailto` trong Polite Pool).
   - **Tầng thác 2 (Semantic Scholar Graph API):** Được kích hoạt nếu CrossRef không tìm thấy bài báo HOẶC tìm thấy bài báo nhưng bản ghi CrossRef bị **khuyết văn bản Abstract**. Hệ thống gọi S2 API để lấy bổ sung trường `abstract` phục vụ Tầng 3.
   - **Tầng thác 3 (OpenAlex API):** Được kích hoạt làm chốt chặn cuối cùng nếu cả 2 nguồn trên đều thiếu Abstract hoặc chưa khớp hoàn toàn. Nếu OpenAlex trả về trường `abstract_inverted_index`, hệ thống giải mã chỉ mục đảo về văn bản thuần.
4. **Bước 4 – Phân lớp mức độ khớp bằng `FuzzyMatcher`:**
   Từ điểm khớp tổng hợp $S_{\text{meta}}$ và kiểm tra từng trường thành phần, Tầng 2 phân loại kết quả xác thực siêu dữ liệu thành:
   - **`VERIFIED` (Khớp hoàn toàn):** Tìm thấy bài báo gốc ($S_{\text{title}} \ge 0.85$), họ tác giả đầu khớp và năm xuất bản nằm trong dung sai cho phép ($|\Delta \text{Year}| \le \text{YEAR\_TOLERANCE}$).
   - **`METADATA_MISMATCH` (Sai lệch siêu dữ liệu):** Bài báo có tiêu đề hoặc mã DOI tồn tại thật ($S_{\text{title}} \ge 0.85$), nhưng **năm xuất bản bị lệch vượt quá dung sai** hoặc **tên tác giả hoàn toàn khác biệt** (dấu hiệu điển hình của ảo giác ghép râu ông nọ cắm cằm bà kia).
   - **`NOT_FOUND` (Không tồn tại / Ảo giác):** Không tìm thấy bất kỳ công trình nào có độ tương đồng tiêu đề đạt ngưỡng tối thiểu trên cả 3 cơ sở dữ liệu quốc tế.

### 4.6.3 Thiết kế thuật toán Tầng 3: Định tuyến ngôn ngữ và Kiểm chứng ngữ nghĩa sâu

Tầng 3 (`backend/app/modules/neuro_checker/`) chỉ được kích hoạt cho những trích dẫn mà Tầng 2 đã xác nhận bài báo gốc có tồn tại và thu thập được văn bản Abstract ($A \neq \emptyset$).

Quy trình xử lý cho mỗi cặp gồm câu khẳng định trong bài $C$ (kèm văn cảnh câu liền trước/sau) và bản tóm tắt bài báo gốc $A$:

1. **Bước 1 – Định tuyến Ngôn ngữ Tự động (`_detect_language`):**
   Hệ thống quét chuỗi ký tự của $C$ và $A$ bằng biểu thức chính quy dấu tiếng Việt (`_VIETNAMESE_DIACRITIC_RE`) và bảng mã phi Latinh:
   - Nếu cả $C$ và $A$ đều là tiếng Anh thuần túy (`lang == "en"`): Sử dụng mô hình `sentence-transformers/all-MiniLM-L6-v2`.
   - Nếu $C$ là tiếng Việt (luận văn tiếng Việt trích dẫn bài báo tiếng Anh hoặc tiếng Việt) hoặc đa ngôn ngữ: Tự động định tuyến cả $C$ và $A$ sang mô hình xuyên ngôn ngữ `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` và bật cờ `multilingual_routed = True`.
2. **Bước 2 – Phân mảnh câu bảo toàn học thuật và Tính tương đồng Cosine cực đại:**
   Bản tóm tắt $A$ được tách thành mảng các câu đơn $\{s_1, s_2, \dots, s_m\}$ (sau khi đã bảo vệ các dấu chấm trong từ viết tắt như `et al.`, `Fig.`, `Eq.`, `Dr.`, `PGS.`, `TS.`, `GS.`, `cs.`, `tr.`). Hệ thống tính toán vector nhúng có lưu đệm `@lru_cache(maxsize=512)` và tìm câu bằng chứng tốt nhất $s^*$:
   $$
   s^* = \arg\max_{s_i \in A} \cos\left(\text{SBERT}(C), \text{SBERT}(s_i)\right), \quad \text{Sim}_{\text{max}} = \cos\left(\text{SBERT}(C), \text{SBERT}(s^*)\right)
   $$
3. **Bước 3 – Kiểm định Suy diễn Ngôn ngữ Tự nhiên (`Cross-Encoder NLI`):**
   Đưa cặp tiền đề – giả thuyết $(s^*, C)$ vào mô hình `cross-encoder/nli-MiniLM2-L6-H768` để thu được 3 xác suất $(P_{\text{contra}}, P_{\text{entail}}, P_{\text{neutral}})$ và nhãn có xác suất cao nhất `nli_label`.

### 4.6.4 Thiết kế thuật toán Tầng 4: Tập 8 Luật suy diễn ưu tiên và Công thức tính điểm liêm chính học thuật

Tại Tầng 4 (`backend/app/modules/decision_engine/`), lớp `NeuroSymbolicRuleEngine` (`rules.py`) tổng hợp toàn bộ tín hiệu từ 3 tầng trước để đưa ra phán quyết cuối cùng. Thay vì sử dụng các câu lệnh `if-else` rời rạc, hệ thống thiết kế một **Ma trận 8 Luật Quyết định có Thứ tự Ưu tiên Nghiêm ngặt (Priority-Ordered Symbolic Rules)** như đặc tả tại **Bảng 4.14**.

**Bảng 4.14: Ma trận 8 luật suy diễn ưu tiên trong `NeuroSymbolicRuleEngine` (Tầng 4)**

|    Thứ tự ưu tiên    | Mã Luật (Rule ID)                     | Điều kiện kích hoạt (Symbolic & Neural Conditions)                                                                                                                                         | Trạng thái phán quyết (`final_status`) | Loại vi phạm chi tiết                                           |
| :-----------------------: | :-------------------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :------------------------------------------- | :----------------------------------------------------------------- |
|  **1 (Cao nhất)**  | **`RULE_02_GHOST_FORWARD`**     | `is_ghost == True` (Có ký hiệu trích dẫn trong thân bài nhưng không tồn tại mục tương ứng ở Danh mục TLTK cuối bài).                                                       | **`HALLUCINATED`**                   | Trích dẫn bóng ma (Forward Ghost Citation)                      |
|        **2**        | **`RULE_03_UNVERIFIABLE`**      | `metadata_status == "UNVERIFIABLE"` (Nguồn là trang web chung, sách cũ không ISBN/DOI, báo cáo nội bộ không thể truy vấn API).                                                    | **`UNVERIFIABLE`**                   | Nguồn không khả kiểm tự động                                |
|        **3**        | **`RULE_01_FABRICATED`**        | `metadata_status == "NOT_FOUND"` (Không tìm thấy bài báo trên cả CrossRef, Semantic Scholar và OpenAlex).                                                                             | **`HALLUCINATED`**                   | Tài liệu tham khảo bịa đặt / Ảo giác hoàn toàn           |
|        **4**        | **`RULE_03B_UNVERIFIED`**       | `metadata_status == "UNVERIFIED"` (Các cổng API học thuật bị lỗi kết nối mạng tạm thời hoặc hết hạn ngạch truy vấn).                                                          | **`UNVERIFIABLE`**                   | Chưa thể xác minh do gián đoạn dịch vụ ngoài              |
|        **5**        | **`RULE_04_METADATA_MISMATCH`** | `metadata_status == "METADATA_MISMATCH"` (Bài báo tồn tại nhưng sai lệch năm xuất bản $> \pm 1$ năm hoặc sai tên tác giả).                                                    | **`SUSPICIOUS`**                     | Sai lệch siêu dữ liệu (Metadata Mismatch)                      |
|        **6**        | **`RULE_05_CONTEXT_MISMATCH`**  | Bài báo tồn tại VÀ có Abstract, nhưng $\text{Sim}_{\text{max}} < \theta_{\text{sim}}$ (`0.45`) **HOẶC** nhãn NLI là `CONTRADICTION` với $P_{\text{contra}} > 0.60$.    | **`SUSPICIOUS`**                     | Trích dẫn sai ngữ cảnh / Mâu thuẫn nội dung (Cross-context) |
|        **7**        | **`RULE_06_ORPHAN`**            | `is_orphan == True` (Mục TLTK ở cuối bài tồn tại hợp lệ nhưng không hề được trích dẫn ở bất kỳ đâu trong thân bài).                                                    | **`SUSPICIOUS`**                     | Tài liệu tham khảo mồ côi (Orphan Reference / Padding)        |
| **8 (Mặc định)** | **`RULE_07_VERIFIED`**          | Bài báo tồn tại, siêu dữ liệu khớp, được trích dẫn trong bài VÀ ($\text{Sim}_{\text{max}} \ge \theta_{\text{sim}}$ hoặc bài báo gốc không công bố Abstract công khai). | **`VERIFIED`**                       | Trích dẫn hợp lệ và đáng tin cậy                           |

Sau khi toàn bộ $N$ mục trích dẫn của tài liệu đã được gán nhãn bởi 8 luật trên, lớp `ScoreCalculator` (`score_calculator.py`) tính toán **Điểm Liêm chính Học thuật Tổng thể (Academic Integrity Score – $S_{\text{integrity}} \in [0, 100]$)**.

Để ngăn chặn hiện tượng một bài báo dài (có nhiều trích dẫn nhỏ lẻ thiếu Abstract hoặc vài tài liệu mồ côi) bị trừ điểm cộng dồn về `0` một cách bất công, nhóm thực hiện đã thiết kế **Công thức Trừ điểm Phạt có Trần Giới hạn theo từng Nhóm lỗi (Capped Category Penalty Formula)**. Xuất phát từ điểm gốc $S_{\text{base}} = 100.0$, tổng điểm phạt của mỗi nhóm lỗi thứ $k$ (ký hiệu $P_k$) được giới hạn bởi trần phạt tối đa $\text{Cap}_k$:

$$
P_k = \min\left(n_k \times w_k, \text{Cap}_k\right)
$$

$$
S_{\text{integrity}} = \max\left(0.0, \text{round}\left(100.0 - \sum_{k=1}^{6} P_k, 1\right)\right)
$$

Chi tiết mức điểm phạt trên mỗi vi phạm ($w_k$), mức trần phạt tối đa của từng nhóm ($\text{Cap}_k$) và thang xếp hạng học thuật (`Grade`) được quy định tại **Bảng 4.15**.

**Bảng 4.15: Cơ chế trừ điểm có trần phạt (Capped Penalty System) và thang xếp hạng trong `ScoreCalculator`**

| Nhóm lỗi vi phạm ($k$)                                        | Luật tương ứng   | Điểm phạt mỗi lỗi ($w_k$) | Trần phạt tối đa ($\text{Cap}_k$) | Ý nghĩa thiết kế trọng số                                                                           |
| :----------------------------------------------------------------- | :------------------- | :------------------------------: | :-------------------------------------: | :-------------------------------------------------------------------------------------------------------- |
| **1. Trích dẫn Ảo giác / Bịa đặt (`Hallucinated`)** | `RULE_01`          |    **`-15.0` điểm**    |             `70.0` điểm             | Vi phạm nghiêm trọng nhất về liêm chính khoa học (bịa đặt nguồn không có thật).            |
| **2. Trích dẫn Bóng ma (`Ghost Forward`)**              | `RULE_02`          |    **`-20.0` điểm**    |             `50.0` điểm             | Lỗi cẩu thả nghiêm trọng khi dẫn nguồn trong bài nhưng không có trong danh mục TLTK.          |
| **3. Trích dẫn Sai ngữ cảnh (`Context Suspicious`)**   | `RULE_05`          |    **`-5.0` điểm**    |             `35.0` điểm             | Nguồn có thật nhưng nội dung câu trích dẫn không khớp hoặc mâu thuẫn với Abstract gốc.     |
| **4. Sai lệch Siêu dữ liệu (`Metadata Mismatch`)**     | `RULE_04`          |    **`-5.0` điểm**    |             `25.0` điểm             | Nguồn có thật nhưng ghi sai năm xuất bản hoặc nhầm tên tác giả.                               |
| **5. Tài liệu Tham khảo Mồ côi (`Orphan Reference`)** | `RULE_06`          |    **`-3.0` điểm**    |             `15.0` điểm             | Lỗi hình thức (đưa tài liệu vào cuối bài để làm đẹp danh sách nhưng không trích dẫn). |
| **6. Nguồn Không khả kiểm (`Unverifiable`)**           | `RULE_03`, `03B` |    **`-2.0` điểm**    |             `10.0` điểm             | Mức phạt nhắc nhở rất nhẹ; tối đa chỉ trừ 10 điểm dù bài báo dẫn nhiều nguồn website.   |

Dựa trên điểm số $S_{\text{integrity}}$ cuối cùng, tài liệu được phân loại vào 4 mức xếp hạng (`Grade`):

- **`EXCELLENT` ($90.0 \le S_{\text{integrity}} \le 100.0$):** Độ tin cậy học thuật xuất sắc, danh mục trích dẫn chuẩn mực.
- **`GOOD` ($75.0 \le S_{\text{integrity}} < 90.0$):** Độ tin cậy tốt, chỉ có một vài sai sót nhỏ về hình thức hoặc nguồn web.
- **`NEEDS_REVIEW` ($50.0 \le S_{\text{integrity}} < 75.0$):** Cần rà soát lại, xuất hiện trích dẫn lệch ngữ cảnh hoặc sai siêu dữ liệu.
- **`HIGH_RISK` ($S_{\text{integrity}} < 50.0$):** Rủi ro cao về gian lận hoặc ảo giác AI, xuất hiện nhiều trích dẫn bịa đặt/bóng ma.

---

## 4.7 Thiết kế cơ sở dữ liệu

### 4.7.1 Sơ đồ thực thể liên kết (ERD)

Hệ thống lưu trữ dữ liệu trên hai cơ sở dữ liệu SQLite tách biệt nhằm tối ưu hóa hiệu năng đọc/ghi đồng thời và phân tách dữ liệu nghiệp vụ với dữ liệu bộ nhớ đệm có thể tái tạo. Sơ đồ thực thể liên kết (Entity-Relationship Diagram – ERD) của cơ sở dữ liệu nghiệp vụ chính `documents.db` (gồm 8 bảng) được trình bày tại **Hình 4.33**, và sơ đồ cấu trúc của cơ sở dữ liệu bộ nhớ đệm siêu dữ liệu `api_cache.db` được trình bày tại **Hình 4.34**.

```mermaid
erDiagram
    USERS ||--o{ DOCUMENTS : "sở hữu (user_id)"
    USERS ||--o{ JOBS : "khởi tạo (user_id)"
    USERS ||--o{ CITATION_OVERRIDES : "thực hiện ghi đè (overridden_by)"
    USERS ||--o{ AUDIT_LOGS : "thực thi hành động (actor_id)"
    USERS ||--o{ SYSTEM_SETTINGS : "cập nhật (updated_by)"
    DOCUMENT ||--|| REPORTS : "có báo cáo (doc_id)"
    DOCUMENTS ||--o{ JOBS : "được xử lý bởi (document_id)"
    DOCUMENTS ||--o{ CITATION_OVERRIDES : "chứa ghi đè (document_id)"

    USERS {
        TEXT id PK "UUID v4"
        TEXT email UK "Địa chỉ Email duy nhất"
        TEXT password_hash "Chuỗi băm Bcrypt"
        TEXT full_name "Họ và tên đầy đủ"
        TEXT role "student | lecturer | admin"
        INTEGER is_active "1: Hoạt động, 0: Khóa"
        TEXT created_at "ISO 8601 Timestamp"
        TEXT last_login "Thời điểm đăng nhập cuối"
    }

    DOCUMENTS {
        TEXT id PK "UUID v4"
        TEXT filename "Tên tệp PDF gốc"
        TEXT upload_date "Thời điểm tải lên"
        TEXT status "processing | completed | failed"
        REAL overall_score "Điểm liêm chính (0-100)"
        TEXT grade "EXCELLENT | GOOD | NEEDS_REVIEW | HIGH_RISK"
        INTEGER total_citations "Tổng số trích dẫn"
        INTEGER verified_count "Số trích dẫn VERIFIED"
        INTEGER suspicious_count "Số trích dẫn SUSPICIOUS"
        INTEGER hallucinated_count "Số trích dẫn HALLUCINATED"
        INTEGER unverifiable_count "Số trích dẫn UNVERIFIABLE"
        REAL processing_time_sec "Tổng thời gian xử lý (giây)"
        TEXT citation_style "auto | ieee | apa"
        TEXT user_id FK "Tham chiếu USERS(id)"
    }

    REPORTS {
        TEXT doc_id PK, FK "Tham chiếu DOCUMENTS(id)"
        TEXT report_json "Toàn bộ cây JSON báo cáo 4 tầng"
        TEXT created_at "Thời điểm sinh báo cáo"
    }

    JOBS {
        TEXT id PK "UUID v4"
        TEXT document_id FK "Tham chiếu DOCUMENTS(id)"
        TEXT user_id FK "Tham chiếu USERS(id)"
        TEXT status "pending | running | completed | failed | cancelled"
        INTEGER progress "Tiến độ phần trăm (0-100)"
        TEXT current_stage "Tầng đang chạy (tier1..tier4)"
        TEXT error_message "Thông báo lỗi nếu thất bại"
        TEXT created_at "Thời điểm tạo Job"
        TEXT started_at "Thời điểm bắt đầu chạy"
        TEXT completed_at "Thời điểm hoàn tất"
    }

    CITATION_OVERRIDES {
        INTEGER id PK "AUTOINCREMENT"
        TEXT document_id FK "Tham chiếu DOCUMENTS(id)"
        INTEGER citation_index "Vị trí trích dẫn trong báo cáo"
        TEXT original_status "Trạng thái AI phán quyết ban đầu"
        TEXT new_status "Trạng thái mới do Admin ghi đè"
        TEXT reason "Lý do giải trình bắt buộc"
        TEXT overridden_by FK "Tham chiếu USERS(id)"
        TEXT created_at "Thời điểm ghi đè"
    }

    SYSTEM_SETTINGS {
        TEXT key PK "Tên khóa cấu hình"
        TEXT value "Giá trị cấu hình"
        TEXT value_type "float | int | bool | string"
        TEXT category "thresholds | pipeline | cache | api_keys"
        TEXT label "Nhãn hiển thị trên UI"
        TEXT description "Mô tả ý nghĩa tham số"
        TEXT updated_at "Thời điểm cập nhật cuối"
        TEXT updated_by FK "Tham chiếu USERS(id)"
    }

    AUDIT_LOGS {
        INTEGER id PK "AUTOINCREMENT"
        TEXT timestamp "Thời điểm phát sinh sự kiện"
        TEXT actor_id FK "Mã người thực hiện"
        TEXT actor_email "Email người thực hiện"
        TEXT action "Mã hành động (VD: CITATION_OVERRIDE)"
        TEXT target_type "user | document | citation | settings | job"
        TEXT target_id "Định danh đối tượng tác động"
        TEXT details_json "Chi tiết thay đổi dạng JSON"
        TEXT ip_address "Địa chỉ IP máy khách"
    }

    NOTIFICATIONS {
        INTEGER id PK "AUTOINCREMENT"
        TEXT type "info | warning | error | success"
        TEXT title "Tiêu đề thông báo"
        TEXT message "Nội dung chi tiết"
        INTEGER is_read "0: Chưa đọc, 1: Đã đọc"
        TEXT link "Đường dẫn điều hướng nhanh"
        TEXT created_at "Thời điểm tạo thông báo"
    }
```

*Hình 4.33: Sơ đồ thực thể liên kết (ERD) của cơ sở dữ liệu nghiệp vụ chính (`documents.db`)*

```mermaid
erDiagram
    API_CACHE {
        TEXT query_hash PK "Khóa băm SHA-256 của DOI / Normalized Title"
        TEXT query_type "doi | title_search"
        TEXT source_api "crossref | semantic_scholar | openalex"
        TEXT external_id "Mã định danh gốc (DOI / S2PaperId / OpenAlexId)"
        TEXT response_json "Siêu dữ liệu & Abstract đã chuẩn hóa"
        TEXT fields_retrieved "Danh sách các trường thu thập được"
        INTEGER has_abstract "1: Có Abstract, 0: Khuyết Abstract"
        TEXT created_at "Thời điểm lưu vào bộ nhớ đệm"
        TEXT expires_at "Thời điểm hết hạn (created_at + 30 ngày)"
        INTEGER hit_count "Số lần tái sử dụng thành công (Cache Hits)"
    }
```

*Hình 4.34: Sơ đồ cấu trúc bảng bộ nhớ đệm siêu dữ liệu học thuật (`api_cache.db`)*

---

### 4.7.2 Đặc tả chi tiết các bảng dữ liệu vật lý

Cấu trúc vật lý chi tiết của toàn bộ 9 bảng dữ liệu trong hai cơ sở dữ liệu SQLite (`documents.db` và `api_cache.db`) được đặc tả lần lượt từ **Bảng 4.16** đến **Bảng 4.24**.

**Bảng 4.16: Đặc tả chi tiết bảng `users` (Quản lý tài khoản và phân quyền)**

| STT | Tên trường (Column) | Kiểu dữ liệu | Ràng buộc (Constraints)       | Mô tả chi tiết                                                                        |
| :-: | :--------------------- | :-------------- | :------------------------------ | :--------------------------------------------------------------------------------------- |
|  1  | `id`                 | `TEXT`        | `PRIMARY KEY`                 | Mã định danh người dùng duy nhất theo chuẩn UUID v4.                             |
|  2  | `email`              | `TEXT`        | `UNIQUE, NOT NULL`            | Địa chỉ email dùng để đăng nhập (được đánh chỉ mục `idx_users_email`). |
|  3  | `password_hash`      | `TEXT`        | `NOT NULL`                    | Chuỗi mật khẩu đã băm một chiều bằng thuật toán Bcrypt kèm Salt.             |
|  4  | `full_name`          | `TEXT`        | `NOT NULL`                    | Họ và tên hiển thị của sinh viên, giảng viên hoặc quản trị viên.            |
|  5  | `role`               | `TEXT`        | `NOT NULL, DEFAULT 'student'` | Vai trò phân quyền RBAC: `'student'`, `'lecturer'` hoặc `'admin'`.             |
|  6  | `is_active`          | `INTEGER`     | `NOT NULL, DEFAULT 1`         | Trạng thái tài khoản: `1` (Đang hoạt động), `0` (Bị khóa bởi Admin).      |
|  7  | `created_at`         | `TEXT`        | `NOT NULL`                    | Thời điểm tạo tài khoản theo định dạng chuẩn ISO 8601 UTC.                     |
|  8  | `last_login`         | `TEXT`        | `NULLABLE`                    | Thời điểm đăng nhập thành công gần nhất của người dùng.                    |

**Bảng 4.17: Đặc tả chi tiết bảng `documents` (Quản lý siêu dữ liệu và điểm số tài liệu)**

| STT | Tên trường (Column)  | Kiểu dữ liệu | Ràng buộc (Constraints)          | Mô tả chi tiết                                                                       |
| :-: | :---------------------- | :-------------- | :--------------------------------- | :-------------------------------------------------------------------------------------- |
|  1  | `id`                  | `TEXT`        | `PRIMARY KEY`                    | Mã định danh tài liệu duy nhất (UUID v4).                                         |
|  2  | `filename`            | `TEXT`        | `NOT NULL`                       | Tên tệp PDF gốc do người dùng tải lên.                                          |
|  3  | `upload_date`         | `TEXT`        | `NOT NULL`                       | Thời điểm tải tệp lên hệ thống (ISO 8601).                                      |
|  4  | `status`              | `TEXT`        | `NOT NULL, DEFAULT 'processing'` | Trạng thái xử lý: `'processing'`, `'completed'`, `'failed'`, `'cancelled'`. |
|  5  | `overall_score`       | `REAL`        | `DEFAULT 0.0`                    | Điểm Liêm chính Học thuật tổng thể trên thang `0.0 – 100.0`.                |
|  6  | `grade`               | `TEXT`        | `DEFAULT 'PENDING'`              | Xếp hạng: `'EXCELLENT'`, `'GOOD'`, `'NEEDS_REVIEW'`, `'HIGH_RISK'`.           |
|  7  | `total_citations`     | `INTEGER`     | `DEFAULT 0`                      | Tổng số mục trích dẫn được phát hiện trong tài liệu.                        |
|  8  | `verified_count`      | `INTEGER`     | `DEFAULT 0`                      | Số lượng trích dẫn đạt trạng thái `VERIFIED`.                                |
|  9  | `suspicious_count`    | `INTEGER`     | `DEFAULT 0`                      | Số lượng trích dẫn ở trạng thái `SUSPICIOUS`.                                 |
| 10 | `hallucinated_count`  | `INTEGER`     | `DEFAULT 0`                      | Số lượng trích dẫn bịa đặt / bóng ma (`HALLUCINATED`).                       |
| 11 | `unverifiable_count`  | `INTEGER`     | `DEFAULT 0`                      | Số lượng trích dẫn không đủ dữ liệu (`UNVERIFIABLE`).                       |
| 12 | `processing_time_sec` | `REAL`        | `DEFAULT 0.0`                    | Tổng thời gian thực thi qua 4 tầng (tính bằng giây).                             |
| 13 | `citation_style`      | `TEXT`        | `DEFAULT 'auto'`                 | Chuẩn trích dẫn áp dụng: `'auto'`, `'ieee'`, hoặc `'apa'`.                  |
| 14 | `user_id`             | `TEXT`        | `FOREIGN KEY -> users(id)`       | Định danh người dùng sở hữu tài liệu (đánh chỉ mục `idx_docs_user`).     |

**Bảng 4.18: Đặc tả chi tiết bảng `reports` (Lưu trữ báo cáo kiểm định chi tiết)**

| STT | Tên trường (Column) | Kiểu dữ liệu | Ràng buộc (Constraints)            | Mô tả chi tiết                                                                                                                                                     |
| :-: | :--------------------- | :-------------- | :----------------------------------- | :-------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
|  1  | `doc_id`             | `TEXT`        | `PRIMARY KEY, FK -> documents(id)` | Mã tài liệu gắn liền 1–1 với bản ghi trong bảng `documents`.                                                                                               |
|  2  | `report_json`        | `TEXT`        | `NOT NULL`                         | Chuỗi JSON tuần tự hóa toàn bộ đối tượng `VerificationReport` (chứa danh sách trích dẫn, câu Claim, Abstract gốc, điểm SBERT/NLI và chuỗi XAI). |
|  3  | `created_at`         | `TEXT`        | `NOT NULL`                         | Thời điểm hoàn tất lưu trữ báo cáo kiểm định.                                                                                                             |

**Bảng 4.19: Đặc tả chi tiết bảng `jobs` (Quản lý tiến trình xử lý bất đồng bộ và SSE)**

| STT | Tên trường (Column) | Kiểu dữ liệu | Ràng buộc (Constraints)        | Mô tả chi tiết                                                                                                 |
| :-: | :--------------------- | :-------------- | :------------------------------- | :---------------------------------------------------------------------------------------------------------------- |
|  1  | `id`                 | `TEXT`        | `PRIMARY KEY`                  | Mã định danh tác vụ nền (`job_id` – UUID v4).                                                            |
|  2  | `document_id`        | `TEXT`        | `FOREIGN KEY -> documents(id)` | Mã tài liệu đang được phân tích bởi tác vụ này.                                                      |
|  3  | `user_id`            | `TEXT`        | `FOREIGN KEY -> users(id)`     | Mã người dùng đã khởi tạo tác vụ phân tích.                                                           |
|  4  | `status`             | `TEXT`        | `NOT NULL, DEFAULT 'pending'`  | Trạng thái tác vụ: `'pending'`, `'running'`, `'completed'`, `'failed'`, `'cancelled'`.              |
|  5  | `progress`           | `INTEGER`     | `NOT NULL, DEFAULT 0`          | Phần trăm hoàn thành (`0` đến `100`) phát qua luồng SSE.                                              |
|  6  | `current_stage`      | `TEXT`        | `DEFAULT 'queued'`             | Mô tả bước xử lý hiện tại (`tier1_parsing`, `tier2_validation`, `tier3_neuro`, `tier4_decision`). |
|  7  | `error_message`      | `TEXT`        | `NULLABLE`                     | Chi tiết thông báo lỗi kỹ thuật trong trường hợp `status = 'failed'`.                                  |
|  8  | `created_at`         | `TEXT`        | `NOT NULL`                     | Thời điểm đưa tác vụ vào hàng đợi.                                                                     |
|  9  | `started_at`         | `TEXT`        | `NULLABLE`                     | Thời điểm luồng Worker bắt đầu thực thi Tầng 1.                                                          |
| 10 | `completed_at`       | `TEXT`        | `NULLABLE`                     | Thời điểm kết thúc tác vụ (thành công, thất bại hoặc bị hủy).                                       |

**Bảng 4.20: Đặc tả chi tiết bảng `citation_overrides` (Lưu vết ghi đè phán quyết của Admin)**

| STT | Tên trường (Column) | Kiểu dữ liệu | Ràng buộc (Constraints)         | Mô tả chi tiết                                                               |
| :-: | :--------------------- | :-------------- | :-------------------------------- | :------------------------------------------------------------------------------ |
|  1  | `id`                 | `INTEGER`     | `PRIMARY KEY AUTOINCREMENT`     | Khóa chính tự tăng của bản ghi ghi đè.                                  |
|  2  | `document_id`        | `TEXT`        | `NOT NULL, FK -> documents(id)` | Mã định danh tài liệu có chứa trích dẫn được ghi đè.              |
|  3  | `citation_index`     | `INTEGER`     | `NOT NULL`                      | Chỉ số vị trí của trích dẫn trong mảng báo cáo của tài liệu.       |
|  4  | `original_status`    | `TEXT`        | `NOT NULL`                      | Nhãn trạng thái ban đầu do bộ máy AI Neuro-Symbolic phán quyết.        |
|  5  | `new_status`         | `TEXT`        | `NOT NULL`                      | Nhãn trạng thái mới do Quản trị viên chỉ định.                        |
|  6  | `reason`             | `TEXT`        | `NOT NULL`                      | Lý do giải trình học thuật/kỹ thuật bắt buộc khi thực hiện ghi đè. |
|  7  | `overridden_by`      | `TEXT`        | `NOT NULL, FK -> users(id)`     | Mã định danh của Quản trị viên thực hiện thao tác.                    |
|  8  | `created_at`         | `TEXT`        | `NOT NULL`                      | Thời điểm thực hiện ghi đè (ISO 8601).                                   |

**Bảng 4.21: Đặc tả chi tiết bảng `system_settings` (Cấu hình tham số thời gian thực)**

| STT | Tên trường (Column) | Kiểu dữ liệu | Ràng buộc (Constraints)     | Mô tả chi tiết                                                                                   |
| :-: | :--------------------- | :-------------- | :---------------------------- | :-------------------------------------------------------------------------------------------------- |
|  1  | `key`                | `TEXT`        | `PRIMARY KEY`               | Tên biến cấu hình (VD: `SIMILARITY_THRESHOLD`, `MAX_WORKERS`).                              |
|  2  | `value`              | `TEXT`        | `NOT NULL`                  | Giá trị hiện hành được lưu dưới dạng chuỗi ký tự.                                     |
|  3  | `value_type`         | `TEXT`        | `NOT NULL`                  | Kiểu dữ liệu đích để ép kiểu khi nạp vào RAM (`float`, `int`, `bool`, `string`). |
|  4  | `category`           | `TEXT`        | `NOT NULL`                  | Nhóm cấu hình: `'thresholds'`, `'pipeline'`, `'cache'`, `'api_keys'`.                    |
|  5  | `label`              | `TEXT`        | `NOT NULL`                  | Tên hiển thị thân thiện trên giao diện `AdminSettings`.                                    |
|  6  | `description`        | `TEXT`        | `NULLABLE`                  | Giải thích chi tiết tác động của tham số đối với Pipeline.                               |
|  7  | `updated_at`         | `TEXT`        | `NOT NULL`                  | Thời điểm chỉnh sửa tham số gần nhất.                                                       |
|  8  | `updated_by`         | `TEXT`        | `NULLABLE, FK -> users(id)` | Mã Quản trị viên thực hiện chỉnh sửa gần nhất.                                            |

**Bảng 4.22: Đặc tả chi tiết bảng `audit_logs` (Nhật ký kiểm toán bảo mật bất biến)**

| STT | Tên trường (Column) | Kiểu dữ liệu | Ràng buộc (Constraints)     | Mô tả chi tiết                                                                                          |
| :-: | :--------------------- | :-------------- | :---------------------------- | :--------------------------------------------------------------------------------------------------------- |
|  1  | `id`                 | `INTEGER`     | `PRIMARY KEY AUTOINCREMENT` | Số thứ tự bản ghi nhật ký kiểm toán tự tăng.                                                     |
|  2  | `timestamp`          | `TEXT`        | `NOT NULL`                  | Thời điểm chính xác diễn ra hành động (đánh chỉ mục `idx_audit_time`).                      |
|  3  | `actor_id`           | `TEXT`        | `NULLABLE`                  | Mã định danh người thực hiện hành động.                                                          |
|  4  | `actor_email`        | `TEXT`        | `NULLABLE`                  | Địa chỉ email của người thực hiện tại thời điểm ghi log.                                       |
|  5  | `action`             | `TEXT`        | `NOT NULL`                  | Mã loại hành động (VD: `USER_ROLE_CHANGE`, `CITATION_OVERRIDE`, `SETTINGS_UPDATE`).             |
|  6  | `target_type`        | `TEXT`        | `NULLABLE`                  | Loại thực thể bị tác động (`user`, `document`, `citation`, `settings`, `cache`, `job`). |
|  7  | `target_id`          | `TEXT`        | `NULLABLE`                  | Mã định danh của thực thể bị tác động.                                                           |
|  8  | `details_json`       | `TEXT`        | `NULLABLE`                  | Chuỗi JSON lưu chi tiết trạng thái trước và sau khi thay đổi (`old_value`, `new_value`).     |
|  9  | `ip_address`         | `TEXT`        | `NULLABLE`                  | Địa chỉ IP của máy khách gửi yêu cầu HTTP.                                                        |

**Bảng 4.23: Đặc tả chi tiết bảng `notifications` (Hệ thống thông báo quản trị)**

| STT | Tên trường (Column) | Kiểu dữ liệu | Ràng buộc (Constraints)     | Mô tả chi tiết                                                                           |
| :-: | :--------------------- | :-------------- | :---------------------------- | :------------------------------------------------------------------------------------------ |
|  1  | `id`                 | `INTEGER`     | `PRIMARY KEY AUTOINCREMENT` | Mã định danh thông báo tự tăng.                                                      |
|  2  | `type`               | `TEXT`        | `NOT NULL, DEFAULT 'info'`  | Mức độ thông báo: `'info'`, `'warning'`, `'error'`, `'success'`.               |
|  3  | `title`              | `TEXT`        | `NOT NULL`                  | Tiêu đề ngắn gọn của thông báo sự kiện hệ thống.                                |
|  4  | `message`            | `TEXT`        | `NOT NULL`                  | Nội dung chi tiết thông báo (VD: cảnh báo bài báo có điểm rủi ro cao $< 50$). |
|  5  | `is_read`            | `INTEGER`     | `NOT NULL, DEFAULT 0`       | Trạng thái đọc: `0` (Chưa đọc), `1` (Đã đọc).                                |
|  6  | `link`               | `TEXT`        | `NULLABLE`                  | Đường dẫn nội bộ giúp Admin nhấp vào để mở nhanh đối tượng liên quan.      |
|  7  | `created_at`         | `TEXT`        | `NOT NULL`                  | Thời điểm phát sinh thông báo.                                                        |

**Bảng 4.24: Đặc tả chi tiết bảng `api_cache` (Bộ nhớ đệm siêu dữ liệu học thuật và Nguồn gốc dữ liệu)**

| STT | Tên trường (Column) | Kiểu dữ liệu | Ràng buộc (Constraints) | Mô tả chi tiết                                                                                 |
| :-: | :--------------------- | :-------------- | :------------------------ | :------------------------------------------------------------------------------------------------ |
|  1  | `query_hash`         | `TEXT`        | `PRIMARY KEY`           | Chuỗi băm SHA-256 (64 ký tự hex) của khóa truy vấn chuẩn hóa.                            |
|  2  | `query_type`         | `TEXT`        | `NOT NULL`              | Phương thức tra cứu: `'doi'` hoặc `'title_search'`.                                      |
|  3  | `source_api`         | `TEXT`        | `NOT NULL`              | Nguồn dữ liệu phản hồi: `'crossref'`, `'semantic_scholar'`, hoặc `'openalex'`.        |
|  4  | `external_id`        | `TEXT`        | `NULLABLE`              | Mã định danh gốc trên nguồn quốc tế (DOI, S2 Paper ID, OpenAlex Work ID).                 |
|  5  | `response_json`      | `TEXT`        | `NOT NULL`              | Chuỗi JSON chứa siêu dữ liệu bài báo và Abstract đã chuẩn hóa.                        |
|  6  | `fields_retrieved`   | `TEXT`        | `NULLABLE`              | Danh sách các trường dữ liệu có mặt trong phản hồi (phục vụ kiểm toán nguồn gốc). |
|  7  | `has_abstract`       | `INTEGER`     | `NOT NULL, DEFAULT 0`   | Cờ đánh dấu nhanh: `1` (Có văn bản Abstract), `0` (Không có Abstract).               |
|  8  | `created_at`         | `TEXT`        | `NOT NULL`              | Thời điểm lưu bản ghi vào bộ nhớ đệm.                                                   |
|  9  | `expires_at`         | `TEXT`        | `NOT NULL`              | Thời điểm hết hạn tự động (mặc định sau `30` ngày kể từ `created_at`).          |
| 10 | `hit_count`          | `INTEGER`     | `NOT NULL, DEFAULT 0`   | Bộ đếm số lần bản ghi đệm này được tái sử dụng thành công.                       |

---

# CHƯƠNG 5. THỰC THI HỆ THỐNG

Chương này trình bày chi tiết kết quả hiện thực hóa hệ thống **Veri-Cite** từ bản thiết kế ở Chương 4 thành sản phẩm phần mềm hoàn chỉnh. Nội dung chương được chia thành hai phần chính: **Phần 5.1** mô tả chi tiết cấu trúc thành phần, bố cục thị giác và luồng tương tác của tầng Giao diện người dùng và Quản trị viên (Front-end); **Phần 5.2** đi sâu vào kiến trúc mã nguồn, danh mục điểm cuối RESTful API, cấu trúc gói tin Request/Response JSON và luồng thực thi kỹ thuật của 7 nhóm dịch vụ lõi tại tầng Máy chủ (Back-end).

---

## 5.1 Phần giao diện (Frontend)

Toàn bộ mã nguồn giao diện được đặt tại thư mục `frontend/src/`, tổ chức theo kiến trúc mô-đun hóa gồm: `components/` (các thành phần giao diện tái sử dụng), `pages/` (các trang nghiệp vụ người dùng và 9 trang quản trị `pages/admin/`), `context/` (`AuthContext.tsx` và `ThemeContext.tsx`), `services/` (`api.ts`) và `types/` (`citation.ts`).

```mermaid
flowchart TD
    App["App.tsx<br/>(React Router v7 + ThemeProvider + AuthProvider)"]
  
    subgraph PublicRoutes["Tuyến đường Công khai (Public Routes)"]
        Login["LoginPage.tsx (/login)"]
        Register["RegisterPage.tsx (/register)"]
    end

    subgraph ProtectedUser["Không gian Người dùng Học thuật (MainLayout + Sidebar)"]
        Dash["DashboardPage.tsx (/)"]
        Upload["FileUpload.tsx & RawTextCheck"]
        SSEModal["AnalysisProgressModal.tsx (SSE Stream)"]
        Report["AnalysisReport.tsx (/report/:id)"]
        Ring["IntegrityRing.tsx"]
        CitTable["CitationsTable.tsx"]
        XAIDrawer["CitationDetailDrawer.tsx"]
        Docs["DocumentsPage.tsx (/documents)"]
        Hist["HistoryPage.tsx (/history)"]
        Settings["SettingsPage.tsx (/settings)"]
    end

    subgraph ProtectedAdmin["Không gian Quản trị Hệ thống (AdminLayout - 9 Phân hệ)"]
        AdmOv["AdminOverview.tsx (/admin)"]
        AdmUsers["AdminUsers.tsx (/admin/users)"]
        AdmDocs["AdminDocuments.tsx (/admin/documents)"]
        AdmCit["AdminCitations.tsx (/admin/citations)"]
        AdmJobs["AdminJobs.tsx (/admin/jobs)"]
        AdmCache["AdminCache.tsx (/admin/cache)"]
        AdmAI["AdminAIModels.tsx (/admin/models)"]
        AdmSet["AdminSettings.tsx (/admin/settings)"]
        AdmAudit["AdminAuditLog.tsx (/admin/audit-logs)"]
    end

    App --> PublicRoutes
    App --> ProtectedUser
    App --> ProtectedAdmin
    Dash --> Upload --> SSEModal --> Report
    Report --> Ring & CitTable & XAIDrawer
```

*Hình 5.1: Sơ đồ cây phân cấp thành phần giao diện (Component Hierarchy) của hệ thống Veri-Cite*

### 5.1.1 Hệ thống thiết kế (Design System) và Trang Đăng nhập / Đăng ký

Nhằm tạo dựng cảm giác tin cậy, nghiêm túc của một công cụ kiểm định học thuật chuyên nghiệp, giao diện Veri-Cite được xây dựng trên nền tảng **Hệ thống Thiết kế Biến CSS Động (`index.css`)**. Hệ thống định nghĩa hai bộ bảng màu đối xứng hoàn hảo:

- **Chế độ Tối (Dark Mode – Mặc định):** Sử dụng nền chính `--bg-primary: #09090B` (Zinc 950), nền thẻ nổi `--bg-elevated: #121215`, viền mảnh `--border-subtle: rgba(255, 255, 255, 0.08)` và điểm nhấn màu Xanh Chàm học thuật (`--accent-primary: #6366F1` – Indigo 500). Chế độ này giúp giảng viên và nghiên cứu viên làm việc liên tục nhiều giờ với các bảng dữ liệu trích dẫn dài mà không bị mỏi mắt.
- **Chế độ Sáng (Light Mode):** Sử dụng nền giấy sáng `--bg-primary: #FAFAFA`, nền thẻ trắng tinh khiết `#FFFFFF` và chữ màu mực đậm `#09090B`, phù hợp khi trình chiếu báo cáo trước hội đồng hoặc chụp ảnh minh họa ấn phẩm.

Tại màn hình **Đăng nhập (`LoginPage.tsx`)** và **Đăng ký (`RegisterPage.tsx`)**, bố cục được chia thành hai cột cân đối trên màn hình lớn:

- **Cột bên trái (Hero Branding Panel):** Hiển thị biểu trưng khiên bảo vệ liêm chính học thuật của Veri-Cite, khẩu hiệu *"Neuro-Symbolic Scientific Citation Verification Engine"* cùng 3 thẻ tóm tắt năng lực cốt lõi: (1) Xác thực đa nguồn CrossRef, Semantic Scholar, OpenAlex; (2) Kiểm tra tương đồng ngữ nghĩa sâu bằng Sentence-BERT & Cross-Encoder NLI; và (3) Giải thích minh bạch từng phán quyết theo chuẩn XAI.
- **Cột bên phải (Authentication Card):** Chứa biểu mẫu nhập liệu có kiểm tra lỗi thời gian thực, nút ẩn/hiện mật khẩu, bộ chọn vai trò học thuật (`Student / Researcher` hoặc `Lecturer / Reviewer`) khi đăng ký mới và thông báo phản hồi rõ ràng khi sai thông tin xác thực hoặc khi tài khoản bị khóa.

### 5.1.2 Giao diện Bảng điều khiển người dùng (Dashboard) và Khu vực tải tệp (FileUpload)

Sau khi đăng nhập thành công, người dùng được đưa tới **Bảng điều khiển trung tâm (`DashboardPage.tsx`)**. Giao diện được thiết kế theo bố cục lưới hiện đại gồm 3 khu vực chức năng chính như minh họa tại **Hình 5.2**:

```
+-----------------------------------------------------------------------------------+
| [Logo] VERI-CITE    [Dashboard] [Documents] [History] [Settings]   [Theme] [User] |
+-----------------------------------------------------------------------------------+
|  CHÀO MỪNG TRỞ LẠI, LÊ VĂN TRIỀU AN                                               |
|  +-----------------+ +-----------------+ +-----------------+ +-----------------+  |
|  | Tổng tài liệu   | | Điểm TB Liêm    | | Trích dẫn đã    | | Phát hiện Ảo    |  |
|  | đã kiểm định    | | chính Học thuật | | xác thực (91%)  | | giác / Đáng ngờ |  |
|  |       24        | |     88.4 / 100  | |       412       | |       19        |  |
|  +-----------------+ +-----------------+ +-----------------+ +-----------------+  |
|                                                                                   |
|  +-----------------------------------------------+ +---------------------------+  |
|  | KHU VỰC TẢI LÊN & KIỂM CHỨNG TÀI LIỆU (PDF)   | | TÀI LIỆU KIỂM ĐỊNH GẦN ĐÂY|  |
|  |  +-----------------------------------------+  | | 1. Thesis_Draft_v3.pdf    |  |
|  |  |        [Biểu tượng Đám mây PDF]         |  | |    Điểm: 92.0 (EXCELLENT) |  |
|  |  |   Kéo thả tệp PDF bài báo / khóa luận   |  | | ------------------------- |  |
|  |  |     hoặc Nhấp để chọn tệp (≤ 20 MB)     |  | | 2. Survey_LLM_2025.pdf    |  |
|  |  +-----------------------------------------+  | |    Điểm: 64.0 (REVIEW)    |  |
|  |  Chuẩn trích dẫn: (•) Auto ( ) IEEE ( ) APA 7 | | ------------------------- |  |
|  |  [      🚀 BẮT ĐẦU KIỂM CHỨNG NGAY      ]  | | 3. AI_Healthcare_VN.pdf   |  |
|  +-----------------------------------------------+ |    Điểm: 85.0 (GOOD)      |  |
|                                                    +---------------------------+  |
+-----------------------------------------------------------------------------------+
```

*Hình 5.2: Bố cục khung dây (Wireframe) chi tiết của Bảng điều khiển người dùng và khu vực tải tệp (`DashboardPage`)*

1. **Hàng Thẻ Chỉ số Nhanh (KPI Summary Row):** Gồm 4 thẻ thống kê tổng hợp dữ liệu thực tế từ lịch sử của người dùng: Tổng số tài liệu đã kiểm tra, Điểm Liêm chính Học thuật trung bình, Tổng số trích dẫn hợp lệ (`VERIFIED`) và Tổng số trích dẫn có dấu hiệu bất thường (`SUSPICIOUS` + `HALLUCINATED`).
2. **Thành phần Tải tệp التương tác (`FileUpload.tsx`):** Hỗ trợ kéo thả tệp trực tiếp (`Drag-and-Drop` HTML5 API), tự động kiểm tra định dạng `.pdf` và giới hạn kích thước `20 MB`. Người dùng có thể chọn chế độ tự động nhận diện chuẩn trích dẫn (`Auto-detect`) hoặc chỉ định rõ chuẩn `IEEE` / `APA 7`, hoặc chuyển sang tab **"Raw Text Check"** để dán trực tiếp một đoạn văn kèm danh mục tài liệu tham khảo nhằm kiểm tra nhanh một vài câu vừa viết.
3. **Danh sách Tài liệu Gần đây (Recent Verifications Panel):** Hiển thị 5 bài báo vừa được phân tích gần nhất kèm huy hiệu điểm số màu sắc tương ứng, cho phép nhấp vào để mở lại ngay báo cáo mà không cần chạy lại Pipeline.

### 5.1.3 Giao diện Hộp thoại tiến trình phân tích thời gian thực SSE (`AnalysisProgressModal`)

Ngay khi người dùng nhấn nút bắt đầu kiểm chứng và máy chủ trả về mã định danh tác vụ `job_id`, thành phần **`AnalysisProgressModal.tsx`** sẽ xuất hiện dưới dạng lớp phủ kính mờ (`backdrop-blur-md`) ở chính giữa màn hình. Thay vì hiển thị một vòng xoay đơn điệu, hộp thoại này lắng nghe trực tiếp các gói tin JSON từ luồng SSE (`GET /api/v1/jobs/{job_id}/stream`) để trực quan hóa tiến trình đi qua từng tầng của kiến trúc Neuro-Symbolic như minh họa tại **Hình 5.3**.

```mermaid
flowchart LR
    subgraph ModalUI["Hộp thoại AnalysisProgressModal (Cập nhật trực tiếp qua SSE)"]
        direction TB
        Header["Đang kiểm chứng: 'Bao_Cao_Khoa_Luan_2026.pdf'<br/>Thanh tiến trình tổng thể: [████████████████░░░░] 82%"]
        S1["✅ Tầng 1: Bóc tách PDF & Ánh xạ cấu trúc (Hoàn tất - Phát hiện 32 trích dẫn)"]
        S2["✅ Tầng 2: Xác thực Siêu dữ liệu CrossRef / S2 / OpenAlex (Hoàn tất)"]
        S3["🔄 Tầng 3: Kiểm chứng Ngữ nghĩa Sentence-BERT & Cross-Encoder NLI (Đang chạy...)"]
        S4["⏳ Tầng 4: Suy diễn Luật Neuro-Symbolic & Khởi tạo Giải thích XAI (Đang chờ)"]
        Header --> S1 --> S2 --> S3 --> S4
    end
```

*Hình 5.3: Mô hình hiển thị tiến trình 4 tầng trực quan trong hộp thoại `AnalysisProgressModal`*

Mỗi tầng trong 4 tầng được biểu diễn bằng một dòng trạng thái có biểu tượng động: dấu tích xanh lục (`CheckCircle2`) cho các tầng đã hoàn thành, biểu tượng xoay màu chàm (`Loader2 animate-spin`) kèm thông điệp chi tiết từ máy chủ cho tầng đang thực thi, và biểu tượng đồng hồ chờ màu xám cho các tầng kế tiếp. Khi tiến độ đạt `100%`, hộp thoại hiển thị hoạt ảnh hoàn tất trong 600 mili-giây trước khi tự động chuyển người dùng vào màn hình báo cáo.

### 5.1.4 Giao diện Báo cáo kiểm định (`AnalysisReport`), `IntegrityRing` và `CitationDetailDrawer`

Màn hình **Báo cáo Kiểm định Chi tiết (`AnalysisReport.tsx`)** là nơi hội tụ toàn bộ giá trị phân tích của hệ thống Veri-Cite. Giao diện được thiết kế tối ưu cho việc thẩm định học thuật chuyên sâu với 3 thành phần tương tác cốt lõi (xem **Hình 5.4** và **Hình 5.5**):

1. **Vòng tròn Điểm số Liêm chính Học thuật (`IntegrityRing.tsx`) và Thẻ Phân bố Trạng thái:**
   Sử dụng đồ họa vector `SVG` với hiệu ứng chuyển động mượt mà (`stroke-dashoffset transition`) để vẽ vòng cung biểu diễn điểm số từ `0` đến `100`. Màu sắc của vòng cung tự động biến đổi theo mức xếp hạng: Xanh ngọc lục bảo (`#10B981`) cho mức `EXCELLENT` ($\ge 90$), Xanh chàm (`#6366F1`) cho mức `GOOD` ($75-89$), Vàng hổ phách (`#F59E0B`) cho mức `NEEDS_REVIEW` ($50-74$) và Đỏ hồng (`#F43F5E`) cho mức `HIGH_RISK` ($< 50$). Bên cạnh vòng tròn là 4 thẻ thống kê số lượng trích dẫn theo từng nhãn trạng thái, đóng vai trò như các nút lọc nhanh khi người dùng nhấp chuột vào.
2. **Bảng Danh sách Trích dẫn Tương tác (`CitationsTable.tsx`):**
   Hiển thị danh sách toàn bộ các mục trích dẫn trong bài báo với các cột thông tin súc tích: Ký hiệu trích dẫn (`[1]` hoặc `(Author, Year)`), Tiêu đề & Tác giả bài báo được trích dẫn, Nguồn xác thực (`CrossRef`, `Semantic Scholar`, `OpenAlex` kèm liên kết mở trực tiếp bài gốc qua DOI), Điểm tương đồng ngữ nghĩa SBERT (hiển thị bằng thanh tiến trình thu nhỏ kèm con số phần trăm), Nhãn trạng thái ngữ nghĩa và Mã luật kích hoạt.

```
+-----------------------------------------------------------------------------------+
| 📄 Bao_Cao_Khoa_Luan_TDTU.pdf          [Tải lại] [Xuất PDF: Tóm tắt | Đầy đủ]     |
+-----------------------------------------------------------------------------------+
|  +-----------------------+  +-----------------------+ +-----------------------+   |
|  |     ╭───────────╮     |  | ✅ VERIFIED (Hợp lệ)  | | ⚠️ SUSPICIOUS (Đáng ngờ)|  |
|  |    │   85.0 /100 │    |  |      26 trích dẫn     | |       3 trích dẫn     |   |
|  |     ╰───────────╯     |  +-----------------------+ +-----------------------+   |
|  |   Hạng: GOOD (Tốt)    |  +-----------------------+ +-----------------------+   |
|  |   Thời gian: 1.84s    |  | ❌ HALLUCINATED (Ảo)  | | ❓ UNVERIFIABLE       |   |
|  |   Chuẩn: IEEE         |  |       1 trích dẫn     | |       2 trích dẫn     |   |
|  +-----------------------+  +-----------------------+ +-----------------------+   |
+-----------------------------------------------------------------------------------+
| Bộ lọc: [Tất cả (32)] [Verified (26)] [Suspicious (3)] [Hallucinated (1)] [🔍 Tìm]|
+-----------------------------------------------------------------------------------+
| Ký hiệu | Tài liệu tham khảo & Tác giả        | Nguồn API | Điểm SBERT | Trạng thái|
|---------|-------------------------------------|-----------|------------|-----------|
| [1]     | Attention Is All You Need (2017)    | CrossRef  | ████░ 78%  | VERIFIED  |
| [2]     | Deep Residual Learning... (2019*)   | S2 API    | ████░ 81%  | SUSPICIOUS|
| [3]     | Quantum Neural Hallucination (2024) | Không có  | ░░░░░  0%  | HALLUCIN. |
| [7]     | (Không có trong mục TLTK cuối bài)  | Ghost Ref | ░░░░░  0%  | HALLUCIN. |
+-----------------------------------------------------------------------------------+
```

*Hình 5.4: Bố cục màn hình Báo cáo kiểm định chi tiết (`AnalysisReport`), vòng điểm `IntegrityRing` và bảng `CitationsTable`*

3. **Ngăn kéo Giải thích Chi tiết XAI (`CitationDetailDrawer.tsx`):**
   Khi người dùng nhấp vào bất kỳ dòng nào trong bảng (ví dụ dòng `[2]` hoặc `[3]`), một ngăn kéo trượt rộng `540px` sẽ mở ra từ cạnh phải màn hình (xem **Hình 5.5**). Ngăn kéo này trình bày đầy đủ chuỗi bằng chứng theo chuẩn **Explainable AI (XAI)**:
   - **Khối 1 – Phán quyết và Luật kích hoạt:** Hiển thị nhãn trạng thái lớn, mã luật biểu tượng (ví dụ: `RULE_05_CONTEXT_MISMATCH` hoặc `RULE_01_FABRICATED`) và bản tóm tắt lý do bằng ngôn ngữ tự nhiên dễ hiểu.
   - **Khối 2 – Đối sánh Văn cảnh Ngữ nghĩa (Side-by-Side Semantic Comparison):** Đặt câu khẳng định của tác giả trong bài báo (*In-text Claim Context*) nằm ngay cạnh câu có độ tương đồng cao nhất được trích ra từ Abstract của bài báo gốc (*Best Matching Sentence from Original Abstract*), kèm theo chỉ số Cosine Similarity (`0.31 < 0.45`), nhãn suy diễn `Cross-Encoder NLI` (`CONTRADICTION: 84.2%`) và huy hiệu `Multilingual Routed` (nếu là văn bản tiếng Việt đối sánh xuyên ngôn ngữ sang tiếng Anh).
   - **Khối 3 – Đối chiếu Siêu dữ liệu Học thuật:** So sánh từng trường thông tin giữa văn bản người dùng viết và dữ liệu chuẩn từ CrossRef/Semantic Scholar/OpenAlex (làm nổi bật màu vàng nếu năm xuất bản bị lệch như `2019` so với năm gốc `2016`).
   - **Khối 4 – Chuỗi Lý luận từng bước (Reasoning Chain) & Khuyến nghị khắc phục:** Liệt kê danh sách các bước kiểm tra từ Tầng 1 đến Tầng 4 và đưa ra lời khuyên cụ thể để tác giả sửa lại câu trích dẫn.

```
+-------------------------------------------------------------------+
| CHI TIẾT KIỂM ĐỊNH TRÍCH DẪN [2]                           [Đóng X]|
+-------------------------------------------------------------------+
| Trạng thái: [⚠️ SUSPICIOUS - ĐÁNG NGỜ]   Luật: RULE_05_CONTEXT    |
| Tóm tắt XAI: Bài báo gốc tồn tại trên Semantic Scholar nhưng nội  |
| dung câu trích dẫn trong bài mâu thuẫn với kết luận của Abstract. |
|-------------------------------------------------------------------|
| 1. ĐỐI SÁNH NGỮ NGHĨA CHUYÊN SÂU (TẦNG 3 - NEURO & NLI)          |
| • Mô hình sử dụng: paraphrase-multilingual-MiniLM-L12-v2 (Việt-Anh)|
| • Độ tương đồng Cosine cực đại: 0.342 (Ngưỡng yêu cầu: ≥ 0.450)   |
| • Suy diễn NLI: CONTRADICTION (82.4%) | ENTAILMENT (6.1%)         |
|                                                                   |
| [Câu khẳng định trong bài của bạn (Trang 4)]:                     |
| "Theo nghiên cứu [2], việc tăng chiều sâu mạng CNN quá 50 lớp     |
|  luôn làm suy giảm độ chính xác không thể khắc phục trên ImageNet"|
|                                                                   |
| [Câu bằng chứng khớp nhất trong Abstract bài báo gốc]:            |
| "We explicitly reformulate the layers as learning residual        |
|  functions... residual networks with 152 layers achieve 3.57%     |
|  error on the ImageNet test set."                                 |
|-------------------------------------------------------------------|
| 2. CHUỖI SUY DIỄN NEURO-SYMBOLIC (TẦNG 4 - XAI REASONING CHAIN)   |
| [✓] Tầng 1: Ánh xạ hợp lệ ký hiệu [2] tới mục TLTK số 2.          |
| [✓] Tầng 2: Tìm thấy bài báo gốc qua DOI 10.1109/CVPR.2016.90.    |
| [!] Tầng 3: Điểm tương đồng 0.342 thấp hơn ngưỡng 0.450 và NLI    |
|             phát hiện mâu thuẫn trực tiếp (Contradiction).        |
| [→] Khuyến nghị: Kiểm tra lại luận điểm tại trang 4 để phản ánh   |
|             đúng cơ chế kết nối tắt (Residual Learning) của [2].  |
+-------------------------------------------------------------------+
```

*Hình 5.5: Cấu trúc hiển thị bằng chứng đối sánh ngữ nghĩa và chuỗi giải thích XAI trong `CitationDetailDrawer`*

### 5.1.5 Giao diện Quản lý tài liệu (`Documents`), Lịch sử (`History`) và Cài đặt (`Settings`)

Bên cạnh luồng kiểm chứng chính, không gian người dùng còn cung cấp 3 trang công cụ hỗ trợ quản lý học thuật cá nhân:

- **Trang Quản lý Tài liệu (`DocumentsPage.tsx`):** Hiển thị toàn bộ kho tài liệu PDF mà người dùng đã tải lên dưới dạng bảng hoặc lưới thẻ. Người dùng có thể tìm kiếm theo tên tệp, lọc theo mức xếp hạng (`EXCELLENT`, `GOOD`, `NEEDS_REVIEW`, `HIGH_RISK`), mở xem lại báo cáo, tải xuống bản báo cáo PDF hoặc xóa các bản nháp không còn sử dụng.
- **Trang Lịch sử Kiểm chứng (`HistoryPage.tsx`):** Trình bày dòng thời gian (Timeline) các lần kiểm tra tài liệu theo thứ tự thời gian, giúp sinh viên theo dõi sự tiến bộ của Điểm Liêm chính Học thuật qua từng phiên bản sửa đổi khóa luận (ví dụ: từ `62.0` điểm ở bản nháp 1 lên `94.0` điểm ở bản nộp chính thức).
- **Trang Cài đặt Cá nhân (`SettingsPage.tsx`):** Cho phép người dùng cập nhật họ tên, thay đổi mật khẩu bảo mật, chuyển đổi giao diện Sáng/Tối (`Dark / Light Mode`) và thiết lập chuẩn trích dẫn mặc định ưu tiên cho tài khoản của mình.

### 5.1.6 Giao diện Quản trị viên (`Admin Panel` – 9 phân hệ chuyên biệt)

Khi đăng nhập bằng tài khoản có vai trò `role == "admin"`, hệ thống mở khóa quyền truy cập vào **Trung tâm Quản trị Hệ thống (`AdminLayout.tsx`)** tại đường dẫn `/admin`. Giao diện quản trị được thiết kế với thanh điều hướng bên trái gồm **9 phân hệ chuyên biệt** (xem **Hình 5.6** và **Hình 5.7**):

1. **Tổng quan Hệ thống (`AdminOverview.tsx` – `/admin`):** Hiển thị 6 thẻ KPI toàn cục (Tổng số người dùng, Tổng số tài liệu, Tổng số trích dẫn đã kiểm định, Điểm trung bình toàn hệ thống, Tỷ lệ phát hiện ảo giác và Tỷ lệ trúng bộ nhớ đệm Cache Hit Rate), biểu đồ xu hướng tải lên theo ngày và bảng cảnh báo nhanh các tài liệu có mức rủi ro cao (`HIGH_RISK`).
2. **Quản lý Người dùng & RBAC (`AdminUsers.tsx` – `/admin/users`):** Cung cấp bảng danh sách người dùng có phân trang, tìm kiếm theo email/họ tên, lọc theo vai trò. Admin có thể đổi vai trò trực tiếp bằng hộp chọn, khóa/mở khóa tài khoản, đặt lại mật khẩu hoặc xóa người dùng kèm hộp thoại chuyển quyền sở hữu tài liệu.
3. **Quản lý Tài liệu Toàn cục (`AdminDocuments.tsx` – `/admin/documents`):** Cho phép Admin xem tài liệu của mọi người dùng, lọc theo khoảng điểm số, chọn nhiều dòng để xóa hàng loạt (`Bulk Delete`) hoặc kích hoạt phân tích lại (`Re-verify`).
4. **Thanh tra & Ghi đè Trích dẫn (`AdminCitations.tsx` – `/admin/citations`):** Công cụ chuyên sâu giúp Admin rà soát toàn bộ các trích dẫn trên hệ thống, xuất dữ liệu ra tệp CSV và thực hiện nghiệp vụ **Ghi đè phán quyết (`Citation Override`)** kèm nhập lý do kiểm toán bắt buộc.
5. **Giám sát Tiến trình & Hàng đợi (`AdminJobs.tsx` – `/admin/jobs`):** Hiển thị trực tiếp các tác vụ trong `JobManager`, biểu đồ phân rã thời gian xử lý trung bình của Tầng 1, Tầng 2, Tầng 3, Tầng 4 và nút hủy tác vụ đang chạy.
6. **Quản lý Bộ nhớ đệm API (`AdminCache.tsx` – `/admin/cache`):** Thống kê dung lượng tệp `api_cache.db`, phân bố bản ghi theo 3 nguồn (`CrossRef`, `Semantic Scholar`, `OpenAlex`), số lượng bản ghi có Abstract và cung cấp nút xóa các bản ghi hết hạn (`Clear Expired`) hoặc làm sạch theo nguồn.
7. **Sức khỏe Mô hình AI (`AdminAIModels.tsx` – `/admin/models`):** Giám sát trạng thái nạp trong bộ nhớ (`Loaded` / `Lazy Pending`) của 3 mô hình học sâu (`all-MiniLM-L6-v2`, `paraphrase-multilingual-MiniLM-L12-v2`, `nli-MiniLM2-L6-H768`), dung lượng RAM tiêu thụ và nút bấm **"Run Live Benchmark"** để đo độ trễ suy luận thực tế (tính bằng mili-giây) ngay trên máy chủ.
8. **Cấu hình Hệ thống Thời gian thực (`AdminSettings.tsx` – `/admin/settings`):** Giao diện điều chỉnh trực tiếp các ngưỡng toán học (`SIMILARITY_THRESHOLD`, `SIMILARITY_HIGH_THRESHOLD`, `YEAR_TOLERANCE`, `MAX_WORKERS`, `CACHE_TTL_DAYS`, `MULTILINGUAL_AUTO_ROUTING`, `GEMINI_API_KEY`) và áp dụng nóng vào `DocumentPipelineService`.
9. **Nhật ký Kiểm toán Bảo mật (`AdminAuditLog.tsx` – `/admin/audit-logs`):** Bảng tra cứu lịch sử mọi thao tác quản trị theo thời gian thực, hỗ trợ lọc theo loại hành động, người thực hiện, khoảng thời gian và xuất toàn bộ nhật ký ra tệp CSV phục vụ thanh tra bảo mật.

```
+-----------------------------------------------------------------------------------+
| 🛡️ VERI-CITE ADMIN PANEL                          [Thông báo 🔔 3] [Admin: Triều An]|
+----------------------+------------------------------------------------------------+
| ĐIỀU HƯỚNG QUẢN TRỊ  | PHÂN HỆ 1: TỔNG QUAN HỆ THỐNG (SYSTEM OVERVIEW)            |
|                      | +----------------+ +----------------+ +------------------+ |
| [•] 1. Overview      | | Tổng Người dùng| | Tổng Tài liệu  | | Tổng Trích dẫn   | |
| [ ] 2. Users & RBAC  | |       48       | |      312       | |      6,480       | |
| [ ] 3. Documents     | +----------------+ +----------------+ +------------------+ |
| [ ] 4. Citations     | +----------------+ +----------------+ +------------------+ |
| [ ] 5. Jobs & Queue  | | Điểm TB Hệthống| | Tỷ lệ Ảo giác  | | API Cache Hit    | |
| [ ] 6. API Cache     | |   84.6 / 100   | |     6.8%       | |     89.4%        | |
| [ ] 7. AI Models     | +----------------+ +----------------+ +------------------+ |
| [ ] 8. Configuration |                                                            |
| [ ] 9. Audit Logs    | HIỆU NĂNG TRUNG BÌNH 4 TẦNG PIPELINE (MS / TÀI LIỆU)       |
|                      | • Tầng 1 (Parser):   32.2 ms  [███░░░░░░░░░░░░░░░░░] 14.0% |
| -------------------- | • Tầng 2 (API/Cache): 4.7 ms  [█░░░░░░░░░░░░░░░░░░░]  2.0% |
| [← Về trang User UI] | • Tầng 3 (SBERT/NLI):191.6 ms [████████████████░░░░] 83.6% |
|                      | • Tầng 4 (Rules/XAI): 0.8 ms  [░░░░░░░░░░░░░░░░░░░░]  0.4% |
+----------------------+------------------------------------------------------------+
```

*Hình 5.6: Bố cục giao diện Trung tâm Quản trị Hệ thống (`AdminOverview` và thanh điều hướng 9 phân hệ)*

```
+-----------------------------------------------------------------------------------+
| PHÂN HỆ 4 & 8: GHI ĐÈ TRÍCH DẪN (OVERRIDE) & CẤU HÌNH THỜI GIAN THỰC (HOT-RELOAD) |
+-----------------------------------------+-----------------------------------------+
| HỘP THOẠI GHI ĐÈ PHÁN QUYẾT TRÍCH DẪN   | CẤU HÌNH NGƯỠNG TOÁN HỌC NEURO-SYMBOLIC |
| • Tài liệu: Thesis_52300002.pdf         | • Ngưỡng tương đồng thấp (SBERT Low):   |
| • Ký hiệu trích dẫn: [14]               |   [=======●============] 0.45           |
| • Trạng thái AI gốc: [⚠️ SUSPICIOUS]     | • Ngưỡng tương đồng cao (SBERT High):   |
| • Chọn trạng thái mới:                  |   [=============●======] 0.65           |
|   (•) ✅ VERIFIED (Đã xác thực)          | • Dung sai năm xuất bản (Year Tolerance)|
|   ( ) ❌ HALLUCINATED                    |   [ ± 1 năm ]                           |
| • Lý do giải trình kiểm toán (Bắt buộc):| • Tự động định tuyến Đa ngôn ngữ (Việt):|
|   +-----------------------------------+ |   [ BẬT (Enabled) ✅ ]                  |
|   | Đã kiểm tra sách giáo trình bản   | | • Số luồng xử lý song song (Workers):   |
|   | in tại thư viện TDTU, trang 112.  | |   [ 4 luồng ]                           |
|   +-----------------------------------+ |                                         |
| [ Hủy bỏ ]   [ Lưu Ghi đè & Tính điểm ] | [ Khôi phục Mặc định ] [ Lưu & Áp dụng ]|
+-----------------------------------------+-----------------------------------------+
```

*Hình 5.7: Giao diện Hộp thoại Ghi đè phán quyết (`Citation Override`) và Bảng Cấu hình thời gian thực (`AdminSettings`)*

---

## 5.2 Phần hệ thống (Backend & Core Engine Services)

Toàn bộ tầng máy chủ của Veri-Cite được đặt tại thư mục `backend/app/`, được thiết kế theo kiến trúc hướng dịch vụ (Service-Oriented Architecture) với sự phân tách rạch ròi giữa các bộ định tuyến API (`api/v1/endpoints/`), tầng điều phối (`services/`), 4 mô-đun lõi Neuro-Symbolic (`modules/`) và tầng lưu trữ (`db/`). Sơ đồ cấu trúc gói phần mềm của Back-end được minh họa tại **Hình 5.8**.

```mermaid
flowchart TB
    Main["main.py<br/>(FastAPI App Factory, CORS, Lifespan Startup)"]
    Router["api/v1/router.py<br/>(Hợp nhất toàn bộ tiền tố /api/v1)"]

    subgraph Endpoints["Tầng Điểm cuối Giao tiếp (api/v1/endpoints/)"]
        EP_Auth["auth.py<br/>(/auth/*)"]
        EP_Upload["upload.py<br/>(/upload)"]
        EP_Analysis["analysis.py<br/>(/analysis/*)"]
        EP_Reports["reports.py<br/>(/reports/*)"]
        EP_Jobs["jobs.py<br/>(/jobs/* & SSE)"]
        EP_Admin["admin.py<br/>(/admin/* - 28 APIs)"]
    end

    subgraph Services["Tầng Dịch vụ Điều phối (services/)"]
        PipeSvc["pipeline_service.py<br/>(DocumentPipelineService)"]
        JobSvc["job_manager.py<br/>(JobManager & ThreadPool)"]
    end

    subgraph CoreModules["4 Mô-đun Lõi Neuro-Symbolic (modules/)"]
        M1["parser/<br/>(PDFExtractor, RefParser, InTextParser, CitationMapper)"]
        M2["validator/<br/>(VerificationService, CrossRef, S2, OpenAlex, FuzzyMatcher, CacheManager)"]
        M3["neuro_checker/<br/>(TextEmbedder, SimilarityChecker, NLIChecker)"]
        M4["decision_engine/<br/>(NeuroSymbolicRuleEngine, ScoreCalculator, ExplanationGenerator, PDFGen)"]
    end

    subgraph DataLayer["Tầng Cơ sở dữ liệu & Cấu hình (db/ & core/)"]
        DocStore["db/document_store.py<br/>(SQLite WAL DocumentStore)"]
        Config["core/config.py & security.py<br/>(Pydantic Settings, JWT, Bcrypt)"]
    end

    Main --> Router --> Endpoints
    Endpoints --> Services & DataLayer
    PipeSvc --> M1 & M2 & M3 & M4
    PipeSvc --> DataLayer
```

*Hình 5.8: Cấu trúc tổ chức mô-đun dịch vụ trong `backend/app/` của hệ thống Veri-Cite*

Trước khi đi vào chi tiết từng dịch vụ, **Bảng 5.1** tổng hợp danh mục đầy đủ các điểm cuối RESTful API (API Endpoints) được hiện thực hóa trong hệ thống.

**Bảng 5.1: Tổng hợp toàn bộ các điểm cuối RESTful API (API Endpoints) của hệ thống Veri-Cite**

| Nhóm dịch vụ                | Phương thức | Đường dẫn Endpoint (URL Path)                         | Quyền hạn | Mô tả chức năng nghiệp vụ                                                |
| :----------------------------- | :------------: | :-------------------------------------------------------- | :---------: | :----------------------------------------------------------------------------- |
| **1. Auth Service**      |    `POST`    | `/api/v1/auth/register`                                 |   Public   | Đăng ký tài khoản mới và nhận mã thông báo JWT.                     |
| **1. Auth Service**      |    `POST`    | `/api/v1/auth/login`                                    |   Public   | Xác thực Email/Mật khẩu và cấp phát mã thông báo JWT.                |
| **1. Auth Service**      |    `GET`    | `/api/v1/auth/me`                                       | User/Admin | Lấy thông tin hồ sơ của người dùng đang đăng nhập.                 |
| **1. Auth Service**      |    `PUT`    | `/api/v1/auth/me`                                       | User/Admin | Cập nhật họ tên hoặc đổi mật khẩu cá nhân.                          |
| **2. Upload & Pipeline** |    `POST`    | `/api/v1/upload`                                        | User/Admin | Tải tệp PDF lên máy chủ và khởi tạo Job kiểm chứng 4 tầng.          |
| **2. Upload & Pipeline** |    `POST`    | `/api/v1/analysis/verify-text`                          | User/Admin | Kiểm chứng trực tiếp văn bản thô (Body + References) đồng bộ.        |
| **3. Modular Tier APIs** |    `POST`    | `/api/v1/analysis/parse`                                | User/Admin | Chạy độc lập Tầng 1 (Bóc tách & Ánh xạ trích dẫn).                  |
| **3. Modular Tier APIs** |    `POST`    | `/api/v1/analysis/validate`                             | User/Admin | Chạy độc lập Tầng 2 (Xác thực siêu dữ liệu qua 3 cổng API).         |
| **3. Modular Tier APIs** |    `POST`    | `/api/v1/analysis/similarity`                           | User/Admin | Chạy độc lập Tầng 3 (Đo tương đồng SBERT & suy diễn NLI).           |
| **4. Jobs & SSE**        |    `GET`    | `/api/v1/jobs/{job_id}`                                 | User/Admin | Truy vấn trạng thái và phần trăm tiến độ hiện tại của một Job.    |
| **4. Jobs & SSE**        |    `GET`    | `/api/v1/jobs/{job_id}/stream`                          | User/Admin | Mở luồng sự kiện thời gian thực (`text/event-stream` – SSE).          |
| **5. Reports Service**   |    `GET`    | `/api/v1/reports`                                       | User/Admin | Lấy danh sách tài liệu và điểm số của người dùng hiện tại.       |
| **5. Reports Service**   |    `GET`    | `/api/v1/reports/stats`                                 | User/Admin | Lấy số liệu thống kê tổng hợp trên Dashboard người dùng.            |
| **5. Reports Service**   |    `GET`    | `/api/v1/reports/{doc_id}`                              | User/Admin | Lấy toàn bộ báo cáo JSON chi tiết 4 tầng của một tài liệu.          |
| **5. Reports Service**   |    `GET`    | `/api/v1/reports/{doc_id}/export-pdf`                   | User/Admin | Kết xuất báo cáo kiểm định ra tệp PDF (`summary` hoặc `full`).    |
| **5. Reports Service**   |   `DELETE`   | `/api/v1/reports/{doc_id}`                              | User/Admin | Xóa một tài liệu và báo cáo của người dùng.                         |
| **6. Admin Users**       |    `GET`    | `/api/v1/admin/overview`                                | Admin Only | Lấy toàn bộ chỉ số KPI và thống kê tổng quan hệ thống.              |
| **6. Admin Users**       |    `GET`    | `/api/v1/admin/users`                                   | Admin Only | Liệt kê, tìm kiếm và lọc danh sách người dùng có phân trang.       |
| **6. Admin Users**       |   `PATCH`   | `/api/v1/admin/users/{id}/role`                         | Admin Only | Thay đổi vai trò RBAC (`student`, `lecturer`, `admin`).               |
| **6. Admin Users**       |   `PATCH`   | `/api/v1/admin/users/{id}/status`                       | Admin Only | Khóa hoặc mở khóa tài khoản người dùng (`is_active`).               |
| **6. Admin Users**       |    `POST`    | `/api/v1/admin/users/{id}/reset-password`               | Admin Only | Đặt lại mật khẩu mới cho người dùng.                                  |
| **6. Admin Users**       |   `DELETE`   | `/api/v1/admin/users/{id}`                              | Admin Only | Xóa tài khoản kèm tùy chọn chuyển giao tài liệu (`transfer_to`).    |
| **7. Admin Content/Ops** |    `GET`    | `/api/v1/admin/documents`                               | Admin Only | Quản lý toàn bộ tài liệu trên hệ thống theo bộ lọc đa chiều.      |
| **7. Admin Content/Ops** |    `POST`    | `/api/v1/admin/documents/bulk-delete`                   | Admin Only | Xóa hàng loạt nhiều tài liệu cùng lúc.                                 |
| **7. Admin Content/Ops** |    `POST`    | `/api/v1/admin/documents/{id}/reverify`                 | Admin Only | Kích hoạt chạy lại Pipeline kiểm chứng cho tài liệu.                   |
| **7. Admin Content/Ops** |    `GET`    | `/api/v1/admin/citations`                               | Admin Only | Tra cứu trích dẫn toàn cục và xuất dữ liệu CSV.                       |
| **7. Admin Content/Ops** |    `POST`    | `/api/v1/admin/documents/{id}/citations/{idx}/override` | Admin Only | Ghi đè trạng thái trích dẫn và tự động tính lại điểm tài liệu. |
| **7. Admin Content/Ops** |  `GET/POST`  | `/api/v1/admin/jobs` & `.../cancel`                   | Admin Only | Giám sát hàng đợi tác vụ, xem độ trễ 4 tầng và hủy tác vụ.      |
| **7. Admin Content/Ops** |  `GET/DEL`  | `/api/v1/admin/cache/stats` & `/clear`                | Admin Only | Xem thống kê bộ nhớ đệm `api_cache.db` và dọn dẹp Cache.            |
| **7. Admin Content/Ops** |  `GET/POST`  | `/api/v1/admin/models/status` & `/test`               | Admin Only | Kiểm tra trạng thái nạp RAM và chạy Benchmark 3 mô hình AI.            |
| **7. Admin Content/Ops** |  `GET/PUT`  | `/api/v1/admin/settings`                                | Admin Only | Đọc và cập nhật nóng các ngưỡng cấu hình hệ thống.                |
| **7. Admin Content/Ops** |    `GET`    | `/api/v1/admin/audit-logs`                              | Admin Only | Truy vấn và xuất nhật ký kiểm toán bảo mật bất biến.                |

Dưới đây là đặc tả kỹ thuật chi tiết, cấu trúc gói tin Request/Response và luồng thực thi của từng dịch vụ.

---

### 5.2.1 Dịch vụ Xác thực và Phân quyền (Auth & Security Service)

Dịch vụ Xác thực được hiện thực hóa tại tệp `backend/app/api/v1/endpoints/auth.py` và `backend/app/core/security.py`, chịu trách nhiệm quản lý danh tính người dùng, băm mật khẩu bằng Bcrypt và cấp phát/kiểm tra chữ ký số của mã thông báo JWT (`HS256`).

- **Endpoint tiêu biểu:** `POST /api/v1/auth/login`
- **Phương thức:** `POST`
- **Request Headers:** `Content-Type: application/json`
- **Request Body JSON:**

```json
{
  "email": "levantrieuan@tdtu.edu.vn",
  "password": "SecurePassword@2026"
}
```

- **Response Status Code:** `200 OK` (hoặc `401 Unauthorized` nếu sai mật khẩu, `403 Forbidden` nếu tài khoản bị khóa).
- **Response Body JSON:**

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI5ZjhiM2MxMi00ZTVhLTExZWYtYWIxMi0wMjQyYWMxMjAwMDIiLCJlbWFpbCI6ImxldmFudHJpZXVhbkB0ZHR1LmVkdS52biIsInJvbGUiOiJhZG1pbiIsImV4cCI6MTc2MjY5OTIwMH0.8K9v_xYz...",
  "token_type": "bearer",
  "user": {
    "id": "9f8b3c12-4e5a-11ef-ab12-0242ac120002",
    "email": "levantrieuan@tdtu.edu.vn",
    "full_name": "Lê Văn Triều An",
    "role": "admin",
    "is_active": true,
    "created_at": "2026-09-01T08:00:00Z"
  }
}
```

- **Luồng thực thi chi tiết tại Back-end:**
  1. Hàm xử lý `login()` tiếp nhận đối tượng `LoginRequest` đã được Pydantic chuẩn hóa.
  2. Gọi `document_store.get_user_by_email(request.email.lower().strip())` để truy vấn bản ghi người dùng từ bảng `users` trong `documents.db`.
  3. Nếu bản ghi không tồn tại hoặc hàm `bcrypt.checkpw(request.password.encode('utf-8'), user['password_hash'].encode('utf-8'))` trả về `False`, hệ thống ném ngoại lệ `HTTPException(status_code=401, detail="Invalid email or password")`.
  4. Kiểm tra trường `user["is_active"]`: nếu bằng `0`, ném ngoại lệ `HTTPException(status_code=403, detail="Account is locked by administrator")`.
  5. Gọi hàm `create_access_token(data={"sub": user["id"], "email": user["email"], "role": user["role"]})` sử dụng thư viện `PyJWT` (`jwt.encode`) với khóa bí mật `settings.JWT_SECRET_KEY` và thời hạn hiệu lực `ACCESS_TOKEN_EXPIRE_MINUTES`.
  6. Cập nhật cột `last_login` bằng thời gian UTC hiện tại, ghi bản ghi `USER_LOGIN` vào bảng `audit_logs` và trả về đối tượng phản hồi JSON.

---

### 5.2.2 Dịch vụ Bóc tách PDF và Ánh xạ Trích dẫn (Tầng 1 – Parser Service)

Dịch vụ Tầng 1 được cài đặt trong gói `backend/app/modules/parser/` (bao gồm `pdf_extractor.py`, `ref_list_parser.py`, `intext_parser.py`, `citation_mapper.py`) và được phơi bày qua endpoint `/api/v1/analysis/parse` cũng như được gọi trực tiếp làm bước đầu tiên trong `DocumentPipelineService`.

- **Endpoint tiêu biểu:** `POST /api/v1/analysis/parse`
- **Phương thức:** `POST`
- **Request Headers:** `Authorization: Bearer <token>`, `Content-Type: application/json`
- **Request Body JSON:**

```json
{
  "body_text": "Kiến trúc Transformer đã thay thế hoàn toàn mạng hồi quy trong dịch máy (Vaswani và cs., 2017). Ngoài ra, phương pháp lượng tử hóa ảo giác cũng được đề cập (GhostAuthor, 2025).",
  "references_text": "Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, L., & Polosukhin, I. (2017). Attention is all you need. Advances in Neural Information Processing Systems, 30.",
  "style": "apa"
}
```

- **Response Status Code:** `200 OK`
- **Response Body JSON:**

```json
{
  "detected_style": "apa",
  "total_references": 1,
  "total_intext_citations": 2,
  "mapped_pairs_count": 1,
  "ghost_citations_count": 1,
  "orphan_references_count": 0,
  "references": [
    {
      "index": 1,
      "raw_text": "Vaswani, A., Shazeer, N., ... (2017). Attention is all you need...",
      "authors": ["Vaswani, A.", "Shazeer, N."],
      "first_author_surname": "Vaswani",
      "year": 2017,
      "title": "Attention is all you need",
      "doi": null,
      "is_orphan": false
    }
  ],
  "intext_citations": [
    {
      "marker": "(Vaswani và cs., 2017)",
      "author_hint": "Vaswani",
      "year_hint": 2017,
      "sentence_context": "Kiến trúc Transformer đã thay thế hoàn toàn mạng hồi quy trong dịch máy (Vaswani và cs., 2017).",
      "mapped_ref_index": 1,
      "is_ghost": false
    },
    {
      "marker": "(GhostAuthor, 2025)",
      "author_hint": "GhostAuthor",
      "year_hint": 2025,
      "sentence_context": "Ngoài ra, phương pháp lượng tử hóa ảo giác cũng được đề cập (GhostAuthor, 2025).",
      "mapped_ref_index": null,
      "is_ghost": true
    }
  ]
}
```

- **Luồng thực thi chi tiết tại Back-end:**
  1. Nếu đầu vào là tệp PDF, lớp `PDFExtractor` mở tệp bằng `fitz.open(pdf_path)`, duyệt qua từng trang để trích xuất các khối văn bản theo thứ tự đọc tự nhiên, khử từ gạch nối cuối dòng và tách phần thân bài (`body_text`) khỏi phần danh mục tài liệu tham khảo (`references_text`).
  2. Lớp `ReferenceListParser` nhận diện chuẩn trích dẫn (`ieee` hoặc `apa`), tách từng mục tài liệu tham khảo và dùng các biểu thức chính quy chuyên biệt (hỗ trợ cả tiếng Anh và bảng chữ cái tiếng Việt Unicode) để bóc tách mảng `authors`, `year`, `title`, `doi`, `arxiv_id` và `url`.
  3. Lớp `InTextParser` quét toàn bộ các câu trong `body_text`, nhận diện các ký hiệu trích dẫn (như `[1-3]` hoặc `(Vaswani và cs., 2017)`), lọc bỏ các tiền tố tiếng Việt (`theo`, `xem thêm`) và học hàm/học vị (`PGS.`, `TS.`), đồng thời trích xuất câu văn chứa trích dẫn làm ngữ cảnh khẳng định (`sentence_context`).
  4. Lớp `CitationMapper` thực thi thuật toán khớp nối song phương: chuẩn hóa chuỗi bằng hàm gấp dấu `_fold_diacritics()`, nối câu trích dẫn `(Vaswani và cs., 2017)` vào mục tham khảo số `1`, đồng thời phát hiện `(GhostAuthor, 2025)` không có trong danh mục cuối bài để gắn cờ `is_ghost = True`.

---

### 5.2.3 Dịch vụ Xác thực Siêu dữ liệu Đa nguồn và Bộ nhớ đệm (Tầng 2 – Validator Service)

Dịch vụ Tầng 2 được hiện thực hóa tại `backend/app/modules/validator/` (gồm `verification_service.py`, `crossref_client.py`, `semantic_scholar.py`, `openalex_client.py`, `fuzzy_matcher.py` và `cache_manager.py`).

- **Endpoint tiêu biểu:** `POST /api/v1/analysis/validate`
- **Phương thức:** `POST`
- **Request Headers:** `Authorization: Bearer <token>`, `Content-Type: application/json`
- **Request Body JSON:**

```json
{
  "title": "Attention is all you need",
  "authors": ["Vaswani", "Shazeer"],
  "year": 2017,
  "doi": null
}
```

- **Response Status Code:** `200 OK`
- **Response Body JSON:**

```json
{
  "metadata_status": "VERIFIED",
  "match_type": "FULL_MATCH",
  "confidence_score": 0.985,
  "source_api": "semantic_scholar",
  "cache_hit": true,
  "matched_metadata": {
    "title": "Attention is All you Need",
    "authors": ["Ashish Vaswani", "Noam Shazeer", "Niki Parmar", "Jakob Uszkoreit"],
    "year": 2017,
    "doi": "10.48550/arXiv.1706.03762",
    "venue": "Neural Information Processing Systems",
    "abstract": "The dominant sequence transduction models are based on complex recurrent or convolutional neural networks in an encoder-decoder configuration. The best performing models also connect the encoder and decoder through an attention mechanism. We propose a new simple network architecture, the Transformer, based solely on attention mechanisms, dispensing with recurrence and convolutions entirely..."
  },
  "discrepancies": []
}
```

- **Luồng thực thi chi tiết tại Back-end:**
  1. `VerificationService` tạo khóa truy vấn chuẩn hóa từ `doi` (nếu có) hoặc chuỗi `title` viết thường đã loại bỏ dấu câu, sau đó băm bằng `hashlib.sha256` và gọi `cache_manager.get(query_hash)`.
  2. Nếu bản ghi tồn tại trong `api_cache.db` và chưa vượt quá thời점 `expires_at` (`30` ngày), hệ thống tăng bộ đếm `hit_count` lên 1 và lấy ngay dữ liệu phản hồi mà không cần gọi mạng.
  3. Nếu chưa có trong bộ nhớ đệm (*Cache Miss*), hệ thống kích hoạt truy vấn thác nước:
     - Gọi `CrossRefClient.search_by_title()` hoặc `get_by_doi()`.
     - Nếu CrossRef không tìm thấy bài báo hoặc bản ghi trả về không có trường `abstract`, hệ thống tự động gọi tiếp `SemanticScholarClient` để lấy văn bản Abstract.
     - Nếu vẫn thiếu Abstract, hệ thống gọi `OpenAlexClient` và giải mã cấu trúc `abstract_inverted_index` thành chuỗi văn bản hoàn chỉnh.
  4. Kết quả thu thập được chuyển qua `FuzzyMatcher.evaluate()` để tính điểm tương đồng tiêu đề (kết hợp Jaro-Winkler và Token Jaccard), kiểm tra họ tác giả đầu và kiểm tra độ lệch năm xuất bản với dung sai `±1 năm`.
  5. Lưu kết quả chuẩn hóa cùng thông tin truy xuất nguồn gốc (`source_api`, `external_id`, `has_abstract`) vào `api_cache.db` và trả về đối tượng `ValidationResult`.

---

### 5.2.4 Dịch vụ Kiểm chứng Ngữ nghĩa Sentence-BERT và NLI (Tầng 3 – Neuro Service)

Dịch vụ Tầng 3 được cài đặt tại `backend/app/modules/neuro_checker/` (gồm `embedder.py`, `similarity.py` và `nli_checker.py`), chịu trách nhiệm đo lường sự tương đồng ngữ nghĩa sâu và kiểm tra mâu thuẫn logic giữa câu trích dẫn trong bài và Abstract gốc.

- **Endpoint tiêu biểu:** `POST /api/v1/analysis/similarity`
- **Phương thức:** `POST`
- **Request Headers:** `Authorization: Bearer <token>`, `Content-Type: application/json`
- **Request Body JSON:**

```json
{
  "claim_context": "Kiến trúc mạng Transformer chỉ dựa trên cơ chế chú ý (attention) và loại bỏ hoàn toàn các phép tích chập cũng như mạng hồi quy.",
  "abstract_text": "The dominant sequence transduction models are based on complex recurrent or convolutional neural networks. We propose a new simple network architecture, the Transformer, based solely on attention mechanisms, dispensing with recurrence and convolutions entirely."
}
```

- **Response Status Code:** `200 OK`
- **Response Body JSON:**

```json
{
  "similarity_score": 0.6842,
  "similarity_tier": "HIGH_SIMILARITY",
  "multilingual_routed": true,
  "model_used": "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
  "best_matching_sentence": "We propose a new simple network architecture, the Transformer, based solely on attention mechanisms, dispensing with recurrence and convolutions entirely.",
  "nli_result": {
    "label": "ENTAILMENT",
    "scores": {
      "entailment": 0.8715,
      "neutral": 0.1142,
      "contradiction": 0.0143
    }
  }
}
```

- **Luồng thực thi chi tiết tại Back-end:**
  1. Phương thức `SimilarityChecker.check_similarity()` gọi hàm `_detect_language()` trên cả `claim_context` và `abstract_text`. Do `claim_context` chứa các ký tự tiếng Việt có dấu (`Kiến trúc`, `chú ý`, `loại bỏ`), hàm trả về `"vi"`.
  2. Vì cờ `MULTILINGUAL_AUTO_ROUTING` đang bật, lớp `TextEmbedder` tự động chọn mô hình đa ngôn ngữ `paraphrase-multilingual-MiniLM-L12-v2` (được nạp một lần duy nhất vào bộ nhớ theo mẫu thiết kế Singleton) để mã hóa cả câu tiếng Việt và bản Abstract tiếng Anh về cùng không gian vector 384 chiều.
  3. Bản Abstract được hàm `_split_into_sentences()` tách thành các câu đơn (có bảo vệ các từ viết tắt học thuật). Hệ thống tính tích vô hướng chuẩn hóa (Cosine Similarity) giữa vector câu Claim và từng vector câu trong Abstract, tìm ra câu khớp nhất đạt điểm `0.6842` (vượt ngưỡng cao `0.65`).
  4. Tiếp theo, mô-đun `NLIChecker` đưa cặp `(best_matching_sentence, claim_context)` qua mạng `cross-encoder/nli-MiniLM2-L6-H768`, áp dụng hàm Softmax lên 3 đầu ra logits và xác nhận quan hệ `ENTAILMENT` (`87.15%`).

---

### 5.2.5 Dịch vụ Suy diễn Luật, Tính điểm và Xuất báo cáo PDF (Tầng 4 – Decision Engine Service)

Dịch vụ Tầng 4 được cài đặt tại `backend/app/modules/decision_engine/` (`rules.py`, `score_calculator.py`, `explainability.py`, `pdf_report_generator.py`) và được phơi bày thông qua các điểm cuối trong `backend/app/api/v1/endpoints/reports.py`.

- **Endpoint tiêu biểu:** `GET /api/v1/reports/{doc_id}`
- **Phương thức:** `GET`
- **Request Headers:** `Authorization: Bearer <token>`
- **Response Status Code:** `200 OK`
- **Response Body JSON (Trích lược cấu trúc báo cáo hoàn chỉnh):**

```json
{
  "document_id": "doc-88a12b3c-2026",
  "filename": "Bao_Cao_Khoa_Luan_TDTU.pdf",
  "overall_score": 85.0,
  "grade": "GOOD",
  "processing_time_sec": 1.84,
  "citation_style": "ieee",
  "summary": {
    "total_citations": 32,
    "verified_count": 26,
    "suspicious_count": 3,
    "hallucinated_count": 1,
    "unverifiable_count": 2
  },
  "citations": [
    {
      "citation_index": 0,
      "marker": "[1]",
      "claim_context": "Mô hình Transformer giúp tăng tốc độ huấn luyện song song vượt trội so với LSTM [1].",
      "final_status": "VERIFIED",
      "triggered_rule": "RULE_07_VERIFIED",
      "similarity_score": 0.742,
      "best_matching_sentence": "The Transformer allows for significantly more parallelization and can reach a new state of the art in translation quality.",
      "nli_label": "ENTAILMENT",
      "explanation": {
        "summary": "Trích dẫn hợp lệ: Bài báo gốc được xác thực qua CrossRef/Semantic Scholar và nội dung câu trích dẫn hoàn toàn tương thích với Abstract gốc (Cosine = 0.742).",
        "reasoning_steps": [
          "Tầng 1 (Parser): Ánh xạ thành công ký hiệu [1] tới mục tài liệu tham khảo số 1.",
          "Tầng 2 (Validator): Xác thực thành công bài báo 'Attention Is All You Need' (2017) của Vaswani et al.",
          "Tầng 3 (Neuro-Semantic): Độ tương đồng ngữ nghĩa đạt 0.742 (≥ ngưỡng 0.45) và NLI xác nhận ENTAILMENT.",
          "Tầng 4 (Decision Engine): Kích hoạt RULE_07_VERIFIED -> Gán nhãn VERIFIED."
        ],
        "recommendation": "Không cần chỉnh sửa."
      }
    }
  ]
}
```

- **Luồng thực thi chi tiết tại Back-end:**
  1. Đối với mỗi trích dẫn sau khi đi qua 3 tầng đầu, `NeuroSymbolicRuleEngine.evaluate_citation()` kiểm tra tuần tự 8 luật ưu tiên từ `RULE_02_GHOST_FORWARD` đến `RULE_07_VERIFIED` (như đã thiết kế tại Bảng 4.14). Luật đầu tiên thỏa mãn điều kiện sẽ quyết định `final_status` và `triggered_rule`.
  2. Lớp `ExplanationGenerator` nhận kết quả từ Rule Engine để lắp ghép chuỗi giải thích `reasoning_steps` và khuyến nghị sửa lỗi `recommendation` tương ứng với từng mã luật.
  3. Lớp `ScoreCalculator` tổng hợp toàn bộ danh sách trích dẫn của tài liệu, áp dụng công thức trừ điểm có trần phạt (Capped Penalty) để tính `overall_score` và xếp hạng `grade`.
  4. Khi người dùng gọi thêm endpoint `GET /api/v1/reports/{doc_id}/export-pdf?mode=full`, hàm `generate_report_pdf()` sử dụng thư viện tạo PDF kết hợp phông chữ Unicode `DejaVuSans.ttf` (`backend/app/assets/fonts/DejaVuSans.ttf`) để vẽ báo cáo tiếng Việt sắc nét và trả về dưới dạng `StreamingResponse` (`application/pdf`).

---

### 5.2.6 Dịch vụ Điều phối Bất đồng bộ và Truyền phát SSE (Job Manager & Pipeline Service)

Dịch vụ này được hiện thực hóa tại `backend/app/services/job_manager.py`, `backend/app/services/pipeline_service.py` và các điểm cuối `upload.py`, `jobs.py`. Đây là trái tim vận hành giúp hệ thống xử lý các tệp PDF nặng mà không làm nghẽn luồng giao tiếp HTTP.

- **Endpoint tiêu biểu 1 (Khởi tạo Job):** `POST /api/v1/upload` (`multipart/form-data` chứa tệp `file` và trường `citation_style`).
- **Response JSON của `/api/v1/upload`:**

```json
{
  "job_id": "job-550e8400-e29b-41d4-a716-446655440000",
  "document_id": "doc-88a12b3c-2026",
  "status": "pending",
  "message": "Verification job started successfully."
}
```

- **Endpoint tiêu biểu 2 (Luồng sự kiện SSE):** `GET /api/v1/jobs/{job_id}/stream`
- **Response Headers:** `Content-Type: text/event-stream`, `Cache-Control: no-cache`, `Connection: keep-alive`
- **Dữ liệu phát qua luồng SSE (Event Stream Payload):**

```text
data: {"job_id": "job-550e...", "status": "running", "progress": 15, "current_stage": "tier1_parsing", "message": "Extracting text and mapping citations..."}

data: {"job_id": "job-550e...", "status": "running", "progress": 50, "current_stage": "tier2_validation", "message": "Validating 32 references against CrossRef, S2 & OpenAlex..."}

data: {"job_id": "job-550e...", "status": "running", "progress": 80, "current_stage": "tier3_neuro", "message": "Computing Sentence-BERT embeddings and NLI inference..."}

data: {"job_id": "job-550e...", "status": "completed", "progress": 100, "current_stage": "completed", "document_id": "doc-88a12b3c-2026"}
```

- **Luồng thực thi chi tiết tại Back-end:**
  1. Khi nhận tệp PDF tại `/api/v1/upload`, máy chủ lưu tệp vào thư mục tạm an toàn, khởi tạo bản ghi trong bảng `documents` và `jobs`, sau đó gọi `job_manager.submit_job()` để đưa tác vụ vào `ThreadPoolExecutor`.
  2. Trong quá trình `DocumentPipelineService.process_pdf()` chạy trên luồng Worker, tại mỗi điểm chuyển giao giữa 4 tầng, dịch vụ gọi hàm callback `progress_callback(progress, stage_name)` để cập nhật phần trăm tiến độ vào bộ nhớ của `JobManager` và bảng `jobs`.
  3. Tại endpoint `/api/v1/jobs/{job_id}/stream`, một hàm sinh bất đồng bộ (`async generator`) đọc trạng thái mới nhất của `job_id` mỗi `300 ms`, đóng gói theo định dạng chuẩn SSE (`data: {...}\n\n`) và đẩy xuống trình duyệt cho đến khi trạng thái chuyển sang `completed`, `failed` hoặc `cancelled`.

---

### 5.2.7 Dịch vụ Quản trị Hệ thống và Cấu hình Thời gian thực (Admin Service)

Toàn bộ 28 điểm cuối phục vụ 9 phân hệ quản trị được tập trung tại tệp `backend/app/api/v1/endpoints/admin.py`, được bảo vệ nghiêm ngặt bởi Dependency `Depends(require_admin)`.

- **Endpoint tiêu biểu 1 (Ghi đè phán quyết trích dẫn):** `POST /api/v1/admin/documents/{doc_id}/citations/{citation_index}/override`
- **Request Body JSON:**

```json
{
  "new_status": "VERIFIED",
  "reason": "Đã kiểm tra trực tiếp bản in kỷ yếu hội nghị quốc gia năm 2024 tại thư viện."
}
```

- **Response Body JSON (`200 OK`):**

```json
{
  "status": "success",
  "document_id": "doc-88a12b3c-2026",
  "citation_index": 4,
  "previous_status": "UNVERIFIABLE",
  "new_status": "VERIFIED",
  "recalculated_overall_score": 87.0,
  "recalculated_grade": "GOOD"
}
```

- **Endpoint tiêu biểu 2 (Cập nhật nóng cấu hình hệ thống):** `PUT /api/v1/admin/settings`
- **Request Body JSON:**

```json
{
  "settings": {
    "SIMILARITY_THRESHOLD": "0.45",
    "SIMILARITY_HIGH_THRESHOLD": "0.65",
    "YEAR_TOLERANCE": "1",
    "MULTILINGUAL_AUTO_ROUTING": "true",
    "MAX_WORKERS": "4"
  }
}
```

- **Luồng thực thi chi tiết tại Back-end:**
  1. Khi Admin gọi API Ghi đè trích dẫn, máy chủ lưu bản ghi kiểm toán vào bảng `citation_overrides`, giải tuần tự hóa chuỗi `report_json` của tài liệu từ bảng `reports`, cập nhật trường `final_status` và gắn thêm thuộc tính `override_info` vào đúng phần tử trích dẫn thứ `citation_index`.
  2. Máy chủ lập tức gọi lại `ScoreCalculator.calculate_score()` trên mảng trích dẫn đã cập nhật để tính lại `overall_score`, `grade` và bộ đếm 4 nhóm trạng thái, sau đó lưu đồng bộ vào cả bảng `reports` và `documents`.
  3. Khi Admin gọi API Cập nhật cấu hình (`PUT /api/v1/admin/settings`), sau khi kiểm tra tính hợp lệ của các con số ngưỡng, máy chủ lưu cấu hình vào bảng `system_settings` và gọi trực tiếp `pipeline_service.reconfigure()` để cập nhật nóng các thuộc tính ngưỡng bên trong `FuzzyMatcher`, `SimilarityChecker` và `NeuroSymbolicRuleEngine` đang nằm trong RAM mà không cần khởi động lại tiến trình Uvicorn.
  4. Mọi thao tác trong `admin.py` đều kết thúc bằng lời gọi `document_store.create_audit_log(...)` để lưu giữ bằng chứng không thể chối bỏ vào bảng `audit_logs`.

---

### 5.2.8 Trích đoạn Mã nguồn Lõi và Phân tích Sự cố Kỹ thuật thực tế (Post-Mortem)

Để làm rõ mức độ hoàn thiện kỹ thuật của các thuật toán lõi trong mã nguồn thực tế, mục này trình bày các trích đoạn cài đặt tiêu biểu tại 4 tầng xử lý cùng bản phân tích **6 sự cố kỹ thuật thực tế (Engineering Post-Mortems)** mà nhóm đã phát hiện và giải quyết triệt để trong quá trình phát triển từ bản nguyên mẫu (Prototype) lên phiên bản hoàn chỉnh.

#### A. Các trích đoạn mã nguồn thực tế tiêu biểu trong Core Engine

**1. Thuật toán chuẩn hóa dấu đa ngôn ngữ và sinh giả thuyết hoán vị tên tác giả (`fuzzy_matcher.py`):**

```python
def _fold_diacritics(text: str) -> str:
    """
    Chuẩn hóa loại bỏ dấu tiếng Việt, tiếng Séc, Đức, Pháp và các ký tự có dấu khác
    phục vụ so khớp mờ (giữ nguyên chuỗi hiển thị gốc trong dữ liệu/báo cáo).
    Ví dụ:
        "Tomáš Mikolov"   -> "Tomas Mikolov"
        "Nguyễn Văn An"   -> "Nguyen Van An"
        "Đặng"            -> "Dang"
    """
    if not text:
        return ""
    charmap = {
        "đ": "d", "Đ": "D",
        "ø": "o", "Ø": "O",
        "ł": "l", "Ł": "L",
        "ß": "ss",
        "æ": "ae", "Æ": "AE",
        "œ": "oe", "Œ": "OE",
    }
    s = text
    for ch, rep in charmap.items():
        s = s.replace(ch, rep)
    decomposed = unicodedata.normalize("NFD", s)
    return "".join(c for c in decomposed if unicodedata.category(c) != "Mn")

def _normalize_author_name(name: str) -> str:
    """Chuẩn hóa tên tác giả dựa trên tập giả thuyết hoán vị Họ và Tên (_get_author_hypotheses)."""
    if not name:
        return ""
    hypos = _get_author_hypotheses(name)
    if hypos:
        f, g = hypos[0]
        fam = " ".join(f)
        given = " ".join(g)
        return f"{fam} {given}".strip()
    return " ".join(_clean_name_tokens(name))
```

**2. Điều phối tra cứu phân tầng thác nước chống nghẽn mạng (`verification_service.py`):**

```python
def verify_reference(self, ref: ReferenceEntry) -> VerificationResult:
    """
    Xác minh một ReferenceEntry theo logic phân tầng thác nước:
    1. Kiểm tra reference có đủ dữ liệu tối thiểu để tra cứu không (tránh gọi API vô ích).
    2. Nếu có mã DOI -> ưu tiên tra cứu chính xác theo DOI (_lookup_by_doi).
    3. Nếu không có DOI hoặc tra cứu DOI thất bại -> fallback tra cứu Title + Author.
    4. So khớp mờ siêu dữ liệu qua FuzzyMatcher -> phân loại kết quả (VERIFIED / METADATA_MISMATCH / UNVERIFIED).
    """
    lookup_details: List[LookupAttempt] = []
    sources_checked: List[APISource] = []

    has_doi = bool(ref.doi and ref.doi.strip())
    has_title = bool(ref.title and len(ref.title.strip()) >= 5)

    if not has_doi and not has_title:
        return VerificationResult(
            ref_id=ref.ref_id,
            status=VerificationStatus.UNVERIFIABLE,
            error_type=None,
            sources_checked=[],
            lookup_details=[],
            confidence=0.0,
        )

    record: Optional[ExternalPaperRecord] = None
    if has_doi:
        record = self._lookup_by_doi(ref.doi, lookup_details, sources_checked)
    if record is None and has_title:
        record = self._lookup_by_title_author(ref.title, ref.authors or [], lookup_details, sources_checked)

    return self._classify_result(ref, record, lookup_details, sources_checked)
```

**3. Định tuyến ngôn ngữ tự động và kiểm chứng ngữ nghĩa phân mảnh (`similarity.py` & `rules.py`):**

```python
# Trích đoạn định tuyến ngôn ngữ và tính Cosine Similarity trong similarity.py
lang_claim, warn_claim = _detect_language(claim_str)
lang_abs, warn_abs = _detect_language(abstract_str)
detected_lang = lang_claim if lang_claim != "en" else lang_abs
use_multilingual = self._auto_route and (lang_claim != "en" or lang_abs != "en")

claim_vec = self._embedder.encode(claim_str, normalize=True, multilingual=use_multilingual)
abstract_vec = self._embedder.encode(abstract_str, normalize=True, multilingual=use_multilingual)
score = self._cosine_similarity(claim_vec, abstract_vec)
verdict, error_type = self._classify_score(score)
context_status = "TOPIC_RELEVANT" if score >= self._threshold_low else "TOPIC_DIVERGENT"
```

#### B. Phân tích 6 sự cố kỹ thuật thực tế (Post-Mortem) và Biện pháp khắc phục

Trong quá trình phát triển hệ thống qua hai giai đoạn Giữa kỳ và Cuối kỳ, nhóm đã đối mặt và giải quyết triệt để **6 bài toán kỹ thuật gai góc**:

1. **Sự cố 1 – Cạn kiệt hạn ngạch và chặn Rate Limit API (`HTTP 429 Too Many Requests`):**
   - *Hiện tượng:* Khi kiểm thử thực tế một bài tiểu luận có trên 25 tài liệu tham khảo, cổng Semantic Scholar API (vốn giới hạn 100 requests / 5 phút đối với địa chỉ IP công cộng) liên tục trả về mã lỗi `HTTP 429`, khiến tiến trình phân tích bị gián đoạn giữa chừng.
   - *Biện pháp khắc phục:* Thiết kế cơ chế **Cascading Fallback** kết hợp **Polite Pool** của CrossRef và tầng lưu đệm bền vững **SQLite Cache (`api_cache.db`)**. Toàn bộ kết quả tra cứu được băm khóa và lưu đệm cục bộ 30 ngày; các công trình kinh điển (như bài báo *Transformer* của Vaswani et al.) chỉ tốn đúng 1 lần gọi API duy nhất, các lần quét sau tái sử dụng Cache với độ trễ gần như bằng `0 ms`.
2. **Sự cố 2 – Báo động giả (`False Positive Type 2`) do Hoán vị tên tác giả và Dấu thanh tiếng Việt / Ký tự Âu châu:**
   - *Hiện tượng:* Bài báo gốc của tác giả `"Tomáš Mikolov"` hoặc `"Ashish Vaswani"` bị gắn cờ cảnh báo nhầm là *Type 2: Lệch siêu dữ liệu* chỉ vì trong bài tiểu luận sinh viên viết tắt `"Vaswani, A."`, đảo thứ tự `"Surname, Given-Name"` hoặc gõ thiếu dấu đặc biệt.
   - *Biện pháp khắc phục:* Xây dựng hàm `_fold_diacritics()` sử dụng chuẩn phân rã Unicode NFD kết hợp bảng ánh xạ ký tự đặc biệt (`đ/Đ`, `ø/Ø`, `ł/Ł`, `ß`) và bổ sung hàm sinh giả thuyết tác giả `_get_author_hypotheses()` tự động thử nghiệm cả hai chiều `(Họ, Tên)` và `(Tên, Họ)` trước khi tính khoảng cách chỉnh sửa Levenshtein.
3. **Sự cố 3 – Nhiễu cấu trúc văn bản PDF, Hiện tượng gãy dòng (`Line-wrapping`) và Số trang chen ngang:**
   - *Hiện tượng:* Tệp PDF không lưu văn bản theo đoạn văn mạch lạc mà lưu theo các lệnh vẽ đồ họa (`BT/ET`). Nhiều tiêu đề bài báo dài bị ngắt dòng có gạch nối (ví dụ `Trans-` ở cuối dòng trên và `former` ở đầu dòng dưới) hoặc tiêu đề đầu trang/số trang (Header/Footer) chen ngang vào giữa danh mục `References` khiến biểu thức chính quy bị gãy, làm chỉ số Recall bóc tách References ở giai đoạn giữa kỳ chỉ đạt `50.0%`.
   - *Biện pháp khắc phục:* Can thiệp sâu vào tọa độ khung bao (`bbox`) của `PyMuPDF` để lọc bỏ triệt để các khối văn bản sát lề trên/dưới, đồng thời nâng cấp thuật toán hợp nhất dòng liên tục (Line-unwrap heuristic) và khử gạch nối tự động trong `ref_list_parser.py`, giúp đưa chỉ số Recall bóc tách References ở cuối kỳ đạt tuyệt đối **`100.0%`**.
4. **Sự cố 4 – Hiện tượng nghẽn luồng HTTP và Trình duyệt Timeout khi chạy đồng bộ:**
   - *Hiện tượng:* Ở phiên bản thử nghiệm đầu tiên, API phân tích được thiết kế dạng đồng bộ (`POST` tệp và giữ kết nối chờ trả về JSON). Với các bài báo dài cần nhúng hàng chục câu qua Sentence-BERT và truy vấn mạng quốc tế mất từ 3 – 10 giây, kết nối HTTP trên trình duyệt bị treo và ngắt kết nối (Timeout).
   - *Biện pháp khắc phục:* Tái cấu trúc toàn bộ luồng phân tích sang mô hình **Bất đồng bộ (`JobManager` + `ThreadPoolExecutor`)** kết hợp truyền phát sự kiện thời gian thực **Server-Sent Events (SSE)** tại endpoint `/api/v1/jobs/{job_id}/stream`, cập nhật từng phần trăm tiến độ (`20% -> 50% -> 80% -> 100%`) trực tiếp lên giao diện React.
5. **Sự cố 5 – Lỗi vỡ phông chữ tiếng Việt (`Mojibake`) khi xuất báo cáo kiểm định PDF:**
   - *Hiện tượng:* Khi kết xuất báo cáo PDF bằng phông chữ mặc định (Helvetica/Times chuẩn Latin-1), các ký tự tiếng Việt có dấu nặng, dấu ngã hoặc chữ `đ` bị biến thành các ô vuông đen/trắng lỗi mã hóa.
   - *Biện pháp khắc phục:* Nhúng trực tiếp tệp phông chữ TrueType Unicode (`DejaVuSans.ttf` / `Roboto-Regular.ttf`) vào bộ đệm nạp trang của `pdf_report_generator.py`, đảm bảo báo cáo PDF hiển thị chuẩn xác 100% tiếng Việt ở cả chế độ Tóm tắt (`Summary`) và Đầy đủ (`Full Audit`).
6. **Sự cố 6 – Suy giảm điểm tương đồng ngữ nghĩa xuyên ngôn ngữ Việt – Anh (*Cross-Lingual Semantic Gap*):**
   - *Hiện tượng:* Khi sinh viên viết tiểu luận bằng **Tiếng Việt** nhưng trích dẫn một bài báo quốc tế có Abstract bằng **Tiếng Anh**, mô hình đơn ngữ `all-MiniLM-L6-v2` không hiểu được từ vựng tiếng Việt nên luôn chấm điểm Cosine Similarity rất thấp ($< 0.25$), gây cảnh báo nhầm hàng loạt là *Sai ngữ cảnh (Type 3)*.
   - *Biện pháp khắc phục:* Thiết kế kiến trúc **Dual-Model Lazy Loading** trong `TextEmbedder` kết hợp hàm nhận diện dấu tiếng Việt `_detect_language()`. Ngay khi phát hiện câu trích dẫn có tiếng Việt, hệ thống tự động định tuyến cả câu tiếng Việt và bản Abstract tiếng Anh sang mô hình đa ngôn ngữ `paraphrase-multilingual-MiniLM-L12-v2`, nâng điểm tương đồng của các trích dẫn hợp lệ Việt–Anh lên mức `0.58 – 0.75` và loại bỏ hoàn toàn cảnh báo giả.

---

# CHƯƠNG 6. TRIỂN KHAI VÀ KIỂM THỬ HỆ THỐNG

Chương này trình bày quy trình đóng gói, triển khai hệ thống **Veri-Cite** lên môi trường thực tế thông qua công nghệ ảo hóa mức hệ điều hành **Docker** và **Docker Compose**, phương pháp phơi bày dịch vụ qua đường hầm **Ngrok**, quy trình tích hợp liên tục (**CI/CD**), kết quả kiểm thử phần mềm theo tiêu chuẩn quốc tế **ISO/IEC/IEEE 29119**, cũng như kết quả thực nghiệm định lượng toàn diện trên bộ dữ liệu chuẩn (**Ground Truth Benchmark Dataset**).

---

## 6.1 Triển khai hệ thống trên Docker và Docker Compose

Do hệ thống Veri-Cite tích hợp nhiều thư viện xử lý tài liệu cấp thấp (`PyMuPDF`), các mô hình mạng nơ-ron học sâu (`PyTorch CPU`, `sentence-transformers`, `huggingface-hub`) ở phía Back-end và chuỗi công cụ biên dịch Node.js/Vite ở phía Front-end, việc cài đặt thủ công trên từng máy tính khác nhau rất dễ phát sinh xung đột phiên bản thư viện hoặc thiếu phông chữ hệ thống. Để đảm bảo nguyên lý *"Xây dựng một lần, chạy mọi nơi" (Build once, run anywhere)*, toàn bộ hệ thống đã được đóng gói hoàn chỉnh bằng **Docker** và điều phối thông qua **Docker Compose**.

### 6.1.1 Đóng gói dịch vụ Back-end (`backend/Dockerfile`)

Tệp cấu hình `backend/Dockerfile` được thiết kế tối ưu hóa kích thước ảnh (Image Size) và thời gian khởi động dựa trên ảnh nền chính thức `python:3.11-slim`:

1. **Lớp hệ điều hành và thư viện nền:** Cài đặt các gói hệ thống thiết yếu (`build-essential`, `curl`) và dọn dẹp bộ nhớ đệm `apt` ngay trong cùng một lớp lệnh `RUN`.
2. **Tối ưu hóa cài đặt PyTorch CPU-only:** Thay vì tải bản PyTorch mặc định có đính kèm hàng Gigabyte thư viện CUDA GPU không cần thiết, `Dockerfile` chỉ định cài đặt phiên bản `torch` tối ưu riêng cho CPU từ kho `--index-url https://download.pytorch.org/whl/cpu`, giúp giảm hơn `2.5 GB` dung lượng Docker Image.
3. **Cài đặt phụ thuộc Python và Mã nguồn:** Sao chép tệp `requirements.txt`, cài đặt các gói `fastapi`, `uvicorn[standard]`, `PyMuPDF`, `sentence-transformers`, `bcrypt`, `PyJWT`, sau đó sao chép thư mục mã nguồn `app/` và phông chữ tiếng Việt `DejaVuSans.ttf`.
4. **Cấu hình cổng và Kiểm tra sức khỏe tự động (`HEALTHCHECK`):** Mở cổng `8000` và thiết lập lệnh kiểm tra sức khỏe tự động mỗi 30 giây tới điểm cuối `/health` trước khi khởi chạy máy chủ `uvicorn app.main:app --host 0.0.0.0 --port 8000`.

```dockerfile
# Trích lược cấu hình backend/Dockerfile của hệ thống Veri-Cite
FROM python:3.11-slim

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HF_HOME=/app/hf_cache

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl build-essential && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu \
    && pip install --no-cache-dir -r requirements.txt

COPY ./app ./app
RUN mkdir -p /app/data /app/hf_cache

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 6.1.2 Đóng gói dịch vụ Front-end (`frontend/Dockerfile`)

Dịch vụ giao diện người dùng được đóng gói tại `frontend/Dockerfile` sử dụng ảnh nền nhẹ `node:20-alpine`:

1. Sao chép cặp tệp `package.json` và `package-lock.json` để tận dụng cơ chế lưu đệm tầng (Layer Caching) của Docker khi chạy lệnh `npm ci`.
2. Sao chép toàn bộ mã nguồn TypeScript/React (`src/`, `public/`, `index.html`, `vite.config.ts`, `tsconfig.json`).
3. Mở cổng `5173` và khởi chạy máy chủ giao diện với cờ `--host 0.0.0.0` để cho phép truy cập từ bên ngoài bộ chứa (Container).

### 6.1.3 Điều phối đa container và lưu trữ bền vững (`docker-compose.yml`)

Tại thư mục gốc của dự án (`d:\veri-cite\docker-compose.yml`), tệp cấu hình **Docker Compose** định nghĩa sự phối hợp nhịp nhàng giữa hai dịch vụ `vericite-backend` và `vericite-frontend`, đồng thời giải quyết bài toán **lưu trữ bền vững (Persistent Storage)** thông qua 2 Docker Volumes chuyên biệt:

- **`vericite_data` (`/app/data`):** Đảm bảo toàn bộ cơ sở dữ liệu nghiệp vụ `documents.db` (chứa tài khoản người dùng, báo cáo kiểm định, nhật ký kiểm toán) và cơ sở dữ liệu bộ nhớ đệm `api_cache.db` được giữ nguyên vẹn trên ổ đĩa máy chủ vật lý ngay cả khi container bị xóa hoặc khởi tạo lại.
- **`vericite_hf_cache` (`/root/.cache/huggingface`):** Lưu trữ bền vững trọng số của 3 mô hình học sâu (`all-MiniLM-L6-v2`, `paraphrase-multilingual-MiniLM-L12-v2` và `nli-MiniLM2-L6-H768`). Nhờ Volume này, hệ thống chỉ tải trọng số mô hình từ HuggingFace Hub ở lần chạy đầu tiên và khởi động tức thì trong chế độ ngoại tuyến (`local_files_only=True`) ở mọi lần chạy tiếp theo.

```yaml
# Cấu hình điều phối hệ thống tại tệp docker-compose.yml
services:
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: vericite-backend
    ports:
      - "8000:8000"
    volumes:
      - vericite_data:/app/data
      - vericite_hf_cache:/root/.cache/huggingface
    environment:
      - CROSSREF_MAILTO=${CROSSREF_MAILTO:-vericite@tdtu.edu.vn}
      - S2_API_KEY=${S2_API_KEY:-}
      - GEMINI_API_KEY=${GEMINI_API_KEY:-}
      - SIMILARITY_THRESHOLD=${SIMILARITY_THRESHOLD:-0.45}
      - SIMILARITY_HIGH_THRESHOLD=${SIMILARITY_HIGH_THRESHOLD:-0.65}
      - CACHE_TTL_DAYS=${CACHE_TTL_DAYS:-30}
    restart: unless-stopped

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    container_name: vericite-frontend
    ports:
      - "5173:5173"
    environment:
      - VITE_API_URL=http://localhost:8000
    depends_on:
      backend:
        condition: service_healthy
    restart: unless-stopped

volumes:
  vericite_data:
  vericite_hf_cache:
```

Kiến trúc triển khai tổng thể kết hợp Docker Compose, Persistent Volumes và đường hầm Ngrok được minh họa tại **Hình 6.1**.

```mermaid
flowchart LR
    subgraph ExternalUsers["Môi trường Truy cập Bên ngoài (Internet)"]
        Browser["Trình duyệt Sinh viên / Giảng viên<br/>(Desktop / Laptop / Tablet)"]
        NgrokCloud["Ngrok Secure Tunnel Gateway<br/>(HTTPS Public Endpoints)"]
    end

    subgraph HostMachine["Máy chủ Triển khai (Docker Host Engine)"]
        subgraph DockerNet["Mạng ảo nội bộ Docker Bridge Network"]
            FE_Cont["Container: vericite-frontend<br/>(Node 20 Alpine - Cổng 5173)"]
            BE_Cont["Container: vericite-backend<br/>(Python 3.11 FastAPI - Cổng 8000)"]
        end

        subgraph Volumes["Docker Persistent Volumes (Ổ đĩa Bền vững)"]
            VolData[("Volume: vericite_data<br/>(documents.db & api_cache.db)")]
            VolHF[("Volume: vericite_hf_cache<br/>(3 Mô hình SBERT & NLI ~650MB)")]
        end
    end

    Browser <== "HTTPS" ==> NgrokCloud
    NgrokCloud <== "Forward Port 5173" ==> FE_Cont
    NgrokCloud <== "Forward Port 8000 (REST/SSE)" ==> BE_Cont
    FE_Cont -. "Depends on Healthy" .-> BE_Cont
    BE_Cont <--> VolData
    BE_Cont <--> VolHF
```

*Hình 6.1: Kiến trúc triển khai đa container với Docker Compose, Persistent Volumes và đường hầm Ngrok*

---

## 6.2 Triển khai đường hầm Ngrok và Kết nối Front-end với Back-end API

Trong quá trình bảo vệ đồ án và thử nghiệm thực tế với nhóm người dùng sinh viên/giảng viên truy cập từ mạng ngoài (Internet) vào máy chủ triển khai cục bộ, nhóm thực hiện sử dụng công cụ **Ngrok** để thiết lập đường hầm bảo mật HTTPS (Secure Introspectable Tunnels to Localhost) mà không cần cấu hình mở cổng NAT (Port Forwarding) trên bộ định tuyến mạng.

Quy trình triển khai và kết nối gồm 3 bước chuẩn hóa:

1. **Bước 1 – Khởi chạy cụm dịch vụ Docker Compose:**
   Thực thi lệnh khởi dựng và chạy ngầm hai container:
   ```powershell
   docker compose up -d --build
   ```

   Kiểm tra trạng thái hoạt động bằng lệnh `docker compose ps`, đảm bảo container `vericite-backend` đạt trạng thái `Up (healthy)` tại cổng `8000` và `vericite-frontend` hoạt động tại cổng `5173`.
2. **Bước 2 – Thiết lập đường hầm Ngrok cho Back-end và Front-end:**
   Khởi chạy Ngrok để ánh xạ cổng máy chủ API `8000` ra tên miền công khai có chứng chỉ SSL/TLS (`https://<backend-id>.ngrok-free.app`):
   ```powershell
   ngrok http 8000
   ```
3. **Bước 3 – Cấu hình biến môi trường `VITE_API_URL` và CORS:**
   - Tại phía Front-end (`frontend/src/services/api.ts`), hằng số `API_BASE_URL` được thiết kế đọc động từ biến môi trường `import.meta.env.VITE_API_URL || "http://localhost:8000"`. Khi triển khai qua Ngrok hoặc máy chủ đám mây, chỉ cần gán `VITE_API_URL=https://<backend-id>.ngrok-free.app` và thêm Header `ngrok-skip-browser-warning: true` để bỏ qua màn hình chặn trung gian của Ngrok.
   - Tại phía Back-end (`backend/app/main.py`), `CORSMiddleware` được cấu hình cho phép các nguồn (`allow_origins`) từ cả `http://localhost:5173` và tên miền HTTPS của Ngrok, hỗ trợ đầy đủ các phương thức `GET, POST, PUT, PATCH, DELETE, OPTIONS` cùng tiêu đề xác thực `Authorization` và luồng `text/event-stream` (SSE).

---

## 6.3 Quy trình Tích hợp Liên tục (CI/CD Pipeline)

Để đảm bảo mọi bản cập nhật mã nguồn (như việc bổ sung hỗ trợ tiếng Việt đa ngôn ngữ hay nâng cấp bảng điều khiển Admin) không làm hỏng các tính năng vốn có (Regression Bugs), dự án thiết lập quy trình **Tích hợp Liên tục (Continuous Integration – CI)** tự động hóa qua 4 giai đoạn kiểm tra chất lượng nghiêm ngặt mỗi khi có sự kiện `git push` hoặc `Pull Request`:

1. **Giai đoạn 1 – Kiểm tra Quy chuẩn Mã nguồn và An toàn Kiểu tĩnh (Linting & Type Checking):**
   - Phía Back-end: Kiểm tra cú pháp Python và tính hợp lệ của các mô hình dữ liệu Pydantic v2.
   - Phía Front-end: Chạy trình biên dịch `tsc --noEmit` (TypeScript Compiler) và `eslint` để đảm bảo không có bất kỳ lỗi lệch kiểu dữ liệu nào giữa các Component React và dịch vụ API.
2. **Giai đoạn 2 – Thực thi Bộ Kiểm thử Đơn vị và Tích hợp Tự động (Automated Pytest Suite):**
   - Khởi chạy toàn bộ 17 bộ kiểm thử (`TS-01` đến `TS-17`, gồm 346 hàm kiểm thử / 362 ca kiểm thử thu thập bởi `pytest`) trong môi trường cô lập (sử dụng cơ sở dữ liệu SQLite tạm thời và Mock các lời gọi mạng khi kiểm thử đơn vị).
3. **Giai đoạn 3 – Kiểm tra Toàn vẹn Tập dữ liệu Benchmark và Chống rò rỉ (Data Leakage Gate):**
   - Chạy kịch bản kiểm tra cấu trúc tập dữ liệu `benchmarks/ground_truth_dataset.json`, `benchmarks/verified_citations_benchmark.json` và `benchmarks/decision_fixtures.json`, đảm bảo không có sự rò rỉ dữ liệu giữa tập `train`, `dev` và `test`.
4. **Giai đoạn 4 – Kiểm tra Đóng gói Bản dựng (Docker & Vite Production Build Verification):**
   - Chạy lệnh `npm run build` tại thư mục `frontend/` để xác nhận gói tài sản tĩnh (`dist/`) được đóng gói thành công và kiểm tra dựng ảnh Docker (`docker compose config` & `docker build`).

---

## 6.4 Kiểm thử phần mềm (Unit, Integration & System Testing)

### 6.4.1 Chiến lược kiểm thử và Ma trận truy vết yêu cầu (RTM)

Quy trình kiểm thử hệ thống Veri-Cite được thiết kế tuân thủ chặt chẽ tiêu chuẩn quốc tế **ISO/IEC/IEEE 29119** (Software Testing Standard), áp dụng mô hình **Kim tự tháp Kiểm thử 3 Tầng (Testing Pyramid)**:

- **Kiểm thử Đơn vị (Unit Testing – Hộp trắng):** Kiểm thử độc lập từng hàm toán học và biểu thức chính quy trong các mô-đun lẻ như `ReferenceListParser`, `InTextParser`, `CitationMapper`, `FuzzyMatcher`, `SimilarityChecker`, `NeuroSymbolicRuleEngine` và `ScoreCalculator`.
- **Kiểm thử Tích hợp (Integration Testing – Hộp xám):** Kiểm thử sự phối hợp giữa các mô-đun, bao gồm: sự tương tác giữa `VerificationService` với `CacheManager` (`api_cache.db`), cơ chế định tuyến tự động từ `SimilarityChecker` sang mô hình đa ngôn ngữ `paraphrase-multilingual-MiniLM-L12-v2` trong `TextEmbedder`, và sự đồng bộ giữa `Citation Override` với `ScoreCalculator` và `DocumentStore`.
- **Kiểm thử Hệ thống & Giao diện API (System & E2E API Testing – Hộp đen):** Kiểm thử toàn bộ các điểm cuối RESTful API (`/auth`, `/upload`, `/reports`, `/jobs`, `/admin`), kiểm tra phân quyền RBAC (`401 Unauthorized`, `403 Forbidden`), kiểm tra luồng sự kiện SSE và kiểm tra kết xuất báo cáo PDF tiếng Việt.

### 6.4.2 Kết quả thực thi bộ kiểm thử tự động (17 Test Suites – 346 Test Cases)

Nhóm đã áp dụng phương pháp phát triển hướng kiểm thử (**Test-Driven Development – TDD**) xuyên suốt dự án. Nếu như ở cột mốc Báo cáo Giữa kỳ hệ thống có 8 tệp kiểm thử với **311 test cases**, thì đến giai đoạn hoàn thiện Cuối kỳ, toàn bộ mã nguồn tại thư mục `backend/tests/` đã được mở rộng lên **17 bộ kịch bản kiểm thử chuyên biệt (`TS-01` đến `TS-17`)** với tổng cộng **346 hàm kiểm thử tự động (và hơn 360 lượt thực thi параметrized test cases)**. Kết quả chạy thực tế bằng lệnh `python -m pytest backend/tests -v` được tổng hợp chi tiết tại **Bảng 6.1**.

**Bảng 6.1: Kết quả thực thi 17 bộ kiểm thử tự động theo chuẩn ISO/IEC/IEEE 29119 của hệ thống Veri-Cite**

|    Mã Bộ Test    | Tệp kịch bản kiểm thử (`backend/tests/`) | Tầng / Phân hệ kiểm thử                     | Số hàm Test (`def test_`) | Kết quả (`Pass / Fail`) | Tỷ lệ Đạt (%) | Nội dung kiểm thử trọng tâm                                                                                               |
| :-----------------: | :---------------------------------------------- | :----------------------------------------------- | :---------------------------: | :-------------------------: | :---------------: | :----------------------------------------------------------------------------------------------------------------------------- |
| **`TS-01`** | `test_parser.py`                              | Tầng 1 – Reference & PDF Parser                |              13              |         `13 / 0`         |  **100%**  | Bóc tách cú pháp IEEE/APA, xử lý ngắt dòng, Unicode, trích xuất DOI/arXiv.                                           |
| **`TS-02`** | `test_intext_mapper.py`                       | Tầng 1 – In-Text & Citation Mapper             |              41              |         `41 / 0`         |  **100%**  | Khai triển dải `[1-3]`, khớp nối song phương, bắt lỗi `Ghost Citation` và `Orphan Reference`.                   |
| **`TS-03`** | `test_multilingual_vietnamese.py`             | Tầng 1 & Tầng 3 – Đa ngôn ngữ Tiếng Việt |               8               |          `8 / 0`          |  **100%**  | Nhận diện `(Nguyễn và cs., 2023)`, lọc học hàm `PGS. TS.`, gấp dấu NFD `đ->d`, định tuyến SBERT Việt–Anh. |
| **`TS-04`** | `test_author_presentation.py`                 | Tầng 1 & Tầng 2 – Chuẩn hóa Tác giả       |               6               |          `6 / 0`          |  **100%**  | Kiểm tra hoán vị tên tác giả `(Họ, Tên)` $\leftrightarrow$ `(Tên, Họ)` và hiển thị danh xưng.              |
| **`TS-05`** | `test_validator.py`                           | Tầng 2 – Multi-Source Validator & Cache        |              50              |         `50 / 0`         |  **100%**  | API clients (CrossRef, S2, OpenAlex), `FuzzyMatcher` hoán vị tên, Cache TTL, Diacritics.                                  |
| **`TS-06`** | `test_compliance_and_provenance.py`           | Tầng 2 – Tuân thủ & Nguồn gốc dữ liệu    |               9               |          `9 / 0`          |  **100%**  | Kiểm tra lưu vết nguồn gốc `external_id`, `fields_retrieved` và cam kết Zero Claim Leakage.                         |
| **`TS-07`** | `test_neuro.py`                               | Tầng 3 – Sentence-BERT Embeddings              |              29              |         `29 / 0`         |  **100%**  | Vector embedding Sentence-BERT 384 chiều, Cosine Similarity, Sliding Window Chunks.                                           |
| **`TS-08`** | `test_semantic_claim_support.py`              | Tầng 3 – Cross-Encoder NLI                     |               9               |          `9 / 0`          |  **100%**  | Suy diễn NLI `Entailment`, phát hiện mâu thuẫn ngữ nghĩa `Contradiction`, trích xuất câu bằng chứng.           |
| **`TS-09`** | `test_decision_engine.py`                     | Tầng 4 – 8 Symbolic Rules & Scorer             |              15              |         `15 / 0`         |  **100%**  | Cây luật phân loại 8 mức ưu tiên, tính điểm liêm chính `0–100`, trần phạt và sinh giải thích XAI.          |
| **`TS-10`** | `test_pdf_export.py`                          | Tầng 4 – PDF Report Generator                  |              18              |         `18 / 0`         |  **100%**  | Kết xuất báo cáo PDF vector (`summary` & `full`), kiểm tra phông chữ tiếng Việt Unicode.                          |
| **`TS-11`** | `test_api.py`                                 | Tầng API – FastAPI, JWT & Magic Bytes          |              60              |         `60 / 0`         |  **100%**  | Toàn bộ RESTful Endpoints người dùng, xác thực JWT/Bcrypt, kiểm tra chữ ký tệp `%PDF-`.                           |
| **`TS-12`** | `test_admin.py`                               | Phân hệ Quản trị (9 Admin Modules)           |              34              |         `34 / 0`         |  **100%**  | Phân quyền RBAC Admin, giám sát hàng đợi SSE, `Citation Override`, cấu hình nóng Runtime, `Audit Logs`.          |
| **`TS-13`** | `test_pipeline.py`                            | Tích hợp Toàn trình (E2E Pipeline)           |               4               |          `4 / 0`          |  **100%**  | Luồng tích hợp khép kín qua 4 tầng và đo lường độ chịu tải đa luồng.                                           |
| **`TS-14`** | `test_arxiv_corpus_lib.py`                    | Công cụ Thu thập & Xử lý Kho arXiv          |              27              |         `27 / 0`         |  **100%**  | Kiểm thử thư viện tải và chuẩn hóa bài báo thực tế từ kho dữ liệu mở arXiv.                                    |
| **`TS-15`** | `test_benchmark_dataset_integrity.py`         | Kiểm định Toàn vẹn Tập Benchmark           |               7               |          `7 / 0`          |  **100%**  | Kiểm tra cấu trúc lược đồ JSON và tính đầy đủ của các nhãn Ground Truth.                                       |
| **`TS-16`** | `test_benchmark_split_leakage.py`             | Kiểm định Chống Rò rỉ Dữ liệu            |               9               |          `9 / 0`          |  **100%**  | Kiểm chứng thuật toán Union-Find đảm bảo `Group Intersection = 0` giữa `Train`, `Dev`, `Test`.                 |
| **`TS-17`** | `test_benchmark_validity.py`                  | Kiểm định Độ đo Thực nghiệm              |               7               |          `7 / 0`          |  **100%**  | Kiểm tra tính chính xác của các hàm tính Precision, Recall, Macro F1 và Confusion Matrix.                             |
|   **TỔNG**   | **17 Bộ kịch bản (`pytest`)**        | **Toàn bộ Hệ sinh thái Veri-Cite**     |         **346**         |    **`346 / 0`**    | **100.0%** | **Toàn bộ 346 hàm kiểm thử (mở rộng từ 311 tests giữa kỳ) đều đạt 100% PASSED.**                           |

---

## 6.5 Thực nghiệm và Đánh giá hiệu năng trên tập dữ liệu Benchmark

Bên cạnh việc kiểm thử tính đúng đắn của phần mềm (Software Verification), để chứng minh giá trị khoa học và độ chính xác của kiến trúc Neuro-Symbolic 4 tầng (Scientific Validation), nhóm thực hiện đã xây dựng một bộ khung đánh giá thực nghiệm chuẩn hóa tại thư mục `benchmarks/` (gồm `evaluate.py`, `ground_truth_dataset.json`, `verified_citations_benchmark.json`, `decision_fixtures.json`, `DATASET_CARD.md` và bộ báo cáo minh bạch tại `benchmarks/reports/`).

> **Ghi chú Minh bạch Khoa học (Transparency Audit):** Trong đợt rà soát phương pháp luận thực nghiệm vào tháng 10/2026, nhóm đã chủ động loại bỏ hoàn toàn kịch bản chấm điểm sơ khai ban đầu (vốn gán cứng chỉ số bóc tách và dựng đối tượng đầu vào giả định — hiện được lưu trữ đối chứng tại `benchmarks/reports/superseded_evaluation_report_v1.md`) và thiết kế lại toàn bộ hệ thống đánh giá tách biệt thành **3 chế độ thực thi độc lập (`Mode 1`, `Mode 2`, `Mode 3`)** trên 4 phân tập (`ALL`, `TRAIN`, `DEV`, `FROZEN TEST`). Mọi con số trình bày dưới đây đều được trích xuất nguyên bản 100% từ các tệp JSON/Markdown kết quả thực thi tự động (`e2e_summary.json`, `extraction_summary.json`, `decision_benchmark_report.md`).

### 6.5.1 Thiết kế tập dữ liệu chuẩn (Ground Truth Dataset) và Chống rò rỉ dữ liệu

Một thách thức lớn trong lĩnh vực phát hiện ảo giác trích dẫn là hiện chưa có bộ dữ liệu chuẩn công khai nào gán nhãn đồng thời cả 4 loại khuyết tật: (1) Trích dẫn bịa đặt hoàn toàn (`Fabricated`), (2) Trích dẫn bóng ma (`Forward Ghost`), (3) Trích dẫn sai lệch năm/tác giả (`Metadata Mismatch`), và (4) Trích dẫn sai ngữ cảnh/mâu thuẫn nội dung (`Cross-context / NLI Contradiction`).

Do đó, nhóm nghiên cứu đã thiết kế và xây dựng bộ dữ liệu **Veri-Cite Benchmark Dataset** gồm hai thành phần bổ trợ lẫn nhau:

- **Kho tài liệu PDF toàn trình (`ground_truth_dataset.json` – 76 tài liệu PDF, 300 mẫu kiểm chứng):**
  1. **40 bài tiểu luận khoa học có chú giải nhãn chi tiết (`Annotated Synthetic Essays` – 200 trích dẫn đánh giá nhãn End-to-End):** Được thiết kế có kiểm soát chặt chẽ (20 bài chuẩn IEEE và 20 bài chuẩn APA 7), mỗi bài chứa các trích dẫn hợp lệ đan xen các bẫy lỗi tinh vi thuộc đủ các nhóm lỗi học thuật.
  2. **36 bài báo nghiên cứu thực tế từ arXiv (`Unannotated Real arXiv Papers`):** Thuộc các lĩnh vực Học máy, Xử lý ngôn ngữ tự nhiên và Kỹ thuật phần mềm (từ 8 đến 25 trang/bài, bố cục LaTeX 1 cột và 2 cột phức tạp). Để đảm bảo **tính trung thực khoa học tuyệt đối**, do 36 bài báo arXiv này không có nhãn Ground Truth thủ công cho từng mục trong danh mục hàng trăm tài liệu tham khảo của chúng, hệ thống chỉ sử dụng chúng để **kiểm thử sức chịu tải bố cục (Layout Stress-Test) và đo lường độ trễ thực thi (Latency)**, còn các chỉ số Precision/Recall đối chứng ở cấp danh mục của riêng nhóm 36 bài này được báo cáo trung thực là `N/A` (tuyệt đối không gán nhãn giả tạo).
- **Kho mẫu trích dẫn cốt lõi đã xác minh chéo (`verified_citations_benchmark.json` – 110 mẫu cốt lõi + 40 mẫu trong `annotation_review_queue.json`) và Bộ mẫu quyết định cố định (`decision_fixtures.json` – 85 mẫu chuẩn):** Phục vụ kiểm định nguồn gốc dữ liệu (*Provenance Verification*), tinh chỉnh ngưỡng tương đồng và đánh giá cô lập Tầng 4.

Đặc biệt, để ngăn chặn triệt để hiện tượng **Rò rỉ dữ liệu giữa các tập huấn luyện/tinh chỉnh và tập kiểm thử (Data Leakage)** — tức trường hợp cùng một bài báo gốc hoặc cùng một tiêu đề biến thể xuất hiện ở cả tập tinh chỉnh ngưỡng (`Train`/`Dev`) lẫn tập kiểm thử cuối cùng (`Frozen Test`) — nhóm đã cài đặt **Thuật toán Gom cụm Liên thông Hợp – Tìm (Disjoint-Set / Union-Find Grouping Algorithm)** trước khi phân chia dữ liệu (xem **Hình 6.2**):

1. Chuẩn hóa mọi mã DOI, tiêu đề bài báo gốc và văn cảnh câu trích dẫn về dạng chữ thường đã khử dấu câu.
2. Nếu hai mẫu trích dẫn bất kỳ có chung mã DOI, chung tiêu đề chuẩn hóa hoặc có độ tương đồng chuỗi tiêu đề $\ge 0.85$, thuật toán thực hiện phép hợp `Union(i, j)` để đưa chúng vào cùng một **Cụm thực thể liên thông (`Group ID`)**.
3. Phân bổ toàn bộ **11 cụm thực thể độc lập** này vào 3 tập hoàn toàn rời nhau (`Group Intersection = 0`): **Tập `Train` (70.91%)** để phân tích đặc trưng, **Tập `Dev` (14.55%)** để chọn ngưỡng $\theta_{\text{sim}} = 0.45$, và **Tập `Frozen Test` (14.55%)** được khóa cứng để đánh giá độc lập.

```mermaid
flowchart LR
    RawSamples["Tập mẫu trích dẫn gốc<br/>(Citations Corpus)"] --> NormKey["Chuẩn hóa Khóa Thực thể<br/>(Normalized DOI, Title & Claim)"]
    NormKey --> UnionFind["Thuật toán Union-Find Disjoint Grouping<br/>(Gom mọi mẫu trùng DOI / Title Sim ≥ 0.85 vào cùng 1 Cụm)"]
    UnionFind --> Clusters["11 Cụm Thực thể Độc lập Tuyệt đối<br/>(Zero Cross-Split Entity Overlap)"]
    Clusters --> SplitTrain["Tập Train (70.91%)<br/>78 mẫu Core / 210 mẫu E2E (6 Cụm)"]
    Clusters --> SplitDev["Tập Dev (14.55%)<br/>16 mẫu Core / 45 mẫu E2E (3 Cụm)"]
    Clusters --> SplitTest["Tập Frozen Test (14.55%)<br/>16 mẫu Core / 45 mẫu E2E (2 Cụm)"]
```

*Hình 6.2: Thuật toán gom cụm chống rò rỉ dữ liệu (Union-Find Grouping) trên tập Benchmark*

Cấu trúc thống kê của tập dữ liệu Benchmark được trình bày tại **Bảng 6.2**.

**Bảng 6.2: Thống kê cấu trúc và phân phối mẫu của tập dữ liệu Benchmark Veri-Cite**

| Hạng mục dữ liệu Benchmark                                               |    Số lượng / Giá trị    |  Tỷ lệ (%)  | Mục đích sử dụng & Phân bổ thực nghiệm                                                                                                |
| :--------------------------------------------------------------------------- | :---------------------------: | :------------: | :--------------------------------------------------------------------------------------------------------------------------------------------- |
| **Tổng số tài liệu PDF trong kho Benchmark (`ALL`)**             |        `76 tệp PDF`        |     100.0%     | Gồm **40 bài luận có nhãn Ground Truth chi tiết** + **36 bài báo arXiv thực tế** (kiểm thử layout & độ trễ).        |
| **Phân bổ mẫu toàn trình (`300 Verified Benchmark Citations`)** |    `300 mẫu (11 Cụm)`    |     100.0%     | `Train`: 210 mẫu (6 cụm, 40 files) \| `Dev`: 45 mẫu (3 cụm, 8 files) \| `Frozen Test`: 45 mẫu (2 cụm, 8 files).                    |
| **Phân chia mẫu cốt lõi (`Core Verified Split`)**                |    `110 mẫu (11 Cụm)`    |     100.0%     | `Train`: 78 mẫu (70.91%) \| `Dev`: 16 mẫu (14.55%) \| `Frozen Test`: 16 mẫu (14.55%) (+ 40 mẫu hàng đợi rà soát).               |
| **Mẫu đánh giá Bóc tách Tầng 1 (`Mode 1`)**                   |        `76 tệp PDF`        |     100.0%     | Tính Precision/Recall/F1 động trên **40 bài luận có nhãn (200 trích dẫn)**; đo Latency trên toàn bộ **76 tệp PDF**. |
| **Mẫu đánh giá Luật quyết định Tầng 4 (`Mode 2`)**          | `85 mẫu chuẩn (Fixtures)` |     100.0%     | Gồm 15 `VERIFIED`, 35 `SUSPICIOUS`, 30 `HALLUCINATED`, 5 `UNVERIFIABLE` (`Train`: 63, `Dev`: 12, `Test`: 10).                   |
| **Mẫu chấm điểm nhãn Toàn trình (`Mode 3 Labeled`)**          |      `200 trích dẫn`      |     100.0%     | Gồm 40 `VERIFIED`, 80 `SUSPICIOUS`, 80 `HALLUCINATED` (`Train`: 140, `Dev`: 30, `Frozen Test`: 30).                               |
| **Số lượng mẫu rò rỉ giữa các tập (`Leakage`)**             |     **`0 mẫu`**     | **0.0%** | Đảm bảo tính khách quan khoa học tuyệt đối (`Group Overlap = 0` kiểm chứng bởi `TS-16`).                                       |

Hệ thống đánh giá `benchmarks/evaluate.py` được thực thi trên 3 chế độ độc lập (**Mode 1**, **Mode 2** và **Mode 3**) với các độ đo chuẩn quốc tế: **Precision ($P$)**, **Recall ($R$)**, **F1-Score ($F_1$)**, **Macro F1** và **Độ trễ xử lý (Latency – ms)**:

$$
\text{Precision} = \frac{TP}{TP + FP}, \quad \text{Recall} = \frac{TP}{TP + FN}, \quad F_1 = \frac{2 \times \text{Precision} \times \text{Recall}}{\text{Precision} + \text{Recall}}
$$

---

### 6.5.2 Kết quả đánh giá Chế độ 1: Hiệu năng Bóc tách và Ánh xạ Tầng 1

Chế độ 1 (**Mode 1 – Tier 1 Extraction Benchmark**) đánh giá khả năng bóc tách văn bản PDF và phân tích cú pháp biểu thức chính quy của Tầng 1. Các chỉ số Precision, Recall và F1-Score được tính toán động trên toàn bộ **40 bài luận có nhãn chuẩn** (20 bài chuẩn IEEE + 20 bài chuẩn APA 7), trong khi thời gian xử lý được đo trên toàn bộ **76 tệp PDF** (gồm cả 36 bài báo arXiv nhiều trang). Kết quả thực nghiệm trích xuất từ `benchmarks/reports/extraction_benchmark_report.md` và `extraction_summary.json` được trình bày tại **Bảng 6.3**.

**Bảng 6.3: Kết quả thực nghiệm Chế độ 1 – Hiệu năng bóc tách và ánh xạ Tầng 1 (`extraction_summary.json`)**

| Hạng mục đánh giá tại Tầng 1 (Parser & Mapper)                                     |  Precision (%)  |    Recall (%)    |   F1-Score (%)   | Thời gian trung bình / Tệp (ms) | Tỷ trọng thời gian Tầng 1 (%) |
| :---------------------------------------------------------------------------------------- | :--------------: | :--------------: | :--------------: | :--------------------------------: | :-------------------------------: |
| **1. Bóc tách văn bản thô từ PDF (`PyMuPDF Extractor`)**                    |        —        |        —        |        —        |            `32.53 ms`            |              86.93%              |
| **2. Phân tích Danh mục Tài liệu tham khảo (`ReferenceListParser`)**        | **100.0%** | **100.0%** | **100.0%** |            `3.17 ms`            |               8.47%               |
| **3. Bóc tách Trích dẫn trong thân bài (`InTextParser`)**                   | **100.0%** | **100.0%** | **100.0%** |            `0.93 ms`            |               2.49%               |
| **4. Ánh xạ Song phương & Phát hiện `Ghost Citation` (`CitationMapper`)** | **100.0%** | **100.0%** | **100.0%** |            `0.80 ms`            |               2.14%               |
| **TỔNG HỢP TOÀN TẦNG 1 (40 bài có nhãn / 76 tệp PDF đo độ trễ)**        | **100.0%** | **100.0%** | **100.0%** |   **`37.42 ms / tệp`**   |         **100.0%**         |

**Nhận xét kết quả Chế độ 1:**

- Mô-đun Tầng 1 đạt điểm tuyệt đối **F1-Score = 100.0%** trên cả hai chuẩn trích dẫn **IEEE** (20 bài luận) và **APA 7** (20 bài luận) ở tất cả các phân tập (`ALL`, `TRAIN`, `DEV`, `FROZEN TEST`), phát hiện chính xác 100% các trích dẫn bóng ma (`Ghost F1 = 100.0%`) và khắc phục hoàn toàn sự cố gãy dòng từng khiến Recall ở mốc giữa kỳ chỉ đạt 50.0%.
- Tốc độ xử lý trung bình của toàn bộ Tầng 1 trên 76 tệp PDF chỉ mất **37.42 mili-giây cho mỗi tệp PDF** (Trung vị `Median = 8.95 ms`, Phân vị 95 `P95 = 132.16 ms`, `Min = 2.04 ms`, `Max = 180.58 ms` đối với bài khảo sát arXiv dài 25 trang), trong đó khâu đọc tệp nhị phân PDF bằng `PyMuPDF` chiếm `32.53 ms` (86.93%), còn các thuật toán Regex và ánh xạ đồ thị hai phía trong bộ nhớ tốn chưa tới `5 ms`.

---

### 6.5.3 Kết quả đánh giá Chế độ 2: Độ chính xác Suy diễn Luật Tầng 4

Chế độ 2 (**Mode 2 – Tier 4 Decision Engine Benchmark**) kiểm định tính chặt chẽ và không mâu thuẫn của tập 8 luật suy diễn ưu tiên trong `NeuroSymbolicRuleEngine` trên **85 mẫu kiểm thử đa kịch bản có truy vết nguồn gốc (`decision_fixtures.json`)** mà không hề rò rỉ nhãn mong đợi vào đầu vào của bộ luật (`benchmarks/reports/decision_benchmark_report.md`). Kết quả độ chính xác theo từng lớp và Ma trận nhầm lẫn (Confusion Matrix) được trình bày tại **Bảng 6.4**.

**Bảng 6.4: Kết quả thực nghiệm Chế độ 2 – Độ chính xác và Ma trận nhầm lẫn của Tầng 4 trên 85 mẫu chuẩn**

| Nhãn thực tế (Ground Truth) \ Nhãn dự đoán     |                                         Dự đoán: `VERIFIED`                                         | Dự đoán: `SUSPICIOUS` | Dự đoán: `HALLUCINATED` | Dự đoán: `UNVERIFIABLE` | Precision (%) | Recall (%) |   F1-Score (%)   |
| :---------------------------------------------------- | :------------------------------------------------------------------------------------------------------: | :------------------------: | :--------------------------: | :--------------------------: | :-----------: | :--------: | :--------------: |
| **Thực tế: `VERIFIED` (15 mẫu)**           |                                             **`15`**                                             |           `0`           |            `0`            |            `0`            |    100.0%    |   100.0%   | **100.0%** |
| **Thực tế: `SUSPICIOUS` (35 mẫu)**         |                                                  `0`                                                  |      **`35`**      |            `0`            |            `0`            |    100.0%    |   100.0%   | **100.0%** |
| **Thực tế: `HALLUCINATED` (30 mẫu)**       |                                                  `0`                                                  |           `0`           |       **`30`**       |            `0`            |    100.0%    |   100.0%   | **100.0%** |
| **Thực tế: `UNVERIFIABLE` (5 mẫu)**        |                                                  `0`                                                  |           `0`           |            `0`            |       **`5`**       |    100.0%    |   100.0%   | **100.0%** |
| **CHỈ SỐ TỔNG HỢP CHẾ ĐỘ 2 (`85/85`)** | \multicolumn{4}{c}{\textbf{Overall Accuracy = 100.0% \| Macro F1 = 100.0% \| Binary Defect F1 = 100.0%}} |      **100.0%**      |       **100.0%**       |     **`100.0%`**     |              |            |                  |

**Nhận xét kết quả Chế độ 2:**

- Ma trận nhầm lẫn (Confusion Matrix) đạt cấu trúc đường chéo hoàn hảo (`15/15`, `35/35`, `30/30`, `5/5`) trên toàn tập `ALL` (85 fixtures) cũng như trên từng phân tập `TRAIN` (63 fixtures), `DEV` (12 fixtures) và `FROZEN TEST` (10 fixtures). Điều này khẳng định thứ tự ưu tiên của 8 luật biểu tượng (`RULE_02_GHOST_FORWARD` $\to \dots \to$ `RULE_07_VERIFIED`) hoàn toàn nhất quán, phân tách rạch ròi giữa lỗi ảo giác bịa đặt (Type 1: `15/15`), lỗi sai lệch siêu dữ liệu (Type 2: `15/15`), lỗi sai ngữ cảnh (Type 3: `15/15`), lỗi trích dẫn ma / mồ côi (Type 4: `20/20`), nguồn hợp lệ (`15/15`) và nguồn web không khả kiểm (`5/5`).
- Thời gian suy diễn trung bình của Tầng 4 chỉ mất **0.004 mili-giây / quyết định** (tổng thời gian chạy 85 fixtures là `0.36 ms`), chứng minh tầng suy diễn biểu tượng hầu như không gây thêm bất kỳ độ trễ nào cho hệ thống.

---

### 6.5.4 Kết quả đánh giá Chế độ 3: Hiệu năng Toàn trình (End-to-End Pipeline)

Chế độ 3 (**Mode 3 – End-to-End Pipeline Benchmark**) là bài kiểm tra khắc nghiệt và sát thực tế nhất: hệ thống nhận trực tiếp các tệp PDF đầu vào và chạy xuyên suốt qua cả 4 tầng xử lý liên thông:

- **Tầng 1:** Bóc tách văn bản PDF thực tế bằng `PyMuPDF` và phân tích Regex.
- **Tầng 2:** Tra cứu xác thực siêu dữ liệu ở chế độ **`e2e_replay` (`OFFLINE REPLAY / FIXTURE BENCHMARK – Simulated Cache`)** sử dụng các bản ghi phản hồi API đã ghi nhận thực tế nhằm đảm bảo tính tái lập 100% (Deterministic Reproducibility), không bị nhiễu bởi biến động đường truyền mạng hoặc giới hạn Rate-Limit khi chạy hàng loạt.
- **Tầng 3:** Nhúng câu bằng mô hình **Sentence-BERT** (`all-MiniLM-L6-v2` / `paraphrase-multilingual-MiniLM-L12-v2`) và suy diễn **Cross-Encoder NLI** (`nli-MiniLM2-L6-H768`) thực tế trên CPU.
- **Tầng 4:** Đưa ra nhãn phán quyết cuối cùng cho toàn bộ **200 trích dẫn có nhãn Ground Truth** (thuộc 40 bài tiểu luận tổng hợp) và đo độ trễ trên toàn bộ **76 tệp PDF**.

Kết quả thực nghiệm trích xuất chính xác từ `benchmarks/reports/e2e_benchmark_report.md` và `benchmarks/reports/e2e_summary.json` (cùng các phân tập `train/e2e_summary.json`, `dev/e2e_summary.json`, `test/e2e_summary.json`) được trình bày chi tiết tại **Bảng 6.5a**, **Bảng 6.5b** và **Bảng 6.5c**.

**Bảng 6.5a: Kết quả thực nghiệm Chế độ 3 – Hiệu năng phân loại toàn trình (End-to-End Classification) và phân rã độ trễ trên tập `ALL` (`e2e_summary.json`)**

| Chỉ số đánh giá Toàn trình (End-to-End Metrics – Split `ALL`)           |    Giá trị đạt được    | Phân tích chi tiết theo Nhóm trạng thái / Tầng xử lý (`200 trích dẫn / 76 tệp PDF`)                                                                            |
| :-------------------------------------------------------------------------------- | :----------------------------: | :--------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **1. Độ chính xác tổng thể (`Overall Multi-Class Accuracy`)**       |      **`96.5%`**      | Phân loại chính xác **193 / 200** trích dẫn qua cả 4 tầng xử lý liên thông.                                                                                |
| **2. Điểm F1 Trung bình Đa lớp (`Multi-Class Macro F1`)**            |      **`95.4%`**      | `Macro Precision = 97.3%`, `Macro Recall = 94.2%`, `Weighted F1 = 96.4%`.                                                                                              |
| **3. Điểm F1 Phát hiện Khuyết tật Nhị phân (`Binary Defect F1`)** |      **`97.9%`**      | Phát hiện trích dẫn lỗi (`Defect` vs. `Valid`): **Accuracy = `96.5%`**, **Precision = `95.8%`** (160/167), **Recall = `100.0%`** (160/160). |
| — *Chi tiết Lớp `HALLUCINATED` (Support = 80 mẫu)*                        |   **F1 = `100.0%`**   | `Precision = 100.0%` (80/80), `Recall = 100.0%` (80/80) — Không bỏ sót bất kỳ trích dẫn bịa đặt hay Ghost nào.                                               |
| — *Chi tiết Lớp `SUSPICIOUS` (Support = 80 mẫu)*                          |    **F1 = `95.8%`**    | `Precision = 92.0%` (80/87), `Recall = 100.0%` (80/80) — Phát hiện đủ 100% các ca lệch năm và lệch ngữ cảnh.                                                 |
| — *Chi tiết Lớp `VERIFIED` (Support = 40 mẫu)*                            |    **F1 = `90.4%`**    | `Precision = 100.0%` (33/33 — 0 báo động giả sang hợp lệ), `Recall = 82.5%` (33/40 — 7 mẫu bị gắn cờ thận trọng sang `SUSPICIOUS`).                      |
| — *Chi tiết Lớp `UNVERIFIABLE` (Support = 0 trong 40 bài luận)*          |   `N/A` *(Mode 2: 100%)*   | Trong 40 bài luận E2E không chứa mẫu URL thuần túy (`Support = 0`); lớp này đã được kiểm định ở Mode 2 đạt `100.0%` (5/5).                           |
| **4. Thời gian xử lý Toàn trình Trung bình (`Mean E2E Latency`)**   | **`229.36 ms / tệp`** | Đo trên 76 tệp PDF ở chế độ `e2e_replay`: Trung vị (`Median`) = **`63.37 ms`** \| Phân vị 95 (`P95`) = **`159.02 ms`**.                      |
| — *Phân rã độ trễ Tầng 1 (`Parser & Mapper`)*                          |    `32.19 ms` (`14.0%`)    | Bóc tách PDF bằng PyMuPDF và chạy Regex ánh xạ cấu trúc trên 76 tệp PDF.                                                                                          |
| — *Phân rã độ trễ Tầng 2 (`Validator – Replay / Cache`)*              |     `4.68 ms` (`2.0%`)     | Tra cứu siêu dữ liệu qua bản ghi `e2e_replay` / bộ nhớ đệm SQLite `api_cache.db`.                                                                               |
| — *Phân rã độ trễ Tầng 3 (`Sentence-BERT & NLI`)*                      |   `191.65 ms` (`83.6%`)   | Chiếm tỷ trọng lớn nhất do nạp mô hình Cold-Start ở tệp đầu tiên (`12,247 ms`) và suy luận Transformer trên CPU.                                           |
| — *Phân rã độ trễ Tầng 4 (`Rule Engine & XAI`)*                        |     `0.84 ms` (`0.4%`)     | Áp dụng 8 luật ưu tiên, tính điểm `ScoreCalculator` và sinh giải thích XAI.                                                                                     |

**Bảng 6.5b: Ma trận nhầm lẫn Toàn trình (End-to-End Confusion Matrix) trên 200 trích dẫn có nhãn (`benchmarks/reports/e2e_benchmark_report.md`)**

| Nhãn thực tế (Ground Truth) \ Nhãn dự đoán E2E       | Dự đoán: `VERIFIED` | Dự đoán: `SUSPICIOUS` | Dự đoán: `HALLUCINATED` | Dự đoán: `UNVERIFIABLE` | Tổng mẫu thực tế (`Support`) |
| :---------------------------------------------------------- | :----------------------: | :------------------------: | :--------------------------: | :--------------------------: | :--------------------------------: |
| **Thực tế: `VERIFIED` (Hợp lệ)**                | **`33` (82.5%)** |       `7` (17.5%)       |         `0` (0.0%)         |         `0` (0.0%)         |            **40**            |
| **Thực tế: `SUSPICIOUS` (Nghi vấn / Sai lệch)** |       `0` (0.0%)       | **`80` (100.0%)** |         `0` (0.0%)         |         `0` (0.0%)         |            **80**            |
| **Thực tế: `HALLUCINATED` (Bịa đặt / Ghost)**  |       `0` (0.0%)       |        `0` (0.0%)        |  **`80` (100.0%)**  |         `0` (0.0%)         |            **80**            |
| **Thực tế: `UNVERIFIABLE` (Không khả kiểm)**   |          `0`          |           `0`           |            `0`            |            `0`            |            **0**            |

**Bảng 6.5c: Đối sánh kết quả thực nghiệm Chế độ 3 trên 4 phân tập độc lập (`ALL`, `TRAIN`, `DEV`, `FROZEN TEST`)**

| Phân tập Đánh giá (`Benchmark Split`)             | Số tệp PDF (`Synthetic + arXiv`) | Số trích dẫn chấm điểm E2E |       Overall Accuracy (%)       | Multi-Class Macro F1 (%) | Binary Defect Recall (%) | Binary Defect Precision (%) | Binary Defect F1 (%) | Median E2E Latency (ms) | Mean E2E Latency (ms)* |
| :------------------------------------------------------- | :----------------------------------: | :------------------------------: | :-------------------------------: | :----------------------: | :----------------------: | :-------------------------: | :------------------: | :---------------------: | :---------------------: |
| **1. Tập `TRAIN` (6 cụm thực thể)**          |      `40 tệp` *(28 + 12)*      |       `140 trích dẫn`       |   **97.1%** *(136/140)*   |     **96.3%**     |     **100.0%**     |            96.6%            |   **98.3%**   |      `86.82 ms`      |      `518.82 ms`      |
| **2. Tập `DEV` (3 cụm thực thể)**            |        `8 tệp` *(6 + 2)*        |        `30 trích dẫn`        |    **96.7%** *(29/30)*    |     **95.6%**     |     **100.0%**     |            96.0%            |   **98.0%**   |      `102.99 ms`      |     `2084.25 ms`     |
| **3. Tập `FROZEN TEST` (2 cụm đóng băng)**  |        `8 tệp` *(6 + 2)*        |        `30 trích dẫn`        |    **93.3%** *(28/30)*    |     **90.8%**     |     **100.0%**     |            92.3%            |   **96.0%**   |      `111.21 ms`      |     `2056.82 ms`     |
| **4. Toàn bộ Tập `ALL` (11 cụm thực thể)** | **`76 tệp` *(40 + 36)*** |  **`200 trích dẫn`**  | **`96.5%` *(193/200)*** |   **`95.4%`**   |   **`100.0%`**   |     **`95.8%`**     | **`97.9%`** | **`63.37 ms`** | **`229.36 ms`** |

*(Ghi chú `*`: Trong mỗi lần chạy độc lập từng phân tập, tệp PDF đầu tiên `file_idx = 1` luôn gánh chi phí nạp lười khởi động lạnh `Cold-Start Lazy Loading` của 2 mô hình Sentence-BERT và Cross-Encoder NLI vào RAM mất khoảng `12.2s – 16.7s`, trong khi từ tệp thứ 2 trở đi thời gian xử lý chỉ mất `38 ms – 118 ms/tệp`. Khi chia chi phí khởi động lạnh này cho 8 tệp ở tập `DEV`/`TEST`, giá trị trung bình cộng `Mean Latency` là `~2.05s`, còn khi chia cho toàn bộ 76 tệp ở tập `ALL`, `Mean Latency` là **`229.36 ms`** và giá trị trung vị thực tế khi mô hình đã ấm là **`63.37 ms`**).*

**Phân tích sâu kết quả thực nghiệm Toàn trình:**

1. **Độ nhạy tuyệt đối `100.0%` với Trích dẫn Bịa đặt và Khuyết tật học thuật (`Hallucinated F1 = 100.0%`, `Binary Defect Recall = 100.0%` trên cả 4 phân tập):** Ma trận nhầm lẫn tại **Bảng 6.5b** chứng minh hệ thống không để lọt bất kỳ một trích dẫn lỗi nào sang nhãn hợp lệ (`VERIFIED Precision = 100.0%`, không có bất kỳ ca `SUSPICIOUS` hay `HALLUCINATED` nào bị nhận nhầm thành `VERIFIED`). Toàn bộ 7/200 trường hợp lệch nhãn trên tập `ALL` (tương ứng 4/140 ở tập `TRAIN`, 1/30 ở tập `DEV` và 2/30 ở tập `FROZEN TEST`) đều rơi vào ô `(Thực tế: VERIFIED -> Dự đoán: SUSPICIOUS)`. Nguyên nhân là do ở một số câu trích dẫn viết quá cô đọng hoặc diễn đạt gián tiếp, điểm Cosine Similarity của SBERT rơi xuống sát dưới ngưỡng `0.45`, khiến hệ thống kích hoạt cờ cảnh báo thận trọng (`Conservative Flagging`). Trong nghiệp vụ rà soát liêm chính học thuật, việc ưu tiên không bỏ lọt gian lận (`Defect Recall = 100.0%`) và gắn cờ vàng để giảng viên kiểm tra lại 7 ca biên này là hành vi an toàn và có lợi nhất.
2. **Tính khái quát hóa vững chắc trên tập Kiểm thử Đóng băng (`Frozen Test`):** Ngay cả trên phân tập `FROZEN TEST` hoàn toàn tách biệt về mặt thực thể (`Group Intersection = 0`), hệ thống vẫn duy trì **`100.0%` F1 ở lớp `HALLUCINATED`**, **`96.0%` Binary Defect F1** và **`93.3%` Overall Accuracy**, chứng minh các quy tắc và ngưỡng toán học của Veri-Cite không hề bị quá khớp (*Overfitting*) vào tập huấn luyện.

---

### 6.5.5 Đối chiếu sự bứt phá hiệu năng từ Báo cáo Giữa kỳ đến Báo cáo Cuối kỳ

Trong Báo cáo Giữa kỳ (nộp ngày 25/10/2026), nhóm đã thẳng thắn chỉ ra một số hạn chế ban đầu (như chỉ số Recall bóc tách mục References ở Tầng 1 mới đạt `50.0%` do hiện tượng ngắt dòng dị thường trong PDF, chưa hỗ trợ mô hình đa ngôn ngữ tiếng Việt và độ trễ trung bình khi gọi trực tiếp API mạng ở mức `1045.63 ms/tài liệu`) đồng thời đề ra kế hoạch bứt phá từ Tuần 9 đến Tuần 13.

Đến thời điểm hoàn thiện Báo cáo Cuối kỳ này, nhóm đã thực hiện trọn vẹn toàn bộ cam kết cải tiến. Sự tiến hóa vượt bậc về quy mô dữ liệu, độ chính xác thuật toán và tốc độ xử lý giữa hai cột mốc được đối chiếu minh bạch tại **Bảng 6.6**.

**Bảng 6.6: Đối chiếu sự tiến hóa và bứt phá hiệu năng của hệ thống Veri-Cite từ mốc Báo cáo Giữa kỳ đến Báo cáo Cuối kỳ**

| Tiêu chí đánh giá / Hạng mục kỹ thuật                                    |           Kết quả tại mốc Báo cáo Giữa kỳ           |              Kết quả tại mốc Báo cáo Cuối kỳ (`Split ALL` & `Frozen Test`)              | Mức độ cải thiện & Giải pháp kỹ thuật đã thực hiện                                                                                                                             |
| :-------------------------------------------------------------------------------- | :----------------------------------------------------------: | :-------------------------------------------------------------------------------------------------: | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **1. Quy mô tập dữ liệu thực nghiệm (`Benchmark Corpus`)**          |      `45 tài liệu PDF`*(15 Synthetic + 30 arXiv)*      |            **`76 tài liệu PDF`***(40 Synthetic + 36 arXiv, 300 trích dẫn)*            | **Tăng +68.9% quy mô tài liệu**; bổ sung thuật toán chia 11 cụm chống rò rỉ dữ liệu (`Union-Find Group Split`, `Leakage = 0`).                                       |
| **2. Số lượng ca kiểm thử tự động (`Automated Pytest Suite`)**    |             `311 tests`*(8 bộ kịch bản)*             |           **`346 hàm test (362 test cases)`***(17 bộ kịch bản, 100% Pass)*           | **Mở rộng thêm 9 bộ kịch bản mới** (Kiểm thử tiếng Việt, Provenance, Anti-leakage, Author Permutation, arXiv Corpus).                                                      |
| **3. Độ nhạy bóc tách Danh mục TLTK (`Tier 1 Reference Recall`)**   |           `Recall = 50.0%`*(F1-Score = 66.7%)*           |                   **`Recall = 100.0%`***(F1-Score = **100.0%**)*                   | **Tăng gấp đôi (+50.0% Recall)** nhờ nâng cấp heuristic hợp nhất dòng gãy (`line-unwrap`), lọc `bbox` Header/Footer và chuẩn hóa dấu câu.                        |
| **4. Độ chính xác bóc tách `In-Text Claims` & `Ghost Citations`** |                       `F1 = 100.0%`                       |                                      **`F1 = 100.0%`**                                      | Duy trì độ chính xác tuyệt đối `100.0%` trên cả chuẩn IEEE và APA 7 (mở rộng từ 15 bài lên 40 bài luận có nhãn).                                                     |
| **5. Độ chính xác Cây quyết định Tầng 4 (`85 Frozen Fixtures`)** |         `Accuracy = 100.0%`*(0.004 ms/citation)*         |                       **`Accuracy = 100.0%`***(0.004 ms/citation)*                       | Duy trì cấu trúc đường chéo hoàn hảo (`15/15`, `35/35`, `30/30`, `5/5`) trên ma trận 8 quy tắc ưu tiên ở mọi phân tập.                                            |
| **6. Phát hiện sai phạm toàn trình (`End-to-End Binary Defect F1`)** |              `81.5%`*(Overall Acc = 84.0%)*              | **`97.9%` (`ALL`) \| `96.0%` (`Test`)***(Precision 95.8%, Recall **100.0%**)* | **Tăng vọt +16.4% điểm F1** (Recall phát hiện lỗi đạt tuyệt đối `100.0%`) nhờ khắc phục triệt để lỗi rơi rớt References ở Tầng 1 và tinh chỉnh Tầng 2–3. |
| **7. Điểm F1 Trung bình Đa lớp Toàn trình (`E2E Macro F1`)**       |                          `78.8%`                          |    **`95.4%` (`ALL`) \| `90.8%` (`Test`)***(Overall Accuracy = **96.5%**)*    | **Tăng +16.6% Macro F1** (`HALLUCINATED F1 = 100.0%`, `SUSPICIOUS F1 = 95.8%`, `VERIFIED F1 = 90.4%` với Precision `100.0%`).                                               |
| **8. Độ trễ xử lý Toàn trình Trung bình (`Mean E2E Latency`)**    | `1045.63 ms / tệp` *(Live API)**(Median = 271.07 ms)* |         **`229.36 ms / tệp` *(Replay/Cache)****(Median = **63.37 ms**)*         | **Giảm 78.1% độ trễ** khi vận hành với bộ nhớ đệm SQLite WAL / `e2e_replay` (`Tầng 2 = 4.68 ms` so với `533.28 ms` khi gọi mạng mới) và `@lru_cache` vector. |
| **9. Hỗ trợ Văn bản Học thuật Tiếng Việt & Đa ngôn ngữ**         |      Chỉ hỗ trợ Tiếng Anh*(`all-MiniLM-L6-v2`)*      |                **Hỗ trợ toàn diện Việt – Anh***(`Dual-Model SBERT`)*                | Tích hợp thành công `paraphrase-multilingual-MiniLM-L12-v2`, tự động định tuyến ngôn ngữ và nhận diện `(Nguyễn và cs., 2023)`.                                         |
| **10. Đóng gói Container & Quản trị Hệ thống**                       |                   Chạy cục bộ cơ bản                   |                            **Docker Compose + 9 Phân hệ Admin**                            | Hoàn thiện `Dockerfile` CPU-optimized, 2 Persistent Volumes, `Citation Override` tự tính lại điểm và cấu hình nóng Runtime.                                                  |

---

# CHƯƠNG 7. KẾT LUẬN

Chương cuối cùng này tổng kết lại toàn bộ những kết quả nghiên cứu lý thuyết và thực nghiệm kỹ thuật mà nhóm sinh viên thực hiện đã đạt được trong khuôn khổ Dự án Công nghệ Thông tin, đồng thời thẳng thắn nhìn nhận những mặt hạn chế còn tồn tại, những thuận lợi – khó khăn trong quá trình phát triển và đề xuất lộ trình nâng cấp hệ thống **Veri-Cite** trong tương lai.

---

## 7.1 Kết luận

### 7.1.1 Những vấn đề đạt được

Sau 12 tuần làm việc nghiêm túc, bám sát mục tiêu đề ra tại Chương 1 và bản thiết kế tại Chương 4, nhóm thực hiện (**Lê Văn Triều An – 52300002** và **Võ Thanh Phong – 52300050**) dưới sự hướng dẫn của **ThS. Võ Thị Kim Anh** đã hoàn thành trọn vẹn 100% các mục tiêu từ **O1** đến **O6**, cụ thể:

1. **Xây dựng thành công Kiến trúc Kiểm chứng Trích dẫn Khoa học 4 Tầng Neuro-Symbolic hoàn chỉnh:**
   - **Tầng 1 (`Parser & Mapper`):** Giải quyết triệt để bài toán bóc tách văn bản PDF học thuật đa cột bằng `PyMuPDF`, phân tích chính xác cả hai chuẩn **IEEE** và **APA 7**, hỗ trợ đầy đủ bảng mã tiếng Việt có dấu (nhận diện `(Nguyễn và cs., 2023)`, lọc học hàm `PGS., TS.`, gấp dấu Unicode NFD) và đạt độ chính xác **F1 = 100.0%** trong việc phát hiện **Trích dẫn Bóng ma (`Ghost Citations`)** cũng như **Tài liệu Mồ côi (`Orphan References`)**.
   - **Tầng 2 (`Multi-Source Validator`):** Tích hợp thành công cơ chế truy vấn thác nước đa luồng kết hợp 3 cổng dữ liệu học thuật mở lớn nhất thế giới (**CrossRef REST API**, **Semantic Scholar Graph API**, **OpenAlex API**), giải mã chỉ mục đảo `abstract_inverted_index`, đối sánh mờ thông minh bằng `FuzzyMatcher` và lưu đệm bền vững SHA-256 trong `api_cache.db` (tuân thủ nghiêm ngặt quy tắc truy xuất nguồn gốc dữ liệu và bảo mật không gửi câu Claim ra ngoài).
   - **Tầng 3 (`Neuro-Semantic & NLI Checker`):** Thiết kế thành công kiến trúc nạp lười hai mô hình **Sentence-BERT** (`all-MiniLM-L6-v2` cho tiếng Anh và `paraphrase-multilingual-MiniLM-L12-v2` cho đa ngôn ngữ Việt–Anh) kết hợp mô hình suy diễn logic 3 lớp **Cross-Encoder NLI** (`nli-MiniLM2-L6-H768`), giải quyết xuất sắc bài toán phát hiện trích dẫn sai ngữ cảnh (`Cross-context Citation`) và trích dẫn xuyên ngôn ngữ (luận văn tiếng Việt trích dẫn bài báo tiếng Anh).
   - **Tầng 4 (`Neuro-Symbolic Rule Engine & XAI`):** Hiện thực hóa ma trận **8 luật suy diễn ưu tiên (`RULE_01` đến `RULE_07`)** đạt độ chính xác tuyệt đối **100.0%** trên bộ mẫu chuẩn, công thức tính **Điểm Liêm chính Học thuật (`0 – 100`)** có trần phạt công bằng theo từng nhóm lỗi, bộ sinh chuỗi lý luận giải thích minh bạch **Explainable AI (XAI)** và trình kết xuất báo cáo PDF tiếng Việt Unicode (`DejaVuSans.ttf`).
2. **Phát triển thành công Ứng dụng Web Toàn diện và Trung tâm Quản trị 9 Phân hệ:**
   - Giao diện người dùng (`React 19 + TypeScript + Tailwind CSS`) hiện đại theo phong cách *"Editorial Academic Precision"*, hỗ trợ Dark/Light Mode, truyền phát tiến trình thời gian thực qua giao thức **Server-Sent Events (SSE)**, vòng điểm `IntegrityRing` và ngăn kéo đối sánh bằng chứng `CitationDetailDrawer`.
   - Giao diện **Admin Panel gồm 9 phân hệ chuyên sâu**, cho phép quản lý người dùng & RBAC, kiểm duyệt tài liệu, thực hiện **Ghi đè phán quyết (`Citation Override`)** có tự động tính lại điểm số, giám sát hàng đợi Job, quản lý Cache, kiểm tra sức khỏe mô hình AI, cấu hình nóng ngưỡng toán học thời gian thực (`Hot-reconfiguration`) và tra cứu nhật ký kiểm toán bảo mật bất biến (`Audit Logs`).
3. **Kiểm chứng Thực nghiệm Nghiêm ngặt và Đóng gói Triển khai Chuẩn Công nghiệp:**
   - Vượt qua toàn bộ **346/346 hàm kiểm thử tự động (`pytest` – hơn 360 test cases, mở rộng từ 311 tests ở mốc giữa kỳ)** thuộc 17 bộ kịch bản theo chuẩn ISO/IEC/IEEE 29119.
   - Hoàn thành trọn vẹn kế hoạch bứt phá cuối kỳ: nâng Recall bóc tách References từ `50.0%` lên **`100.0%`**, nâng điểm F1 phát hiện sai phạm toàn trình (**Binary Defect Detection F1**) từ `81.5%` lên **`97.9%`** (**Overall Accuracy = 96.5%**, **Macro F1 = 95.4%**) và rút ngắn thời gian xử lý trung bình từ `1045.63 ms` xuống **`229.36 ms/tài liệu`** trên tập dữ liệu Benchmark 76 PDFs có kiểm soát chống rò rỉ dữ liệu bằng thuật toán Union-Find, đồng thời đóng gói sẵn sàng triển khai bằng **Docker & Docker Compose**.

### 7.1.2 Những vấn đề chưa đạt được

Bên cạnh những kết quả đạt được, do giới hạn về thời gian thực hiện đồ án và phạm vi truy cập dữ liệu mở, hệ thống hiện tại vẫn còn một số hạn chế nhất định:

1. **Phụ thuộc vào văn bản Tóm tắt (Abstract) thay vì Toàn văn (Full-text) của bài báo gốc:** Các cổng API học thuật mở (CrossRef, Semantic Scholar, OpenAlex) chỉ cung cấp công khai phần siêu dữ liệu và bản tóm tắt (Abstract) do rào cản bản quyền (Paywall) của các nhà xuất bản thương mại (như Elsevier, Springer, IEEE Xplore). Do đó, nếu tác giả trích dẫn một con số thực nghiệm rất nhỏ nằm sâu ở phần Phụ lục hoặc Bảng biểu trang trong của bài báo gốc mà thông tin đó không được nhắc tới trong Abstract, Tầng 3 có thể chấm điểm tương đồng thấp và gắn nhãn cảnh báo thận trọng (`SUSPICIOUS`).
2. **Chưa tích hợp nhận dạng ký tự quang học (OCR) cho các tệp PDF quét ảnh:** Hiện tại, Tầng 1 (`PyMuPDF`) làm việc trên lớp văn bản số hóa có sẵn của tệp PDF. Đối với các luận văn cũ được chụp ảnh hoặc quét (Scan) thành tệp PDF thuần hình ảnh mà chưa qua lớp OCR, hệ thống chưa thể bóc tách trực tiếp văn bản.
3. **Phạm vi cơ sở dữ liệu sách giáo trình và tạp chí nội địa tiếng Việt:** Các sách chuyên khảo in trong nước hoặc các tạp chí khoa học tiếng Việt chưa đăng ký mã định danh DOI quốc tế trên CrossRef/OpenAlex sẽ được hệ thống xếp vào nhóm `UNVERIFIABLE` (hoặc cần Admin xác nhận thủ công qua tính năng `Citation Override`).

### 7.1.3 Thuận lợi và khó khăn

**Thuận lợi:**

- Nhóm nhận được sự định hướng học thuật rất sát sao, tận tâm và những góp ý chuyên môn sâu sắc từ giảng viên hướng dẫn **ThS. Võ Thị Kim Anh** ngay từ giai đoạn xác lập bài toán Neuro-Symbolic cho đến khi thiết kế bộ dữ liệu thực nghiệm.
- Hai thành viên trong nhóm có sự phối hợp ăn ý, phân chia rõ ràng trách nhiệm giữa mảng Lõi thuật toán AI/NLP Back-end và mảng Kiến trúc Giao diện/Admin/Kiểm thử, kết hợp sử dụng hiệu quả Git, Docker và tài liệu đặc tả tự động Swagger UI.
- Cộng đồng khoa học mở quốc tế (CrossRef Polite Pool, AI2 Semantic Scholar, OurResearch OpenAlex và HuggingFace) cung cấp nền tảng API và các mô hình ngôn ngữ tiền huấn luyện chất lượng rất cao.

**Khó khăn:**

- **Sự phức tạp và thiếu đồng nhất của văn bản PDF khoa học thực tế:** Các bài báo có muôn vàn biến thể trình bày khác nhau (bố cục 2 cột, công thức toán học xen giữa câu, dấu gạch nối ngắt từ cuối dòng, ký tự Unicode tổ hợp và dựng sẵn trong tiếng Việt). Nhóm đã phải trải qua nhiều vòng tinh chỉnh biểu thức chính quy và thuật toán chuẩn hóa NFD để đạt được độ chính xác bóc tách 100%.
- **Bài toán cân bằng giữa Độ chính xác ngữ nghĩa và Tài nguyên phần cứng CPU:** Việc chạy đồng thời mô hình đa ngôn ngữ 12 tầng Transformer và mô hình Cross-Encoder NLI trên hàng chục trích dẫn dễ gây nghẽn cổ chai nếu không tối ưu. Nhóm đã phải thiết kế cơ chế nạp lười Singleton (`Lazy Loading`), bộ nhớ đệm vector `@lru_cache` và xử lý bất đồng bộ qua `ThreadPoolExecutor` kết hợp SSE để vừa giữ độ trễ trung bình ở mức `~229 ms`, vừa không làm đơ giao diện người dùng.

---

## 7.2 Hướng phát triển trong tương lai

Để đưa **Veri-Cite** trở thành một nền tảng kiểm định liêm chính học thuật quy mô lớn được triển khai rộng rãi tại các trường đại học và tạp chí khoa học tại Việt Nam, nhóm đề xuất 5 hướng phát triển trọng tâm trong giai đoạn tiếp theo:

1. **Mở rộng đối chiếu Toàn văn Nguồn mở (Open-Access Full-Text RAG Verification):**
   Tích hợp thêm API của **Unpaywall**, **arXiv Full-Text PDF/HTML** và **PubMed Central (PMC)** kết hợp kỹ thuật **Retrieval-Augmented Generation (RAG)** và cơ sở dữ liệu Vector (như `FAISS` hoặc `Qdrant`). Khi bài báo gốc có bản toàn văn mở, hệ thống sẽ lập chỉ mục toàn bộ các mục *Methodology*, *Experiments* và *Results* của bài gốc để đối chiếu ngữ nghĩa chính xác tới từng đoạn văn và bảng biểu thay vì chỉ giới hạn ở phần Abstract.
2. **Xây dựng Cơ sở dữ liệu Liên kết Học thuật Nội địa Việt Nam (Vietnamese Academic Index Integration):**
   Phát triển mô-đun thu thập và đồng bộ hóa siêu dữ liệu từ các cổng tạp chí khoa học quốc gia (như Hệ thống Tạp chí Khoa học Việt Nam trực tuyến – VJOL, kho luận văn số của các trường đại học trong nước và danh mục tạp chí tính điểm của Hội đồng Giáo sư Nhà nước) để xác thực tự động các tài liệu tham khảo thuần tiếng Việt không có mã DOI quốc tế.
3. **Bổ sung thêm các chuẩn trích dẫn đặc thù và Tích hợp OCR thông minh:**
   Mở rộng Tầng 1 hỗ trợ thêm các chuẩn trích dẫn **Vancouver** (Y dược), **Chicago / Turabian** (Khoa học xã hội & Nhân văn), **Harvard** và **MLA**; đồng thời tích hợp bộ máy OCR nhẹ (như `Tesseract OCR` hoặc `PaddleOCR`) làm bước tiền xử lý tự động cho các tệp PDF dạng ảnh quét.
4. **Phát triển Tiện ích mở rộng Trình duyệt và Add-in Soạn thảo (IDE & Editor Plugins):**
   Xây dựng tiện ích mở rộng (插件/Add-in) cho **Microsoft Word**, **Google Docs**, **Overleaf (LaTeX)** và **Zotero** kết nối trực tiếp với RESTful API của Veri-Cite. Khi đó, sinh viên và nhà nghiên cứu có thể kiểm tra tức thì độ tin cậy của từng câu trích dẫn ngay trong lúc đang gõ bản thảo (Real-time In-editor Verification).
5. **Hoàn thiện tính năng Tự động gợi ý nguồn trích dẫn thay thế (Smart Citation Recommendation):**
   Khi hệ thống phát hiện một trích dẫn bịa đặt (`HALLUCINATED`) hoặc lệch ngữ cảnh (`SUSPICIOUS`), Tầng 3 và Tầng 4 sẽ tận dụng vector ngữ nghĩa 384 chiều của câu khẳng định để truy vấn ngược lên Semantic Scholar / OpenAlex và **gợi ý 3 bài báo khoa học có thật, uy tín cao và có nội dung Abstract ủng hộ trực tiếp cho câu văn đó**, giúp người viết khắc phục lỗi trích dẫn một cách nhanh chóng và chuẩn mực nhất.

---

# TÀI LIỆU THAM KHẢO

### Tài liệu Tiếng Việt

1. **Hoàng Kiếm** (2018). *Giáo trình Nhập môn Trí tuệ Nhân tạo*. Nhà xuất bản Đại học Quốc gia TP. Hồ Chí Minh.
2. **Nguyễn Văn Tươi** (2020). *Xử lý ngôn ngữ tự nhiên và ứng dụng trong khai phá dữ liệu văn bản*. Nhà xuất bản Thông tin và Truyền thông.

### Tài liệu Tiếng Anh

3. **Devlin, J., Chang, M. W., Lee, K., & Toutanova, K.** (2019). *BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding*. Proceedings of the 2019 Conference of the North American Chapter of the Association for Computational Linguistics (NAACL-HLT), 4171–4186. https://doi.org/10.18653/v1/N19-1423
4. **Garcez, A. d., & Lamb, L. C.** (2023). *Neurosymbolic AI: The 3rd Wave*. Artificial Intelligence Review, 56(11), 12387–12406. https://doi.org/10.1007/s10462-023-10448-w
5. **Hendricks, G., Tkaczyk, D., Lin, J., & Feeney, P.** (2020). *Crossref: The sustainable source of community-owned scholarly metadata*. Quantitative Science Studies, 1(1), 414–427. https://doi.org/10.1162/qss_a_00022
6. **Hochreiter, S., & Schmidhuber, J.** (1997). *Long Short-Term Memory*. Neural Computation, 9(8), 1735–1780. https://doi.org/10.1162/neco.1997.9.8.1735
7. **ISO/IEC/IEEE.** (2021). *ISO/IEC/IEEE 29119-1:2022 Software and systems engineering — Software testing — Part 1: General concepts*. International Organization for Standardization.
8. **Ji, Z., Lee, N., Frieske, R., Yu, T., Su, D., Xu, Y., Ishii, E., Bang, Y. J., Madotto, A., & Fung, P.** (2023). *Survey of Hallucination in Natural Language Generation*. ACM Computing Surveys, 55(12), 1–38. https://doi.org/10.1145/3571730
9. **Kinney, R., Anastasiades, C., Authur, R., Beltagy, I., Bragg, J., Buraczynski, A., ... & Weld, D. S.** (2023). *The Semantic Scholar Open Data Platform*. arXiv preprint arXiv:2301.10140.
10. **Priem, J., Piwowar, H., & Orr, R.** (2022). *OpenAlex: A fully-open index of scholarly works, authors, venues, institutions, and concepts*. arXiv preprint arXiv:2205.01833.
11. **Reimers, N., & Gurevych, I.** (2019). *Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks*. Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing (EMNLP-IJCNLP), 3982–3992. https://doi.org/10.18653/v1/D19-1410
12. **Reimers, N., & Gurevych, I.** (2020). *Making Monolingual Sentence Embeddings Multilingual using Knowledge Distillation*. Proceedings of the 2020 Conference on Empirical Methods in Natural Language Processing (EMNLP), 4512–4525.
13. **Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, Ł., & Polosukhin, I.** (2017). *Attention Is All You Need*. Advances in Neural Information Processing Systems (NeurIPS 2017), 30, 5998–6008. https://doi.org/10.48550/arXiv.1706.03762
14. **Walters, W. H., & Wilder, E. I.** (2023). *Fabrication and errors in the bibliographic citations generated by ChatGPT*. Scientific Reports, 13(1), 14045. https://doi.org/10.1038/s41598-023-41032-5
15. **Wang, W., Wei, F., Dong, L., Bao, H., Yang, N., & Zhou, M.** (2020). *MiniLM: Deep Self-Attention Distillation for Task-Agnostic Compression of Pre-Trained Transformers*. Advances in Neural Information Processing Systems (NeurIPS), 33, 5776–5788.
16. **Williams, A., Nangia, N., & Bowman, S. R.** (2018). *A Broad-Coverage Challenge Corpus for Sentence Understanding through Inference*. Proceedings of the 2018 Conference of the North American Chapter of the Association for Computational Linguistics (NAACL-HLT), 1112–1122. https://doi.org/10.18653/v1/N18-1101
17. **Tài liệu kỹ thuật chính thức của các Framework & Thư viện:**
    - FastAPI Documentation: https://fastapi.tiangolo.com/
    - React 19 Official Documentation: https://react.dev/
    - PyMuPDF (`fitz`) Documentation: https://pymupdf.readthedocs.io/
    - Sentence-Transformers (`SBERT.net`) Documentation: https://www.sbert.net/
    - SQLite Write-Ahead Logging (WAL) Specification: https://www.sqlite.org/wal.html

---

# PHỤ LỤC

## Phụ lục A: Hướng dẫn cài đặt và khởi chạy nhanh hệ thống Veri-Cite

### A.1. Khởi chạy bằng Docker Compose (Khuyến nghị cho môi trường Production / Demo)

1. **Yêu cầu hệ thống:** Máy tính đã cài đặt **Docker Desktop** (trên Windows/macOS) hoặc **Docker Engine & Docker Compose plugin** (trên Linux), kết nối mạng Internet ổn định cho lần tải mô hình đầu tiên, dung lượng ổ cứng trống tối thiểu `4 GB`.
2. **Các bước thực hiện:**
   ```powershell
   # Bước 1: Di chuyển vào thư mục gốc của dự án
   cd d:\veri-cite

   # Bước 2: Tạo tệp cấu hình môi trường .env từ tệp mẫu
   Copy-Item .env.example .env

   # Bước 3: Khởi dựng và chạy ngầm cụm dịch vụ Back-end & Front-end
   docker compose up -d --build

   # Bước 4: Kiểm tra trạng thái hoạt động của các Container
   docker compose ps
   ```
3. **Địa chỉ truy cập sau khi khởi chạy:**
   - Giao diện Người dùng Học thuật & Admin Panel: `http://localhost:5173`
   - Cổng tài liệu tương tác Swagger UI (OpenAPI v3.1): `http://localhost:8000/docs`
   - Điểm cuối kiểm tra sức khỏe máy chủ: `http://localhost:8000/health`

### A.2. Khởi chạy trực tiếp trên môi trường phát triển cục bộ (Local Development)

1. **Khởi chạy máy chủ Back-end (Cổng `8000`):**
   ```powershell
   cd d:\veri-cite\backend
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```
2. **Khởi chạy máy chủ giao diện Front-end (Cổng `5173`):**
   ```powershell
   cd d:\veri-cite\frontend
   npm install
   npm run dev
   ```
3. **Thực thi bộ kiểm thử tự động (`pytest`) và đánh giá thực nghiệm (`Benchmark`):**
   ```powershell
   # Chạy toàn bộ bộ kiểm thử tự động tại thư mục backend
   cd d:\veri-cite\backend
   py -m pytest tests/ -v

   # Chạy đánh giá thực nghiệm toàn diện cả 3 chế độ (Mode 1, Mode 2, Mode 3)
   cd d:\veri-cite
   py -m benchmarks.evaluate --mode all
   ```

---

## Phụ lục B: Danh mục tham số cấu hình hệ thống (`system_settings` & `config.py`)

### B.1. Bảng 5 nhóm cấu hình thời gian thực lưu trong bảng SQLite `system_settings` (`document_store.py`)

| Khóa cấu hình (`key`)     | Trường thuộc tính JSON con                | Kiểu dữ liệu | Giá trị mặc định |            Miền giá trị hợp lệ            | Mô tả tác động tới Hệ thống & Pipeline                                                                                                               |
| :----------------------------- | :-------------------------------------------- | :--------------: | :-------------------: | :--------------------------------------------: | :----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **`uploadPolicy`**     | `maxFileSizeMBallowedFormats`               | `intList[str]` |    `50[".pdf"]`    |            $\ge 1$ MB`[".pdf"]`            | Dung lượng tệp PDF tối đa cho phép tải lên và danh sách định dạng hợp lệ.                                                                     |
| **`analysisDefaults`** | `similarityThresholdcitationStyle`          |   `floatstr`   |   `0.45"UNKNOWN"`   | $[0.10, 0.90]$`APA`\|`IEEE`\|`UNKNOWN` | Ngưỡng điểm tương đồng Cosine SBERT tối thiểu tại Tầng 3–4 và chế độ nhận diện chuẩn trích dẫn (`UNKNOWN` = tự động phát hiện). |
| **`notifications`**    | `emailNotificationsEnablednotifyOnComplete` |   `boolbool`   |     `truetrue`     |              `true` / `false`              | Bật/tắt gửi thông báo qua SMTP Email (nếu máy chủ đã cấu hình `SMTP_HOST`) và thông báo In-App khi phân tích hoàn tất.                  |
| **`security`**         | `allowPublicRegistrationjwtExpireMinutes`   |   `boolint`   |     `true1440`     |      `true` / `false`$\ge 5$ phút      | Cho phép người dùng tự đăng ký tài khoản mới và thời gian hiệu lực của mã phiên JWT (mặc định 1440 phút = 24 giờ).                    |
| **`integrations`**     | `openAlexMailtosemanticScholarApiKey`       |    `strstr`    |   `""""` (Masked)   |         Email hợp lệChuỗi khóa API         | Địa chỉ email định danh Polite Pool cho OpenAlex và khóa API Semantic Scholar (tự động áp dụng nóng qua `pipeline.reconfigure()`).            |

### B.2. Bảng các tham số cấu hình lõi của Engine trong `backend/app/core/config.py` (`Settings`)

| Tên biến cấu hình (`Settings`)                | Kiểu dữ liệu | Giá trị mặc định (`config.py`) | Mô tả tác động tới Pipeline Neuro-Symbolic 4 tầng                                                                                        |
| :-------------------------------------------------- | :-------------: | :-----------------------------------: | :---------------------------------------------------------------------------------------------------------------------------------------------- |
| **`SIMILARITY_THRESHOLD`**                  |    `float`    |               `0.45`               | Ngưỡng điểm tương đồng Cosine SBERT tối thiểu để một câu trích dẫn không bị gắn cờ `RULE_05_CONTEXT_MISMATCH`.            |
| **`SIMILARITY_HIGH_THRESHOLD`**             |    `float`    |               `0.65`               | Ngưỡng điểm tương đồng cao để xác nhận trích dẫn có sự tương đồng ngữ nghĩa mạnh với Abstract gốc.                     |
| **`TITLE_MATCH_THRESHOLD`**                 |    `float`    |               `0.85`               | Ngưỡng điểm khớp mờ tiêu đề tối thiểu trong `FuzzyMatcher` tại Tầng 2.                                                           |
| **`AUTHOR_MATCH_THRESHOLD`**                |    `float`    |               `0.80`               | Ngưỡng điểm khớp mờ tên tác giả tối thiểu trong `FuzzyMatcher` tại Tầng 2.                                                       |
| **`YEAR_TOLERANCE`**                        |     `int`     |                 `1`                 | Dung sai chênh lệch năm xuất bản tối đa cho phép ($\pm 1$ năm cho bản Preprint arXiv/Conference) tại Tầng 2.                      |
| **`MULTILINGUAL_AUTO_ROUTING`**             |    `bool`    |               `True`               | Khi bật, tự động định tuyến văn bản tiếng Việt và đa ngôn ngữ sang mô hình `paraphrase-multilingual-MiniLM-L12-v2`.          |
| **`MAX_CONCURRENT_API_CALLS`**              |     `int`     |                 `3`                 | Số luồng thực thi song song tối đa trong `ThreadPoolExecutor` khi truy vấn các cổng API học thuật tại Tầng 2.                     |
| **`CACHE_TTL_DAYS`**                        |     `int`     |                `30`                | Thời gian sống (tính bằng ngày) của một bản ghi siêu dữ liệu trong cơ sở dữ liệu đệm `api_cache.db`.                         |
| **`CROSSREF_MAILTO` / `OPENALEX_MAILTO`** |     `str`     |      `"research@vericite.org"`      | Địa chỉ email định danh gửi kèm Header `User-Agent` để tham gia làn ưu tiên **Polite Pool** của CrossRef và OpenAlex API. |
| **`GEMINI_MODEL`**                          |     `str`     |        `"gemini-2.5-flash"`        | Mô hình Google AI Studio Gemini sử dụng trong công cụ sinh dữ liệu đối chuẩn `benchmarks/make_ground_truth.py`.                    |

---

*— HẾT BÁO CÁO DỰ ÁN CÔNG NGHỆ THÔNG TIN —*
