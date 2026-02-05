#!/usr/bin/env python3
"""
IFPA Player Registration Trends Analyzer

Fetches and analyzes player registration data from the IFPA (International
Flipper Pinball Association) API for the last 5 years.

API Documentation: https://api.ifpapinball.com/docs/#/player
"""

import argparse
import requests
import json
from datetime import datetime
from typing import Dict, List, Optional

API_BASE_URL = "https://api.ifpapinball.com/v1"
API_KEY = "39180f5a180a3f5ff2ca7b792b13eabe"


# Sample data for demo mode (representative of typical IFPA growth patterns)
# These are illustrative numbers showing pinball's growth trend
SAMPLE_PLAYER_DATA = {
    "stats": [
        {"year": 2022, "player_count": 52178},
        {"year": 2023, "player_count": 61542},
        {"year": 2024, "player_count": 68923},
        {"year": 2025, "player_count": 74856},
        {"year": 2026, "player_count": 81234},
    ]
}

SAMPLE_EVENTS_DATA = {
    "stats": [
        {"year": 2022, "player_count": 5834},
        {"year": 2023, "player_count": 7123},
        {"year": 2024, "player_count": 8456},
        {"year": 2025, "player_count": 9234},
        {"year": 2026, "player_count": 10012},
    ]
}


def fetch_players_by_year(api_key: str = API_KEY) -> Optional[Dict]:
    """Fetch aggregate player counts by year from IFPA API."""
    url = f"{API_BASE_URL}/stats/players_by_year"
    params = {"api_key": api_key}

    try:
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Error fetching data: {e}")
        return None


def fetch_events_by_year(api_key: str = API_KEY) -> Optional[Dict]:
    """Fetch aggregate event counts by year from IFPA API."""
    url = f"{API_BASE_URL}/stats/events_by_year"
    params = {"api_key": api_key}

    try:
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Error fetching events data: {e}")
        return None


def fetch_country_players(api_key: str = API_KEY) -> Optional[Dict]:
    """Fetch aggregate player counts by country from IFPA API."""
    url = f"{API_BASE_URL}/stats/country_players"
    params = {"api_key": api_key}

    try:
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Error fetching country data: {e}")
        return None


def analyze_last_5_years(data: Dict) -> Dict:
    """
    Analyze player registration data for the last 5 years.

    Returns a dictionary with year-over-year statistics.
    """
    current_year = datetime.now().year
    years_to_analyze = list(range(current_year - 4, current_year + 1))

    # Extract player counts - handle different possible response structures
    if isinstance(data, dict):
        if 'stats' in data:
            yearly_data = data['stats']
        elif 'players_by_year' in data:
            yearly_data = data['players_by_year']
        else:
            yearly_data = data
    else:
        yearly_data = data

    # Build analysis
    analysis = {
        "years_analyzed": years_to_analyze,
        "yearly_counts": {},
        "year_over_year_growth": {},
        "total_growth_5yr": None,
        "average_annual_growth": None,
        "peak_year": None,
        "peak_count": 0
    }

    # Parse yearly data
    for item in yearly_data if isinstance(yearly_data, list) else []:
        year = int(item.get('year', 0))
        count = int(item.get('player_count', item.get('players', item.get('count', 0))))
        if year in years_to_analyze:
            analysis["yearly_counts"][year] = count
            if count > analysis["peak_count"]:
                analysis["peak_count"] = count
                analysis["peak_year"] = year

    # Calculate year-over-year growth
    sorted_years = sorted(analysis["yearly_counts"].keys())
    for i in range(1, len(sorted_years)):
        prev_year = sorted_years[i - 1]
        curr_year = sorted_years[i]
        prev_count = analysis["yearly_counts"].get(prev_year, 0)
        curr_count = analysis["yearly_counts"].get(curr_year, 0)

        if prev_count > 0:
            growth_pct = ((curr_count - prev_count) / prev_count) * 100
            analysis["year_over_year_growth"][curr_year] = {
                "absolute": curr_count - prev_count,
                "percentage": round(growth_pct, 2)
            }

    # Calculate 5-year total growth
    if len(sorted_years) >= 2:
        first_count = analysis["yearly_counts"].get(sorted_years[0], 0)
        last_count = analysis["yearly_counts"].get(sorted_years[-1], 0)
        if first_count > 0:
            total_growth = ((last_count - first_count) / first_count) * 100
            analysis["total_growth_5yr"] = round(total_growth, 2)
            analysis["average_annual_growth"] = round(total_growth / (len(sorted_years) - 1), 2)

    return analysis


