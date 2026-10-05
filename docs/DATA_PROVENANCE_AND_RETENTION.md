# VeriCite — Chính sách Nguồn gốc Dữ liệu, Lưu trữ và Tuân thủ API Học thuật
*(Academic Data Provenance, Retention & API Compliance Policy)*

---

## 1. Mục đích và Phạm vi Áp dụng (Purpose & Scope)

Tài liệu này quy định cách **VeriCite** thu thập, xử lý, lưu trữ tạm (cache) và hiển thị dữ liệu học thuật từ các nhà cung cấp siêu dữ liệu chính thức:
- **Crossref REST API** (Cơ quan đăng ký DOI chính thức cho xuất bản học thuật)
- **Semantic Scholar Academic Graph API** (Viện Trí tuệ Nhân tạo Allen - AI2)
- **OpenAlex REST API** (OurResearch - Catalog học thuật mở toàn cầu)

### Mục đích cốt lõi của VeriCite
VeriCite được thiết kế độc quyền cho mục đích:
1. **Kiểm tra liêm chính trích dẫn (Citation Integrity Verification)** trong nghiên cứu khoa học và giáo dục đại học.
2. **Phát hiện trích dẫn bịa đặt / trích dẫn ma (Hallucinated / Ghost Citations)** do các mô hình sinh văn bản (LLM) tự ý tạo ra trong bài luận học thuật.
3. **Đối soát tính chuẩn xác ngữ nghĩa (Semantic & NLI Alignment)** giữa câu trích dẫn trong bài với tóm tắt khoa học được bình duyệt.

---

## 2. Các Nguyên tắc Bất biến (Core Invariants)

1. **Nguyên tắc Tối thiểu hóa Dữ liệu (Data Minimization)**:
   - Chỉ tra cứu **on-demand** theo mã định danh duy nhất (DOI) hoặc cặp thuộc tính thư mục tối thiểu (`title` + `author`).
   - **Tuyệt đối KHÔNG gửi toàn văn bài luận, đoạn văn hoặc câu khẳng định (claims) của người dùng** tới bất kỳ API bên thứ ba nào. Quá trình kiểm tra ngữ nghĩa (Neuro Checker & NLI) diễn ra **100% cục bộ trên máy chủ nội bộ** thông qua mô hình Transformer mã nguồn mở (`all-MiniLM-L6-v2`, `nli-MiniLM2-L6-H768`).
2. **Nghiêm cấm Thu thập Dữ liệu Hàng loạt (Anti-Bulk Scraping)**:
   - **Tuyệt đối KHÔNG cào HTML (web scraping)** từ website của các nhà xuất bản thương mại (Elsevier, Springer Nature, Wiley, IEEE, Taylor & Francis...).
   - **Tuyệt đối KHÔNG tải full-text hàng loạt (bulk PDF download)** từ các kho dữ liệu.
   - **Tuyệt đối KHÔNG sao chép toàn bộ cơ sở dữ liệu (database dumping/replication)**; VeriCite là một công cụ xác minh liên kết trực tiếp, không phải là kho lưu trữ lại các CSDL học thuật.
3. **Phân định Rõ ràng giữa Siêu dữ liệu (Metadata) và Nội dung Tóm tắt (Abstract)**:
   - Siêu dữ liệu thư mục (Title, Authors, Year, DOI, Venue, URL) thuộc phạm vi phạm vi công cộng (Public Domain / CC0).
   - Nội dung tóm tắt (Abstract) do nhà xuất bản sở hữu bản quyền riêng; VeriCite chỉ sử dụng tạm thời trong bộ nhớ đệm nội bộ để tính toán độ tương đồng ngữ nghĩa, không phân phối lại như một dataset độc lập.
4. **An toàn Bảo mật & Benchmark Công khai**:
   - Tuyệt đối không commit API key, secret token hay email cá nhân vào Git repository.
   - Bộ benchmark công khai chỉ chứa nhãn kiểm chứng và mã định danh công khai (DOI / S2 ID), không bao gồm dữ liệu hạn chế quyền sử dụng.

---

## 3. Rà soát Điều khoản & Giấy phép Từng Nguồn (Provider Terms & Licensing)

### 3.1. Crossref REST API
*Tài liệu chính thức: https://www.crossref.org/documentation/retrieve-metadata/rest-api/*

- **Bản quyền & Giấy phép**:
  - Dữ liệu siêu dữ liệu thư mục của Crossref được đóng góp cho phạm vi công cộng theo giấy phép **Creative Commons CC0 1.0 Universal**.
  - Abstracts do các thành viên Crossref nộp lên có thể áp dụng các giấy phép bản quyền khác nhau của từng nhà xuất bản.
- **Polite Pool & Rate Limiting**:
  - Yêu cầu cung cấp thông tin liên hệ trong tiêu đề `User-Agent` dạng: `VeriCite/1.0 (https://...; mailto:your-email@domain.org)`.
  - Rate limit khuyến nghị: ~50 requests/giây cho polite pool; ~1 req/s cho anonymous pool.
  - Phản hồi **HTTP 429**: Crossref trả về header `Retry-After`. Client phải tuân thủ giá trị giây được chỉ định trước khi retry.
