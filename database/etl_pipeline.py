"""
================================================================================
ETL PIPELINE: CSV → SQLite Relational Database
================================================================================
Author: Germán Falcioni
Date: October 2025

PURPOSE:
Load and transform 130K+ wine reviews from a flat CSV into a normalized
SQLite database with 6 related tables, enforcing referential integrity
and data validation throughout the process.

PIPELINE:
  Phase 0 — Create database schema (6 tables with FK constraints)
  Phase 1 — Read and clean CSV
  Phase 2 — Extract unique entities (countries, varieties, tasters, etc.)
  Phase 3 — Load independent tables (countries, varieties, tasters)
  Phase 4 — Load dependent tables (regions, wineries)
  Phase 5 — Load central fact table (wines)
  Phase 6 — Validate referential integrity

USAGE:
  python etl_pipeline.py

REQUIREMENTS:
  - pandas, sqlite3 (standard library)
  - schema.sql in the same directory
  - ../data/130wine.csv
================================================================================
"""

import sqlite3
import pandas as pd
import sys

print("=" * 70)
print("ETL PIPELINE: Wine Reviews → Relational Database")
print("=" * 70)

# =============================================================================
# CONFIGURATION
# =============================================================================
DB_NAME = 'vinos.db'
CSV_FILE = '../data/130wine.csv'
SQL_SCRIPT = 'schema.sql'

# =============================================================================
# PHASE 0: CREATE DATABASE SCHEMA
# =============================================================================
print("\nPhase 0: Creating database schema...")

try:
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON")

    with open(SQL_SCRIPT, 'r', encoding='utf-8') as f:
        sql_script = f.read()
        cursor.executescript(sql_script)

    print("  OK — 6-table schema created successfully")

except FileNotFoundError:
    print(f"  ERROR: {SQL_SCRIPT} not found")
    print(f"  Make sure schema.sql is in the same directory")
    sys.exit(1)
except Exception as e:
    print(f"  ERROR creating schema: {e}")
    sys.exit(1)

# =============================================================================
# PHASE 1: READ AND CLEAN CSV
# =============================================================================
print("\nPhase 1: Reading and cleaning CSV...")

try:
    df = pd.read_csv(
        CSV_FILE,
        on_bad_lines='skip',
        encoding='utf-8',
        low_memory=False
    )

    # Clean column names
    df.columns = [col.strip().rstrip(';').strip() for col in df.columns]
    df = df.loc[:, ~df.columns.duplicated()]
    df = df.loc[:, df.columns.notna() & (df.columns != '')]

    print(f"  OK — CSV loaded: {len(df):,} records")

    # Filter: remove rows without valid scores
    df['points'] = pd.to_numeric(df['points'], errors='coerce')
    df_clean = df.dropna(subset=['points']).copy()

    # Convert price to numeric
    if 'price' in df_clean.columns:
        df_clean.loc[:, 'price'] = pd.to_numeric(df_clean['price'], errors='coerce')

    print(f"  OK — Usable records (valid scores): {len(df_clean):,}")

    # Strip whitespace from text columns
    for col in ['country', 'variety', 'winery', 'taster_name', 'title', 'region_1', 'province']:
        if col in df_clean.columns:
            df_clean.loc[:, col] = df_clean[col].str.strip()

    print("  OK — Text fields cleaned")

    if len(df_clean) == 0:
        print("  ERROR: No valid records after cleaning")
        sys.exit(1)

except FileNotFoundError:
    print(f"  ERROR: {CSV_FILE} not found")
    print(f"  Make sure 130wine.csv is in the data/ directory")
    sys.exit(1)
except Exception as e:
    print(f"  ERROR reading CSV: {e}")
    sys.exit(1)

# =============================================================================
# PHASE 2: EXTRACT UNIQUE ENTITIES
# =============================================================================
print("\nPhase 2: Extracting unique entities...")

countries = df_clean['country'].dropna().unique()
varieties = df_clean['variety'].dropna().unique()

tasters_df = df_clean[['taster_name', 'taster_twitter_handle']].dropna(
    subset=['taster_name']
).groupby('taster_name', as_index=False).first()

df_clean.loc[:, 'region_final'] = df_clean['region_1'].fillna(df_clean['province'])
regions_df = df_clean[['region_final', 'country']].dropna().drop_duplicates()

wineries_df = df_clean[['winery', 'region_final']].dropna(subset=['winery']).drop_duplicates()

print(f"  {len(countries)} countries")
print(f"  {len(varieties)} varieties")
print(f"  {len(tasters_df)} tasters")
print(f"  {len(regions_df)} regions")
print(f"  {len(wineries_df)} wineries")

# =============================================================================
# PHASE 3: LOAD INDEPENDENT TABLES
# =============================================================================
print("\nPhase 3: Loading independent tables...")

try:
    country_map = {}
    variety_map = {}
    taster_map = {}

    # COUNTRIES
    print("  Inserting countries...", end=" ")
    for country in countries:
        cursor.execute("INSERT INTO countries (country_name) VALUES (?)", (country,))
        country_map[country] = cursor.lastrowid
    print(f"OK — {len(countries)}")

    # VARIETIES
    print("  Inserting varieties...", end=" ")
    for variety in varieties:
        cursor.execute("INSERT INTO varieties (variety_name) VALUES (?)", (variety,))
        variety_map[variety] = cursor.lastrowid
    print(f"OK — {len(varieties)}")

    # TASTERS
    print("  Inserting tasters...", end=" ")
    for _, row in tasters_df.iterrows():
        cursor.execute(
            "INSERT INTO tasters (taster_name, taster_twitter_handle) VALUES (?, ?)",
            (row['taster_name'], row.get('taster_twitter_handle'))
        )
        taster_map[row['taster_name']] = cursor.lastrowid
    print(f"OK — {len(tasters_df)}")

    conn.commit()

