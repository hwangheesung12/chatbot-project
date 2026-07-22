import sqlite3
from pathlib import Path


DB_PATH = Path(__file__).parent / "chatbot.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


def init_db():
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS chat_rooms (
                room_id INTEGER PRIMARY KEY AUTOINCREMENT,
                room_name TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS messages (
                message_id INTEGER PRIMARY KEY AUTOINCREMENT,
                room_id INTEGER NOT NULL,
                role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
                content TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (room_id)
                    REFERENCES chat_rooms(room_id)
                    ON DELETE CASCADE
            )
            """
        )


def create_chat_room(room_name):
    room_name = room_name.strip()

    if not room_name:
        raise ValueError("채팅방 이름을 입력해야 합니다.")

    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO chat_rooms (room_name)
            VALUES (?)
            """,
            (room_name,),
        )

        return cursor.lastrowid


def get_chat_rooms():
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT room_id, room_name, created_at
            FROM chat_rooms
            ORDER BY created_at DESC, room_id DESC
            """
        ).fetchall()

    return [dict(row) for row in rows]


def get_chat_room(room_id):
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT room_id, room_name, created_at
            FROM chat_rooms
            WHERE room_id = ?
            """,
            (room_id,),
        ).fetchone()

    return dict(row) if row else None


def delete_chat_room(room_id):
    with get_connection() as conn:
        conn.execute(
            """
            DELETE FROM chat_rooms
            WHERE room_id = ?
            """,
            (room_id,),
        )


def add_message(room_id, role, content):
    if role not in ("user", "assistant"):
        raise ValueError("role은 user 또는 assistant여야 합니다.")

    content = content.strip()

    if not content:
        raise ValueError("메시지 내용이 비어 있습니다.")

    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO messages (room_id, role, content)
            VALUES (?, ?, ?)
            """,
            (room_id, role, content),
        )


def get_messages(room_id):
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT message_id, room_id, role, content, created_at
            FROM messages
            WHERE room_id = ?
            ORDER BY created_at ASC, message_id ASC
            """,
            (room_id,),
        ).fetchall()

    return [dict(row) for row in rows]


def clear_messages(room_id):
    with get_connection() as conn:
        conn.execute(
            """
            DELETE FROM messages
            WHERE room_id = ?
            """,
            (room_id,),
        )