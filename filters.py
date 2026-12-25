import pandas as pd


def apply_filters(df, regions=None, income_groups=None, countries=None,
                  year_range=None, unemployment_range=None, keyword=""):
    out = df.copy()

    if regions is not None and len(regions) > 0:
        out = out[out["region"].isin(regions)]
    if income_groups is not None and len(income_groups) > 0:
        out = out[out["income_group"].isin(income_groups)]
    if countries:
        out = out[out["country"].isin(countries)]
    if year_range:
        out = out[out["year"].between(year_range[0], year_range[1])]
    if unemployment_range:
        low, high = unemployment_range
        out = out[out["unemployment_rate"].between(low, high)]
    if keyword and keyword.strip():
        term = keyword.strip().lower()
        out = out[out["country"].fillna("").str.lower().str.contains(term, regex=False)]

    return out