#!/usr/bin/env python3
"""
Google Maps Lead Finder — find business leads from Google Maps for any location and industry.
"""

import argparse
import csv
import os
import sys
import time
from datetime import datetime

import requests
from dotenv import load_dotenv

load_dotenv()

API_URL = "https://places.googleapis.com/v1/places:searchText"
FIELD_MASK = (
    "places.id,places.displayName,places.formattedAddress,"
    "places.rating,places.userRatingCount,places.websiteUri,"
    "nextPageToken"
)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Find business leads from Google Maps for any location and industry."
    )
    parser.add_argument("--location", required=True, help='Location to search, e.g. "Manchester"')
    parser.add_argument("--industry", required=True, help='Industry/business type, e.g. "plumber"')
    parser.add_argument(
        "--areas",
        help='Comma-separated sub-areas to search, e.g. "North,South,East,West,Central"',
    )
    parser.add_argument("--min-reviews", type=int, default=0, help="Minimum review count filter (default: 0)")
    parser.add_argument("--max-reviews", type=int, default=None, help="Maximum review count filter (default: no limit)")
    parser.add_argument("--max-pages", type=int, default=10, help="Max pagination pages per area (default: 10)")
    parser.add_argument("--output", help="Custom output CSV filename (default: auto-generated with date)")
    return parser.parse_args()


def get_api_key():
    key = os.getenv("GOOGLE_MAPS_API_KEY")
    if not key:
        print("Error: GOOGLE_MAPS_API_KEY not found.")
        print("Set it in a .env file or as an environment variable.")
        sys.exit(1)
    return key


def fetch_all_pages(query, api_key, max_pages=10):
    """Fetch all pages of results for a given search query."""
    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": api_key,
        "X-Goog-FieldMask": FIELD_MASK,
    }

    all_places = []
    next_token = None

    for page_num in range(1, max_pages + 1):
        data = {
            "textQuery": query,
            "maxResultCount": 20,
            "rankPreference": "RELEVANCE",
        }
        if next_token:
            data["pageToken"] = next_token

        print(f"  Fetching page {page_num}...")
        resp = requests.post(API_URL, headers=headers, json=data)

        if resp.status_code != 200:
            print(f"  Error {resp.status_code}: {resp.text}")
            break

        result = resp.json()
        places = result.get("places", [])
        all_places.extend(places)
        print(f"  Page {page_num}: {len(places)} results")

        next_token = result.get("nextPageToken")
        if not next_token:
            break

        time.sleep(0.5)

    return all_places


def main():
    args = parse_args()
    api_key = get_api_key()

    # Build list of search areas
    if args.areas:
        areas = [a.strip() for a in args.areas.split(",")]
        search_queries = [f"{args.industry} in {area} {args.location}" for area in areas]
    else:
        search_queries = [f"{args.industry} in {args.location}"]

    # Fetch results
    all_results = []
    seen_ids = set()

    print(f"Searching for '{args.industry}' in {args.location}...")
    print("=" * 60)

    for query in search_queries:
        print(f"\nQuery: {query}")
        print("-" * 60)
        places = fetch_all_pages(query, api_key, max_pages=args.max_pages)

        new_count = 0
        for place in places:
            place_id = place.get("id")
            if place_id and place_id not in seen_ids:
                seen_ids.add(place_id)
                all_results.append(place)
                new_count += 1

        print(f"  {len(places)} results, {new_count} new (after dedup)")

    print(f"\n{'=' * 60}")
    print(f"Total unique results: {len(all_results)}")

    # Filter by review count
    filtered = []
    for p in all_results:
        reviews = p.get("userRatingCount", 0)
        if reviews < args.min_reviews:
            continue
        if args.max_reviews is not None and reviews > args.max_reviews:
            continue
        filtered.append(p)

    if args.min_reviews > 0 or args.max_reviews is not None:
        low = args.min_reviews
        high = args.max_reviews if args.max_reviews is not None else "unlimited"
        print(f"After filtering ({low}-{high} reviews): {len(filtered)}")

    # Sort by reviews descending, then rating descending
    filtered.sort(key=lambda p: (p.get("userRatingCount", 0), p.get("rating", 0)), reverse=True)

    # Build rows
    columns = ["Name", "Rating", "Reviews", "Address", "Website"]

    rows = []
    for p in filtered:
        name = p.get("displayName", {}).get("text", "Unknown")
        rating = p.get("rating", 0)
        reviews = p.get("userRatingCount", 0)
        address = p.get("formattedAddress", "")
        website = p.get("websiteUri", "")
        rows.append([name, rating, reviews, address, website])

    # Output filename
    if args.output:
        filename = args.output
    else:
        safe_industry = args.industry.replace(" ", "-")
        safe_location = args.location.replace(" ", "-")
        date_str = datetime.now().strftime("%Y-%m-%d")
        filename = f"{safe_industry}-{safe_location}-{date_str}.csv"

    # Write CSV
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        writer.writerows(rows)

    print(f"\nSaved {len(rows)} results to {filename}")


if __name__ == "__main__":
    main()
