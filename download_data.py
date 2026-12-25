"""
Downloads a real, open World Bank dataset for the dashboard.
Dataset: World Development Indicators, 2000-2024.
License: CC BY 4.0 (credit World Bank; original indicators are attributed in README).
Run: python download_data.py
"""
from pathlib import Path
import time
import requests
import pandas as pd

OUT = Path("data/world_bank_employment_indicators.csv")
START_YEAR, END_YEAR = 2000, 2024

INDICATORS = {
    "unemployment_rate": "SL.UEM.TOTL.ZS",
    "youth_unemployment_rate": "SL.UEM.1524.ZS",
    "labor_force_participation": "SL.TLF.CACT.ZS",
    "labor_force_total": "SL.TLF.TOTL.IN",
    "employment_to_population": "SL.EMP.TOTL.SP.ZS",
    "female_labor_participation": "SL.TLF.CACT.FE.ZS",
    "male_labor_participation": "SL.TLF.CACT.MA.ZS",
    "population_total": "SP.POP.TOTL",
    "gdp_per_capita": "NY.GDP.PCAP.CD",
    "secondary_enrollment": "SE.SEC.ENRR",
}

BASE = "https://api.worldbank.org/v2"


def get_country_metadata():
    """Fetch real Region and Income Group metadata for every country from World Bank."""
    url = f"{BASE}/country"
    params = {"format": "json", "per_page": 400}
    response = requests.get(url, params=params, timeout=90)
    response.raise_for_status()
    payload = response.json()

    if not isinstance(payload, list) or len(payload) < 2 or not payload[1]:
        raise RuntimeError("Could not fetch country metadata from World Bank API.")

    rows = []
    for item in payload[1]:
        iso3 = item.get("id", "")
        region_val = (item.get("region") or {}).get("value", "")
        income_val = (item.get("incomeLevel") or {}).get("value", "")

        # Skip World Bank regional/income aggregates
        if not iso3 or len(iso3) != 3 or region_val == "Aggregates":
            continue

        rows.append({
            "iso3": iso3,
            "country": item.get("name"),
            "region": region_val,
            "income_group": income_val,
        })

    return pd.DataFrame(rows)


def get_indicator(name, code):
    url = f"{BASE}/country/all/indicator/{code}"
    params = {"date": f"{START_YEAR}:{END_YEAR}", "format": "json", "per_page": 20000}
    response = requests.get(url, params=params, timeout=90)
    response.raise_for_status()
    payload = response.json()

    if not isinstance(payload, list) or len(payload) < 2 or payload[1] is None:
        print(f"Warning: no data returned for {name} ({code})")
        return pd.DataFrame(columns=["iso3", "year", name])

    rows = []
    for item in payload[1]:
        iso3 = item.get("countryiso3code", "")
        if not iso3 or len(iso3) != 3:
            continue
        rows.append({
            "iso3": iso3,
            "year": int(item["date"]),
            name: item.get("value"),
        })

    return pd.DataFrame(rows)


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)

    print("Downloading country metadata (Region & Income Group)...")
    meta = get_country_metadata()
    print(f"Fetched metadata for {len(meta):,} countries.")

    merged = None
    for name, code in INDICATORS.items():
        print(f"Downloading {name} ({code})...")
        frame = get_indicator(name, code)
        if merged is None:
            merged = frame
        else:
            merged = merged.merge(frame, on=["iso3", "year"], how="outer")
        time.sleep(0.15)

    if merged is None or merged.empty:
        raise RuntimeError("No data was downloaded. Check your internet connection.")

    # Merge real country names, regions, and income groups (inner join drops aggregates)
    merged = meta.merge(merged, on="iso3", how="inner")

    first_cols = ["country", "iso3", "year", "region", "income_group"]
    other_cols = [c for c in INDICATORS.keys() if c in merged.columns]
    merged = merged[first_cols + other_cols]

    merged = merged.sort_values(["country", "year"]).reset_index(drop=True)
    merged.to_csv(OUT, index=False)

    print(f"\nSaved {len(merged):,} rows and {len(merged.columns)} columns to {OUT}")
    print(f"Regions found: {merged['region'].nunique()} -> {sorted(merged['region'].dropna().unique().tolist())}")
    print(f"Income Groups found: {merged['income_group'].nunique()} -> {sorted(merged['income_group'].dropna().unique().tolist())}")


if __name__ == "__main__":
    main()