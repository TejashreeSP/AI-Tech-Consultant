import time, xml.etree.ElementTree as ET
import requests
from bs4 import BeautifulSoup
from .config import SITEMAP_URL, CRAWL_DELAY_SECONDS, MAX_CRAWL_PAGES
HEADERS = {"User-Agent": "AITechConsultantCapstone/1.0 (educational crawler)"}

def sitemap_urls():
    r = requests.get(SITEMAP_URL, timeout=30, headers=HEADERS)
    r.raise_for_status()
    root = ET.fromstring(r.content)
    return list(dict.fromkeys(n.text.strip() for n in root.iter()
                              if n.tag.endswith("loc") and n.text))

def fetch_article(url):
    r = requests.get(url, timeout=30, headers=HEADERS)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()
    main = soup.find("main") or soup.find("article") or soup.body or soup
    title = soup.title.get_text(" ", strip=True) if soup.title else url
    images = []
    for img in main.find_all("img"):
        src = img.get("src") or img.get("data-src")
        if src:
            images.append({"url": requests.compat.urljoin(url, src), "alt": img.get("alt", "")})
    return {"url": url, "title": title, "text": main.get_text("\\n", strip=True), "images": images}

def crawl(limit=None):
    urls = sitemap_urls()
    results, errors = [], []
    for url in urls[:(limit or MAX_CRAWL_PAGES)]:
        try:
            results.append(fetch_article(url))
        except Exception as e:
            errors.append({"url": url, "error": str(e)})
        time.sleep(CRAWL_DELAY_SECONDS)
    return {"discovered": len(urls), "processed": results, "errors": errors}
