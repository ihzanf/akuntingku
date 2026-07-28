"""
Management command: python manage.py scrape_gmaps_leads --location "..." [options]

Finds cafes, bakeries, and gelato/ice cream shops via the official Google
Places API (New) and exports them to a CSV lead list — built for Daily
Vanilla's B2B sales prospecting (these businesses are prime vanilla bean
buyers).

Requires a GOOGLE_MAPS_API_KEY with the "Places API (New)" enabled.
Uses the documented Text Search endpoint rather than scraping the Google
Maps website directly, which is against Google's Terms of Service and
easily blocked.
"""
import csv
import os
import time

import requests
from django.core.management.base import BaseCommand, CommandError

SEARCH_URL = "https://places.googleapis.com/v1/places:searchText"

FIELD_MASK = ",".join([
    "places.id",
    "places.displayName",
    "places.formattedAddress",
    "places.nationalPhoneNumber",
    "places.internationalPhoneNumber",
    "places.websiteUri",
    "places.rating",
    "places.userRatingCount",
    "places.priceLevel",
    "places.businessStatus",
    "places.googleMapsUri",
    "places.location",
    "places.primaryTypeDisplayName",
    "nextPageToken",
])

# Friendly label -> Places API (New) Table A type, used for includedType filtering.
CATEGORY_TYPES = {
    "cafe": "cafe",
    "bakery": "bakery",
    "gelato": "ice_cream_shop",
}

PAGE_SIZE = 20
MAX_PAGES_PER_CATEGORY = 3  # Places API caps Text Search at 60 results (3 pages).
PAGE_TOKEN_DELAY_SECONDS = 2  # Google requires a short delay before a page token is valid.


class Command(BaseCommand):
    help = "Scrape cafe/bakery/gelato business leads for a location via the Google Places API."

    def add_arguments(self, parser):
        parser.add_argument(
            "--location", required=True,
            help='Place to search, e.g. "Jakarta, Indonesia" or "Bandung, Jawa Barat"',
        )
        parser.add_argument(
            "--categories", default="cafe,bakery,gelato",
            help="Comma-separated categories to search: cafe,bakery,gelato (default: all three)",
        )
        parser.add_argument(
            "--max-results", type=int, default=60,
            help="Max results per category, up to 60 (default: 60)",
        )
        parser.add_argument(
            "--min-rating", type=float, default=0,
            help="Skip places with a rating below this value (default: 0, no filter)",
        )
        parser.add_argument(
            "--output", default=None,
            help="Output CSV path (default: gmaps_leads_<slug>.csv in the current directory)",
        )
        parser.add_argument(
            "--api-key", default=None,
            help="Override the GOOGLE_MAPS_API_KEY environment variable",
        )

    def handle(self, *args, **options):
        api_key = options["api_key"] or os.environ.get("GOOGLE_MAPS_API_KEY")
        if not api_key:
            raise CommandError(
                "No API key found. Set GOOGLE_MAPS_API_KEY in your environment/.env, "
                "or pass --api-key."
            )

        location = options["location"]
        categories = [c.strip().lower() for c in options["categories"].split(",") if c.strip()]
        for category in categories:
            if category not in CATEGORY_TYPES:
                raise CommandError(
                    f"Unknown category '{category}'. Choose from: {', '.join(CATEGORY_TYPES)}"
                )

        max_results = max(1, min(options["max_results"], PAGE_SIZE * MAX_PAGES_PER_CATEGORY))
        min_rating = options["min_rating"]

        output_path = options["output"] or self._default_output_path(location)

        session = requests.Session()
        seen_place_ids = set()
        leads = []

        for category in categories:
            self.stdout.write(f"Searching '{category}' near {location}...")
            results = self._search_category(session, api_key, category, location, max_results)
            new_count = 0
            for place in results:
                place_id = place.get("id")
                if not place_id or place_id in seen_place_ids:
                    continue
                seen_place_ids.add(place_id)
                lead = self._parse_place(place, category)
                if lead["rating"] != "" and float(lead["rating"]) < min_rating:
                    continue
                leads.append(lead)
                new_count += 1
            self.stdout.write(f"  -> {new_count} new leads")

        self._write_csv(output_path, leads)
        self.stdout.write(self.style.SUCCESS(
            f"Saved {len(leads)} leads to {output_path}"
        ))

    def _search_category(self, session, api_key, category, location, max_results):
        place_type = CATEGORY_TYPES[category]
        text_query = f"{category} in {location}"
        results = []
        page_token = None

        while True:
            body = {"textQuery": text_query, "includedType": place_type, "pageSize": PAGE_SIZE}
            if page_token:
                body["pageToken"] = page_token

            response = session.post(
                SEARCH_URL,
                json=body,
                headers={
                    "Content-Type": "application/json",
                    "X-Goog-Api-Key": api_key,
                    "X-Goog-FieldMask": FIELD_MASK,
                },
                timeout=30,
            )
            if response.status_code != 200:
                raise CommandError(
                    f"Google Places API error ({response.status_code}) for '{text_query}': "
                    f"{response.text}"
                )

            data = response.json()
            results.extend(data.get("places", []))

            page_token = data.get("nextPageToken")
            if not page_token or len(results) >= max_results:
                break
            time.sleep(PAGE_TOKEN_DELAY_SECONDS)

        return results[:max_results]

    @staticmethod
    def _parse_place(place, category):
        location = place.get("location", {})
        return {
            "name": place.get("displayName", {}).get("text", ""),
            "category": category,
            "address": place.get("formattedAddress", ""),
            "phone": place.get("internationalPhoneNumber") or place.get("nationalPhoneNumber", ""),
            "website": place.get("websiteUri", ""),
            "rating": place.get("rating", ""),
            "review_count": place.get("userRatingCount", ""),
            "price_level": place.get("priceLevel", ""),
            "business_status": place.get("businessStatus", ""),
            "maps_url": place.get("googleMapsUri", ""),
            "latitude": location.get("latitude", ""),
            "longitude": location.get("longitude", ""),
            "place_id": place.get("id", ""),
        }

    @staticmethod
    def _default_output_path(location):
        slug = "".join(c if c.isalnum() else "_" for c in location.lower()).strip("_")
        return f"gmaps_leads_{slug}.csv"

    @staticmethod
    def _write_csv(path, leads):
        fieldnames = [
            "name", "category", "address", "phone", "website", "rating",
            "review_count", "price_level", "business_status", "maps_url",
            "latitude", "longitude", "place_id",
        ]
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(leads)
