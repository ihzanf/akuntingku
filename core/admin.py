"""
Akuntingku Admin Configuration
"""
from django.contrib import admin
from .models import (
    Company, Account, JournalEntry, JournalLine,
    Contact, Invoice, InvoiceLine, Bill, BillLine,
    Expense, Income, Payment, Tax, Currency
)


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ["name", "email", "created_at"]
    search_fields = ["name", "email"]


@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):
    list_display = ["code", "name", "account_type", "parent", "is_active"]
    list_filter = ["account_type", "is_active"]
    search_fields = ["code", "name"]


@admin.register(JournalEntry)
class JournalEntryAdmin(admin.ModelAdmin):
    list_display = ["reference", "date", "status", "created_at"]
    list_filter = ["status", "date"]
    search_fields = ["reference", "description"]


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ["name", "company_name", "contact_type", "email"]
    list_filter = ["contact_type"]
    search_fields = ["name", "company_name", "email"]


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ["number", "contact", "date", "total", "status"]
    list_filter = ["status", "date"]
    search_fields = ["number", "contact__name"]


@admin.register(Bill)
class BillAdmin(admin.ModelAdmin):
    list_display = ["number", "contact", "date", "total", "status"]
    list_filter = ["status", "date"]
    search_fields = ["number", "contact__name"]


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ["description", "amount", "account", "date", "status"]
    list_filter = ["status", "date"]
    search_fields = ["description"]


@admin.register(Income)
class IncomeAdmin(admin.ModelAdmin):
    list_display = ["description", "amount", "account", "date", "status"]
    list_filter = ["status", "date"]
    search_fields = ["description"]


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ["contact", "amount", "payment_type", "date", "payment_method"]
    list_filter = ["payment_type", "payment_method", "date"]
    search_fields = ["contact__name"]


@admin.register(Tax)
class TaxAdmin(admin.ModelAdmin):
    list_display = ["name", "rate", "is_active"]
    list_filter = ["is_active"]


@admin.register(Currency)
class CurrencyAdmin(admin.ModelAdmin):
    list_display = ["code", "name", "symbol", "exchange_rate", "is_base"]
    list_filter = ["is_base", "is_active"]
