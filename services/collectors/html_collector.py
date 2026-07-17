import requests


class HtmlCollector:

    def fetch(self, url: str) -> str:

        headers = {"User-Agent": ("Mozilla/5.0 " "(Windows NT 10.0; Win64; x64)")}

        response = requests.get(url, headers=headers, timeout=30)

        response.raise_for_status()

        response.encoding = response.apparent_encoding

        return response.text
