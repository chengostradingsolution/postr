# 🧾 POSTR – GST Invoice & Billing System

> A Django-based GST-compliant invoicing and POS billing system built for Indian businesses, featuring invoice generation, customer ledger tracking, and real-time sales workflows.

---

## 📌 Overview

POSTR is a full-featured **GST invoice generator and POS billing web application** designed to handle end-to-end retail billing operations.

It combines:

* 🧾 GST-compliant invoicing
* 🛒 POS interface for quick billing
* 📊 Customer ledger & payment tracking

Built with **Django** and powered by **PostgreSQL/SQLite**, the system is structured for clarity, extensibility, and production readiness.

---

## ✨ Key Capabilities

### 🧾 GST Invoice Generation

* Generate tax-compliant invoices
* Support for:

  * CGST / SGST (intra-state)
  * IGST (inter-state)
* Invoice templates:

  * Standard invoice
  * Proforma invoice
* Export-ready invoice views (`invoice_page.html`, `iv_page.html`, `proforma_invoice.html`)

---

### 🛒 POS Billing System

* Multiple POS interfaces (`pos.html`, `pos2.html`, `pos3.html`)
* Fast checkout flow (`checkout.html`, `checkpage.html`)
* Receipt generation (`receipt.html`, `receipt2.html`)
* Real-time billing experience

---

### 👥 Customer Management

* Customer records & history
* Ledger tracking (`customer_ledger.html`)
* Detailed customer view (`customer_detail.html`)
* Payment tracking (`add_payment.html`, `payments.html`)

---

### 📦 Product & Category Management

* Product CRUD operations (`manage_product.html`)
* Category management (`manage_category.html`)
* Inventory-ready structure

---

### 📊 Sales & Reporting

* Sales tracking (`sales.html`)
* Ledger PDF export (`ledger_pdf.html`)
* Invoice history and reporting views

---

### 🔐 Authentication

* Login system (`login.html`)
* Django admin integration

---

## 🏗️ Project Architecture

```id="wq8r2p"
Client (Browser)
      │
      ▼
Django Templates (UI Layer)
      │
      ▼
Views (views.py)
      │
      ▼
Business Logic (utils.py / models.py)
      │
      ▼
Django ORM
      │
      ▼
Database (SQLite / PostgreSQL)
```

---

## 📂 Project Structure

```id="d2m9qs"
postr/
│
├── manage.py
├── pos/                        # Core Django project
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── posApp/                    # Main application
│   ├── models.py             # Data models (products, invoices, customers)
│   ├── views.py              # Business logic & request handling
│   ├── urls.py               # App routing
│   ├── utils.py              # Helper functions (tax, invoice logic)
│   ├── admin.py
│   ├── tests.py
│   └── migrations/
│
├── templates/posApp/         # UI templates
│   ├── pos.html
│   ├── invoice_page.html
│   ├── receipt.html
│   ├── customers.html
│   ├── products.html
│   └── ...
│
├── static/                   # Static assets
├── staticfiles/              # Collected static files
├── media/ (if used)
│
├── requirements.txt
├── db.sqlite3                # Default DB (dev)
└── LICENSE
```

---

## ⚙️ Installation & Setup

### 1. Clone Repository

```bash id="jz7k2c"
git clone https://github.com/chengostradingsolution/postr.git
cd postr
```

---

### 2. Create Virtual Environment

```bash id="9l2p4v"
python -m venv venv
source venv/bin/activate
```

---

### 3. Install Dependencies

```bash id="k3p9fw"
pip install -r requirements.txt
```

---

### 4. Apply Migrations

```bash id="p8q1mv"
python manage.py migrate
```

---

### 5. Create Superuser

```bash id="c7x2dn"
python manage.py createsuperuser
```

---

### 6. Run Server

```bash id="z4v8sk"
python manage.py runserver
```

---

## 🌐 Access Points

* App: http://127.0.0.1:8000/
* Admin Panel: http://127.0.0.1:8000/admin/

---

## 🧠 GST Logic (Conceptual)

```id="7p4xsd"
If same state:
    CGST = rate / 2
    SGST = rate / 2

If different state:
    IGST = full rate
```

Handled within:

* `utils.py`
* Invoice rendering templates

---

## 📄 Invoice & Document Support

* Invoice view pages
* Receipt generation
* Ledger PDF export
* Stored sample PDFs:

  * `post1.pdf`
  * `post2.pdf`

---

## 🧪 Testing

```bash id="n6k3pt"
python manage.py test
```

Includes:

* Model validation
* View testing
* Billing flow checks

---

## 🚀 Deployment (Production)

### Recommended Stack

* **Gunicorn** (WSGI server)
* **Nginx** (reverse proxy)
* **PostgreSQL** (database)

```bash id="f2m8qk"
gunicorn pos.wsgi:application
```

---

## 🔐 Security Considerations

* Disable `DEBUG` in production
* Use environment variables for secrets
* Enable HTTPS
* Configure allowed hosts
* Secure financial data handling

---

## 📈 Performance Notes

* Use `select_related` / `prefetch_related`
* Optimize invoice queries
* Use caching for frequent data (Redis optional)

---

## 🧩 Extensibility

* GST return reports (GSTR-1)
* E-invoice API integration
* Barcode scanner integration
* PWA support (already scaffolded in `/pwa`)
* REST API (Django REST Framework)

---

## 📱 Progressive Web App (PWA)

* PWA assets present in `/pwa`
* Can be extended for offline billing support

---

## 🤝 Contributing

1. Fork the repository
2. Create a new branch
3. Commit your changes
4. Submit a Pull Request

---

## 📜 License

This project is licensed under the MIT License.

---

## ⚠️ Disclaimer

This software assists in GST invoice generation. Users are responsible for ensuring compliance with current tax regulations.

---

## 👨‍💻 Maintainer

**Chengos Trading Solution**

---

## 🗺️ Roadmap

* [ ] Full PostgreSQL migration
* [ ] Multi-user role system
* [ ] GST return export
* [ ] Cloud deployment (SaaS)
* [ ] Mobile POS interface

---
