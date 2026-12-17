from pathlib import Path
import hashlib
import hmac
import secrets

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
USER_FILE = BASE_DIR / "Users.csv"
VALID_ROLES = {"admin", "user"}
USER_COLUMNS = ["用户名", "密码哈希", "角色"]


class UserManager:
    def __init__(self, filename=USER_FILE):
        self.filename = Path(filename)

        if self.filename.exists():
            try:
                self.users = pd.read_csv(self.filename, dtype=str).fillna("")
            except pd.errors.EmptyDataError:
                self.users = pd.DataFrame(columns=USER_COLUMNS)
        else:
            self.users = pd.DataFrame(columns=USER_COLUMNS)

        required = set(USER_COLUMNS)
        if not self.users.empty and not required.issubset(set(self.users.columns)):
            raise RuntimeError("Users.csv 表头不正确")

        if self.users.empty:
            self._create_default_users()

    def _create_default_users(self):
        """Users.csv 不存在或为空时，初始化测试账号。"""
        self.add_user("admin", "admin123", "admin")
        self.add_user("reader1", "123456", "user")

    @staticmethod
    def hash_password(password):
        salt = secrets.token_hex(16)
        digest = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(salt),
            100_000,
        ).hex()
        return f"{salt}${digest}"

    @staticmethod
    def verify_password(password, stored):
        try:
            salt, expected = stored.split("$", 1)
            actual = hashlib.pbkdf2_hmac(
                "sha256",
                password.encode("utf-8"),
                bytes.fromhex(salt),
                100_000,
            ).hex()
        except (ValueError, TypeError):
            return False

        return hmac.compare_digest(actual, expected)

    def save(self):
        self.users.to_csv(self.filename, index=False, encoding="utf-8-sig")

    def add_user(self, username, password, role="user"):
        username = "" if username is None else str(username).strip()
        password = "" if password is None else str(password)
        role = "user" if role is None else str(role).strip()

        if not username:
            return False, "用户名要填写"
        if not password:
            return False, "密码要填写"
        if len(password) < 6:
            return False, "密码至少 6 位"
        if role not in VALID_ROLES:
            return False, "角色只能是 admin 或 user"

        exists = self.users["用户名"] == username
        if not self.users[exists].empty:
            return False, "用户名已存在"

        new_user = pd.DataFrame([{
            "用户名": username,
            "密码哈希": self.hash_password(password),
            "角色": role,
        }])

        self.users = pd.concat([self.users, new_user], ignore_index=True)
        self.save()
        return True, "用户新增成功"

    def change_password(self, username, new_password):
        username = "" if username is None else str(username).strip()
        new_password = "" if new_password is None else str(new_password)

        if not username:
            return False, "用户名要填写"
        if not new_password:
            return False, "新密码要填写"
        if len(new_password) < 6:
            return False, "密码至少 6 位"

        mask = self.users["用户名"] == username
        if self.users[mask].empty:
            return False, "用户不存在"

        self.users.loc[mask, "密码哈希"] = self.hash_password(new_password)
        self.save()
        return True, "密码修改成功"

    def delete_user(self, username):
        username = "" if username is None else str(username).strip()

        if not username:
            return False, "用户名要填写"

        mask = self.users["用户名"] == username
        matched = self.users[mask]
        if matched.empty:
            return False, "用户不存在"

        if matched.iloc[0]["角色"] == "admin":
            admin_count = int((self.users["角色"] == "admin").sum())
            if admin_count <= 1:
                return False, "至少保留一个管理员"

        self.users = self.users[~mask].reset_index(drop=True)
        self.save()
        return True, "用户删除成功"

    def login(self, username, password):
        username = "" if username is None else str(username).strip()
        password = "" if password is None else str(password)

        if not username or not password:
            return None

        matched = self.users[self.users["用户名"] == username]
        if matched.empty:
            return None

        row = matched.iloc[0]
        if row["角色"] not in VALID_ROLES:
            return None

        if not self.verify_password(password, row["密码哈希"]):
            return None

        return {
            "用户名": row["用户名"],
            "角色": row["角色"],
        }
