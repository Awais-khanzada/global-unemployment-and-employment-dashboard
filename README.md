# Global Employment & Unemployment Dashboard

## Project overview
An interactive data-visualization dashboard built with Python, Pandas, NumPy, Matplotlib, Seaborn, and Streamlit. It explores labor-market indicators for countries across 2000–2024.

## Dataset
The project downloads a real dataset from the **World Bank World Development Indicators (WDI)** API. It combines these indicators:

| Dashboard column | World Bank indicator |
|---|---|
| unemployment_rate | SL.UEM.TOTL.ZS |
| youth_unemployment_rate | SL.UEM.1524.ZS |
| labor_force_participation | SL.TLF.CACT.ZS |
| labor_force_total | SL.TLF.TOTL.IN |
| employment_to_population | SL.EMP.TOTL.SP.ZS |
| female_labor_participation | SL.TLF.CACT.FE.ZS |
| male_labor_participation | SL.TLF.CACT.MA.ZS |
| population_total | SP.POP.TOTL |
| gdp_per_capita | NY.GDP.PCAP.CD |
| secondary_enrollment | SE.SEC.ENRR |

Source: https://data.worldbank.org/
API documentation: https://datahelpdesk.worldbank.org/knowledgebase/articles/889392-about-the-indicators-api-documentation
License: World Bank WDI data is generally provided under **CC BY 4.0**. Credit: World Bank, World Development Indicators. Indicator source notes and terms should be checked on the individual indicator pages.

The downloader saves the combined file as `data/world_bank_employment_indicators.csv`. The project is designed to produce a multi-country dataset with more than 1,000 country-year rows and 10+ columns. Some indicators have missing values; these are real gaps in the source and are retained for cleaning/EDA.

## Installation and run
1. Install Python 3.10 or newer.
2. Open a terminal in the project folder.
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Download the dataset:
   ```bash
   python download_data.py
   ```
5. Start the dashboard:
   ```bash
   streamlit run app.py
   ```

An internet connection is required for the first dataset download.

## Dashboard features
- KPI cards: total records, countries, average unemployment, highest unemployment.
- Filters: region, income group, country multi-select, year range, unemployment numerical range, and country keyword search.
- Reset filters button.
- All charts use the same filtered dataframe and update together.
- Filtered data can be viewed and downloaded.

## Required charts
1. Pie chart — countries by income group.
2. Histogram — unemployment-rate distribution.
3. Line chart — average unemployment rate over time.
4. Bar chart — average unemployment rate by region.
5. Scatter plot — GDP per capita versus unemployment rate.
6. Box plot — unemployment spread by income group.
7. Heatmap — correlation between numerical indicators.
8. Area chart — labor-market participation trends.
9. Count plot — country-year records by region.
10. Violin plot — youth unemployment distribution by income group.

## Data cleaning and preparation
The downloader:
- retrieves ten indicators from the World Bank API;
- merges them by country code and year;
- excludes aggregate regions and income groups;
- sorts records by country and year;
- keeps missing values visible for analysis.
The dashboard converts numeric columns to numeric types and removes duplicate country-year records.

## Folder structure
```text
dashboard_project/
├── data/
│   └── world_bank_employment_indicators.csv  # created by download_data.py
├── notebooks/
│   └── analysis.ipynb
├── app.py
├── charts.py
├── filters.py
├── download_data.py
├── requirements.txt
└── README.md
```

## Main insights
Insights should be written after running the dashboard and examining the downloaded data. Do not invent findings before analyzing the actual downloaded dataset.

## Demo guide (5–10 minutes)
1. Introduce the dashboard and dataset source.
2. Show the KPI cards.
3. Apply region, country, and year filters.
4. Explain at least three charts.
5. Show that all charts update together.
6. Open the filtered data table and download CSV.
7. Briefly explain data cleaning and limitations.

## Academic integrity note
This is a starter project. Review the code, run it, verify the dataset size and source metadata, and be prepared to explain each part in your own words. Confirm the dataset with your instructor before final submission, as required in the project brief.
