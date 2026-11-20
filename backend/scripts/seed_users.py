"""
Script khởi tạo và sinh tài khoản thử nghiệm / mặc định cho hệ thống VeriCite.

Sử dụng:
    python -m backend.scripts.seed_users
    hoặc
    python scripts/seed_users.py
"""

import sys
import logging
from pathlib import Path

# Thêm thư mục gốc vào PYTHONPATH nếu cần
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.app.core.config import get_settings
from backend.app.core.security import hash_password
from backend.app.db.document_store import DocumentStore

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger("seed_users")

DEFAULT_USERS_TO_SEED = [
    {
        "id": "admin-001",
        "name": "System Administrator",
        "email": "admin@vericite.edu",
        "password": "admin123",
        "avatar": "https://ui-avatars.com/api/?name=Admin&background=dc2626&color=fff&size=128",
        "role": "admin",
        "department": "System Administration",
        "status": "active",
    },
    {
        "id": "user-001",
        "name": "Vo Hoang Phong",
        "email": "phong.vo@university.edu",
        "password": "password123",
        "avatar": "https://ui-avatars.com/api/?name=Vo+Hoang+Phong&background=2563eb&color=fff&size=128",
        "role": "admin",
        "department": "Faculty of Information Technology",
        "status": "active",
    },
    {
        "id": "user-002",
        "name": "Lecturer Test",
        "email": "lecturer@university.edu",
        "password": "password123",
        "avatar": "https://ui-avatars.com/api/?name=Lecturer+Test&background=2563eb&color=fff&size=128",
        "role": "lecturer",
        "department": "Faculty of Information Technology",
        "status": "active",
    },
    {
        "id": "user-003",
        "name": "Nguyen Van A",
        "email": "student.a@university.edu",
        "password": "password123",
        "avatar": "https://ui-avatars.com/api/?name=Nguyen+Van+A&background=10b981&color=fff&size=128",
        "role": "student",
        "department": "Faculty of Computer Science",
        "status": "active",
    },
]


def seed_default_users():
    """Khởi tạo hoặc cập nhật danh sách người dùng mặc định trong database."""
    settings = get_settings()
    store = DocumentStore(settings)
    conn = store._connect()
    try:
        # Migration dọn dẹp các email cá nhân bị nhầm trước đây
        conn.execute(
            """
            UPDATE users
            SET email = 'lecturer@university.edu',
                name = 'Lecturer Test',
                avatar = 'https://ui-avatars.com/api/?name=Lecturer+Test&background=2563eb&color=fff&size=128'
            WHERE email = 'thanhphongvo21112005@gmail.com'
               OR (id = 'user-002' AND (email LIKE '%@gmail.com' OR name LIKE '%Phong%'));
            """
        )

        logger.info("Đang sinh và đồng bộ tài khoản thử nghiệm...")
        for u in DEFAULT_USERS_TO_SEED:
            conn.execute(
                """
                INSERT INTO users (id, name, email, hashed_password, avatar, role, department, status, last_login)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, NULL)
                ON CONFLICT(email) DO UPDATE SET
                    name = excluded.name,
                    hashed_password = excluded.hashed_password,
                    avatar = excluded.avatar,
                    role = excluded.role,
                    department = excluded.department,
                    status = COALESCE(users.status, 'active')
                """,
                (
                    u["id"],
                    u["name"],
                    u["email"],
                    hash_password(u["password"]),
                    u["avatar"],
                    u["role"],
                    u["department"],
                    u["status"],
                ),
            )
        conn.commit()

        # Hiển thị bảng tổng kết
        cursor = conn.cursor()
        users = cursor.execute(
            "SELECT id, name, email, role, department, status FROM users ORDER BY id ASC"
        ).fetchall()

        print("\n" + "=" * 80)
        print("DANH SÁCH TÀI KHOẢN HỆ THỐNG VERICITE".center(80))
        print("=" * 80)
        print(f"{'ID':<10} | {'Tên':<22} | {'Email':<26} | {'Vai trò':<10} | {'Trạng thái'}")
        print("-" * 80)
        for row in users:
            print(f"{row['id']:<10} | {row['name']:<22} | {row['email']:<26} | {row['role']:<10} | {row['status']}")
        print("=" * 80 + "\n")
        logger.info("Sinh và cập nhật tài khoản thành công!")
    finally:
        conn.close()


if __name__ == "__main__":
    seed_default_users()
