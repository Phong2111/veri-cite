# Paper Reproducibility Evaluation (`ICCIES 2027`)

Thư mục này lưu giữ các script tái lập số liệu cho bài báo nghiên cứu (Table 4 & Table 6):

- `paper_parser_eval.py`: Sinh lại 15 PDF tổng hợp chuẩn (`out/pdfs/`) từ `SEED_01..SEED_15` và xuất kết quả bóc tách Tầng 1 (`out/parser_table4.json`, `out/parser_per_doc.csv`).
- `paper_vericite_types.py`: Đo tỷ lệ phát hiện theo từng nhóm lỗi `Type 1..4` ở chế độ `replay` hoặc `live` (`out/vericite_<mode>_types.json`).
- `paper_llm_baseline.py`: Đường cơ sở zero-shot LLM đối chứng.
- `paper_per_doc.py`: Bảng tóm tắt dự đoán từng bài báo từ `vericite_live_types.json`.
