"""
Cấu hình Logging tập trung cho VeriCite.

Cung cấp logger cho từng module với format nhất quán,
giúp tracing dễ dàng qua các tầng pipeline.
"""

import logging
import sys

_LOG_FORMAT = (
    "%(asctime)s | %(levelname)-8s | %(name)-30s | %(message)s"
)
_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

_configured = False


def setup_logging(level: int = logging.INFO) -> None:
    """
    Thiết lập logging một lần duy nhất cho toàn ứng dụng.

    Gọi hàm này ở entry point (main.py) trước khi chạy bất kỳ logic nào.
    """
    global _configured
    if _configured:
        return

    root_logger = logging.getLogger()
    root_logger.setLevel(level)

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(
        logging.Formatter(fmt=_LOG_FORMAT, datefmt=_DATE_FORMAT)
    )
    root_logger.addHandler(console_handler)

    # Giảm noise từ thư viện bên ngoài
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("sentence_transformers").setLevel(logging.WARNING)

    _configured = True


def get_logger(name: str) -> logging.Logger:
    """
    Lấy logger cho một module cụ thể.

    Sử dụng:
        logger = get_logger(__name__)
        logger.info("Đang tra cứu CrossRef cho DOI: %s", doi)

    Args:
        name: Thường truyền ``__name__`` để tự động gán theo module path.
    """
    return logging.getLogger(name)
