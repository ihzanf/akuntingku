"""
Django models for Akuntingku — Double-Entry Accounting System
"""
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.utils import timezone
from decimal import Decimal
import uuid


class Company(models.Model):
    """Business entity — NURA or Daily Vanilla"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    tagline = models.CharField(max_length=300, blank=True)
    address = models.TextField(blank=True)
    phone = models.CharField(max_length=50, blank=True)
    email = models.EmailField(blank=True)
    tax_id = models.CharField(max_length=50, blank=True, verbose_name="Tax ID / NPWP")
    logo = models.ImageField(upload_to="company_logos/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Account(models.Model):
    """Chart of Accounts — hierarchical account tree"""

    class AccountType(models.TextChoices):
        ASSET = "ASSET", "Asset"
        LIABILITY = "LIABILITY", "Liability"
        EQUITY = "EQUITY", "Equity"
        REVENUE = "REVENUE", "Revenue"
        EXPENSE = "EXPENSE", "Expense"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="accounts")
    code = models.CharField(max_length=20)
    name = models.CharField(max_length=200)
    account_type = models.CharField(max_length=20, choices=AccountType.choices)
    parent = models.ForeignKey(
        "self", on_delete=models.SET_NULL, null=True, blank=True, related_name="children"
    )
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["code"]
        unique_together = ["company", "code"]

    def __str__(self):
        return f"{self.code} — {self.name}"

    def get_balance(self):
        """Calculate account balance from all posted journal lines"""
        from django.db.models import Sum

        result = self.journal_lines.aggregate(
            total_debit=Sum("debit"), total_credit=Sum("credit")
        )
        debit = result["total_debit"] or Decimal("0.00")
        credit = result["total_credit"] or Decimal("0.00")

        if self.account_type in (self.AccountType.ASSET, self.AccountType.EXPENSE):
            return debit - credit
        else:
            return credit - debit

    balance = property(get_balance)


class JournalEntry(models.Model):
    """Double-entry journal transaction"""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        POSTED = "POSTED", "Posted"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="journal_entries")
    date = models.DateField(default=timezone.now)
    reference = models.CharField(max_length=50, blank=True)
    description = models.TextField()
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date", "-created_at"]

    def __str__(self):
        return f"{self.reference or self.id} — {self.date}"

    def get_total_debit(self):
        return sum(line.debit for line in self.lines.all())

    def get_total_credit(self):
        return sum(line.credit for line in self.lines.all())

    def is_balanced(self):
        return self.get_total_debit() == self.get_total_credit()

    total_debit = property(get_total_debit)
    total_credit = property(get_total_credit)


class JournalLine(models.Model):
    """Individual line in a journal entry"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    journal_entry = models.ForeignKey(
        JournalEntry, on_delete=models.CASCADE, related_name="lines"
    )
    account = models.ForeignKey(Account, on_delete=models.PROTECT, related_name="journal_lines")
    debit = models.DecimalField(
        max_digits=18, decimal_places=2, default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))]
    )
    credit = models.DecimalField(
        max_digits=18, decimal_places=2, default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))]
    )
    memo = models.CharField(max_length=500, blank=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.account.name}: Dr {self.debit} / Cr {self.credit}"


class Contact(models.Model):
    """Customers and Vendors"""

    class ContactType(models.TextChoices):
        CUSTOMER = "CUSTOMER", "Customer"
        VENDOR = "VENDOR", "Vendor"
        BOTH = "BOTH", "Customer & Vendor"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="contacts")
    contact_type = models.CharField(max_length=10, choices=ContactType.choices)
    name = models.CharField(max_length=200)
    company_name = models.CharField(max_length=200, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=50, blank=True)
    address = models.TextField(blank=True)
    tax_id = models.CharField(max_length=50, blank=True, verbose_name="Tax ID")
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        unique_together = ["company", "email"]

    def __str__(self):
        return self.name

    def get_balance(self):
        """Returns total receivable (+) or payable (-)"""
        from django.db.models import Sum

        debits = sum(
            p.amount
            for p in self.payments_made.all()
            if p.payment_type == "RECEIVED"
        )
        credits = sum(
            i.total for i in self.invoices.filter(status__in=["SENT", "PARTIAL", "OVERDUE"])
        )
        return credits - debits


