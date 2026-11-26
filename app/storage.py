"""Thread-safe SQLite persistence layer for OrderFlow."""

from datetime import datetime, timezone
import os
import sqlite3
import threading
from typing import Any
import uuid


VALID_STATUSES = ("pending", "confirmed", "shipped", "cancelled")


class OrderStore:
    """Manages order persistence in SQLite with explicit connection locking."""

    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        self._lock = threading.Lock()
        if db_path != ":memory:":
            parent = os.path.dirname(os.path.abspath(db_path))
            os.makedirs(parent, exist_ok=True)
        self._conn = sqlite3.connect(db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        with self._lock:
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS orders (
                    id TEXT PRIMARY KEY,
                    customer_id TEXT NOT NULL,
                    item_sku TEXT NOT NULL,
                    quantity INTEGER NOT NULL,
                    unit_price REAL NOT NULL,
                    total_amount REAL NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            self._conn.commit()

    def ping(self) -> bool:
        """Verify database readiness."""
        try:
            with self._lock:
                self._conn.execute("SELECT 1").fetchone()
            return True
        except sqlite3.Error:
            return False

    def create_order(
        self,
        customer_id: str,
        item_sku: str,
        quantity: int,
        unit_price: float,
    ) -> dict[str, Any]:
        now = datetime.now(timezone.utc).isoformat()
        order_id = f"ord-{uuid.uuid4().hex[:12]}"
        total_amount = round(quantity * unit_price, 2)
        with self._lock:
            self._conn.execute(
                """
                INSERT INTO orders (
                    id, customer_id, item_sku, quantity, unit_price,
                    total_amount, status, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    order_id,
                    customer_id,
                    item_sku,
                    quantity,
                    unit_price,
                    total_amount,
                    "pending",
                    now,
                    now,
                ),
            )
            self._conn.commit()
        return self.get_order(order_id)  # type: ignore[return-value]

    def list_orders(self, status: str | None = None) -> list[dict[str, Any]]:
        with self._lock:
            if status:
                rows = self._conn.execute(
                    "SELECT * FROM orders WHERE status = ? ORDER BY created_at DESC",
                    (status,),
                ).fetchall()
            else:
                rows = self._conn.execute(
                    "SELECT * FROM orders ORDER BY created_at DESC"
                ).fetchall()
        return [dict(row) for row in rows]

    def get_order(self, order_id: str) -> dict[str, Any] | None:
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM orders WHERE id = ?",
                (order_id,),
            ).fetchone()
        return dict(row) if row else None

    def update_status(self, order_id: str, status: str) -> dict[str, Any] | None:
        if status not in VALID_STATUSES:
            raise ValueError(f"Unsupported status: {status}")
        now = datetime.now(timezone.utc).isoformat()
        with self._lock:
            cur = self._conn.execute(
                "UPDATE orders SET status = ?, updated_at = ? WHERE id = ?",
                (status, now, order_id),
            )
            self._conn.commit()
            if cur.rowcount == 0:
                return None
        return self.get_order(order_id)

    def delete_order(self, order_id: str) -> bool:
        with self._lock:
            cur = self._conn.execute("DELETE FROM orders WHERE id = ?", (order_id,))
            self._conn.commit()
            return cur.rowcount > 0

    def count_orders(self) -> int:
        with self._lock:
            row = self._conn.execute("SELECT COUNT(*) AS total FROM orders").fetchone()
        return int(row["total"]) if row else 0

    def close(self) -> None:
        with self._lock:
            self._conn.close()
