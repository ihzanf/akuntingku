"""
Akuntingku Context Processors
"""
from django.core.cache import cache


def company_context(request):
    """Add active company to every template context"""
    return {
        "active_company": getattr(request, "active_company", None),
    }


def sidebar_menu(request):
    """Sidebar navigation items"""
    menu = [
        {
            "section": "main",
            "items": [
                {
                    "name": "Dashboard",
                    "url": "/",
                    "icon": "layout-dashboard",
                    "exact": True,
                },
                {
                    "name": "Invoices",
                    "url": "/invoices/",
                    "icon": "file-text",
                },
                {
                    "name": "Bills",
                    "url": "/bills/",
                    "icon": "file-minus",
                },
                {
                    "name": "Income",
                    "url": "/income/",
                    "icon": "trending-up",
                },
                {
                    "name": "Expenses",
                    "url": "/expenses/",
                    "icon": "trending-down",
                },
                {
                    "name": "Payments",
                    "url": "/payments/",
                    "icon": "credit-card",
                },
            ],
        },
        {
            "section": "accounting",
            "items": [
                {
                    "name": "Chart of Accounts",
                    "url": "/accounts/",
                    "icon": "book-open",
                },
                {
                    "name": "Journal Entries",
                    "url": "/journal/",
                    "icon": "scroll-text",
                },
                {
                    "name": "Contacts",
                    "url": "/contacts/",
                    "icon": "users",
                },
            ],
        },
        {
            "section": "reports",
            "items": [
                {
                    "name": "Reports",
                    "url": "/reports/",
                    "icon": "bar-chart-2",
                },
            ],
        },
        {
            "section": "system",
            "items": [
                {
                    "name": "Settings",
                    "url": "/settings/",
                    "icon": "settings",
                },
            ],
        },
    ]
    return {"sidebar_menu": menu}
