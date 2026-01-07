from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse


# -----------------------------
# Unified scrape result
# -----------------------------
@dataclass(frozen=True)
class ScrapeResult:
    url: str
    site_key: str
    method_used: str
    text: str


# -----------------------------
# Helpers
# -----------------------------
def _project_root() -> Path:
    # services/ -> cms_template_builder/
    return Path(__file__).resolve().parents[1]


def _load_site_profiles() -> dict:
    profiles_path = _project_root() / "schemas" / "site_profiles.json"
    if not profiles_path.exists():
        return {}
    with profiles_path.open("r", encoding="utf-8") as f:
        return json.load(f)


def _detect_site_key(url: str) -> str:
    """
    Very simple domain-based site detection.
    Extend later if needed.
    """
    netloc = urlparse(url).netloc.lower()

    if "sharafdg" in netloc:
        return "sharafdg"
    if "amazon" in netloc:
        return "amazon"
    if "noon" in netloc:
        return "noon"

    return "default"


# -----------------------------
# Scraper adapters (placeholders)
# -----------------------------
def _scrape_with_bs4(url: str) -> str:
    # Placeholder: requests + BeautifulSoup
    return ""


def _scrape_with_crawl4ai(url: str) -> str:
    # Placeholder: Crawl4AI JS-rendered scrape
    return ""


def _scrape_with_browser(url: str, profile: dict) -> str:
    # Placeholder: Playwright/Selenium with clicks based on profile
    return ""


# -----------------------------
# Orchestrator (single entry point)
# -----------------------------
def scrape_url(url: str) -> ScrapeResult:
    """
    Orchestrates scraping using fallback strategy:
    1) BS4
    2) Crawl4AI
    3) Browser (if enabled in site profile)
    """
    site_key = _detect_site_key(url)
    profiles = _load_site_profiles()
    profile = profiles.get(site_key, profiles.get("default", {}))

    # 1) Fast HTML scrape
    text = _scrape_with_bs4(url)
    if text.strip():
        return ScrapeResult(
            url=url,
            site_key=site_key,
            method_used="bs4",
            text=text,
        )

    # 2) JS-rendered scrape
    text = _scrape_with_crawl4ai(url)
    if text.strip():
        return ScrapeResult(
            url=url,
            site_key=site_key,
            method_used="crawl4ai",
            text=text,
        )

    # 3) Browser-based scrape (only if enabled)
    if profile.get("enable_clicks"):
        text = _scrape_with_browser(url, profile)
        if text.strip():
            return ScrapeResult(
                url=url,
                site_key=site_key,
                method_used="browser",
                text=text,
            )

    # Nothing worked (yet)
    return ScrapeResult(
        url=url,
        site_key=site_key,
        method_used="none",
        text="",
    )