except Exception as e:
    conn.rollback()
    print(f"\n  ERROR in Phase 3: {e}")
    sys.exit(1)

# =============================================================================
# PHASE 4: LOAD DEPENDENT TABLES
# =============================================================================
print("\nPhase 4: Loading dependent tables...")

try:
    region_map = {}
    winery_map = {}

    # REGIONS
    print("  Inserting regions...", end=" ")
    for _, row in regions_df.iterrows():
        id_country = country_map.get(row['country'])
        if id_country:
            cursor.execute(
                "INSERT INTO regions (region_name, id_country) VALUES (?, ?)",
                (row['region_final'], id_country)
            )
            region_map[(row['region_final'], row['country'])] = cursor.lastrowid
    print(f"OK — {len(regions_df)}")

    # WINERIES
    print("  Inserting wineries...", end=" ")
    for _, row in wineries_df.iterrows():
        id_region = None
        if pd.notna(row['region_final']):
            mask = df_clean['winery'] == row['winery']
            if mask.any():
                winery_country = df_clean.loc[mask, 'country'].iloc[0]
                id_region = region_map.get((row['region_final'], winery_country))

        cursor.execute(
            "INSERT INTO wineries (winery_name, id_region) VALUES (?, ?)",
            (row['winery'], id_region)
        )
        winery_map[row['winery']] = cursor.lastrowid
    print(f"OK — {len(wineries_df)}")

    conn.commit()

except Exception as e:
    conn.rollback()
    print(f"\n  ERROR in Phase 4: {e}")
    sys.exit(1)

# =============================================================================
# PHASE 5: LOAD CENTRAL TABLE (WINES)
# =============================================================================
print("\nPhase 5: Loading wines table...")
print("  (This may take a moment...)")

try:
    wines_inserted = 0
    wines_skipped = 0

    records = df_clean.to_dict('records')

    for i, record in enumerate(records):
        try:
            country_value = record.get('country')
            variety_value = record.get('variety')

            if pd.isna(country_value) or pd.isna(variety_value):
                wines_skipped += 1
                continue

            id_country = country_map.get(country_value)
            id_variety = variety_map.get(variety_value)

            if not id_country or not id_variety:
                wines_skipped += 1
                continue

            taster_value = record.get('taster_name')
            id_taster = taster_map.get(taster_value) if pd.notna(taster_value) else None

            region_value = record.get('region_final')
            id_region = region_map.get((region_value, country_value)) if pd.notna(region_value) else None

            winery_value = record.get('winery')
            id_winery = winery_map.get(winery_value) if pd.notna(winery_value) else None

            title = record.get('title', '')
            points = int(record['points'])
            price = float(record['price']) if pd.notna(record.get('price')) else None
            description = record.get('description', '')

            cursor.execute("""
                INSERT INTO wines
                (title, points, price, description, id_country, id_variety,
                 id_region, id_winery, id_taster)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (title, points, price, description, id_country, id_variety,
                  id_region, id_winery, id_taster))

            wines_inserted += 1

            if wines_inserted % 500 == 0:
                print(f"  Processed: {wines_inserted:,} wines...")

        except Exception:
            wines_skipped += 1
            continue

    conn.commit()

    print(f"\n  OK — {wines_inserted:,} wines inserted successfully")
    if wines_skipped > 0:
        print(f"  WARNING: {wines_skipped} wine(s) skipped due to errors")

except Exception as e:
    conn.rollback()
    print(f"\n  ERROR in Phase 5: {e}")
    sys.exit(1)

# =============================================================================
# PHASE 6: VALIDATION
# =============================================================================
print("\nPhase 6: Validating database integrity...")

cursor.execute("SELECT COUNT(*) FROM countries")
total_countries = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM varieties")
total_varieties = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM tasters")
total_tasters = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM regions")
total_regions = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM wineries")
total_wineries = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM wines")
total_wines = cursor.fetchone()[0]

print("\n  Load summary:")
print(f"    Countries:  {total_countries:>5,}")
print(f"    Varieties:  {total_varieties:>5,}")
print(f"    Tasters:    {total_tasters:>5,}")
print(f"    Regions:    {total_regions:>5,}")
print(f"    Wineries:   {total_wineries:>5,}")
print(f"    Wines:      {total_wines:>5,}")

# Check referential integrity
cursor.execute("""
    SELECT COUNT(*) FROM wines w
    LEFT JOIN countries c ON w.id_country = c.id_country
    WHERE c.id_country IS NULL
""")
broken_refs = cursor.fetchone()[0]

if broken_refs > 0:
    print(f"\n  WARNING: {broken_refs} wines with broken references")
else:
    print("\n  OK — Referential integrity verified: 0 broken references")

# Score statistics
cursor.execute("SELECT MIN(points), MAX(points), AVG(points) FROM wines")
min_p, max_p, avg_p = cursor.fetchone()
print(f"  OK — Score range: {min_p}–{max_p} (avg: {avg_p:.2f})")

conn.close()

print("\n" + "=" * 70)
print("ETL PIPELINE COMPLETED SUCCESSFULLY")
print("=" * 70)
print(f"\nDatabase ready: {DB_NAME}")
print(f"Total wines loaded: {total_wines:,}")
print("\nNext steps:")
print("  1. Run advanced_analysis.R for strategic analysis")
print("  2. Open interactive/wine_analyzer.html for exploration")
print("=" * 70)
