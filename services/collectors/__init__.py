from .html_collector import HtmlCollector
from .api_collector import ApiCollector
from .pdf_collector import PdfCollector
from .browser_collector import BrowserCollector

COLLECTOR_REGISTRY = {
    "html": HtmlCollector(),
    "api": ApiCollector(),
    "pdf": PdfCollector(),
    "browser": BrowserCollector(),
}
