import requests


class PdfCollector:

    def fetch(self, url: str) -> bytes:

        response = requests.get(url, timeout=30)

        response.raise_for_status()

        return response.content
