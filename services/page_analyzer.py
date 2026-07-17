import re

from bs4 import BeautifulSoup


def analyze_html(
    html: str
) -> None:

    soup = BeautifulSoup(
        html,
        "html.parser"
    )


    print(
        "========== iframe =========="
    )

    for iframe in soup.find_all(
        "iframe"
    ):

        print(
            iframe.get("src")
        )


    print(
        "========== script =========="
    )

    for script in soup.find_all(
        "script"
    ):

        src = script.get("src")

        if src:
            print(
                src
            )


    print(
        "========== possible api =========="
    )


    urls = re.findall(
        r"https?://[^\s\"']+",
        html
    )


    for url in urls:

        if (
            "api" in url.lower()
            or
            "json" in url.lower()
            or
            "ajax" in url.lower()
        ):
            print(url)