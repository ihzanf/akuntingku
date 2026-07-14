# AKUNTINGKU — Full Accounting Application Specification

## 1. Concept & Vision

**Akuntingku** is a professional, production-ready accounting application designed for Indonesian small-to-medium businesses — specifically built for **NURA** (premium hijab brand) and **Daily Vanilla** (B2B vanilla bean exporter). It replaces manual bookkeeping with a clean, modern double-entry accounting system that feels premium and is genuinely enjoyable to use.

The aesthetic is **editorial-meets-fintech**: warm cream and mocha tones for brand consistency with NURA/Daily Vanilla, combined with the precision and clarity of modern financial software. It should feel like a high-end Swiss accounting tool crossed with a boutique Indonesian design studio — not Odoo's cluttered interface.

**Core philosophy**: Accounting software should be powerful enough for a CFO but simple enough for a business owner with no accounting background.

---

## 2. Design Language

### Aesthetic Direction
Minimal luxury meets fintech clarity. Think: Notion's cleanliness + Stripe's financial precision + warm Indonesian brand identity.

### Color Palette
```
--bg-primary:      #FAFAF8    (warm off-white — main background)
--bg-secondary:    #F3F1EC    (warm beige — cards, sidebar)
--bg-tertiary:     #ECEAE2    (slightly deeper — hover states)
--surface:         #FFFFFF    (pure white — card surfaces)
--accent-primary:  #2C2C2C    (near-black — primary text, strong UI)
--accent-secondary:#6B6357    (warm mocha — secondary text)
--accent-muted:    #9C9590    (muted warm — placeholder, disabled)
--accent-gold:     #C9A84C    (warm gold — highlights, badges, CTAs)
--accent-green:    #2D7D4F    (income/revenue — deep green)
--accent-red:      #C0392B    (expense/payment due — deep red)
--accent-blue:     #2563EB    (links, info — clear blue)
--accent-purple:   #7C3AED    (asset/liability — subtle purple)
--border:          #E5E1D8    (warm border)
--shadow:          rgba(44, 44, 44, 0.06)
```

### Typography
- **Headings**: Sora (Google Fonts) — geometric, modern, authoritative
- **Body**: Inter (Google Fonts) — crisp, readable, professional
- **Monospace**: JetBrains Mono — for numbers, amounts, codes

### Spatial System
- Base unit: 4px
- Spacing scale: 4, 8, 12, 16, 20, 24, 32, 40, 48, 64px
- Border radius: 6px (cards), 4px (inputs), 8px (modals)
- Card padding: 24px
- Page padding: 32px (desktop), 16px (mobile)

### Motion Philosophy
- Subtle, purposeful transitions only
- Hover: 150ms ease-out
- Page transitions: 200ms fade
- Charts: 600ms animate-in on load
- No gratuitous animations — this is professional software

### Visual Assets
- Icons: Lucide Icons (consistent 1.5px stroke)
- Charts: Chart.js 4 with custom color palette
- No stock photos — pure UI

---

## 3. Layout & Structure

### Application Shell
```
┌─────────────────────────────────────────────────────────┐
│  HEADER: Company switcher │ Search │ Notifications │ 👤 │
├──────────┬──────────────────────────────────────────────┤
│          │                                              │
│ SIDEBAR  │           MAIN CONTENT AREA                  │
│          │                                              │
│  Logo    │  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐      │
│          │  │ KPI  │ │ KPI  │ │ KPI  │ │ KPI  │      │
│  Dashboard│  └──────┘ └──────┘ └──────┘ └──────┘      │
│  Invoices│                                              │
│  Bills   │  [Chart Area — Revenue vs Expenses]          │
│  Expenses│                                              │
│  Income  │  [Recent Transactions Table]                 │
│  Payments│                                              │
│  Accounts│                                              │
│  Contacts│                                              │
│  Reports │                                              │
│  ─────── │                                              │
│  Settings│                                              │
└──────────┴──────────────────────────────────────────────┘
```

### Page Types
1. **Dashboard** — KPI cards + charts + recent activity
2. **List Views** — sortable tables with filters, search, bulk actions
3. **Form Views** — clean forms with validation feedback
4. **Report Views** — print-ready financial statements
5. **Settings** — organized in sections

### Responsive Strategy
- Desktop (>1200px): Full sidebar + main content
- Tablet (768-1200px): Collapsible sidebar
- Mobile (<768px): Bottom nav + hamburger menu

---

## 4. Features & Interactions

### 4.1 Multi-Company Support
- Switch between NURA and Daily Vanilla from header
- Each company has isolated data (accounts, transactions, reports)
- Default company remembers last selection

### 4.2 Dashboard
- **KPI Cards** (4 cards top row):
  1. Total Revenue (this month) — green with ↑ trend
  2. Total Expenses (this month) — red with ↑ trend
  3. Net Profit — blue (Revenue - Expenses)
  4. Outstanding Invoices — gold/amber