- **Tối thiểu hóa Endpoint & Fields**:
  - Tra cứu DOI: `GET /works/{doi}` (Lưu ý: Crossref REST API không hỗ trợ tham số `select` trên endpoint đơn DOI).
  - Tra cứu theo Title: `GET /works?query.bibliographic={title}&query.author={author}&rows=5&select=DOI,title,author,published-print,published-online,issued,container-title,abstract,URL`.
- **Ghi nhận công lao (Attribution)**:
  - Khuyến khích gắn link DOI chuẩn `https://doi.org/{doi}` và ghi nhận nguồn: `"Crossref (Metadata CC0)"`.

---

### 3.2. Semantic Scholar Academic Graph API (AI2)
*Giấy phép chính thức: https://api.semanticscholar.org/license/*

- **Bản quyền & Phạm vi Cấp phép (Section 2a)**:
  - Giấy phép tiêu chuẩn giới hạn cho **mục đích phi thương mại, nghiên cứu và giáo dục** (legitimate, non-commercial, research and/or educational purposes).
  - Sử dụng cho mục đích thương mại bắt buộc phải nộp đơn xin **Expanded License Key** từ AI2.
  - Nghiêm cấm bán lại (resell), đóng gói lại (repackage), hay crawl hàng loạt.
- **Yêu cầu Bắt buộc về Attribution & Liên kết (Section 2a & 3)**:
  - Bất kỳ hiển thị công khai nào của dữ liệu Semantic Scholar **bắt buộc phải có tên và logo của Semantic Scholar**.
  - Mọi liên kết dẫn về Semantic Scholar **bắt buộc phải kèm tham số UTM: `utm_source=api`** (Ví dụ: `https://www.semanticscholar.org/paper/{paperId}?utm_source=api`).
  - Ghi nhận đóng góp theo chuẩn mực học thuật: `"Powered by Semantic Scholar (AI2)"`.
- **Rate Limiting & 429 Backoff**:
  - Public Tier (không key): 1 request/giây.
  - API Key Tier: 10 requests/giây.
  - Phản hồi **HTTP 429**: Client phải đọc `Retry-After` header và áp dụng thuật toán exponential backoff an toàn luồng.
- **Tối thiểu hóa Endpoint & Fields**:
  - Endpoint: `GET /graph/v1/paper/{paper_id}?fields=title,authors,year,abstract,venue,externalIds,url,citationCount`.
  - Search: `GET /graph/v1/paper/search?query={title}&limit=3&fields=title,authors,year,abstract,venue,externalIds,url,citationCount`.

---

### 3.3. OpenAlex REST API (OurResearch)
*Tài liệu chính thức: https://docs.openalex.org/*

- **Bản quyền & Giấy phép**:
  - Toàn bộ catalog siêu dữ liệu OpenAlex được phát hành dưới giấy phép **CC0 (Creative Commons Zero)**.
- **Cập nhật Điều khoản Kỹ thuật (2026 Transition)**:
  - Tham số URL `mailto` trong "polite pool" cũ hiện đã bị loại bỏ/bỏ qua.
  - OpenAlex chuyển sang quản lý hạn ngạch qua **Free API Key** (`api_key` param hoặc header `Authorization: Bearer <key>`).
  - Unauthenticated requests bị giới hạn ngặt nghèo hơn theo ngân sách hàng ngày.
- **Xử lý Abstract (Inverted Index)**:
  - OpenAlex tôn trọng bản quyền văn bản bằng cách lưu trữ abstract dưới dạng chỉ mục ngược `abstract_inverted_index` thay vì văn bản thô verbatim.
  - VeriCite giải mã chỉ mục ngược này trong bộ nhớ để phục vụ tính toán độ tương đồng.
- **Tối thiểu hóa Endpoint & Fields**:
  - Single Work: `GET /works/doi:{doi}?select=id,doi,title,authorships,publication_year,primary_location,abstract_inverted_index`.
  - Search: `GET /works?filter=title.search:{clean_title}&per_page=5&select=id,doi,title,authorships,publication_year,primary_location,abstract_inverted_index`.
- **Ghi nhận công lao (Attribution)**:
  - Ghi nhận nguồn: `"OpenAlex (Catalog Data CC0)"` và liên kết tới Work Entity URL `https://openalex.org/{id}`.

---

## 4. Kiến trúc Lưu trữ Tạm & Vòng đời Dữ liệu (Cache & Retention Policy)

Nhằm tuân thủ nguyên tắc không tạo bản sao cơ sở dữ liệu và bảo vệ quyền sở hữu trí tuệ, VeriCite thiết lập cơ chế bộ nhớ đệm SQLite có thời hạn nghiêm ngặt:

