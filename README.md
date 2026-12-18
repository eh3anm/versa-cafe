<div align="center">

# ☕ VersCafe — Cafe Management Panel

**An offline-first, RTL Persian cafe management dashboard built with Python, Flask, SQLite, and Bootstrap 5.**

**پنل مدیریت آفلاین و راست‌چین برای کافه ورس، ساخته‌شده با پایتون، فلسک، SQLite و بوت‌استرپ ۵.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.1-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![SQLite](https://img.shields.io/badge/SQLite-3-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Bootstrap 5](https://img.shields.io/badge/Bootstrap-5.3%20RTL-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white)](https://getbootstrap.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-22C55E?style=for-the-badge)](LICENSE)

[English](#-english-documentation) • [فارسی](#-مستندات-فارسی)

</div>

---

## 📸 Visual Showcase / پیش‌نمایش تصویری

<p align="center">
  <img src="assets/screenshots/welcome.png" alt="VersCafe Welcome Screen" width="88%" />
</p>

<p align="center">
  <img src="assets/screenshots/dashboard.png" alt="VersCafe Admin Dashboard" width="88%" />
</p>

<details>
  <summary>🧾 View Create Order Modal with Live Price Preview / مشاهده مودال ثبت سفارش با محاسبه آنی جمع</summary>
  <p align="center">
    <img src="assets/screenshots/order-modal.png" alt="VersCafe Order Modal" width="88%" />
  </p>
</details>

---

## 🇬🇧 English Documentation

### Overview & Key Features

**VersCafe** is a lightweight, self-hosted cafe management web panel designed for everyday operations without requiring an external database server.

- **Real-Time KPI Overview:** Displays total revenue (automatically excluding cancelled orders), total orders, registered customers, and menu item count.
- **Full CRUD Management:**
  - **Menu Items:** Create, edit, toggle availability (`فعال` / `غیرفعال`), categorize, and delete items.
  - **Customers:** Manage customer profiles with phone validation that preserves leading zeros (e.g., `09123456789`).
  - **Orders:** Create and update customer orders with quantity, live price preview, notes, timestamps, and status workflow (`در انتظار`, `در حال آماده‌سازی`, `تحویل شد`, `پرداخت شد`, `لغو شد`).
- **Instant Client-Side Search:** Filter menu items, customers, and orders live without reloading the page.
- **Security & Reliability:** Built-in session-based CSRF protection on all state-changing routes, parameterized SQLite queries, security response headers, health check endpoint (`GET /health`), and automated `unittest` coverage.
- **One-Command Demo Seeding:** Run `python3 seed.py` to populate realistic sample Persian cafe data.

### Tech Stack

- **Backend:** Python 3.10+, Flask 3.1, SQLite 3 (with foreign keys enabled)
- **Frontend:** Jinja2 templates, Bootstrap 5.3 RTL, Bootstrap Icons, Vazirmatn typography, Vanilla JavaScript
- **Testing:** Python `unittest` + Flask test client

### Getting Started

#### Prerequisites
- Python **3.10+** and `pip`

#### Installation & Running Locally

```bash
# 1. Clone the repository
git clone https://github.com/eh3anm/versa-cafe.git
cd versa-cafe

# 2. Create a virtual environment & install dependencies
python3 -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 3. Configure environment variables (optional)
cp .env.example .env

# 4. (Optional) Seed sample cafe data
python3 seed.py

# 5. Start the application
python3 app.py
# Or using Flask CLI:
flask --app app run
```

Open `http://127.0.0.1:5000` in your browser.

#### Environment Variables

| Variable | Default | Description |
| :--- | :--- | :--- |
| `SECRET_KEY` | Random per process | Flask session & CSRF signing secret |
| `DATABASE_PATH` | `db.sqlite3` | Path to the SQLite database file |
| `HOST` | `127.0.0.1` | Bind host for `python3 app.py` |
| `PORT` | `5000` | Port for `python3 app.py` |
| `FLASK_DEBUG` | `0` | Set to `1` for local debug mode |

### Usage & Testing

1. Open `/` for the welcome landing page and click **ورود به داشبورد** (`/dashboard`).
2. Add menu items and customers using the modal dialogs.
3. Create orders and observe the live total preview and KPI updates.
4. Run the automated test suite:

```bash
python3 -m unittest discover -s tests -v
```

### Project Structure

```text
versa-cafe/
├── assets/
│   └── screenshots/
│       ├── dashboard.png
│       ├── order-modal.png
│       └── welcome.png
├── static/
│   ├── css/styles.css       # Custom coffee-palette RTL styling
│   └── js/app.js            # Live table filtering, modals & price preview
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── welcome.html
│   ├── errors/              # Custom 404 & 500 error pages
│   └── partials/            # Create/edit & delete confirmation modals
├── tests/
│   └── test_app.py          # Automated Flask CRUD & security tests
├── app.py                   # Flask app factory, routes & CSRF middleware
├── db.py                    # SQLite connection, migrations & demo seeder
├── schema.sql               # Core relational database schema
├── seed.py                  # CLI helper to seed sample data
├── requirements.txt
├── .env.example
├── LICENSE                  # MIT License
└── README.md
```

---

<div dir="rtl">

## 🇮🇷 مستندات فارسی

### معرفی و ویژگی‌های کلیدی

پروژه **کافه ورس (VersCafe)** یک پنل مدیریت آفلاین، سبک و راست‌چین برای مدیریت روزانه کافه است که بدون نیاز به سرور دیتابیس خارجی، با **Flask** و **SQLite** اجرا می‌شود.

- **داشبورد آماری لحظه‌ای:** نمایش فروش کل (با حذف خودکار سفارش‌های لغوشده از درآمد)، تعداد سفارش‌ها، تعداد مشتریان و تعداد آیتم‌های منو.
- **مدیریت کامل (CRUD):**
  - **منو:** افزودن، ویرایش، حذف، دسته‌بندی و تغییر وضعیت فعال/غیرفعال آیتم‌ها.
  - **مشتریان:** ثبت، ویرایش و حذف مشتریان با اعتبارسنجی شماره تماس و حفظ صفر ابتدایی (مانند `09123456789`).
  - **سفارش‌ها:** ثبت و ویرایش سفارش همراه با محاسبه آنی جمع کل، یادداشت، تاریخ ثبت و مدیریت وضعیت (`در انتظار`، `در حال آماده‌سازی`، `تحویل شد`، `پرداخت شد`، `لغو شد`).
- **جستجوی سریع در جداول:** فیلتر آنی منو، مشتریان و سفارش‌ها بدون بارگذاری مجدد صفحه.
- **امنیت و پایداری:** محافظت CSRF مبتنی بر Session در تمامی فرم‌ها، کوئری‌های پارامتری SQLite، هدرهای امنیتی HTTP، مسیر بررسی سلامت (`/health`) و تست‌های خودکار.
- **داده نمونه آماده:** با اجرای دستور `python3 seed.py` می‌توانید داده‌های نمونه فارسی برای تست و نمایش اضافه کنید.

### فناوری‌های استفاده‌شده

- **بک‌اند:** Python 3.10+، Flask 3.1، SQLite 3
- **فرانت‌اند:** Jinja2، Bootstrap 5.3 RTL، Bootstrap Icons، فونت Vazirmatn، JavaScript
- **تست:** `unittest` و Flask Test Client

### راه‌اندازی و اجرا

</div>

```bash
# کلون کردن پروژه
git clone https://github.com/eh3anm/versa-cafe.git
cd versa-cafe

# ساخت محیط مجازی و نصب وابستگی‌ها
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# (اختیاری) اضافه کردن داده‌های نمونه
python3 seed.py

# اجرای برنامه
python3 app.py

# اجرای تست‌های خودکار
python3 -m unittest discover -s tests -v
```

---

## 📄 License & Author / مجوز و نویسنده

- **License:** Distributed under the **MIT License**. See [`LICENSE`](LICENSE) for full details.
- **مجوز:** این پروژه تحت مجوز **MIT** منتشر شده است. برای جزئیات بیشتر فایل [`LICENSE`](LICENSE) را مطالعه کنید.
- **Author / نویسنده:** [Ehsan Khodadust (`@eh3anm`)](https://github.com/eh3anm)
