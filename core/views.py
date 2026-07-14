"""
Akuntingku Views — All application views
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_http_methods
from django.core.paginator import Paginator
from django.db.models import Sum, Q
from django.conf import settings
from django.template.loader import render_to_string
from django.utils import timezone
from datetime import date, timedelta
import json

from .models import (
    Company, Account, JournalEntry, JournalLine,
    Contact, Invoice, InvoiceLine, Bill, BillLine,
    Expense, Income, Payment, Tax, Currency
)
from .forms import (
    AccountForm, JournalEntryForm, JournalLineForm,
    ContactForm, InvoiceForm, InvoiceLineForm,
    BillForm, BillLineForm, ExpenseForm, IncomeForm,
    PaymentForm, TaxForm, CurrencyForm, CompanyForm
)
from .utils import (
    get_balance_sheet, get_profit_and_loss, get_cash_flow,
    get_trial_balance, get_dashboard_kpis, format_currency
)
from decimal import Decimal


# ════════════════════════════════════════════════════════════
# DECORATORS
# ════════════════════════════════════════════════════════════

def require_company(view_func):
    """Redirect to login if no company selected"""
    def wrapper(request, *args, **kwargs):
        if not getattr(request, "active_company", None):
            messages.warning(request, "Please select a company first.")
            return redirect("settings")
        return view_func(request, *args, **kwargs)
    return wrapper


# ════════════════════════════════════════════════════════════
# AUTH
# ════════════════════════════════════════════════════════════

def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            # Set default company
            company = Company.objects.first()
            if company:
                request.session["active_company_id"] = str(company.id)
            return redirect("dashboard")
        messages.error(request, "Invalid username or password.")
    return render(request, "core/auth/login.html")


def logout_view(request):
    logout(request)
    return redirect("login")


# ════════════════════════════════════════════════════════════
# DASHBOARD
# ════════════════════════════════════════════════════════════

@login_required
@require_company
def dashboard(request):
    company = request.active_company
    kpis = get_dashboard_kpis(company)
    recent_entries = JournalEntry.objects.filter(
        company=company, status="POSTED"
    ).order_by("-date", "-created_at")[:10]
    recent_invoices = Invoice.objects.filter(
        company=company
    ).order_by("-date")[:5]
    context = {
        "page_title": "Dashboard",
        "kpis": kpis,
        "recent_entries": recent_entries,
        "recent_invoices": recent_invoices,
        "currency_symbol": getattr(settings, "CURRENCY_SYMBOL", "Rp "),
        "monthly_data_json": json.dumps(kpis["monthly_data"]),
    }
    return render(request, "core/dashboard.html", context)


# ════════════════════════════════════════════════════════════
# ACCOUNTS
# ════════════════════════════════════════════════════════════

@login_required
@require_company
def account_list(request):
    company = request.active_company
    accounts = Account.objects.filter(company=company).select_related("parent").order_by("code")
    account_type = request.GET.get("type")
    if account_type:
        accounts = accounts.filter(account_type=account_type)
    context = {
        "page_title": "Chart of Accounts",
        "accounts": accounts,
        "account_types": Account.AccountType.choices,
        "selected_type": account_type,
    }
    return render(request, "core/accounts/list.html", context)


@login_required
@require_company
def account_create(request):
    company = request.active_company
    if request.method == "POST":
        form = AccountForm(request.POST)
        if form.is_valid():
            account = form.save(commit=False)
            account.company = company
            account.save()
            messages.success(request, f"Account '{account.name}' created.")
            return redirect("account_list")
    else:
        form = AccountForm()
    context = {
        "page_title": "New Account",
        "form": form,
        "action": "create",
    }
    return render(request, "core/accounts/form.html", context)


@login_required
@require_company
def account_edit(request, pk):
    company = request.active_company
    account = get_object_or_404(Account, pk=pk, company=company)
    if request.method == "POST":
        form = AccountForm(request.POST, instance=account)
        if form.is_valid():
            form.save()
            messages.success(request, "Account updated.")
            return redirect("account_list")
    else:
        form = AccountForm(instance=account)
    context = {
        "page_title": f"Edit — {account.name}",
        "form": form,
        "account": account,
        "action": "edit",
    }
    return render(request, "core/accounts/form.html", context)


@login_required
@require_company
@require_http_methods(["POST"])
def account_delete(request, pk):
    company = request.active_company
    account = get_object_or_404(Account, pk=pk, company=company)
    if account.journal_lines.exists():
        messages.error(request, "Cannot delete account with journal entries.")
    else:
        messages.success(request, f"Account '{account.name}' deleted.")
        account.delete()
    return redirect("account_list")


# ════════════════════════════════════════════════════════════
# JOURNAL ENTRIES
# ════════════════════════════════════════════════════════════

@login_required
@require_company
def journal_list(request):
    company = request.active_company
    entries = JournalEntry.objects.filter(company=company).order_by("-date", "-created_at")
    status = request.GET.get("status")
    if status:
        entries = entries.filter(status=status)
    paginator = Paginator(entries, 25)
    page = request.GET.get("page", 1)
    context = {
        "page_title": "Journal Entries",
        "entries": paginator.get_page(page),
        "selected_status": status,
    }
    return render(request, "core/journal/list.html", context)


@login_required
@require_company
def journal_create(request):
    company = request.active_company
    if request.method == "POST":
        form = JournalEntryForm(request.POST)
        if form.is_valid():
            entry = form.save(commit=False)
            entry.company = company
            entry.created_by = request.user
            entry.save()
            # Add lines
            accounts = request.POST.getlist("line_account")
            debits = request.POST.getlist("line_debit")
            credits = request.POST.getlist("line_credit")
            memos = request.POST.getlist("line_memo")
            for acc_id, dr, cr, memo in zip(accounts, debits, credits, memos):
                if acc_id:
                    JournalLine.objects.create(
                        journal_entry=entry,
                        account_id=acc_id,
                        debit=Decimal(dr or "0.00"),
                        credit=Decimal(cr or "0.00"),
                        memo=memo,
                    )
            if entry.status == "POSTED" and not entry.is_balanced():
                messages.error(request, "Journal entry must balance (debits = credits).")
            else:
                messages.success(request, "Journal entry created.")
            return redirect("journal_detail", entry.pk)
    else:
        form = JournalEntryForm()
    context = {
        "page_title": "New Journal Entry",
        "form": form,
        "accounts": Account.objects.filter(company=company, is_active=True).order_by("code"),
    }
    return render(request, "core/journal/form.html", context)


@login_required
@require_company
def journal_detail(request, pk):
    company = request.active_company
    entry = get_object_or_404(JournalEntry, pk=pk, company=company)
    context = {
        "page_title": f"Journal Entry — {entry.reference or entry.id}",
        "entry": entry,
    }
    return render(request, "core/journal/detail.html", context)


@login_required
@require_company
@require_http_methods(["POST"])
def journal_post(request, pk):
    company = request.active_company
    entry = get_object_or_404(JournalEntry, pk=pk, company=company)
    if entry.status == "POSTED":
        messages.warning(request, "Entry already posted.")
    elif not entry.is_balanced():
        messages.error(request, "Cannot post unbalanced entry. Debits must equal credits.")
    else:
        entry.status = "POSTED"
        entry.save()
        messages.success(request, "Journal entry posted.")
    return redirect("journal_detail", entry.pk)


@login_required
@require_company
@require_http_methods(["POST"])
def journal_reverse(request, pk):
    company = request.active_company
    entry = get_object_or_404(JournalEntry, pk=pk, company=company)
    if entry.status != "POSTED":
        messages.warning(request, "Only posted entries can be reversed.")
    else:
        # Create reversal entry
        reverse = JournalEntry.objects.create(
            company=company,
            date=date.today(),
            reference=entry.reference + "-R" if entry.reference else f"REV-{entry.id}",
            description=f"Reversal of: {entry.description}",
            status="POSTED",
            created_by=request.user,
        )
        for line in entry.lines.all():
            JournalLine.objects.create(
                journal_entry=reverse,
                account=line.account,
                debit=line.credit,
                credit=line.debit,
                memo=f"Reversal: {line.memo}",
            )
        entry.status = "DRAFT"
        entry.save()
        messages.success(request, f"Entry reversed. New entry: {reverse.reference}")
    return redirect("journal_detail", entry.pk)


# ════════════════════════════════════════════════════════════
# INVOICES
# ════════════════════════════════════════════════════════════

@login_required
@require_company
def invoice_list(request):
    company = request.active_company
    invoices = Invoice.objects.filter(company=company).select_related("contact").order_by("-date")
    status = request.GET.get("status")
    if status:
        invoices = invoices.filter(status=status)
    paginator = Paginator(invoices, 25)
    context = {
        "page_title": "Invoices",
        "invoices": paginator.get_page(request.GET.get("page", 1)),
        "selected_status": status,
    }
    return render(request, "core/invoices/list.html", context)


@login_required
@require_company
def invoice_create(request):
    company = request.active_company
    if request.method == "POST":
        form = InvoiceForm(request.POST)
        if form.is_valid():
            invoice = form.save(commit=False)
            invoice.company = company
            invoice.save()
            # Add lines
            descs = request.POST.getlist("line_description")
            accounts = request.POST.getlist("line_account")
            qtys = request.POST.getlist("line_qty")
            prices = request.POST.getlist("line_price")
            tax_ids = request.POST.getlist("line_tax")
            for desc, acc_id, qty, price, tax_id in zip(descs, accounts, qtys, prices, tax_ids):
                if desc and acc_id:
                    line = InvoiceLine(
                        invoice=invoice,
                        description=desc,
                        account_id=acc_id,
                        quantity=Decimal(qty or "1.00"),
                        unit_price=Decimal(price or "0.00"),
                    )
                    if tax_id:
                        line.tax_id = tax_id
                    line.save()
            invoice.subtotal = sum(l.quantity * l.unit_price for l in invoice.lines.all())
            invoice.tax_amount = sum(
                (l.quantity * l.unit_price) * (l.tax.rate / 100) if l.tax else Decimal("0.00")
                for l in invoice.lines.all()
            )
            invoice.total = invoice.subtotal + invoice.tax_amount
            invoice.save()
            messages.success(request, f"Invoice {invoice.number} created.")
            return redirect("invoice_list")
    else:
        form = InvoiceForm()
    context = {
        "page_title": "New Invoice",
        "form": form,
        "taxes": Tax.objects.filter(company=company, is_active=True),
    }
    return render(request, "core/invoices/form.html", context)


@login_required
@require_company
def invoice_detail(request, pk):
    company = request.active_company
    invoice = get_object_or_404(Invoice, pk=pk, company=company)
    context = {
        "page_title": f"Invoice {invoice.number}",
        "invoice": invoice,
    }
    return render(request, "core/invoices/detail.html", context)


@login_required
@require_company
def invoice_edit(request, pk):
    company = request.active_company
    invoice = get_object_or_404(Invoice, pk=pk, company=company)
    if invoice.status not in ["DRAFT"]:
        messages.error(request, "Only draft invoices can be edited.")
        return redirect("invoice_list")
    if request.method == "POST":
        form = InvoiceForm(request.POST, instance=invoice)
        if form.is_valid():
            form.save()
            messages.success(request, "Invoice updated.")
            return redirect("invoice_list")
    else:
        form = InvoiceForm(instance=invoice)
    context = {"page_title": f"Edit Invoice {invoice.number}", "form": form, "invoice": invoice}
    return render(request, "core/invoices/form.html", context)


@login_required
@require_company
@require_http_methods(["POST"])
def invoice_delete(request, pk):
    company = request.active_company
    invoice = get_object_or_404(Invoice, pk=pk, company=company)
    if invoice.status not in ["DRAFT"]:
        messages.error(request, "Only draft invoices can be deleted.")
    else:
        invoice.delete()
        messages.success(request, "Invoice deleted.")
    return redirect("invoice_list")


@login_required
@require_company
@require_http_methods(["POST"])
def invoice_send(request, pk):
    company = request.active_company
    invoice = get_object_or_404(Invoice, pk=pk, company=company)
    invoice.status = "SENT"
    invoice.save()
    messages.success(request, f"Invoice {invoice.number} marked as sent.")
    return redirect("invoice_detail", invoice.pk)


@login_required
@require_company
@require_http_methods(["POST"])
def invoice_mark_paid(request, pk):
    company = request.active_company
    invoice = get_object_or_404(Invoice, pk=pk, company=company)
    invoice.status = "PAID"
    invoice.save()
    messages.success(request, f"Invoice {invoice.number} marked as paid.")
    return redirect("invoice_detail", invoice.pk)


# ════════════════════════════════════════════════════════════
# BILLS
# ════════════════════════════════════════════════════════════

@login_required
@require_company
def bill_list(request):
    company = request.active_company
    bills = Bill.objects.filter(company=company).select_related("contact").order_by("-date")
    status = request.GET.get("status")
    if status:
        bills = bills.filter(status=status)
    context = {
        "page_title": "Bills",
        "bills": Paginator(bills, 25).get_page(request.GET.get("page", 1)),
        "selected_status": status,
    }
    return render(request, "core/bills/list.html", context)


@login_required
@require_company
def bill_create(request):
    company = request.active_company
    if request.method == "POST":
        form = BillForm(request.POST)
        if form.is_valid():
            bill = form.save(commit=False)
            bill.company = company
            bill.save()
            descs = request.POST.getlist("line_description")
            accounts = request.POST.getlist("line_account")
            qtys = request.POST.getlist("line_qty")
            prices = request.POST.getlist("line_price")
            for desc, acc_id, qty, price in zip(descs, accounts, qtys, prices):
                if desc and acc_id:
                    BillLine.objects.create(
                        bill=bill,
                        description=desc,
                        account_id=acc_id,
                        quantity=Decimal(qty or "1.00"),
                        unit_price=Decimal(price or "0.00"),
                    )
            bill.subtotal = sum(l.amount for l in bill.lines.all())
            bill.total = bill.subtotal + bill.tax_amount
            bill.save()
            messages.success(request, f"Bill {bill.number} created.")
            return redirect("bill_list")
    else:
        form = BillForm()
    context = {
        "page_title": "New Bill",
        "form": form,
        "taxes": Tax.objects.filter(company=company, is_active=True),
    }
    return render(request, "core/bills/form.html", context)


@login_required
@require_company
def bill_detail(request, pk):
    company = request.active_company
    bill = get_object_or_404(Bill, pk=pk, company=company)
    context = {"page_title": f"Bill {bill.number}", "bill": bill}
    return render(request, "core/bills/detail.html", context)


@login_required
@require_company
def bill_edit(request, pk):
    company = request.active_company
    bill = get_object_or_404(Bill, pk=pk, company=company)
    if bill.status != "DRAFT":
        messages.error(request, "Only draft bills can be edited.")
        return redirect("bill_list")
    if request.method == "POST":
        form = BillForm(request.POST, instance=bill)
        if form.is_valid():
            form.save()
            messages.success(request, "Bill updated.")
            return redirect("bill_list")
    else:
        form = BillForm(instance=bill)
    context = {"page_title": f"Edit Bill {bill.number}", "form": form, "bill": bill}
    return render(request, "core/bills/form.html", context)


@login_required
@require_company
@require_http_methods(["POST"])
def bill_delete(request, pk):
    company = request.active_company
    bill = get_object_or_404(Bill, pk=pk, company=company)
    if bill.status != "DRAFT":
        messages.error(request, "Only draft bills can be deleted.")
    else:
        bill.delete()
        messages.success(request, "Bill deleted.")
    return redirect("bill_list")


@login_required
@require_company
@require_http_methods(["POST"])
def bill_mark_paid(request, pk):
    company = request.active_company
    bill = get_object_or_404(Bill, pk=pk, company=company)
    bill.status = "PAID"
    bill.save()
    messages.success(request, f"Bill {bill.number} marked as paid.")
    return redirect("bill_detail", bill.pk)


# ════════════════════════════════════════════════════════════
# EXPENSES
# ════════════════════════════════════════════════════════════

@login_required
@require_company
def expense_list(request):
    company = request.active_company
    expenses = Expense.objects.filter(company=company).select_related("account", "contact").order_by("-date")
    status = request.GET.get("status")
    if status:
        expenses = expenses.filter(status=status)
    context = {
        "page_title": "Expenses",
        "expenses": Paginator(expenses, 25).get_page(request.GET.get("page", 1)),
        "selected_status": status,
    }
    return render(request, "core/expenses/list.html", context)


@login_required
@require_company
def expense_create(request):
    company = request.active_company
    if request.method == "POST":
        form = ExpenseForm(request.POST, request.FILES)
        if form.is_valid():
            expense = form.save(commit=False)
            expense.company = company
            expense.save()
            messages.success(request, "Expense recorded.")
            return redirect("expense_list")
    else:
        form = ExpenseForm()
    context = {"page_title": "New Expense", "form": form}
    return render(request, "core/expenses/form.html", context)


@login_required
@require_company
def expense_edit(request, pk):
    company = request.active_company
    expense = get_object_or_404(Expense, pk=pk, company=company)
    if request.method == "POST":
        form = ExpenseForm(request.POST, request.FILES, instance=expense)
        if form.is_valid():
            form.save()
            messages.success(request, "Expense updated.")
            return redirect("expense_list")
    else:
        form = ExpenseForm(instance=expense)
    context = {"page_title": "Edit Expense", "form": form, "expense": expense}
    return render(request, "core/expenses/form.html", context)


@login_required
@require_company
@require_http_methods(["POST"])
def expense_delete(request, pk):
    company = request.active_company
    expense = get_object_or_404(Expense, pk=pk, company=company)
    expense.delete()
    messages.success(request, "Expense deleted.")
    return redirect("expense_list")


@login_required
@require_company
@require_http_methods(["POST"])
def expense_approve(request, pk):
    company = request.active_company
    expense = get_object_or_404(Expense, pk=pk, company=company)
    expense.status = "APPROVED"
    expense.save()
    messages.success(request, "Expense approved.")
    return redirect("expense_list")


# ════════════════════════════════════════════════════════════
# INCOME
# ════════════════════════════════════════════════════════════

@login_required
@require_company
def income_list(request):
    company = request.active_company
    incomes = Income.objects.filter(company=company).select_related("account", "contact").order_by("-date")
    status = request.GET.get("status")
    if status:
        incomes = incomes.filter(status=status)
    context = {
        "page_title": "Income",
        "incomes": Paginator(incomes, 25).get_page(request.GET.get("page", 1)),
        "selected_status": status,
    }
    return render(request, "core/income/list.html", context)


@login_required
@require_company
def income_create(request):
    company = request.active_company
    if request.method == "POST":
        form = IncomeForm(request.POST)
        if form.is_valid():
            income = form.save(commit=False)
            income.company = company
            income.save()
            messages.success(request, "Income recorded.")
            return redirect("income_list")
    else:
        form = IncomeForm()
    context = {"page_title": "Record Income", "form": form}
    return render(request, "core/income/form.html", context)


@login_required
@require_company
def income_edit(request, pk):
    company = request.active_company
    income = get_object_or_404(Income, pk=pk, company=company)
    if request.method == "POST":
        form = IncomeForm(request.POST, instance=income)
        if form.is_valid():
            form.save()
            messages.success(request, "Income updated.")
            return redirect("income_list")
    else:
        form = IncomeForm(instance=income)
    context = {"page_title": "Edit Income", "form": form, "income": income}
    return render(request, "core/income/form.html", context)


@login_required
@require_company
@require_http_methods(["POST"])
def income_delete(request, pk):
    company = request.active_company
    income = get_object_or_404(Income, pk=pk, company=company)
    income.delete()
    messages.success(request, "Income deleted.")
    return redirect("income_list")


@login_required
@require_company
@require_http_methods(["POST"])
def income_confirm(request, pk):
    company = request.active_company
    income = get_object_or_404(Income, pk=pk, company=company)
    income.status = "CONFIRMED"
    income.save()
    messages.success(request, "Income confirmed.")
    return redirect("income_list")


# ════════════════════════════════════════════════════════════
# PAYMENTS
# ════════════════════════════════════════════════════════════

@login_required
@require_company
def payment_list(request):
    company = request.active_company
    payments = Payment.objects.filter(company=company).select_related("contact").order_by("-date")
    ptype = request.GET.get("type")
    if ptype:
        payments = payments.filter(payment_type=ptype)
    context = {
        "page_title": "Payments",
        "payments": Paginator(payments, 25).get_page(request.GET.get("page", 1)),
        "selected_type": ptype,
    }
    return render(request, "core/payments/list.html", context)


@login_required
@require_company
def payment_create(request):
    company = request.active_company
    if request.method == "POST":
        form = PaymentForm(request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.company = company
            payment.save()
            # Update related invoice/bill status
            if payment.invoice:
                if payment.amount >= payment.invoice.outstanding:
                    payment.invoice.status = "PAID"
                else:
                    payment.invoice.status = "PARTIAL"
                payment.invoice.save()
            if payment.bill:
                if payment.amount >= payment.bill.outstanding:
                    payment.bill.status = "PAID"
                else:
                    payment.bill.status = "PARTIAL"
                payment.bill.save()
            messages.success(request, "Payment recorded.")
            return redirect("payment_list")
    else:
        form = PaymentForm()
    context = {"page_title": "Record Payment", "form": form}
    return render(request, "core/payments/form.html", context)


@login_required
@require_company
@require_http_methods(["POST"])
def payment_delete(request, pk):
    company = request.active_company
    payment = get_object_or_404(Payment, pk=pk, company=company)
    # Reset invoice/bill status
    if payment.invoice:
        payment.invoice.status = "SENT"
        payment.invoice.save()
    if payment.bill:
        payment.bill.status = "RECEIVED"
        payment.bill.save()
    payment.delete()
    messages.success(request, "Payment deleted.")
    return redirect("payment_list")


# ════════════════════════════════════════════════════════════
# CONTACTS
# ════════════════════════════════════════════════════════════

@login_required
@require_company
def contact_list(request):
    company = request.active_company
    contacts = Contact.objects.filter(company=company).order_by("name")
    contact_type = request.GET.get("type")
    if contact_type:
        contacts = contacts.filter(contact_type=contact_type)
    context = {
        "page_title": "Contacts",
        "contacts": Paginator(contacts, 25).get_page(request.GET.get("page", 1)),
        "selected_type": contact_type,
    }
    return render(request, "core/contacts/list.html", context)


@login_required
@require_company
def contact_create(request):
    company = request.active_company
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            contact = form.save(commit=False)
            contact.company = company
            contact.save()
            messages.success(request, f"Contact '{contact.name}' created.")
            return redirect("contact_list")
    else:
        form = ContactForm()
    context = {"page_title": "New Contact", "form": form}
    return render(request, "core/contacts/form.html", context)


@login_required
@require_company
def contact_edit(request, pk):
    company = request.active_company
    contact = get_object_or_404(Contact, pk=pk, company=company)
    if request.method == "POST":
        form = ContactForm(request.POST, instance=contact)
        if form.is_valid():
            form.save()
            messages.success(request, "Contact updated.")
            return redirect("contact_list")
    else:
        form = ContactForm(instance=contact)
    context = {"page_title": f"Edit — {contact.name}", "form": form, "contact": contact}
    return render(request, "core/contacts/form.html", context)


@login_required
@require_company
@require_http_methods(["POST"])
def contact_delete(request, pk):
    company = request.active_company
    contact = get_object_or_404(Contact, pk=pk, company=company)
    contact.delete()
    messages.success(request, "Contact deleted.")
    return redirect("contact_list")


# ════════════════════════════════════════════════════════════
# REPORTS
# ════════════════════════════════════════════════════════════

@login_required
@require_company
def reports_menu(request):
    context = {"page_title": "Reports"}
    return render(request, "core/reports/menu.html", context)


@login_required
@require_company
def balance_sheet(request):
    company = request.active_company
    as_of = request.GET.get("date")
    as_of_date = date.fromisoformat(as_of) if as_of else date.today()
    data = get_balance_sheet(company, as_of_date)
    context = {
        "page_title": "Balance Sheet",
        "report_data": data,
        "as_of_date": as_of_date,
    }
    return render(request, "core/reports/balance_sheet.html", context)


@login_required
@require_company
def profit_loss(request):
    company = request.active_company
    start = request.GET.get("start") or date(date.today().year, 1, 1).isoformat()
    end = request.GET.get("end") or date.today().isoformat()
    data = get_profit_and_loss(company, date.fromisoformat(start), date.fromisoformat(end))
    context = {
        "page_title": "Profit & Loss",
        "report_data": data,
        "start_date": start,
        "end_date": end,
    }
    return render(request, "core/reports/profit_loss.html", context)


@login_required
@require_company
def cash_flow(request):
    company = request.active_company
    start = request.GET.get("start") or date(date.today().year, 1, 1).isoformat()
    end = request.GET.get("end") or date.today().isoformat()
    data = get_cash_flow(company, date.fromisoformat(start), date.fromisoformat(end))
    context = {
        "page_title": "Cash Flow Statement",
        "report_data": data,
        "start_date": start,
        "end_date": end,
    }
    return render(request, "core/reports/cash_flow.html", context)


@login_required
@require_company
def trial_balance(request):
    company = request.active_company
    as_of = request.GET.get("date") or date.today().isoformat()
    data = get_trial_balance(company, date.fromisoformat(as_of))
    context = {
        "page_title": "Trial Balance",
        "report_data": data,
        "as_of_date": as_of,
    }
    return render(request, "core/reports/trial_balance.html", context)


# ════════════════════════════════════════════════════════════
# SETTINGS
# ════════════════════════════════════════════════════════════

@login_required
def settings_view(request):
    context = {"page_title": "Settings"}
    return render(request, "core/settings/settings.html", context)


@login_required
@require_company
def company_settings(request):
    company = request.active_company
    if request.method == "POST":
        form = CompanyForm(request.POST, request.FILES, instance=company)
        if form.is_valid():
            form.save()
            messages.success(request, "Company settings updated.")
            return redirect("settings")
    else:
        form = CompanyForm(instance=company)
    context = {"page_title": "Company Settings", "form": form, "company": company}
    return render(request, "core/settings/company.html", context)


@login_required
@require_company
def tax_list(request):
    company = request.active_company
    taxes = Tax.objects.filter(company=company).order_by("name")
    context = {"page_title": "Taxes", "taxes": taxes}
    return render(request, "core/settings/tax_list.html", context)


@login_required
@require_company
def tax_create(request):
    company = request.active_company
    if request.method == "POST":
        form = TaxForm(request.POST)
        if form.is_valid():
            tax = form.save(commit=False)
            tax.company = company
            tax.save()
            messages.success(request, f"Tax '{tax.name}' created.")
            return redirect("tax_list")
    else:
        form = TaxForm()
    context = {"page_title": "New Tax", "form": form}
    return render(request, "core/settings/tax_form.html", context)


@login_required
@require_company
def tax_edit(request, pk):
    company = request.active_company
    tax = get_object_or_404(Tax, pk=pk, company=company)
    if request.method == "POST":
        form = TaxForm(request.POST, instance=tax)
        if form.is_valid():
            form.save()
            messages.success(request, "Tax updated.")
            return redirect("tax_list")
    else:
        form = TaxForm(instance=tax)
    context = {"page_title": f"Edit — {tax.name}", "form": form, "tax": tax}
    return render(request, "core/settings/tax_form.html", context)


@login_required
@require_company
@require_http_methods(["POST"])
def tax_delete(request, pk):
    company = request.active_company
    tax = get_object_or_404(Tax, pk=pk, company=company)
    tax.delete()
    messages.success(request, "Tax deleted.")
    return redirect("tax_list")


@login_required
@require_company
def currency_list(request):
    company = request.active_company
    currencies = Currency.objects.filter(company=company).order_by("-is_base", "code")
    context = {"page_title": "Currencies", "currencies": currencies}
    return render(request, "core/settings/currency_list.html", context)


# ════════════════════════════════════════════════════════════
# COMPANY SWITCHER
# ════════════════════════════════════════════════════════════

@login_required
def switch_company(request, company_id):
    company = get_object_or_404(Company, id=company_id)
    request.session["active_company_id"] = str(company.id)
    return redirect("dashboard")


# ════════════════════════════════════════════════════════════
# API VIEWS (for AJAX)
# ════════════════════════════════════════════════════════════

@login_required
def api_contacts_by_type(request, contact_type):
    if not hasattr(request, "active_company") or not request.active_company:
        return JsonResponse({"error": "No company selected"}, status=400)
    contacts = Contact.objects.filter(
        company=request.active_company,
        contact_type__in=[contact_type, "BOTH"]
    ).values("id", "name", "company_name")
    return JsonResponse({"contacts": list(contacts)})


@login_required
def api_invoices_by_contact(request, contact_id):
    if not hasattr(request, "active_company") or not request.active_company:
        return JsonResponse({"error": "No company selected"}, status=400)
    invoices = Invoice.objects.filter(
        company=request.active_company,
        contact_id=contact_id,
        status__in=["SENT", "PARTIAL", "OVERDUE"]
    ).values("id", "number", "total", "outstanding")
    return JsonResponse({"invoices": list(invoices)})


@login_required
def api_bills_by_contact(request, contact_id):
    if not hasattr(request, "active_company") or not request.active_company:
        return JsonResponse({"error": "No company selected"}, status=400)
    bills = Bill.objects.filter(
        company=request.active_company,
        contact_id=contact_id,
        status__in=["RECEIVED", "PARTIAL"]
    ).values("id", "number", "total", "outstanding")
    return JsonResponse({"bills": list(bills)})


@login_required
def api_accounts_by_type(request, account_type):
    if not hasattr(request, "active_company") or not request.active_company:
        return JsonResponse({"error": "No company selected"}, status=400)
    accounts = Account.objects.filter(
        company=request.active_company,
        account_type=account_type,
        is_active=True
    ).values("id", "code", "name")
    return JsonResponse({"accounts": list(accounts)})
