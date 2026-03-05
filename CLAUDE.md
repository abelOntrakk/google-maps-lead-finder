# Google Maps Lead Finder

A CLI tool that finds business leads from Google Maps for any location and industry.

## Tech Stack
- Python 3
- Google Places API (v1, Text Search)
- python-dotenv for config

## How to Run
```bash
pip install -r requirements.txt
cp .env.example .env  # Add your Google Maps API key
python lead_finder.py --location "London" --industry "plumber"
```

## Key Files
- `lead_finder.py` — the single CLI script (search, dedup, filtering, CSV output)
- `.env` — stores `GOOGLE_MAPS_API_KEY` (not committed)

## Notes
- The Google Places API returns max 20 results per page; pagination uses `nextPageToken`
- Results are deduplicated by place ID when searching multiple sub-areas