- **Revenue vs Expense Chart** — bar chart, last 6 months, monthly breakdown
- **Cash Flow Chart** — line chart, income vs spending trend
- **Recent Transactions** — last 10 journal entries with account, amount, date
- All charts animate on load with 600ms ease

### 4.3 Chart of Accounts
- Hierarchical account tree (2 levels: Group → Account)
- Account types: Asset, Liability, Equity, Revenue, Expense
- Each account has: Code, Name, Type, Parent, Description, Tax Applicable
- CRUD operations with confirmation dialogs
- Balance display per account (computed from journal entries)
- Search and filter by type

### 4.4 Journal Entries
- Double-entry: every entry has at least 2 lines (debit + credit)
- Auto-balancing: balance must equal 0 to save
- Reference number auto-generated: JE-2026-0001
- Fields: Date, Reference, Description, Lines (Account + Debit/Credit + Memo)
- Status: Draft → Posted (locked from editing)
- Can reverse/adjust entries

### 4.5 Invoices (Sales Invoices)
- Customer selection from contacts
- Auto line items from products/services (future)
- Manual line items: Description, Account, Quantity, Unit Price, Tax, Amount
- Invoice number: INV-YYYY-NNNN format
- Status flow: Draft → Sent → Paid (or Partially Paid) → Overdue
- Due date tracking with color coding (green=safe, amber=soon, red=overdue)
- Print-friendly invoice template
- Mark as paid → creates Payment automatically

### 4.6 Bills (Vendor Invoices)
- Vendor selection from contacts
- Same line item structure as invoices
- Status: Draft → Received → Paid (or Partially Paid)
- Bill number: BILL-YYYY-NNNN format

### 4.7 Expenses
- Single-entry expense tracking (unlike journal entries)
- Fields: Date, Description, Amount, Category (from Expense accounts), Vendor, Reference, Receipt upload
- Category auto-links to Chart of Accounts (Expense type)
- Status: Pending → Approved → Paid
- Bulk approve feature

### 4.8 Income
- Single-entry income tracking
- Fields: Date, Description, Amount, Category (from Revenue accounts), Customer, Reference
- Status: Pending → Confirmed
- Links to invoice if applicable

### 4.9 Payments
- Record payments received (from Invoice) or payments made (to Bill)
- Auto-reconciliation: payment reduces invoice/bill balance
- Multi-currency: store original amount + converted amount
- Payment methods: Bank Transfer, Cash, Check, Other
- Partial payment tracking

### 4.10 Contacts (Customers & Vendors)
- Type: Customer, Vendor, or Both
- Fields: Name, Company, Email, Phone, Address, Tax ID, Notes
- Balance summary: total receivable (for customers) or payable (for vendors)
- Quick filter tabs: All | Customers | Vendors

### 4.11 Reports

**Balance Sheet**
- Assets = Liabilities + Equity
- Assets breakdown (current vs non-current)
- Liabilities breakdown
- Equity section
- Date range selector

**Profit & Loss (Income Statement)**
- Revenue section with breakdown
- Expense section with breakdown by category
- Gross Profit = Revenue - COGS
- Net Profit = Revenue - All Expenses
- Comparison with previous period

**Cash Flow Statement**
- Operating Activities (indirect method)
- Investing Activities
- Financing Activities
- Net Cash Change
- Beginning/Ending Cash

**Trial Balance**
- All accounts with debit/credit columns
- Total debit must equal total credit
- Date range selector

---

## 5. Component Inventory

### Sidebar Navigation
- States: expanded (240px), collapsed (64px icons only)
- Active state: gold left border + gold text + light gold background
- Hover: subtle background change
- Company logo at top

### KPI Card
- States: default, loading (skeleton), positive trend (green arrow), negative trend (red arrow)
- Shows: metric name, value (large, monospace font), trend percentage, period label

### Data Table
- Sortable columns (click header to sort)
- Row hover: light highlight
- Selected row: gold left border
- Bulk select checkbox
- Pagination: 25/50/100 per page
- Empty state: illustrated message

### Form Input
- States: default, focus (gold border), error (red border + message), disabled (grayed)
- Label above input
- Helper text below
- Required indicator: gold asterisk

