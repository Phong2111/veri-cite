"""
Hằng số và Enum dùng chung cho toàn bộ pipeline VeriCite.
"""

from enum import Enum


class VerificationStatus(str, Enum):
    """Trạng thái xác minh cuối cùng cho một citation."""

    VERIFIED = "VERIFIED"
    """Xanh — Nguồn tồn tại thật + nội dung trích dẫn phù hợp."""

    SUSPICIOUS = "SUSPICIOUS"
    """Vàng — Nguồn tồn tại nhưng nội dung trích dẫn có thể sai ngữ cảnh."""

    HALLUCINATED = "HALLUCINATED"
    """Đỏ — Nguồn bịa đặt, không tìm thấy trong bất kỳ CSDL nào."""

    METADATA_MISMATCH = "METADATA_MISMATCH"
    """Cam — Nguồn có thể tồn tại nhưng siêu dữ liệu bị sai lệch."""

    UNVERIFIABLE = "UNVERIFIABLE"
    """Xám — Không đủ thông tin để tra cứu (thiếu title, thiếu author…)."""

    UNVERIFIED = "UNVERIFIED"
    """Xám nhạt — Tra cứu không thành công do lỗi API / rate limit / coverage hạn chế. Không có bằng chứng bịa đặt."""

    PENDING = "PENDING"
    """Chưa kiểm tra — đang chờ xử lý."""


class ErrorType(str, Enum):
    """Phân loại lỗi phát hiện được."""

    TYPE_1_FABRICATED = "TYPE_1"
    """Loại 1: Nguồn bịa đặt 100% — không tồn tại trong CSDL học thuật."""

    TYPE_2_METADATA = "TYPE_2"
    """Loại 2: Sai lệch siêu dữ liệu — tiêu đề/tác giả/năm không khớp chính xác."""

    TYPE_3_CONTEXT = "TYPE_3"
    """Loại 3: Trích dẫn sai ngữ cảnh — nguồn thật nhưng nội dung không liên quan."""

    TYPE_4_GHOST = "TYPE_4"
    """Loại 4: Trích dẫn ma / mồ côi (Ghost citation hoặc Orphan reference)."""


class APISource(str, Enum):
    """Nguồn API học thuật."""

    CROSSREF = "crossref"
    SEMANTIC_SCHOLAR = "semantic_scholar"
    OPENALEX = "openalex"
    VJOL_LOCAL = "vjol_local"
    DOAJ = "doaj"
    CORE = "core"


class LookupType(str, Enum):
    """Phương thức tra cứu."""

    DOI = "doi"
    TITLE_AUTHOR = "title_author"


class MatchLevel(str, Enum):
    """Mức độ khớp metadata."""

    FULL_MATCH = "FULL_MATCH"
    """Title + Authors + Year đều khớp."""

    PARTIAL_MATCH = "PARTIAL_MATCH"
    """Title khớp nhưng Authors hoặc Year bị lệch."""

    WEAK_MATCH = "WEAK_MATCH"
    """Title khớp ở mức thấp, metadata khác không khớp."""

    NO_MATCH = "NO_MATCH"
    """Hoàn toàn không khớp."""
