CMS Template Builder (Internal Tool)
Purpose

Internal web tool to generate CMS upload templates for e-commerce listings.
Users select an attribute template, provide product URLs (single or batch), auto-populate fields using scraping + LLM extraction, manually review/select values, and export the final CMS-ready CSV.

Folder Structure

app.py
Streamlit UI (forms, tables, user interaction)

services/
Backend logic (scraping, LLM extraction, data merging)

schemas/
Attribute templates / CMS schemas (JSON/YAML)

outputs/
Exported CSV files

How to Run (later)

Activate virtual environment

Run Streamlit app from project root

Next Steps

Load attribute templates into UI

Build single-SKU input flow

Integrate Crawl4AI scraping

Add LLM-based attribute mapping

Build review + export table