### Button
- Primary: dark fill (#2C2C2C), white text, hover: slightly lighter
- Secondary: border only, dark text, hover: light fill
- Danger: red fill, white text
- Sizes: sm (32px), md (40px), lg (48px)
- Loading state: spinner replaces text

### Status Badge
- Draft: gray background, dark text
- Sent / Received: blue background
- Paid / Confirmed: green background
- Overdue: red background
- Pending: amber background

### Modal / Dialog
- Centered overlay (dark semi-transparent backdrop)
- Slide-up animation (200ms)
- Close: X button or click outside
- Action buttons: Cancel (secondary) + Confirm (primary)

### Chart
- Consistent color palette matching brand
- Tooltip on hover with exact values
- Legend below chart
- Responsive sizing
- Loading state: skeleton

---

## 6. Technical Approach

### Stack
- **Backend**: Django 5 (LTS) — Python 3.11+
- **Database**: PostgreSQL 15+ (1TB storage hosting)
- **Frontend**: Django Templates + Vanilla JavaScript (no React/Vue — keeps it simple and fast)
- **Charts**: Chart.js 4
- **Icons**: Lucide Icons
- **Fonts**: Sora + Inter (Google Fonts)
- **Deployment**: cPanel / VPS with Gunicorn + Nginx

### Architecture
```
akuntingku/
├── manage.py
├── requirements.txt
├── README.md
├── akuntingku/
│   ├── __init__.py
│   ├── settings.py          # Django settings
│   ├── urls.py              # Root URL config
│   ├── wsgi.py
│   └── asgi.py
└── core/
    ├── __init__.py
    ├── models.py            # All accounting models
    ├── views.py             # All view functions
    ├── urls.py               # App URL routing
    ├── admin.py              # Admin interface
    ├── context_processors.py # Global template context
    ├── forms.py              # Django forms
    ├── utils.py              # Accounting calculation helpers
    ├── migrations/           # Database migrations
    ├── templates/core/      # HTML templates
    │   ├── base.html
    │   ├── dashboard.html
    │   ├── accounts/
    │   ├── invoices/
    │   ├── bills/
    │   ├── expenses/
    │   ├── income/
    │   ├── payments/
    │   ├── contacts/
    │   ├── reports/
    │   └── auth/
    └── static/css/
        └── main.css
    └── static/js/
        └── app.js
```

### Database Schema

**Company** — isolated data per business
- id, name, tagline, address, phone, email, tax_id, logo, created_at

**Account** — chart of accounts tree
- id, company, code, name, account_type (ENUM), parent (FK), description, is_active, created_at

**JournalEntry** — double-entry transactions
- id, company, date, reference, description, status (DRAFT/POSTED), created_by, created_at

**JournalLine** — lines within a journal entry
- id, journal_entry (FK), account (FK), debit, credit, memo

**Contact** — customers and vendors
- id, company, type (CUSTOMER/VENDOR/BOTH), name, company_name, email, phone, address, tax_id, notes

**Invoice** — sales invoices
- id, company, number, contact (FK), date, due_date, status, subtotal, tax_amount, total, notes, created_at

**InvoiceLine**
- id, invoice (FK), description, account (FK), quantity, unit_price, tax_rate, amount

**Bill** — vendor invoices
- id, company, number, contact (FK), date, due_date, status, subtotal, tax_amount, total, notes

**BillLine**
- id, bill (FK), description, account (FK), quantity, unit_price, tax_rate, amount

**Expense** — single-entry expenses
- id, company, date, description, amount, account (FK), contact (FK), reference, status, receipt, created_at

**Income** — single-entry income
- id, company, date, description, amount, account (FK), contact (FK), reference, status, invoice (FK), created_at

**Payment** — money in/out
- id, company, date, amount, payment_type (RECEIVED/MADE), contact (FK), invoice (FK), bill (FK), payment_method, reference, notes

**Tax** — tax configurations
- id, company, name, rate, applicable_account (FK)

**Currency** — multi-currency support
- id, code, name, symbol, exchange_rate, is_base

### Accounting Logic
- Every journal entry must balance: SUM(debits) = SUM(credits)
- Invoice: creates journal entry with Debit (Accounts Receivable) + Credit (Revenue)
- Bill: creates journal entry with Debit (Expense/Asset) + Credit (Accounts Payable)
- Payment received: Debit (Bank/Cash) + Credit (Accounts Receivable)
- Balance Sheet equation: Assets = Liabilities + Equity always holds
- All amounts stored as Decimal (2 decimal places)

### Security
- User authentication with Django's auth system
- Company-based data isolation (users only see their company's data)
- CSRF protection on all forms
- Input validation server-side
- SQL injection protection via ORM
- XSS protection via Django templates

### Deployment
1. Create PostgreSQL database on hosting
2. Upload project files via cPanel File Manager or FTP
3. Create virtual environment: `python -m venv venv`
4. Install: `pip install -r requirements.txt`
5. Set environment variables (SECRET_KEY, DB credentials)
6. Run migrations: `python manage.py migrate`
7. Create superuser: `python manage.py createsuperuser`
8. Configure Gunicorn + Nginx (or use cPanel Python app)

---

## 7. Future Considerations (Out of Scope for v1)
- Multi-currency invoices and exchange rate management
- Product/Service catalog
- Recurring transactions (auto-post monthly rent, etc.)
- Bank feed auto-import (Plaid/Stripe integration)
- Mobile app
- API for third-party integrations
