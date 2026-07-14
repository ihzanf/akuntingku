"""
Akuntingku Accounting Utilities
Helpers for financial calculations and report generation.
"""
from decimal import Decimal
from django.db.models import Sum, Q
from datetime import date, timedelta
from calendar import monthrange


def format_currency(amount, symbol="Rp ", decimal_places=0):
    """Format a Decimal as currency string"""
    if amount is None:
        return f"{symbol}0"
    if decimal_places == 0:
        return f"{symbol}{int(amount):,}".replace(",", ".")
    return f"{symbol}{amount:,.{decimal_places}f}"


def get_month_range(year, month):
    """Return (first_day, last_day) of a given month"""
    first_day = date(year, month, 1)
    last_day = date(year, month, monthrange(year, month)[1])
    return first_day, last_day


def get_quarter_range(year, quarter):
    """Return (first_day, last_day) of a quarter"""
    if quarter == 1:
        return date(year, 1, 1), date(year, 3, 31)
    elif quarter == 2:
        return date(year, 4, 1), date(year, 6, 30)
    elif quarter == 3:
        return date(year, 7, 1), date(year, 9, 30)
    else:
        return date(year, 10, 1), date(year, 12, 31)


def generate_monthly_series(months=6, end_date=None):
    """Generate a list of (year, month) tuples going back N months"""
    if end_date is None:
        end_date = date.today()
    result = []
    for i in range(months - 1, -1, -1):
        d = date(end_date.year, end_date.month, 1)
        # Go back i months
        year = d.year
        month = d.month
        for _ in range(i):
            month -= 1
            if month < 1:
                month = 12
                year -= 1
        result.append((year, month))
    return result


# ──────────────────────────────────────────────────────────────
# Report: Balance Sheet
# ──────────────────────────────────────────────────────────────

def get_balance_sheet(company, as_of_date=None):
    """Return balance sheet data as of a given date"""
    from core.models import JournalEntry, Account

    if as_of_date is None:
        as_of_date = date.today()

    # Only posted entries up to as_of_date
    entries = JournalEntry.objects.filter(
        company=company,
        status="POSTED",
        date__lte=as_of_date
    )

    accounts = Account.objects.filter(company=company, is_active=True)

    assets = []
    liabilities = []
    equity = []

    asset_total = Decimal("0.00")
    liability_total = Decimal("0.00")
    equity_total = Decimal("0.00")

    for account in accounts:
        balance = get_account_balance(account, entries)
        if balance == 0:
            continue
        if account.account_type == Account.AccountType.ASSET:
            assets.append({"account": account, "balance": balance})
            asset_total += balance
        elif account.account_type == Account.AccountType.LIABILITY:
            liabilities.append({"account": account, "balance": balance})
            liability_total += balance
        elif account.account_type == Account.AccountType.EQUITY:
            equity.append({"account": account, "balance": balance})
            equity_total += balance

    # Calculate net income (Revenue - Expense) for the period
    revenue_total = Decimal("0.00")
    expense_total = Decimal("0.00")
    for account in accounts.filter(account_type=Account.AccountType.REVENUE):
        revenue_total += get_account_balance(account, entries)
    for account in accounts.filter(account_type=Account.AccountType.EXPENSE):
        expense_total += get_account_balance(account, entries)

    net_income = revenue_total - expense_total

    return {
        "as_of_date": as_of_date,
        "assets": assets,
        "asset_total": asset_total,
        "liabilities": liabilities,
        "liability_total": liability_total,
        "equity": equity,
        "equity_total": equity_total,
        "net_income": net_income,
        "total_liability_equity": liability_total + equity_total + net_income,
    }


def get_account_balance(account, entries_qs):
    """Calculate account balance from a filtered queryset of journal entries"""
    result = account.journal_lines.filter(
        journal_entry__in=entries_qs
    ).aggregate(total_debit=Sum("debit"), total_credit=Sum("credit"))

    debit = result["total_debit"] or Decimal("0.00")
    credit = result["total_credit"] or Decimal("0.00")

    if account.account_type in (account.AccountType.ASSET, account.AccountType.EXPENSE):
        return debit - credit
    return credit - debit


