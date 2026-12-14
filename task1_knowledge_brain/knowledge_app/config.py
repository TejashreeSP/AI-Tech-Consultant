import os
from dotenv import load_dotenv
load_dotenv()
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-3-5-sonnet-latest")
CHROMA_PATH = os.getenv("CHROMA_PATH", "./data/chroma")
CRAWL_DELAY_SECONDS = float(os.getenv("CRAWL_DELAY_SECONDS", "1"))
MAX_CRAWL_PAGES = int(os.getenv("MAX_CRAWL_PAGES", "20"))
SITEMAP_URL = "https://support.brilliantdirectories.com/support/sitemap.xml"
