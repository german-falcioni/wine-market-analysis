-- ============================================================================
-- RELATIONAL DATABASE SCHEMA — Wine Market Analysis
-- ============================================================================
-- Author: Germán Falcioni
-- Date: October 2025
--
-- PURPOSE: Normalized schema (6 tables) to store and analyze 130K+ wine
-- reviews from WineEnthusiast, with referential integrity and indexing
-- for efficient analytical queries.
-- ============================================================================

-- ============================================================================
-- TABLE 1: COUNTRIES
-- ============================================================================
-- Wine-producing countries
-- Cardinality: ~44 unique countries in the dataset
-- Relations: 1:N with wines, 1:N with regions
-- ============================================================================

CREATE TABLE countries (
    id_country INTEGER PRIMARY KEY AUTOINCREMENT,
    country_name TEXT NOT NULL UNIQUE
);

CREATE INDEX idx_country_name ON countries(country_name);

-- ============================================================================
-- TABLE 2: VARIETIES (Grape varieties)
-- ============================================================================
-- Cardinality: ~615 unique varieties
-- Relations: 1:N with wines
-- ============================================================================

CREATE TABLE varieties (
    id_variety INTEGER PRIMARY KEY AUTOINCREMENT,
    variety_name TEXT NOT NULL UNIQUE
);

CREATE INDEX idx_variety_name ON varieties(variety_name);

-- ============================================================================
-- TABLE 3: TASTERS (Professional reviewers)
-- ============================================================================
-- Cardinality: ~29 professional tasters
-- Relations: 1:N with wines
-- ============================================================================

CREATE TABLE tasters (
    id_taster INTEGER PRIMARY KEY AUTOINCREMENT,
    taster_name TEXT NOT NULL UNIQUE,
    taster_twitter_handle TEXT
);

CREATE INDEX idx_taster_name ON tasters(taster_name);

-- ============================================================================
-- TABLE 4: REGIONS (Wine-producing regions)
-- ============================================================================
-- Dependent on countries
-- Relations: N:1 with countries, 1:N with wineries
-- ============================================================================

CREATE TABLE regions (
    id_region INTEGER PRIMARY KEY AUTOINCREMENT,
    region_name TEXT NOT NULL,
    id_country INTEGER,
    FOREIGN KEY (id_country) REFERENCES countries(id_country)
);

CREATE INDEX idx_region_name ON regions(region_name);
CREATE INDEX idx_region_country ON regions(id_country);

-- ============================================================================
-- TABLE 5: WINERIES (Wine producers)
-- ============================================================================
-- Dependent on regions
-- Relations: N:1 with regions, 1:N with wines
-- ============================================================================

CREATE TABLE wineries (
    id_winery INTEGER PRIMARY KEY AUTOINCREMENT,
    winery_name TEXT NOT NULL,
    id_region INTEGER,
    FOREIGN KEY (id_region) REFERENCES regions(id_region)
);

CREATE INDEX idx_winery_name ON wineries(winery_name);

-- ============================================================================
-- TABLE 6: WINES (Central fact table)
-- ============================================================================
-- Main table with all wine reviews
-- Relations: N:1 with countries, varieties, regions, wineries, tasters
-- ============================================================================

CREATE TABLE wines (
    id_wine INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    points INTEGER NOT NULL,
    price REAL,
    description TEXT,
    id_country INTEGER NOT NULL,
    id_variety INTEGER NOT NULL,
    id_region INTEGER,
    id_winery INTEGER,
    id_taster INTEGER,
    FOREIGN KEY (id_country) REFERENCES countries(id_country),
    FOREIGN KEY (id_variety) REFERENCES varieties(id_variety),
    FOREIGN KEY (id_region) REFERENCES regions(id_region),
    FOREIGN KEY (id_winery) REFERENCES wineries(id_winery),
    FOREIGN KEY (id_taster) REFERENCES tasters(id_taster)
);

CREATE INDEX idx_wines_country ON wines(id_country);
CREATE INDEX idx_wines_variety ON wines(id_variety);
CREATE INDEX idx_wines_points ON wines(points);
CREATE INDEX idx_wines_price ON wines(price);
