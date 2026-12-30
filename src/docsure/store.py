"""Review queue in SQLite."""

import json
import sqlite3
from contextlib import closing
from pathlib import Path


class Store:
    def __init__(self, path: Path):
        self.path = path
        self._run(
            "CREATE TABLE IF NOT EXISTS docs (id INTEGER PRIMARY KEY, name TEXT, status TEXT, result TEXT)"
        )

    def _run(self, sql: str, args: tuple = ()) -> tuple[list, int]:
        with closing(sqlite3.connect(self.path)) as db, db:
            cur = db.execute(sql, args)
            return cur.fetchall(), cur.lastrowid

    def add(self, name: str, result: dict) -> int:
        status = "auto-approved" if result["auto_approved"] else "needs review"
        return self._run(
            "INSERT INTO docs (name, status, result) VALUES (?, ?, ?)", (name, status, json.dumps(result))
        )[1]

    def all(self) -> list[dict]:
        rows = self._run("SELECT id, name, status, result FROM docs ORDER BY id DESC")[0]
        return [{"id": i, "name": n, "status": s, **json.loads(r)} for i, n, s, r in rows]

    def confirm(self, doc_id: int, fields: dict) -> bool:
        rows = self._run("SELECT result FROM docs WHERE id = ?", (doc_id,))[0]
        if not rows:
            return False
        result = json.loads(rows[0][0])
        result["fields"] = fields
        self._run(
            "UPDATE docs SET status = 'reviewed', result = ? WHERE id = ?", (json.dumps(result), doc_id)
        )
        return True
