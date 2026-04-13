"""
================================================================================
EXPLORATORY DATA ANALYSIS — 130K Wine Reviews
================================================================================
Author: Germán Falcioni
Date: 2025

PURPOSE:
Initial exploration of the WineEnthusiast dataset to assess data quality,
distribution patterns, and key statistics before building the relational
database and running advanced analyses.

OUTPUTS:
- Dataset overview and quality metrics
- Top countries and varieties by volume
- Price-quality correlation (preliminary)
- Data completeness assessment
================================================================================
"""

import pandas as pd
import numpy as np

print("=" * 60)
print("EXPLORATORY DATA ANALYSIS — 130K Wine Reviews")
print("=" * 60)

try:
    # LOAD DATA
    print("\nLoading dataset...")
    df = pd.read_csv(
        '../data/130wine.csv',
        on_bad_lines='skip',
        encoding='utf-8',
        low_memory=False
    )

    print(f"Total records loaded: {len(df):,}")
    print(f"Columns: {list(df.columns)}")

    # BASIC CLEANING
    print("\nCleaning data...")

    relevant_cols = [col for col in ['country', 'points', 'price', 'variety', 'description']
                     if col in df.columns]
    print(f"Columns available for analysis: {relevant_cols}")

    df_clean = df.copy()

    if 'points' in df_clean.columns:
        df_clean['points'] = pd.to_numeric(df_clean['points'], errors='coerce')
        df_clean = df_clean.dropna(subset=['points'])
        print(f"Records with valid scores: {len(df_clean):,}")

    # DESCRIPTIVE STATISTICS
    print("\n" + "=" * 60)
    print("KEY STATISTICS")
    print("=" * 60)

    if 'points' in df_clean.columns:
        print(f"Average score: {df_clean['points'].mean():.2f}")
        print(f"Min score: {df_clean['points'].min()}")
        print(f"Max score: {df_clean['points'].max()}")
        print(f"Std deviation: {df_clean['points'].std():.2f}")

    if 'price' in df_clean.columns:
        df_clean['price'] = pd.to_numeric(df_clean['price'], errors='coerce')
        avg_price = df_clean['price'].mean()
        if not pd.isna(avg_price):
            print(f"Average price: ${avg_price:.2f}")
            print(f"Median price: ${df_clean['price'].median():.2f}")

    if 'country' in df_clean.columns:
        print(f"Unique countries: {df_clean['country'].nunique()}")

    if 'variety' in df_clean.columns:
        print(f"Unique grape varieties: {df_clean['variety'].nunique()}")

    # TOP COUNTRIES BY REVIEW COUNT
    if 'country' in df_clean.columns:
        print("\n" + "=" * 60)
        print("TOP 10 COUNTRIES BY NUMBER OF REVIEWS")
        print("=" * 60)
        top_countries = df_clean['country'].value_counts().head(10)
        for i, (country, count) in enumerate(top_countries.items(), 1):
            print(f"{i:2d}. {country}: {count:,} reviews")

    # TOP VARIETIES
    if 'variety' in df_clean.columns:
        print("\n" + "=" * 60)
        print("TOP 10 GRAPE VARIETIES")
        print("=" * 60)
        top_varieties = df_clean['variety'].value_counts().head(10)
        for i, (variety, count) in enumerate(top_varieties.items(), 1):
            print(f"{i:2d}. {variety}: {count:,} wines")

    # PRICE-QUALITY CORRELATION
    if 'price' in df_clean.columns and 'points' in df_clean.columns:
        print("\n" + "=" * 60)
        print("PRICE-QUALITY ANALYSIS")
        print("=" * 60)
        df_valid = df_clean[df_clean['price'].notna() & df_clean['points'].notna()]

        if len(df_valid) > 100:
            correlation = df_valid['price'].corr(df_valid['points'])
            print(f"Price-score correlation: {correlation:.3f}")

            percentiles = df_valid['price'].quantile([0.25, 0.5, 0.75]).values
            df_valid = df_valid.copy()
            df_valid['price_category'] = pd.cut(
                df_valid['price'],
                bins=[0, percentiles[0], percentiles[1], percentiles[2], df_valid['price'].max()],
                labels=['Budget', 'Mid-Low', 'Mid-High', 'Premium']
            )

            breakdown = df_valid.groupby('price_category', observed=True)['points'].agg(['mean', 'count'])
            print("\nAverage score by price category:")
            print(breakdown)

    # DATA QUALITY ASSESSMENT
    print("\n" + "=" * 60)
    print("DATA QUALITY ASSESSMENT")
    print("=" * 60)
    total_cells = len(df) * len(df.columns)
    null_cells = df.isnull().sum().sum()
    null_pct = (null_cells / total_cells) * 100

    print(f"Total cells: {total_cells:,}")
    print(f"Null cells: {null_cells:,}")
    print(f"Null percentage: {null_pct:.1f}%")
    print(f"Usable records: {len(df_clean):,} of {len(df):,} ({(len(df_clean)/len(df))*100:.1f}%)")

    print("\nNull count per column:")
    for col in df.columns:
        nulls = df[col].isnull().sum()
        if nulls > 0:
            print(f"  {col}: {nulls:,} ({nulls/len(df)*100:.1f}%)")

    print("\n" + "=" * 60)
    print("EXPLORATORY ANALYSIS COMPLETE")
    print("=" * 60)
    print("Data ready for ETL pipeline and advanced analysis.")

except FileNotFoundError:
    print("Error: 130wine.csv not found.")
    print("Make sure the CSV file is in the data/ directory.")
except Exception as e:
    print(f"Error during analysis: {e}")
