from dataclasses import dataclass

import requests

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
}


@dataclass
class DownloadResult:
    content: str | bytes
    content_type: str
    final_url: str
    status_code: int


def download_content(
    url: str, timeout: int = 30, debug: bool = False
) -> DownloadResult:
    response = requests.get(
        url, headers=DEFAULT_HEADERS, timeout=timeout, allow_redirects=True
    )

    response.raise_for_status()

    content_type = response.headers.get("Content-Type", "").lower()

    if "application/pdf" in content_type or url.lower().endswith(".pdf"):
        content: str | bytes = response.content
    else:
        response.encoding = response.apparent_encoding or "utf-8"

        content = response.text

    if debug:
        print("HTTP状态码：", response.status_code)
        print("最终网址：", response.url)
        print("内容类型：", content_type)
        print("响应大小：", len(response.content))

    return DownloadResult(
        content=content,
        content_type=content_type,
        final_url=response.url,
        status_code=response.status_code,
    )