### 4.1. Schema Bảng `api_cache` với Kiểm toán Nguồn gốc (Provenance Audit)
```sql
CREATE TABLE IF NOT EXISTS api_cache (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    cache_key        TEXT    UNIQUE NOT NULL,   -- SHA-256(source::lookup_type::query)
    api_source       TEXT    NOT NULL,          -- 'crossref' | 'semantic_scholar' | 'openalex'
    lookup_type      TEXT    NOT NULL,          -- 'doi' | 'title_author'
    query_params     TEXT    NOT NULL,          -- JSON tham số truy vấn
    response_data    TEXT    NOT NULL,          -- JSON dữ liệu chuẩn hóa ExternalPaperRecord
    found            INTEGER NOT NULL DEFAULT 0,-- 1: tìm thấy, 0: không tồn tại
    created_at       TEXT    NOT NULL DEFAULT (datetime('now')),
    expires_at       TEXT    NOT NULL,          -- Thời điểm hết hạn (created_at + TTL)
    external_id      TEXT,                      -- DOI / S2 paperId / OpenAlex ID
    fields_retrieved TEXT,                      -- JSON danh sách các trường thực tế đã lấy
    has_abstract     INTEGER NOT NULL DEFAULT 0 -- 1: có chứa abstract, 0: chỉ có metadata
);
```

### 4.2. Thời gian Lưu trữ (Retention & TTL)
- **TTL mặc định**: `CACHE_TTL_DAYS = 30` ngày (cấu hình linh hoạt qua biến môi trường).
- **Cơ chế thu dọn (Garbage Collection)**:
  - Khi tra cứu, các bản ghi có `expires_at <= NOW()` tự động bị coi là Cache Miss và loại bỏ.
  - Lệnh gọi bảo trì định kỳ `CacheManager.delete_expired()` xóa sạch các bản ghi quá hạn khỏi đĩa cứng.
- **Không lưu dữ liệu thừa**: Trường `raw_response` từ API gốc bị loại trừ khỏi bộ nhớ đệm để tiết kiệm dung lượng và tránh lưu trữ các trường dữ liệu ngoài ý muốn.

---

## 5. Cấu hình An toàn & Bật/Tắt Từng Provider (Safety Controls)

Trong `backend/app/core/config.py`, hệ thống cung cấp các biến môi trường cho phép người vận hành bật/tắt độc lập từng nguồn tra cứu mà không cần sửa code:

```ini
# Bật/tắt an toàn từng API nguồn
ENABLE_CROSSREF=true
ENABLE_SEMANTIC_SCHOLAR=true
ENABLE_OPENALEX=true

# Giới hạn an toàn thử nghiệm trực tiếp (mặc định TẮT để chống crawl ngoài ý muốn)
ENABLE_LIVE_API_TEST=false

# Thông tin định danh API
CROSSREF_MAILTO=research@vericite.org
SEMANTIC_SCHOLAR_API_KEY=
OPENALEX_MAILTO=research@vericite.org
OPENALEX_API_KEY=
```

Khi một provider bị tắt:
1. `VerificationService` sẽ loại bỏ client đó khỏi danh sách cascading lookup.
2. Các kết quả đã cache từ trước của provider đó vẫn có thể tái sử dụng nếu chưa hết hạn, nhưng không có bất kỳ cuộc gọi mạng mới nào ra ngoài.

---

## 6. Hiển thị Attribution trên Giao diện & Báo cáo (UI & Report Attribution)

Mọi báo cáo xác minh (`CitationVerificationReport` & `DocumentVerificationReport`) đều tự động tổng hợp thông tin ghi nhận công lao của từng trích dẫn:

1. **Trên từng thẻ trích dẫn**:
   - Hiển thị badge nguồn dữ liệu: `Crossref (Metadata CC0)`, `Powered by Semantic Scholar (AI2)`, hoặc `OpenAlex (Catalog Data CC0)`.
   - Nút liên kết `"View source"` tự động đính kèm `utm_source=api` nếu dẫn về trang bài báo trên Semantic Scholar.
2. **Trên báo cáo tổng hợp**:
   - Trường `data_attributions` liệt kê đầy đủ các tổ chức cung cấp dữ liệu tham gia vào phiên phân tích.
   - Khuyến cáo học thuật: Dữ liệu được sử dụng cho mục đích kiểm chứng phi thương mại phục vụ liêm chính nghiên cứu.

---

## 7. Quy định Thử nghiệm API Trực tiếp (Live Testing Safeguards)

- Không bao giờ chạy các bài test gọi API thật trong quy trình CI/CD thường quy để tránh gây tải cho máy chủ công cộng và chạm giới hạn rate limit.
- Bài kiểm thử trực tiếp (`test_live_provider_gated.py`) được bảo vệ bằng cờ `ENABLE_LIVE_API_TEST=true`.
- Mỗi lần kích hoạt chỉ thực hiện **chính xác 1 request** tra cứu 1 DOI duy nhất đã được chỉ định, kiểm tra tính toàn vẹn của kết nối, rate limiter, và header lịch sự, sau đó dừng ngay lập tức.