# ──────────────────────────────────────────────────────────────
# Report: Profit & Loss
# ──────────────────────────────────────────────────────────────

def get_profit_and_loss(company, start_date, end_date):
    """Return P&L data for a date range"""
    from core.models import JournalEntry, Account

    entries = JournalEntry.objects.filter(
        company=company,
        status="POSTED",
        date__gte=start_date,
        date__lte=end_date
    )

    accounts = Account.objects.filter(company=company, is_active=True)

    revenue_lines = []
    expense_lines = []
    revenue_total = Decimal("0.00")
    expense_total = Decimal("0.00")

    for account in accounts.filter(account_type=Account.AccountType.REVENUE):
        balance = get_account_balance(account, entries)
        if balance != 0:
            revenue_lines.append({"account": account, "amount": balance})
            revenue_total += balance

    for account in accounts.filter(account_type=Account.AccountType.EXPENSE):
        balance = get_account_balance(account, entries)
        if balance != 0:
            expense_lines.append({"account": account, "amount": balance})
            expense_total += balance

    return {
        "start_date": start_date,
        "end_date": end_date,
        "revenue_lines": revenue_lines,
        "revenue_total": revenue_total,
        "expense_lines": expense_lines,
        "expense_total": expense_total,
        "net_profit": revenue_total - expense_total,
    }


# ──────────────────────────────────────────────────────────────
# Report: Cash Flow (simplified indirect method)
# ──────────────────────────────────────────────────────────────

def get_cash_flow(company, start_date, end_date):
    """Return cash flow statement"""
    from core.models import JournalEntry, Account

    entries = JournalEntry.objects.filter(
        company=company,
        status="POSTED",
        date__gte=start_date,
        date__lte=end_date
    )

    # Find cash/bank accounts (user-configurable or default)
    cash_accounts = Account.objects.filter(
        company=company,
        is_active=True,
        account_type=Account.AccountType.ASSET
    )

    beginning_cash = Decimal("0.00")
    ending_cash = Decimal("0.00")

    # Cash flow from operating activities
    operating_inflow = Decimal("0.00")
    operating_outflow = Decimal("0.00")

    revenue_accounts = Account.objects.filter(
        company=company, account_type=Account.AccountType.REVENUE
    )
    expense_accounts = Account.objects.filter(
        company=company, account_type=Account.AccountType.EXPENSE
    )

    for acc in revenue_accounts:
        beginning_cash += get_account_balance(acc, JournalEntry.objects.filter(
            company=company, status="POSTED", date__lt=start_date
        ))

    for acc in cash_accounts:
        beginning_cash += get_account_balance(acc, JournalEntry.objects.filter(
            company=company, status="POSTED", date__lt=start_date
        ))
        ending_cash += get_account_balance(acc, entries)

    return {
        "start_date": start_date,
        "end_date": end_date,
        "beginning_cash": beginning_cash,
        "operating_inflow": operating_inflow,
        "operating_outflow": operating_outflow,
        "ending_cash": ending_cash,
    }


# ──────────────────────────────────────────────────────────────
# Report: Trial Balance
# ──────────────────────────────────────────────────────────────

