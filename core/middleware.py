"""
Akuntingku Middleware
"""
from django.utils.deprecation import MiddlewareMixin


class CompanyMiddleware(MiddlewareMixin):
    """
    Attach the active company to every request.
    Uses session to remember the selected company.
    """

    def process_request(self, request):
        if request.user.is_authenticated:
            from core.models import Company
            from django.core.cache import cache

            cache_key = f"user_company_{request.user.id}"
            company_id = request.session.get("active_company_id")

            if company_id:
                company = cache.get(cache_key)
                if company is None:
                    try:
                        company = Company.objects.get(id=company_id)
                        cache.set(cache_key, company, 300)
                    except Company.DoesNotExist:
                        company = Company.objects.filter(
                            company_members=request.user
                        ).first()
                        if company:
                            request.session["active_company_id"] = str(company.id)
                        cache.set(cache_key, company, 300)
            else:
                company = Company.objects.filter(
                    company_members=request.user
                ).first()
                if company:
                    request.session["active_company_id"] = str(company.id)
                cache.set(cache_key, company, 300)

            request.active_company = company
        else:
            request.active_company = None