class Tax(models.Model):
    """Tax configuration"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="taxes")
    name = models.CharField(max_length=100)
    rate = models.DecimalField(max_digits=5, decimal_places=2)
    description = models.CharField(max_length=200, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.rate}%)"


class Invoice(models.Model):
    """Sales Invoice"""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        SENT = "SENT", "Sent"
        PARTIAL = "PARTIAL", "Partially Paid"
        PAID = "PAID", "Paid"
        OVERDUE = "OVERDUE", "Overdue"
        CANCELLED = "CANCELLED", "Cancelled"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="invoices")
    number = models.CharField(max_length=50)
    contact = models.ForeignKey(Contact, on_delete=models.PROTECT, related_name="invoices")
    date = models.DateField(default=timezone.now)
    due_date = models.DateField()
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.DRAFT)
    subtotal = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0.00"))
    tax_amount = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0.00"))
    total = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0.00"))
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date", "-created_at"]
        unique_together = ["company", "number"]

    def __str__(self):
        return self.number

    def get_paid_amount(self):
        return sum(p.amount for p in self.payments.all())

    def get_outstanding(self):
        return self.total - self.get_paid_amount()

    paid_amount = property(get_paid_amount)
    outstanding = property(get_outstanding)

    def save(self, *args, **kwargs):
        if self.number == "" or self.number is None:
            year = self.date.year
            count = Invoice.objects.filter(
                company=self.company, number__startswith=f"INV-{year}-"
            ).count()
            self.number = f"INV-{year}-{str(count + 1).zfill(4)}"
        super().save(*args, **kwargs)


class InvoiceLine(models.Model):
    """Line item on an invoice"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name="lines")
    description = models.CharField(max_length=500)
    account = models.ForeignKey(Account, on_delete=models.PROTECT, related_name="invoice_lines")
    quantity = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("1.00"))
    unit_price = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0.00"))
    tax = models.ForeignKey(Tax, on_delete=models.SET_NULL, null=True, blank=True)
    amount = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0.00"))

    class Meta:
        ordering = ["id"]

    def save(self, *args, **kwargs):
        if self.tax and self.tax.rate:
            taxable = self.quantity * self.unit_price
            self.amount = taxable + (taxable * self.tax.rate / Decimal("100"))
        else:
            self.amount = self.quantity * self.unit_price
        super().save(*args, **kwargs)


class Bill(models.Model):
    """Vendor Invoice / Bill"""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        RECEIVED = "RECEIVED", "Received"
        PARTIAL = "PARTIAL", "Partially Paid"
        PAID = "PAID", "Paid"
        CANCELLED = "CANCELLED", "Cancelled"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="bills")
    number = models.CharField(max_length=50, blank=True)
    contact = models.ForeignKey(Contact, on_delete=models.PROTECT, related_name="bills")
    date = models.DateField(default=timezone.now)
    due_date = models.DateField()
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.DRAFT)
    subtotal = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0.00"))
    tax_amount = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0.00"))
    total = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0.00"))
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date", "-created_at"]

    def __str__(self):
        return self.number or f"Bill {self.id}"

    def get_paid_amount(self):
        return sum(p.amount for p in self.payments.all())

    def get_outstanding(self):
        return self.total - self.get_paid_amount()

    paid_amount = property(get_paid_amount)
    outstanding = property(get_outstanding)

    def save(self, *args, **kwargs):
        if not self.number:
            year = self.date.year
            count = Bill.objects.filter(
                company=self.company, number__startswith=f"BILL-{year}-"
            ).count()
            self.number = f"BILL-{year}-{str(count + 1).zfill(4)}"
        super().save(*args, **kwargs)