def get_trial_balance(company, as_of_date=None):
    """Return trial balance as of a date"""
    from core.models import JournalEntry, Account

    if as_of_date is None:
        as_of_date = date.today()

    entries = JournalEntry.objects.filter(
        company=company,
        status="POSTED",
        date__lte=as_of_date
    )

    accounts = Account.objects.filter(company=company, is_active=True)
    lines = []

    total_debit = Decimal("0.00")
    total_credit = Decimal("0.00")

    for account in accounts:
        result = account.journal_lines.filter(
            journal_entry__in=entries
        ).aggregate(total_debit=Sum("debit"), total_credit=Sum("credit"))

        debit = result["total_debit"] or Decimal("0.00")
        credit = result["total_credit"] or Decimal("0.00")

        if debit == 0 and credit == 0:
            continue

        lines.append({
            "account": account,
            "debit": debit,
            "credit": credit,
        })

        total_debit += debit
        total_credit += credit

    return {
        "as_of_date": as_of_date,
        "lines": lines,
        "total_debit": total_debit,
        "total_credit": total_credit,
        "is_balanced": total_debit == total_credit,
    }


# ──────────────────────────────────────────────────────────────
# Dashboard KPI helpers
# ──────────────────────────────────────────────────────────────

def get_dashboard_kpis(company):
    """Return dashboard KPI metrics"""
    from core.models import Invoice, Bill, Expense, Income, JournalEntry
    from core.utils import generate_monthly_series
    from django.db.models import Sum

    today = date.today()
    first_of_month = date(today.year, today.month, 1)

    # Revenue this month
    revenue = Income.objects.filter(
        company=company,
        status="CONFIRMED",
        date__gte=first_of_month
    ).aggregate(total=Sum("amount"))["total"] or Decimal("0.00")

    # Also check journal entries for revenue accounts
    from core.models import Account
    revenue_accts = Account.objects.filter(
        company=company, account_type=Account.AccountType.REVENUE
    )
    je_revenue = Decimal("0.00")
    for acc in revenue_accts:
        je_revenue += get_account_balance(
            acc,
            JournalEntry.objects.filter(
                company=company, status="POSTED", date__gte=first_of_month
            )
        )

    total_revenue = revenue + je_revenue

    # Expenses this month
    expense_accts = Account.objects.filter(
        company=company, account_type=Account.AccountType.EXPENSE
    )
    expenses = Expense.objects.filter(
        company=company, status="PAID", date__gte=first_of_month
    ).aggregate(total=Sum("amount"))["total"] or Decimal("0.00")

    je_expenses = Decimal("0.00")
    for acc in expense_accts:
        je_expenses += get_account_balance(
            acc,
            JournalEntry.objects.filter(
                company=company, status="POSTED", date__gte=first_of_month
            )
        )

    total_expenses = expenses + je_expenses

    # Outstanding invoices
    outstanding = Invoice.objects.filter(
        company=company,
        status__in=["SENT", "PARTIAL", "OVERDUE"]
    ).aggregate(total=Sum("total"))["total"] or Decimal("0.00")

    # Outstanding bills
    bills_payable = Bill.objects.filter(
        company=company,
        status__in=["RECEIVED", "PARTIAL"]
    ).aggregate(total=Sum("total"))["total"] or Decimal("0.00")

    # Monthly revenue/expense for chart
    monthly_data = []
    for year, month in generate_monthly_series(6, today):
        first, last = get_month_range(year, month)
        month_entries = JournalEntry.objects.filter(
            company=company, status="POSTED", date__gte=first, date__lte=last
        )

        m_revenue = Decimal("0.00")
        for acc in revenue_accts:
            m_revenue += get_account_balance(acc, month_entries)

        m_expense = Decimal("0.00")
        for acc in expense_accts:
            m_expense += get_account_balance(acc, month_entries)

        monthly_data.append({
            "year": year,
            "month": month,
            "label": first.strftime("%b %Y"),
            "revenue": max(Decimal("0.00"), m_revenue),
            "expense": max(Decimal("0.00"), m_expense),
            "profit": max(Decimal("0.00"), m_revenue - m_expense),
        })

    return {
        "revenue_this_month": total_revenue,
        "expenses_this_month": total_expenses,
        "net_profit": total_revenue - total_expenses,
        "outstanding_invoices": outstanding,
        "bills_payable": bills_payable,
        "monthly_data": monthly_data,
    }
