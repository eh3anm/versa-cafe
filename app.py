"""VersCafe — Offline-first Persian Cafe Management Panel built with Flask & SQLite."""

from __future__ import annotations

import os
import re
import secrets
from pathlib import Path
from typing import Any

from flask import (
    Flask,
    abort,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from db import DEFAULT_DB_PATH, ORDER_STATUSES, Database

PHONE_PATTERN = re.compile(r"^\+?\d{7,15}$")


def _get_or_create_csrf_token() -> str:
    token = session.get("_csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        session["_csrf_token"] = token
    return token


def create_app(
    db_path: Path | str | None = None,
    testing: bool = False,
) -> Flask:
    """Create and configure the VersCafe Flask application."""
    app = Flask(__name__)
    app.config["TESTING"] = testing
    app.config["SECRET_KEY"] = (
        os.environ.get("SECRET_KEY")
        or ("test-secret-key" if testing else secrets.token_hex(32))
    )
    app.config["WTF_CSRF_ENABLED"] = not testing or os.environ.get("ENABLE_TEST_CSRF") == "1"

    resolved_db = Path(db_path or os.environ.get("DATABASE_PATH", DEFAULT_DB_PATH))
    db = Database(resolved_db)
    db.init_db()
    app.extensions["db"] = db

    @app.context_processor
    def inject_globals() -> dict[str, Any]:
        return {
            "csrf_token": _get_or_create_csrf_token,
            "order_statuses": ORDER_STATUSES,
        }

    @app.before_request
    def verify_csrf() -> None:
        if request.method == "POST" and app.config.get("WTF_CSRF_ENABLED", True):
            expected = session.get("_csrf_token")
            provided = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token")
            if not expected or not provided or not secrets.compare_digest(expected, provided):
                abort(400, description="Invalid or missing CSRF token.")

    @app.after_request
    def add_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        return response

    @app.template_filter("money")
    def money(value: Any) -> Any:
        try:
            return f"{int(value):,}"
        except (TypeError, ValueError):
            return value

    def fetch_dashboard_data():
        items = db.query(
            """
            SELECT ID, Name, Price, Category, IsAvailable
            FROM menu
            ORDER BY ID DESC
            """
        )
        customers = db.query(
            """
            SELECT ID, FirstName, LastName, Phone, CreatedAt
            FROM user
            ORDER BY ID DESC
            """
        )
        orders = db.query(
            """
            SELECT
                c.ID            AS OrderID,
                c.quantity      AS Quantity,
                c.ItemPrice     AS ItemPrice,
                c.TotalPrice    AS TotalPrice,
                c.Status        AS Status,
                c.Notes         AS Notes,
                c.CreatedAt     AS CreatedAt,
                u.ID            AS UserID,
                u.FirstName     AS FirstName,
                u.LastName      AS LastName,
                u.Phone         AS Phone,
                m.ID            AS ItemID,
                m.Name          AS ItemName,
                m.Category      AS Category
            FROM checkout c
            JOIN user u ON u.ID = c.UserID
            JOIN menu m ON m.ID = c.ItemID
            ORDER BY c.ID DESC
            """
        )

        total_customers = db.query("SELECT COUNT(*) AS C FROM user", one=True)["C"]
        total_items = db.query("SELECT COUNT(*) AS C FROM menu", one=True)["C"]
        total_orders = db.query("SELECT COUNT(*) AS C FROM checkout", one=True)["C"]
        total_revenue = db.query(
            "SELECT COALESCE(SUM(TotalPrice), 0) AS S FROM checkout WHERE Status != 'لغو شد'",
            one=True,
        )["S"]

        stats = {
            "customers": total_customers,
            "items": total_items,
            "orders": total_orders,
            "revenue": total_revenue,
        }
        return items, customers, orders, stats

    @app.get("/")
    def welcome():
        return render_template("welcome.html")

    @app.get("/health")
    def health():
        return jsonify({"status": "ok", "database": str(db.db_path.name)})

    @app.get("/dashboard")
    def dashboard():
        items, customers, orders, stats = fetch_dashboard_data()
        return render_template(
            "dashboard.html",
            items=items,
            customers=customers,
            orders=orders,
            stats=stats,
        )

    # -------------------------
    # Menu CRUD
    # -------------------------
    @app.post("/menu")
    def menu_create():
        name = (request.form.get("name") or "").strip()
        category = (request.form.get("category") or "عمومی").strip() or "عمومی"
        price_raw = (request.form.get("price") or "0").strip()
        is_available = 1 if request.form.get("is_available") == "on" else 0

        if not name:
            flash("نام آیتم نمی‌تواند خالی باشد.", "danger")
            return redirect(url_for("dashboard"))

        try:
            price = int(price_raw)
            if price < 0:
                raise ValueError
        except ValueError:
            flash("قیمت نامعتبر است.", "danger")
            return redirect(url_for("dashboard"))

        db.execute(
            "INSERT INTO menu(Name, Price, Category, IsAvailable) VALUES (?, ?, ?, ?)",
            (name, price, category, is_available),
        )
        flash("آیتم منو با موفقیت اضافه شد.", "success")
        return redirect(url_for("dashboard"))

    @app.post("/menu/<int:item_id>/update")
    def menu_update(item_id: int):
        name = (request.form.get("name") or "").strip()
        category = (request.form.get("category") or "عمومی").strip() or "عمومی"
        price_raw = (request.form.get("price") or "0").strip()
        is_available = 1 if request.form.get("is_available") == "on" else 0

        if not db.query("SELECT ID FROM menu WHERE ID = ?", (item_id,), one=True):
            abort(404)

        if not name:
            flash("نام آیتم نمی‌تواند خالی باشد.", "danger")
            return redirect(url_for("dashboard"))

        try:
            price = int(price_raw)
            if price < 0:
                raise ValueError
        except ValueError:
            flash("قیمت نامعتبر است.", "danger")
            return redirect(url_for("dashboard"))

        db.execute(
            "UPDATE menu SET Name = ?, Price = ?, Category = ?, IsAvailable = ? WHERE ID = ?",
            (name, price, category, is_available, item_id),
        )
        flash("آیتم منو بروزرسانی شد.", "success")
        return redirect(url_for("dashboard"))

    @app.post("/menu/<int:item_id>/delete")
    def menu_delete(item_id: int):
        db.execute("DELETE FROM checkout WHERE ItemID = ?", (item_id,))
        db.execute("DELETE FROM menu WHERE ID = ?", (item_id,))
        flash("آیتم منو حذف شد.", "success")
        return redirect(url_for("dashboard"))

    # -------------------------
    # Customer CRUD
    # -------------------------
    @app.post("/customers")
    def customer_create():
        first = (request.form.get("first_name") or "").strip()
        last = (request.form.get("last_name") or "").strip()
        phone = (request.form.get("phone") or "").strip()

        if not first or not last:
            flash("نام و نام خانوادگی الزامی است.", "danger")
            return redirect(url_for("dashboard"))

        if not PHONE_PATTERN.match(phone):
            flash("شماره تماس نامعتبر است (۷ تا ۱۵ رقم وارد کنید).", "danger")
            return redirect(url_for("dashboard"))

        db.execute(
            "INSERT INTO user(FirstName, LastName, Phone, CreatedAt) VALUES (?, ?, ?, datetime('now'))",
            (first, last, phone),
        )
        flash("مشتری با موفقیت اضافه شد.", "success")
        return redirect(url_for("dashboard"))

    @app.post("/customers/<int:user_id>/update")
    def customer_update(user_id: int):
        first = (request.form.get("first_name") or "").strip()
        last = (request.form.get("last_name") or "").strip()
        phone = (request.form.get("phone") or "").strip()

        if not db.query("SELECT ID FROM user WHERE ID = ?", (user_id,), one=True):
            abort(404)

        if not first or not last:
            flash("نام و نام خانوادگی الزامی است.", "danger")
            return redirect(url_for("dashboard"))

        if not PHONE_PATTERN.match(phone):
            flash("شماره تماس نامعتبر است (۷ تا ۱۵ رقم وارد کنید).", "danger")
            return redirect(url_for("dashboard"))

        db.execute(
            "UPDATE user SET FirstName = ?, LastName = ?, Phone = ? WHERE ID = ?",
            (first, last, phone, user_id),
        )
        flash("اطلاعات مشتری بروزرسانی شد.", "success")
        return redirect(url_for("dashboard"))

    @app.post("/customers/<int:user_id>/delete")
    def customer_delete(user_id: int):
        db.execute("DELETE FROM checkout WHERE UserID = ?", (user_id,))
        db.execute("DELETE FROM user WHERE ID = ?", (user_id,))
        flash("مشتری حذف شد.", "success")
        return redirect(url_for("dashboard"))

    # -------------------------
    # Order CRUD
    # -------------------------
    @app.post("/orders")
    def order_create():
        user_id_raw = (request.form.get("user_id") or "").strip()
        item_id_raw = (request.form.get("item_id") or "").strip()
        qty_raw = (request.form.get("quantity") or "1").strip()
        status = (request.form.get("status") or "در انتظار").strip()
        notes = (request.form.get("notes") or "").strip() or None

        try:
            user_id_i = int(user_id_raw)
            item_id_i = int(item_id_raw)
            qty = int(qty_raw)
            if qty <= 0:
                raise ValueError
        except ValueError:
            flash("اطلاعات سفارش نامعتبر است.", "danger")
            return redirect(url_for("dashboard"))

        if status not in ORDER_STATUSES:
            flash("وضعیت سفارش نامعتبر است.", "danger")
            return redirect(url_for("dashboard"))

        if not db.query("SELECT ID FROM user WHERE ID = ?", (user_id_i,), one=True):
            flash("مشتری انتخاب‌شده وجود ندارد.", "danger")
            return redirect(url_for("dashboard"))

        item = db.query("SELECT Price FROM menu WHERE ID = ?", (item_id_i,), one=True)
        if not item:
            flash("آیتم انتخاب‌شده وجود ندارد.", "danger")
            return redirect(url_for("dashboard"))

        item_price = int(item["Price"] or 0)
        total = item_price * qty

        db.execute(
            """
            INSERT INTO checkout(UserID, quantity, ItemID, ItemPrice, TotalPrice, Status, Notes, CreatedAt)
            VALUES (?, ?, ?, ?, ?, ?, ?, datetime('now'))
            """,
            (user_id_i, qty, item_id_i, item_price, total, status, notes),
        )
        flash("سفارش ثبت شد.", "success")
        return redirect(url_for("dashboard"))

    @app.post("/orders/<int:order_id>/update")
    def order_update(order_id: int):
        user_id_raw = (request.form.get("user_id") or "").strip()
        item_id_raw = (request.form.get("item_id") or "").strip()
        qty_raw = (request.form.get("quantity") or "1").strip()
        status = (request.form.get("status") or "در انتظار").strip()
        notes = (request.form.get("notes") or "").strip() or None

        if not db.query("SELECT ID FROM checkout WHERE ID = ?", (order_id,), one=True):
            abort(404)

        try:
            user_id_i = int(user_id_raw)
            item_id_i = int(item_id_raw)
            qty = int(qty_raw)
            if qty <= 0:
                raise ValueError
        except ValueError:
            flash("اطلاعات سفارش نامعتبر است.", "danger")
            return redirect(url_for("dashboard"))

        if status not in ORDER_STATUSES:
            flash("وضعیت سفارش نامعتبر است.", "danger")
            return redirect(url_for("dashboard"))

        if not db.query("SELECT ID FROM user WHERE ID = ?", (user_id_i,), one=True):
            flash("مشتری انتخاب‌شده وجود ندارد.", "danger")
            return redirect(url_for("dashboard"))

        item = db.query("SELECT Price FROM menu WHERE ID = ?", (item_id_i,), one=True)
        if not item:
            flash("آیتم انتخاب‌شده وجود ندارد.", "danger")
            return redirect(url_for("dashboard"))

        item_price = int(item["Price"] or 0)
        total = item_price * qty

        db.execute(
            """
            UPDATE checkout
            SET UserID = ?, quantity = ?, ItemID = ?, ItemPrice = ?, TotalPrice = ?, Status = ?, Notes = ?
            WHERE ID = ?
            """,
            (user_id_i, qty, item_id_i, item_price, total, status, notes, order_id),
        )
        flash("سفارش بروزرسانی شد.", "success")
        return redirect(url_for("dashboard"))

    @app.post("/orders/<int:order_id>/delete")
    def order_delete(order_id: int):
        db.execute("DELETE FROM checkout WHERE ID = ?", (order_id,))
        flash("سفارش حذف شد.", "success")
        return redirect(url_for("dashboard"))

    @app.errorhandler(404)
    def not_found(_):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(_):
        return render_template("errors/500.html"), 500

    return app


app = create_app()


if __name__ == "__main__":
    debug_mode = os.environ.get("FLASK_DEBUG", "0") == "1"
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "5000"))
    app.run(host=host, port=port, debug=debug_mode)
