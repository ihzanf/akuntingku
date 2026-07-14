"""
Akuntingku Django Forms
"""
from django import forms
from django.core.exceptions import ValidationError
from .models import (
    Company, Account, JournalEntry, JournalLine,
    Contact, Invoice, InvoiceLine, Bill, BillLine,
    Expense, Income, Payment, Tax, Currency
)
from decimal import Decimal


class AccountForm(forms.ModelForm):
    class Meta:
        model = Account
        fields = ["code", "name", "account_type", "parent", "description", "is_active"]
        widgets = {
            "code": forms.TextInput(attrs={"class": "form-input", "placeholder": "e.g. 1100"}),
            "name": forms.TextInput(attrs={"class": "form-input", "placeholder": "e.g. Cash in Bank"}),
            "account_type": forms.Select(attrs={"class": "form-select"}),
            "parent": forms.Select(attrs={"class": "form-select"}),
            "description": forms.Textarea(attrs={"class": "form-textarea", "rows": 3}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-checkbox"}),
        }


class JournalEntryForm(forms.ModelForm):
    class Meta:
        model = JournalEntry
        fields = ["date", "reference", "description"]
        widgets = {
            "date": forms.DateInput(attrs={"class": "form-input", "type": "date"}),
            "reference": forms.TextInput(attrs={"class": "form-input", "placeholder": "Auto-generated if blank"}),
            "description": forms.TextInput(attrs={"class": "form-input", "placeholder": "Transaction description"}),
        }


class JournalLineForm(forms.ModelForm):
    class Meta:
        model = JournalLine
        fields = ["account", "debit", "credit", "memo"]
        widgets = {
            "account": forms.Select(attrs={"class": "form-select"}),
            "debit": forms.NumberInput(attrs={"class": "form-input", "placeholder": "0.00", "step": "0.01"}),
            "credit": forms.NumberInput(attrs={"class": "form-input", "placeholder": "0.00", "step": "0.01"}),
            "memo": forms.TextInput(attrs={"class": "form-input", "placeholder": "Optional note"}),
        }


class ContactForm(forms.ModelForm):
    class Meta:
        model = Contact
        fields = ["contact_type", "name", "company_name", "email", "phone", "address", "tax_id", "notes"]
        widgets = {
            "contact_type": forms.Select(attrs={"class": "form-select"}),
            "name": forms.TextInput(attrs={"class": "form-input", "placeholder": "Contact name"}),
            "company_name": forms.TextInput(attrs={"class": "form-input", "placeholder": "Company name"}),
            "email": forms.EmailInput(attrs={"class": "form-input", "placeholder": "email@example.com"}),
            "phone": forms.TextInput(attrs={"class": "form-input", "placeholder": "+62 ..."}),
            "address": forms.Textarea(attrs={"class": "form-textarea", "rows": 3}),
            "tax_id": forms.TextInput(attrs={"class": "form-input", "placeholder": "Tax ID / NPWP"}),
            "notes": forms.Textarea(attrs={"class": "form-textarea", "rows": 2}),
        }


class InvoiceForm(forms.ModelForm):
    class Meta:
        model = Invoice
        fields = ["contact", "date", "due_date", "notes"]
        widgets = {
            "contact": forms.Select(attrs={"class": "form-select"}),
            "date": forms.DateInput(attrs={"class": "form-input", "type": "date"}),
            "due_date": forms.DateInput(attrs={"class": "form-input", "type": "date"}),
            "notes": forms.Textarea(attrs={"class": "form-textarea", "rows": 3}),
        }


class InvoiceLineForm(forms.ModelForm):
    class Meta:
        model = InvoiceLine
        fields = ["description", "account", "quantity", "unit_price", "tax"]
        widgets = {
            "description": forms.TextInput(attrs={"class": "form-input", "placeholder": "Item description"}),
            "account": forms.Select(attrs={"class": "form-select"}),
            "quantity": forms.NumberInput(attrs={"class": "form-input", "step": "0.01", "value": "1"}),
            "unit_price": forms.NumberInput(attrs={"class": "form-input", "step": "0.01", "placeholder": "0.00"}),
            "tax": forms.Select(attrs={"class": "form-select"}),
        }


class BillForm(forms.ModelForm):
    class Meta:
        model = Bill
        fields = ["contact", "date", "due_date", "notes"]
        widgets = {
            "contact": forms.Select(attrs={"class": "form-select"}),
            "date": forms.DateInput(attrs={"class": "form-input", "type": "date"}),
            "due_date": forms.DateInput(attrs={"class": "form-input", "type": "date"}),
            "notes": forms.Textarea(attrs={"class": "form-textarea", "rows": 3}),
        }


class BillLineForm(forms.ModelForm):
    class Meta:
        model = BillLine
        fields = ["description", "account", "quantity", "unit_price", "tax"]
        widgets = {
            "description": forms.TextInput(attrs={"class": "form-input", "placeholder": "Item description"}),
            "account": forms.Select(attrs={"class": "form-select"}),
            "quantity": forms.NumberInput(attrs={"class": "form-input", "step": "0.01", "value": "1"}),
            "unit_price": forms.NumberInput(attrs={"class": "form-input", "step": "0.01", "placeholder": "0.00"}),
            "tax": forms.Select(attrs={"class": "form-select"}),
        }


class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ["date", "description", "amount", "account", "contact", "reference", "receipt", "notes"]
        widgets = {
            "date": forms.DateInput(attrs={"class": "form-input", "type": "date"}),
            "description": forms.TextInput(attrs={"class": "form-input", "placeholder": "Expense description"}),
            "amount": forms.NumberInput(attrs={"class": "form-input", "step": "0.01", "placeholder": "0.00"}),
            "account": forms.Select(attrs={"class": "form-select"}),
            "contact": forms.Select(attrs={"class": "form-select"}),
            "reference": forms.TextInput(attrs={"class": "form-input", "placeholder": "Receipt/invoice ref"}),
            "receipt": forms.FileInput(attrs={"class": "form-input"}),
            "notes": forms.Textarea(attrs={"class": "form-textarea", "rows": 2}),
        }


class IncomeForm(forms.ModelForm):
    class Meta:
        model = Income
        fields = ["date", "description", "amount", "account", "contact", "reference", "notes"]
        widgets = {
            "date": forms.DateInput(attrs={"class": "form-input", "type": "date"}),
            "description": forms.TextInput(attrs={"class": "form-input", "placeholder": "Income description"}),
            "amount": forms.NumberInput(attrs={"class": "form-input", "step": "0.01", "placeholder": "0.00"}),
            "account": forms.Select(attrs={"class": "form-select"}),
            "contact": forms.Select(attrs={"class": "form-select"}),
            "reference": forms.TextInput(attrs={"class": "form-input", "placeholder": "Reference number"}),
            "notes": forms.Textarea(attrs={"class": "form-textarea", "rows": 2}),
        }


class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ["date", "amount", "payment_type", "contact", "invoice", "bill", "payment_method", "reference", "notes"]
        widgets = {
            "date": forms.DateInput(attrs={"class": "form-input", "type": "date"}),
            "amount": forms.NumberInput(attrs={"class": "form-input", "step": "0.01", "placeholder": "0.00"}),
            "payment_type": forms.Select(attrs={"class": "form-select"}),
            "contact": forms.Select(attrs={"class": "form-select"}),
            "invoice": forms.Select(attrs={"class": "form-select"}),
            "bill": forms.Select(attrs={"class": "form-select"}),
            "payment_method": forms.Select(attrs={"class": "form-select"}),
            "reference": forms.TextInput(attrs={"class": "form-input", "placeholder": "Payment reference"}),
            "notes": forms.Textarea(attrs={"class": "form-textarea", "rows": 2}),
        }


class TaxForm(forms.ModelForm):
    class Meta:
        model = Tax
        fields = ["name", "rate", "description", "is_active"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-input", "placeholder": "e.g. PPN 11%"}),
            "rate": forms.NumberInput(attrs={"class": "form-input", "step": "0.01", "placeholder": "11.00"}),
            "description": forms.TextInput(attrs={"class": "form-input", "placeholder": "Description"}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-checkbox"}),
        }


class CurrencyForm(forms.ModelForm):
    class Meta:
        model = Currency
        fields = ["code", "name", "symbol", "exchange_rate", "is_base"]
        widgets = {
            "code": forms.TextInput(attrs={"class": "form-input", "placeholder": "USD", "maxlength": 3}),
            "name": forms.TextInput(attrs={"class": "form-input", "placeholder": "US Dollar"}),
            "symbol": forms.TextInput(attrs={"class": "form-input", "placeholder": "$"}),
            "exchange_rate": forms.NumberInput(attrs={"class": "form-input", "step": "0.0001"}),
            "is_base": forms.CheckboxInput(attrs={"class": "form-checkbox"}),
        }


class CompanyForm(forms.ModelForm):
    class Meta:
        model = Company
        fields = ["name", "tagline", "address", "phone", "email", "tax_id", "logo"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-input"}),
            "tagline": forms.TextInput(attrs={"class": "form-input"}),
            "address": forms.Textarea(attrs={"class": "form-textarea", "rows": 3}),
            "phone": forms.TextInput(attrs={"class": "form-input"}),
            "email": forms.EmailInput(attrs={"class": "form-input"}),
            "tax_id": forms.TextInput(attrs={"class": "form-input"}),
            "logo": forms.FileInput(attrs={"class": "form-input"}),
        }
