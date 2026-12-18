"""Automated test suite for VersCafe Flask application."""

from __future__ import annotations

import os
import re
import tempfile
import unittest
from pathlib import Path

from app import create_app


class VersCafeTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmpdir.name) / "test.sqlite3"
        os.environ["ENABLE_TEST_CSRF"] = "1"
        self.app = create_app(db_path=self.db_path, testing=True)
        self.client = self.app.test_client()

    def tearDown(self) -> None:
        os.environ.pop("ENABLE_TEST_CSRF", None)
        self.tmpdir.cleanup()

    def _get_csrf_token(self) -> str:
        resp = self.client.get("/dashboard")
        self.assertEqual(resp.status_code, 200)
        match = re.search(r'name="csrf_token" value="([^"]+)"', resp.get_data(as_text=True))
        self.assertIsNotNone(match)
        return match.group(1)

    def test_welcome_and_health_routes(self) -> None:
        self.assertEqual(self.client.get("/").status_code, 200)
        health = self.client.get("/health")
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.get_json()["status"], "ok")

    def test_csrf_blocks_missing_token(self) -> None:
        resp = self.client.post("/menu", data={"name": "Espresso", "price": "50000"})
        self.assertEqual(resp.status_code, 400)

    def test_full_crud_and_cancelled_revenue_exclusion(self) -> None:
        token = self._get_csrf_token()

        # Create menu item
        resp = self.client.post(
            "/menu",
            data={
                "csrf_token": token,
                "name": "اسپرسو",
                "category": "قهوه گرم",
                "price": "65000",
                "is_available": "on",
            },
            follow_redirects=True,
        )
        self.assertEqual(resp.status_code, 200)
        self.assertIn("اسپرسو", resp.get_data(as_text=True))

        # Create customer preserving leading zero in phone
        resp = self.client.post(
            "/customers",
            data={
                "csrf_token": token,
                "first_name": "احسان",
                "last_name": "خدادوست",
                "phone": "09123456789",
            },
            follow_redirects=True,
        )
        self.assertEqual(resp.status_code, 200)
        self.assertIn("09123456789", resp.get_data(as_text=True))

        # Create paid order (2 x 65,000 = 130,000)
        resp = self.client.post(
            "/orders",
            data={
                "csrf_token": token,
                "user_id": "1",
                "item_id": "1",
                "quantity": "2",
                "status": "پرداخت شد",
                "notes": "بدون شکر",
            },
            follow_redirects=True,
        )
        self.assertEqual(resp.status_code, 200)
        self.assertIn("130,000", resp.get_data(as_text=True))

        # Create cancelled order (must NOT be counted in total revenue)
        resp = self.client.post(
            "/orders",
            data={
                "csrf_token": token,
                "user_id": "1",
                "item_id": "1",
                "quantity": "5",
                "status": "لغو شد",
            },
            follow_redirects=True,
        )
        self.assertEqual(resp.status_code, 200)
        body = resp.get_data(as_text=True)
        # Revenue card must still show 130,000 (not 455,000)
        self.assertIn("130,000", body)
        self.assertNotIn("455,000", body)

        # Delete menu item cascades cleanly
        resp = self.client.post("/menu/1/delete", data={"csrf_token": token}, follow_redirects=True)
        self.assertEqual(resp.status_code, 200)

    def test_404_page(self) -> None:
        resp = self.client.get("/does-not-exist")
        self.assertEqual(resp.status_code, 404)


if __name__ == "__main__":
    unittest.main()
