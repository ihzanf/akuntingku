# Akuntingku

**Professional double-entry accounting software for Indonesian businesses.**

Built for **NURA** (premium hijab brand) and **Daily Vanilla** (B2B vanilla bean exporter) — and ready for any small-to-medium business that needs clean, modern accounting without Odoo's complexity.

---

## Features

- **Multi-Company Support** — Switch between NURA, Daily Vanilla, and any other business instantly
- **Double-Entry Accounting** — Every transaction balances: Debits = Credits
- **Chart of Accounts** — Hierarchical account tree with full balance tracking
- **Journal Entries** — Manual double-entry with draft/post/reverse workflow
- **Invoices** — Customer invoicing with auto-numbering, status tracking, payment reconciliation
- **Bills** — Vendor invoice management with payment tracking
- **Expenses** — Single-entry expense tracking with approval workflow
- **Income** — Revenue recording with confirmation workflow
- **Payments** — Full payment recording linked to invoices/bills
- **Contacts** — Customers and vendors with balance tracking
- **Financial Reports** — Balance Sheet, Profit & Loss, Cash Flow, Trial Balance
- **Taxes** — Configurable tax rates (e.g. PPN 11%)
- **Multi-Currency** — Currency support with exchange rates

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.11 + Django 5 (LTS) |
| Database | PostgreSQL 15+ |
| Frontend | Django Templates + Vanilla JS |
| Charts | Chart.js 4 |
| Icons | Lucide Icons |
| Fonts | Sora + Inter (Google Fonts) |
| Deploy | cPanel / VPS (Gunicorn + Nginx) |

---

## Quick Start (Local Development)

### 1. Clone / Extract

```bash
cd akuntingku
```

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate        # Linux/Mac
# OR
venv\Scripts\activate           # Windows
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Setup PostgreSQL

Create a PostgreSQL database:

```sql
CREATE DATABASE akuntingku;
CREATE USER akuntingku_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE akuntingku TO akuntingku_user;
```

### 5. Configure Environment

Copy `.env.example` to `.env` and fill in your values:

```bash
cp .env.example .env
```

Edit `.env`:
```
DJANGO_SECRET_KEY=your-super-secret-key-here
DJANGO_DEBUG=True
DB_NAME=akuntingku
DB_USER=akuntingku_user
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
```

### 6. Run Migrations

```bash
python manage.py migrate
```

### 7. Create Superuser

```bash
python manage.py createsuperuser
# Follow prompts to set username/email/password
```

### 8. Run Server

```bash
python manage.py runserver
```

