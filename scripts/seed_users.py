"""
Proxy script để chạy seed_users từ thư mục gốc:
python scripts/seed_users.py
"""

import sys
from pathlib import Path

# Thêm thư mục gốc vào PYTHONPATH
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.scripts.seed_users import seed_default_users

if __name__ == "__main__":
    seed_default_users()
