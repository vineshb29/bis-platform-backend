import sqlite3

from app.handlers.platform_database import Database
from app.schemas import UserResponse


class AccountHandler:
    def __init__(self, database: Database) -> None:
        self.database = database

    def get_by_id(self, identifier: str) -> sqlite3.Row | None:
        with self.database.connect() as connection:
            return connection.execute(
                "SELECT id, email, full_name, created_at FROM users WHERE id = ?",
                (identifier,),
            ).fetchone()

    def get_by_email(self, email: str) -> sqlite3.Row | None:
        with self.database.connect() as connection:
            return connection.execute(
                "SELECT * FROM users WHERE email = ?", (email,)
            ).fetchone()

    def create_account(self, user: UserResponse, password_hash: str) -> None:
        with self.database.connect() as connection:
            connection.execute(
                "INSERT INTO users (id, email, full_name, password_hash, created_at) VALUES (?, ?, ?, ?, ?)",
                (user.id, user.email, user.full_name, password_hash, user.created_at),
            )