Open: [http://localhost:8000](http://localhost:8000)

Login with your superuser credentials, then go to **Settings → Company** to create your company (NURA, Daily Vanilla, etc.).

---

## Deployment to cPanel

### Prerequisites

- cPanel hosting with **Python 3.11+** support (or any VPS)
- **PostgreSQL** database created via cPanel → PostgreSQL Databases
- SSH or Terminal access

### Step-by-Step

#### 1. Upload Files

Upload the entire `akuntingku/` folder to your hosting via:
- cPanel File Manager → public_html or a subdomain folder
- Or via FTP/SFTP

#### 2. Setup Python App (cPanel)

1. Go to **cPanel → Setup Python App**
2. Click **Create Application**
3. Configure:
   - **Python version**: 3.11 or 3.12
   - **Application root**: `/home/username/akuntingku`
   - **Application URL**: your domain or subdomain
   - **Application startup file**: `passenger_wsgi.py` (auto-generated)
   - **Log file**: `passenger.log`
4. Click **Create**
5. Note the virtual environment path shown (e.g. `/home/username/venv`)

#### 3. Install Dependencies

SSH into your hosting, then:

```bash
cd ~/akuntingku
/home/username/venv/bin/pip install -r requirements.txt
```

#### 4. Create PostgreSQL Database

Via cPanel → **PostgreSQL Databases**:
1. Create database: `akuntingku`
2. Create user: `akuntingku_user` with a password
3. Grant all privileges

#### 5. Configure Environment Variables

```bash
cd ~/akuntingku
nano .env
```

Paste:
```
DJANGO_SECRET_KEY=your-production-secret-key-min-50-chars
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
DB_ENGINE=django.db.backends.postgresql
DB_NAME=akuntingku
DB_USER=akuntingku_user
DB_PASSWORD=your_db_password
DB_HOST=localhost
DB_PORT=5432
```

#### 6. Run Migrations

```bash
cd ~/akuntingku
/home/username/venv/bin/python manage.py migrate
```

#### 7. Collect Static Files

```bash
/home/username/venv/bin/python manage.py collectstatic --noinput
```

#### 8. Create Superuser

```bash
/home/username/venv/bin/python manage.py createsuperuser
```

#### 9. Restart Python App

In cPanel → **Setup Python App** → click **Restart** for your app.

---

## Deployment to Railway (Free Tier)

Railway offers a free tier that includes PostgreSQL + web app hosting.

### 1. Create Railway Account

[railway.app](https://railway.app) — sign up with GitHub

### 2. New Project

- **Provision PostgreSQL** → Railway will create a DB and give you `DATABASE_URL`
- **Deploy from GitHub** → push this repo to GitHub and connect

### 3. Environment Variables

In Railway dashboard, add:
```
DJANGO_SECRET_KEY=<generate-a-long-random-key>
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=<your-railway-app-url>
```

Railway auto-provides `DATABASE_URL` — Django will detect and use it.

### 4. Deploy

Railway auto-deploys on push to `main`. Done.

---

## Deployment to VPS (Ubuntu + Nginx + Gunicorn)

```bash
# SSH into your VPS
ssh root@your-server

# Install packages
apt update && apt install -y python3.11 python3.11-venv nginx postgresql certbot

# Create database
sudo -u postgres psql
CREATE DATABASE akuntingku;
CREATE USER akuntingku_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE akuntingku TO akuntingku_user;
\q

# Setup app
cd /var/www
git clone <your-repo> akuntingku
cd akuntingku
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt gunicorn

# Configure .env
cp .env.example .env
nano .env  # fill in DB and secret key

# Migrate
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py createsuperuser

# Gunicorn systemd service
nano /etc/systemd/system/akuntingku.service
```

Create systemd service:
```ini
[Unit]
Description=Akuntingku Gunicorn
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/akuntingku
EnvironmentFile=/var/www/akuntingku/.env
ExecStart=/var/www/akuntingku/venv/bin/gunicorn --workers 3 --bind unix:/var/www/akuntingku/akuntingku.sock akuntingku.wsgi:application

[Install]
WantedBy=multi-user.target
```

```bash
systemctl enable akuntingku
systemctl start akuntingku
```

Nginx config:
```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://unix:/var/www/akuntingku/akuntingku.sock;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /static/ {
        alias /var/www/akuntingku/staticfiles/;
    }

    location /media/ {
        alias /var/www/akuntingku/media/;
    }
}
```

```bash
systemctl reload nginx
certbot --nginx -d yourdomain.com
```

---

## Initial Setup (First Time Use)

1. **Login** → Go to `/admin/` create superuser first
2. **Create Company** → Settings → Company → Add NURA, Daily Vanilla
3. **Create Accounts** → Chart of Accounts → Add your account structure
4. **Add Taxes** → Settings → Taxes → e.g. PPN 11%
5. **Add Contacts** → Contacts → Add customers and vendors
6. **Start Recording** → Journal Entries, Invoices, Expenses, Income

### Recommended Account Structure

```
ASSETS (1xxx)
  1100 — Cash
  1200 — Bank Accounts
  1300 — Accounts Receivable
  1400 — Inventory

LIABILITIES (2xxx)
  2100 — Accounts Payable
  2200 — Taxes Payable

EQUITY (3xxx)
  3100 — Owner Capital
  3200 — Retained Earnings

REVENUE (4xxx)
  4100 — Sales Revenue
  4200 — Other Income

EXPENSES (5xxx)
  5100 — Cost of Goods Sold
  5200 — Operating Expenses
  5300 — Salaries & Wages
```

---

## Lead Generation: Google Maps Scraper (`scrape_gmaps_leads`)

Finds cafes, bakeries, and gelato/ice cream shops in a given area — Daily
Vanilla's core prospect list — and exports them to CSV. It calls the
official Google Places API (New) rather than scraping the Google Maps
website, which is against Google's Terms of Service and gets blocked.

### Setup

1. Create an API key in the [Google Cloud Console](https://console.cloud.google.com/) and enable **Places API (New)**.
2. Add it to `.env`:
   ```
   GOOGLE_MAPS_API_KEY=your-google-maps-api-key
   ```

### Usage

```bash
# All three categories (cafe, bakery, gelato) around a location
python manage.py scrape_gmaps_leads --location "Jakarta, Indonesia"

# Only bakeries, top-rated only, custom output file
python manage.py scrape_gmaps_leads \
  --location "Bandung, Jawa Barat" \
  --categories bakery \
  --min-rating 4.0 \
  --output leads_bandung.csv
```

| Option | Description |
|---|---|
| `--location` | **Required.** Area to search, e.g. `"Jakarta, Indonesia"` |
| `--categories` | Comma-separated: `cafe,bakery,gelato` (default: all three) |
| `--max-results` | Max results per category, up to 60 (default: 60) |
| `--min-rating` | Skip places rated below this (default: 0) |
| `--output` | CSV path (default: `gmaps_leads_<location>.csv`) |
| `--api-key` | Override the `GOOGLE_MAPS_API_KEY` env var |

Output CSV columns: `name, category, address, phone, website, rating, review_count, price_level, business_status, maps_url, latitude, longitude, place_id`. Review the CSV and add promising leads as **Contacts** manually — the command does not write to the database.

Google's Places API is a paid, metered service (Text Search billed per request/page). Check current pricing before large runs.

---

## Project Structure

```
akuntingku/
├── manage.py
├── requirements.txt
├── README.md
├── SPEC.md
├── .env.example
├── akuntingku/
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
└── core/
    ├── models.py         # All database models
    ├── views.py          # All view functions
    ├── urls.py           # URL routing
    ├── forms.py          # Django forms
    ├── admin.py          # Admin interface
    ├── utils.py          # Accounting calculations
    ├── middleware.py      # Company context
    ├── context_processors.py
    ├── migrations/
    ├── templates/core/   # All HTML templates
    │   ├── base.html
    │   ├── dashboard.html
    │   ├── accounts/
    │   ├── invoices/
    │   ├── bills/
    │   ├── expenses/
    │   ├── income/
    │   ├── payments/
    │   ├── contacts/
    │   ├── journal/
    │   ├── reports/
    │   └── settings/
    └── static/
        ├── css/main.css
        └── js/app.js
```

---

## Support

For issues with this app, check:
1. Are migrations applied? `python manage.py showmigrations`
2. Is the database created? Check PostgreSQL
3. Are environment variables set correctly?
4. Check server logs for error details

---

## License

Proprietary — Built for NURA and Daily Vanilla. All rights reserved.
