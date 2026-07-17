import requests

from urllib.parse import urljoin


def analyze_scripts(html: str, base_url: str):

    from bs4 import BeautifulSoup

    soup = BeautifulSoup(html, "html.parser")

    scripts = soup.find_all("script")

    for script in scripts:

        src = script.get("src")

        if not src:
            continue

        js_url = urljoin(base_url, src)

        print("下载JS:", js_url)

        response = requests.get(js_url, timeout=20)

        response.encoding = "utf-8"

        filename = src.split("/")[-1]

        with open(filename, "w", encoding="utf-8") as f:

            f.write(response.text)

        print("保存:", filename)
