"""
Management command: python manage.py seed_accounts <company_id>
Seeds the chart of accounts for a newly created company.
"""
from django.core.management.base import BaseCommand, CommandError
from core.models import Company, Account


ACCOUNTS = [
    # ── ASSETS ──────────────────────────────────────────────────
    {"code": "1100", "name": "Cash", "type": Account.AccountType.ASSET, "children": [
        {"code": "1110", "name": "Cash on Hand", "type": Account.AccountType.ASSET},
        {"code": "1120", "name": "Bank BCA", "type": Account.AccountType.ASSET},
        {"code": "1121", "name": "Bank Mandiri", "type": Account.AccountType.ASSET},
        {"code": "1122", "name": "Bank BRI", "type": Account.AccountType.ASSET},
        {"code": "1129", "name": "Other Bank Accounts", "type": Account.AccountType.ASSET},
    ]},
    {"code": "1200", "name": "Accounts Receivable", "type": Account.AccountType.ASSET, "children": [
        {"code": "1210", "name": "Customers", "type": Account.AccountType.ASSET},
    ]},
    {"code": "1300", "name": "Inventory / Stock", "type": Account.AccountType.ASSET, "children": [
        {"code": "1310", "name": "Finished Goods", "type": Account.AccountType.ASSET},
        {"code": "1320", "name": "Raw Materials", "type": Account.AccountType.ASSET},
    ]},
    {"code": "1400", "name": "Prepaid Expenses", "type": Account.AccountType.ASSET, "children": [
        {"code": "1410", "name": "Prepaid Rent", "type": Account.AccountType.ASSET},
        {"code": "1420", "name": "Prepaid Insurance", "type": Account.AccountType.ASSET},
    ]},
    {"code": "1500", "name": "Fixed Assets", "type": Account.AccountType.ASSET, "children": [
        {"code": "1510", "name": "Office Equipment", "type": Account.AccountType.ASSET},
        {"code": "1520", "name": "Furniture & Fixtures", "type": Account.AccountType.ASSET},
        {"code": "1530", "name": "Vehicles", "type": Account.AccountType.ASSET},
        {"code": "1540", "name": "Accumulated Depreciation", "type": Account.AccountType.ASSET},  # contra
    ]},

    # ── LIABILITIES ─────────────────────────────────────────────
    {"code": "2100", "name": "Accounts Payable", "type": Account.AccountType.LIABILITY, "children": [
        {"code": "2110", "name": "Suppliers / Vendors", "type": Account.AccountType.LIABILITY},
    ]},
    {"code": "2200", "name": "Taxes Payable", "type": Account.AccountType.LIABILITY, "children": [
        {"code": "2210", "name": "PPN Output Tax Payable", "type": Account.AccountType.LIABILITY},
        {"code": "2220", "name": "Income Tax Payable", "type": Account.AccountType.LIABILITY},
    ]},
    {"code": "2300", "name": "Loans Payable", "type": Account.AccountType.LIABILITY, "children": [
        {"code": "2310", "name": "Bank Loans", "type": Account.AccountType.LIABILITY},
    ]},

    # ── EQUITY ───────────────────────────────────────────────────
    {"code": "3100", "name": "Owner Capital", "type": Account.AccountType.EQUITY, "children": [
        {"code": "3110", "name": "Owner Equity", "type": Account.AccountType.EQUITY},
        {"code": "3120", "name": "Owner Drawings", "type": Account.AccountType.EQUITY},  # contra
    ]},
    {"code": "3200", "name": "Retained Earnings", "type": Account.AccountType.EQUITY, "children": [
        {"code": "3210", "name": "Current Year Earnings", "type": Account.AccountType.EQUITY},
        {"code": "3220", "name": "Prior Year Earnings", "type": Account.AccountType.EQUITY},
    ]},

    # ── REVENUE ──────────────────────────────────────────────────
    {"code": "4100", "name": "Sales Revenue", "type": Account.AccountType.REVENUE, "children": [
        {"code": "4110", "name": "Product Sales", "type": Account.AccountType.REVENUE},
        {"code": "4120", "name": "Service Revenue", "type": Account.AccountType.REVENUE},
        {"code": "4130", "name": "Export Revenue", "type": Account.AccountType.REVENUE},
    ]},
    {"code": "4200", "name": "Other Income", "type": Account.AccountType.REVENUE, "children": [
        {"code": "4210", "name": "Interest Income", "type": Account.AccountType.REVENUE},
        {"code": "4220", "name": "Miscellaneous Income", "type": Account.AccountType.REVENUE},
    ]},

    # ── EXPENSES ─────────────────────────────────────────────────
    {"code": "5100", "name": "Cost of Goods Sold", "type": Account.AccountType.EXPENSE, "children": [
        {"code": "5110", "name": "Direct Material Costs", "type": Account.AccountType.EXPENSE},
        {"code": "5120", "name": "Direct Labor Costs", "type": Account.AccountType.EXPENSE},
        {"code": "5130", "name": "Manufacturing Overhead", "type": Account.AccountType.EXPENSE},
    ]},
    {"code": "5200", "name": "Operating Expenses", "type": Account.AccountType.EXPENSE, "children": [
        {"code": "5210", "name": "Rent Expense", "type": Account.AccountType.EXPENSE},
        {"code": "5220", "name": "Utilities Expense", "type": Account.AccountType.EXPENSE},
        {"code": "5230", "name": "Office Supplies", "type": Account.AccountType.EXPENSE},
        {"code": "5240", "name": "Communication Expense", "type": Account.AccountType.EXPENSE},
    ]},
    {"code": "5300", "name": "Payroll Expenses", "type": Account.AccountType.EXPENSE, "children": [
        {"code": "5310", "name": "Salaries & Wages", "type": Account.AccountType.EXPENSE},
        {"code": "5320", "name": "Employee Benefits", "type": Account.AccountType.EXPENSE},
        {"code": "5330", "name": "BPJS & Taxes", "type": Account.AccountType.EXPENSE},
    ]},
    {"code": "5400", "name": "Marketing Expenses", "type": Account.AccountType.EXPENSE, "children": [
        {"code": "5410", "name": "Advertising", "type": Account.AccountType.EXPENSE},
        {"code": "5420", "name": "Promotions & Events", "type": Account.AccountType.EXPENSE},
        {"code": "5430", "name": "Platform Fees (Shopee/TikTok)", "type": Account.AccountType.EXPENSE},
    ]},
    {"code": "5500", "name": "Professional Fees", "type": Account.AccountType.EXPENSE, "children": [
        {"code": "5510", "name": "Accounting Fees", "type": Account.AccountType.EXPENSE},
        {"code": "5520", "name": "Legal Fees", "type": Account.AccountType.EXPENSE},
        {"code": "5530", "name": "Consulting Fees", "type": Account.AccountType.EXPENSE},
    ]},
    {"code": "5600", "name": "Transportation", "type": Account.AccountType.EXPENSE, "children": [
        {"code": "5610", "name": "Shipping & Delivery", "type": Account.AccountType.EXPENSE},
        {"code": "5620", "name": "Fuel & Vehicle", "type": Account.AccountType.EXPENSE},
    ]},
    {"code": "5700", "name": "Depreciation & Amortization", "type": Account.AccountType.EXPENSE, "children": [
        {"code": "5710", "name": "Depreciation Expense", "type": Account.AccountType.EXPENSE},
    ]},
    {"code": "5800", "name": "Other Expenses", "type": Account.AccountType.EXPENSE, "children": [
        {"code": "5810", "name": "Bank Charges", "type": Account.AccountType.EXPENSE},
        {"code": "5820", "name": "Insurance Expense", "type": Account.AccountType.EXPENSE},
        {"code": "5890", "name": "Miscellaneous Expenses", "type": Account.AccountType.EXPENSE},
    ]},
]


class Command(BaseCommand):
    help = "Seed chart of accounts for a company"

    def add_arguments(self, parser):
        parser.add_argument("company_id", type=str, help="Company UUID")

    def handle(self, *args, **options):
        try:
            company = Company.objects.get(id=options["company_id"])
        except Company.DoesNotExist:
            raise CommandError(f"Company with ID '{options['company_id']}' not found.")

        created = 0
        for group_data in ACCOUNTS:
            parent = Account.objects.create(
                company=company,
                code=group_data["code"],
                name=group_data["name"],
                account_type=group_data["type"],
                description=f"Parent account — {group_data['name']}",
            )
            created += 1

            for child_data in group_data.get("children", []):
                Account.objects.create(
                    company=company,
                    code=child_data["code"],
                    name=child_data["name"],
                    account_type=child_data["type"],
                    parent=parent,
                )
                created += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"✓ Created {created} accounts for '{company.name}'. "
                f"Run 'python manage.py migrate' if not already done."
            )
        )
