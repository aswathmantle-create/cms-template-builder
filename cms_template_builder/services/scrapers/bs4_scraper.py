from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional

import requests
from bs4 import BeautifulSoup


@dataclass(frozen=True)
class Bs4ScrapeResult:
    url: str
    title: str
    meta_description: str
    text: str


def _clean_text(text: Optional[str]) -> str:
    if not text:
        return ""
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def scrape_bs4(url: str, timeout: int = 20) -> Bs4ScrapeResult:
    """
    Baseline HTML scraper using Requests + BeautifulSoup.
    - No JS rendering
    - No clicks
    - Fast and stable
    """
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (X11; Linux x86_64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
    }

    response = requests.get(url, headers=headers, timeout=timeout)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "lxml")

    # Remove noise
    for tag in soup(["script", "style", "noscript", "svg", "canvas"]):
        tag.decompose()

    # Title
    title = _clean_text(
        soup.title.get_text(" ", strip=True) if soup.title else ""
    )

    # Meta description (often useful for PDPs)
    meta_desc_tag = soup.find("meta", attrs={"name": "description"})
    meta_description = _clean_text(
        meta_desc_tag.get("content") if meta_desc_tag else ""
    )

    # Visible text
    body_text = _clean_text(soup.get_text(" ", strip=True))

    return Bs4ScrapeResult(
        url=url,
        title=title,
        meta_description=meta_description,
        text=body_text,
    )
