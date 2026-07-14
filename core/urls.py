"""
Akuntingku URL Configuration
"""
from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),

    # Auth
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),

    # Accounts
    path("accounts/", views.account_list, name="account_list"),
    path("accounts/new/", views.account_create, name="account_create"),
    path("accounts/<uuid:pk>/edit/", views.account_edit, name="account_edit"),
    path("accounts/<uuid:pk>/delete/", views.account_delete, name="account_delete"),

    # Journal
    path("journal/", views.journal_list, name="journal_list"),
    path("journal/new/", views.journal_create, name="journal_create"),
    path("journal/<uuid:pk>/", views.journal_detail, name="journal_detail"),
    path("journal/<uuid:pk>/post/", views.journal_post, name="journal_post"),
    path("journal/<uuid:pk>/reverse/", views.journal_reverse, name="journal_reverse"),

    # Invoices
    path("invoices/", views.invoice_list, name="invoice_list"),
    path("invoices/new/", views.invoice_create, name="invoice_create"),
    path("invoices/<uuid:pk>/", views.invoice_detail, name="invoice_detail"),
    path("invoices/<uuid:pk>/edit/", views.invoice_edit, name="invoice_edit"),
    path("invoices/<uuid:pk>/delete/", views.invoice_delete, name="invoice_delete"),
    path("invoices/<uuid:pk>/send/", views.invoice_send, name="invoice_send"),
    path("invoices/<uuid:pk>/mark-paid/", views.invoice_mark_paid, name="invoice_mark_paid"),

    # Bills
    path("bills/", views.bill_list, name="bill_list"),
    path("bills/new/", views.bill_create, name="bill_create"),
    path("bills/<uuid:pk>/", views.bill_detail, name="bill_detail"),
    path("bills/<uuid:pk>/edit/", views.bill_edit, name="bill_edit"),
    path("bills/<uuid:pk>/delete/", views.bill_delete, name="bill_delete"),
    path("bills/<uuid:pk>/mark-paid/", views.bill_mark_paid, name="bill_mark_paid"),

    # Expenses
    path("expenses/", views.expense_list, name="expense_list"),
    path("expenses/new/", views.expense_create, name="expense_create"),
    path("expenses/<uuid:pk>/edit/", views.expense_edit, name="expense_edit"),
    path("expenses/<uuid:pk>/delete/", views.expense_delete, name="expense_delete"),
    path("expenses/<uuid:pk>/approve/", views.expense_approve, name="expense_approve"),

    # Income
    path("income/", views.income_list, name="income_list"),
    path("income/new/", views.income_create, name="income_create"),
    path("income/<uuid:pk>/edit/", views.income_edit, name="income_edit"),
    path("income/<uuid:pk>/delete/", views.income_delete, name="income_delete"),
    path("income/<uuid:pk>/confirm/", views.income_confirm, name="income_confirm"),

    # Payments
    path("payments/", views.payment_list, name="payment_list"),
    path("payments/new/", views.payment_create, name="payment_create"),
    path("payments/<uuid:pk>/delete/", views.payment_delete, name="payment_delete"),

    # Contacts
    path("contacts/", views.contact_list, name="contact_list"),
    path("contacts/new/", views.contact_create, name="contact_create"),
    path("contacts/<uuid:pk>/edit/", views.contact_edit, name="contact_edit"),
    path("contacts/<uuid:pk>/delete/", views.contact_delete, name="contact_delete"),

    # Reports
    path("reports/", views.reports_menu, name="reports_menu"),
    path("reports/balance-sheet/", views.balance_sheet, name="balance_sheet"),
    path("reports/profit-loss/", views.profit_loss, name="profit_loss"),
    path("reports/cash-flow/", views.cash_flow, name="cash_flow"),
    path("reports/trial-balance/", views.trial_balance, name="trial_balance"),

    # Settings
    path("settings/", views.settings_view, name="settings"),
    path("settings/company/", views.company_settings, name="company_settings"),
    path("settings/taxes/", views.tax_list, name="tax_list"),
    path("settings/taxes/new/", views.tax_create, name="tax_create"),
    path("settings/taxes/<uuid:pk>/edit/", views.tax_edit, name="tax_edit"),
    path("settings/taxes/<uuid:pk>/delete/", views.tax_delete, name="tax_delete"),
    path("settings/currencies/", views.currency_list, name="currency_list"),

    # Company switcher
    path("company/switch/<uuid:company_id>/", views.switch_company, name="switch_company"),

    # API (for AJAX)
    path("api/contacts/by-type/<str:contact_type>/", views.api_contacts_by_type, name="api_contacts_by_type"),
    path("api/invoices/by-contact/<uuid:contact_id>/", views.api_invoices_by_contact, name="api_invoices_by_contact"),
    path("api/bills/by-contact/<uuid:contact_id>/", views.api_bills_by_contact, name="api_bills_by_contact"),
    path("api/accounts/by-type/<str:account_type>/", views.api_accounts_by_type, name="api_accounts_by_type"),
]