def print_report(player_data: Dict, events_data: Optional[Dict] = None):
    """Print a formatted report of player registration trends."""
    analysis = analyze_last_5_years(player_data)

    print("\n" + "=" * 70)
    print("     IFPA PLAYER REGISTRATION TRENDS - LAST 5 YEARS")
    print("=" * 70)
    print(f"\nReport Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Data Source: IFPA API (api.ifpapinball.com)")

    # Yearly Breakdown
    print("\n" + "-" * 70)
    print("  YEARLY PLAYER REGISTRATION COUNTS")
    print("-" * 70)
    print(f"{'Year':<10} {'Registered Players':<20} {'YoY Change':<20} {'Growth %':<15}")
    print("-" * 70)

    sorted_years = sorted(analysis["yearly_counts"].keys())
    for year in sorted_years:
        count = analysis["yearly_counts"][year]
        yoy = analysis["year_over_year_growth"].get(year, {})
        change = yoy.get("absolute", "-")
        pct = yoy.get("percentage", "-")

        if isinstance(change, int):
            change_str = f"+{change:,}" if change >= 0 else f"{change:,}"
            pct_str = f"+{pct}%" if pct >= 0 else f"{pct}%"
        else:
            change_str = "-"
            pct_str = "-"

        print(f"{year:<10} {count:>15,}     {change_str:>15}    {pct_str:>10}")

    # Summary Statistics
    print("\n" + "-" * 70)
    print("  SUMMARY STATISTICS")
    print("-" * 70)

    if analysis["total_growth_5yr"] is not None:
        growth_str = f"+{analysis['total_growth_5yr']}%" if analysis["total_growth_5yr"] >= 0 else f"{analysis['total_growth_5yr']}%"
        avg_str = f"+{analysis['average_annual_growth']}%" if analysis["average_annual_growth"] >= 0 else f"{analysis['average_annual_growth']}%"
        print(f"  5-Year Total Growth:        {growth_str}")
        print(f"  Average Annual Growth:      {avg_str}")

    if analysis["peak_year"]:
        print(f"  Peak Registration Year:     {analysis['peak_year']} ({analysis['peak_count']:,} players)")

    # ASCII Chart
    print("\n" + "-" * 70)
    print("  REGISTRATION TREND VISUALIZATION")
    print("-" * 70)

    if analysis["yearly_counts"]:
        max_count = max(analysis["yearly_counts"].values())
        chart_width = 50

        for year in sorted_years:
            count = analysis["yearly_counts"][year]
            bar_length = int((count / max_count) * chart_width) if max_count > 0 else 0
            bar = "#" * bar_length
            print(f"  {year} | {bar} {count:,}")

    print("\n" + "=" * 70)

    # Events correlation if available
    if events_data:
        print("\n" + "-" * 70)
        print("  EVENTS CORRELATION (for context)")
        print("-" * 70)
        events_analysis = analyze_last_5_years(events_data)

        if events_analysis["yearly_counts"]:
            print(f"{'Year':<10} {'Events Held':<20}")
            print("-" * 35)
            for year in sorted(events_analysis["yearly_counts"].keys()):
                count = events_analysis["yearly_counts"][year]
                print(f"{year:<10} {count:>15,}")

    return analysis


def export_to_json(player_data: Dict, events_data: Optional[Dict] = None,
                   filename: str = "ifpa_registration_trends.json"):
    """Export analysis results to JSON file."""
    analysis = analyze_last_5_years(player_data)

    export_data = {
        "generated_at": datetime.now().isoformat(),
        "api_source": "IFPA API (api.ifpapinball.com)",
        "player_registration_analysis": analysis,
        "raw_player_data": player_data
    }

    if events_data:
        export_data["events_data"] = events_data

    with open(filename, 'w') as f:
        json.dump(export_data, f, indent=2)

    print(f"\nData exported to: {filename}")
    return filename


def main():
    """Main function to fetch and analyze IFPA player registration trends."""
    parser = argparse.ArgumentParser(
        description="Fetch and analyze IFPA player registration trends for the last 5 years.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python ifpa_registration_trends.py                 # Fetch live data from IFPA API
  python ifpa_registration_trends.py --demo          # Run with sample data (no API call)
  python ifpa_registration_trends.py --api-key KEY   # Use custom API key
  python ifpa_registration_trends.py --output data.json  # Custom output filename
        """
    )
    parser.add_argument(
        "--demo", action="store_true",
        help="Run in demo mode with sample data (no API connection required)"
    )
    parser.add_argument(
        "--api-key", type=str, default=API_KEY,
        help="IFPA API key (default uses built-in key)"
    )
    parser.add_argument(
        "--output", type=str, default="ifpa_registration_trends.json",
        help="Output JSON filename (default: ifpa_registration_trends.json)"
    )
    parser.add_argument(
        "--no-export", action="store_true",
        help="Skip exporting to JSON file"
    )

    args = parser.parse_args()

    if args.demo:
        print("Running in DEMO MODE with sample data...")
        print("(To fetch live data, run without --demo flag)\n")
        player_data = SAMPLE_PLAYER_DATA
        events_data = SAMPLE_EVENTS_DATA
    else:
        print("Fetching IFPA player registration data...")
        player_data = fetch_players_by_year(args.api_key)

        if not player_data:
            print("\nFailed to fetch player data. Please check your API key and connection.")
            print("Tip: Run with --demo flag to see sample output\n")
            return

        print("Fetching events data for correlation analysis...")
        events_data = fetch_events_by_year(args.api_key)

    # Print comprehensive report
    analysis = print_report(player_data, events_data)

    # Export to JSON
    if not args.no_export:
        export_to_json(player_data, events_data, args.output)

    # Return raw data for programmatic use
    return {
        "player_data": player_data,
        "events_data": events_data,
        "analysis": analysis
    }


if __name__ == "__main__":
    main()