class BillLine(models.Model):
    """Line item on a bill"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    bill = models.ForeignKey(Bill, on_delete=models.CASCADE, related_name="lines")
    description = models.CharField(max_length=500)
    account = models.ForeignKey(Account, on_delete=models.PROTECT, related_name="bill_lines")
    quantity = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("1.00"))
    unit_price = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0.00"))
    tax = models.ForeignKey(Tax, on_delete=models.SET_NULL, null=True, blank=True)
    amount = models.DecimalField(max_digits=18, decimal_places=2, default=Decimal("0.00"))

    class Meta:
        ordering = ["id"]

    def save(self, *args, **kwargs):
        if self.tax and self.tax.rate:
            taxable = self.quantity * self.unit_price
            self.amount = taxable + (taxable * self.tax.rate / Decimal("100"))
        else:
            self.amount = self.quantity * self.unit_price
        super().save(*args, **kwargs)


class Expense(models.Model):
    """Single-entry expense tracking"""

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        APPROVED = "APPROVED", "Approved"
        PAID = "PAID", "Paid"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="expenses")
    date = models.DateField(default=timezone.now)
    description = models.CharField(max_length=500)
    amount = models.DecimalField(max_digits=18, decimal_places=2)
    account = models.ForeignKey(Account, on_delete=models.PROTECT, related_name="expenses")
    contact = models.ForeignKey(
        Contact, on_delete=models.SET_NULL, null=True, blank=True, related_name="expenses"
    )
    reference = models.CharField(max_length=100, blank=True)
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.PENDING)
    receipt = models.FileField(upload_to="expense_receipts/", blank=True, null=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date", "-created_at"]

    def __str__(self):
        return f"{self.description} — {self.amount}"


class Income(models.Model):
    """Single-entry income tracking"""

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        CONFIRMED = "CONFIRMED", "Confirmed"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="incomes")
    date = models.DateField(default=timezone.now)
    description = models.CharField(max_length=500)
    amount = models.DecimalField(max_digits=18, decimal_places=2)
    account = models.ForeignKey(Account, on_delete=models.PROTECT, related_name="incomes")
    contact = models.ForeignKey(
        Contact, on_delete=models.SET_NULL, null=True, blank=True, related_name="incomes"
    )
    reference = models.CharField(max_length=100, blank=True)
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.PENDING)
    invoice = models.ForeignKey(
        Invoice, on_delete=models.SET_NULL, null=True, blank=True, related_name="income_records"
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date", "-created_at"]

    def __str__(self):
        return f"{self.description} — {self.amount}"


class Payment(models.Model):
    """Money received or paid out"""

    class PaymentType(models.TextChoices):
        RECEIVED = "RECEIVED", "Payment Received"
        MADE = "MADE", "Payment Made"

    class PaymentMethod(models.TextChoices):
        BANK_TRANSFER = "BANK_TRANSFER", "Bank Transfer"
        CASH = "CASH", "Cash"
        CHECK = "CHECK", "Check"
        OTHER = "OTHER", "Other"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="payments")
    date = models.DateField(default=timezone.now)
    amount = models.DecimalField(max_digits=18, decimal_places=2)
    payment_type = models.CharField(max_length=10, choices=PaymentType.choices)
    contact = models.ForeignKey(Contact, on_delete=models.PROTECT, related_name="payments")
    invoice = models.ForeignKey(
        Invoice, on_delete=models.SET_NULL, null=True, blank=True, related_name="payments"
    )
    bill = models.ForeignKey(
        Bill, on_delete=models.SET_NULL, null=True, blank=True, related_name="payments"
    )
    payment_method = models.CharField(max_length=20, choices=PaymentMethod.choices)
    reference = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date", "-created_at"]

    def __str__(self):
        return f"{self.payment_type} — {self.amount} to {self.contact.name}"


class Currency(models.Model):
    """Multi-currency support"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="currencies")
    code = models.CharField(max_length=3)  # USD, IDR, EUR
    name = models.CharField(max_length=100)
    symbol = models.CharField(max_length=5)
    exchange_rate = models.DecimalField(
        max_digits=12, decimal_places=4, default=Decimal("1.0000"),
        help_text="Rate to convert to base currency"
    )
    is_base = models.BooleanField(default=False, help_text="Base currency for this company")
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ["company", "code"]
        ordering = ["-is_base", "code"]

    def __str__(self):
        return f"{self.code} ({self.symbol})"


# ── Company ↔ User Many-to-Many ──────────────────────────────────
# This allows the same user to manage multiple companies
Company._meta.get_field("name")  # ensure model is loaded
# Add members field dynamically (Django doesn't support it in Meta above)
Company.add_to_class(
    "members",
    models.ManyToManyField(User, related_name="companies", blank=True)
)
