# Google Maps Lead Finder

Find business leads from Google Maps for any location and industry. Outputs a CSV with business name, rating, reviews, address, and website.

## Disclaimer

This tool uses the [Google Places API](https://developers.google.com/maps/documentation/places/web-service/overview). By using this tool, you agree to comply with the [Google Maps Platform Terms of Service](https://cloud.google.com/maps-platform/terms). It is your responsibility to review and adhere to these terms, including any restrictions on data usage, storage, and display.

You must provide your own Google Maps API key. You are solely responsible for any API usage costs incurred. Google charges per API request — see [Google Maps pricing](https://developers.google.com/maps/billing-and-pricing/pricing) for details.

This tool is provided as-is for educational and research purposes. The authors are not responsible for how it is used or any consequences arising from its use.

## Features

- Search any industry in any location
- Sub-area searching for better coverage in large cities
- Deduplication by Google Place ID
- Filter by review count (min/max)
- Date-stamped CSV output

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Get a [Google Maps API key](https://console.cloud.google.com/apis/credentials) with the Places API enabled.

3. Create a `.env` file:
   ```bash
   cp .env.example .env
   ```
   Then add your API key to `.env`.

## Usage

Basic search:
```bash
python lead_finder.py --location "Manchester" --industry "driving instructor"
```

Search across sub-areas for better coverage:
```bash
python lead_finder.py --location "London" --industry "plumber" --areas "North,South,East,West,Central"
```

Filter by review count:
```bash
python lead_finder.py --location "London" --industry "driving instructor" --min-reviews 5 --max-reviews 25
```

Custom output filename:
```bash
python lead_finder.py --location "London" --industry "tutor" --output results.csv
```

## CLI Options

| Option | Description | Default |
|---|---|---|
| `--location` | Location to search (required) | — |
| `--industry` | Industry/business type (required) | — |
| `--areas` | Comma-separated sub-areas | just the location |
| `--min-reviews` | Minimum review count | 0 |
| `--max-reviews` | Maximum review count | no limit |
| `--max-pages` | Max API pages per area | 10 |
| `--output` | Custom output filename | auto-generated |

## Output

CSV file with columns: Name, Rating, Reviews, Address, Website. Results are sorted by review count descending, then rating.

## License

MIT — see [LICENSE](LICENSE).
