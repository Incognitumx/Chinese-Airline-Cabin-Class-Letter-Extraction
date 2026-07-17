import re

from bs4 import BeautifulSoup

CABIN_LEVEL_ALIASES = {
    "豪华头等舱": "头等舱",
    "头等舱": "头等舱",
    "豪华公务舱": "公务舱",
    "公务舱": "公务舱",
    "商务舱": "公务舱",
    "超级经济舱": "超级经济舱",
    "高端经济舱": "超级经济舱",
    "优选经济舱": "超级经济舱",
    "明珠经济舱": "超级经济舱",
    "经济舱": "经济舱",
}


def extract_page_text(html: str) -> str:
    """
    从 HTML 中提取纯文字。
    """
    soup = BeautifulSoup(html, "html.parser")

    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()

    return soup.get_text(" ", strip=True)


def normalize_cabin_level(raw_level: str) -> str | None:
    """
    把不同航司的舱位名称统一成标准名称。
    """
    for alias, standard_name in CABIN_LEVEL_ALIASES.items():
        if alias in raw_level:
            return standard_name

    return None


def extract_booking_classes(text: str) -> list[str]:
    """
    从 C/D/Q/I 之类的内容中提取单个舱位字母。
    """
    cleaned_text = text.upper().strip()

    return re.findall(r"(?<![A-Z])[A-Z](?![A-Z])", cleaned_text)


def validate_keywords(
    page_text: str, required_keywords: list[str], airline_name: str
) -> None:
    """
    检查网页是否仍包含预期关键词。
    """
    missing_keywords = [
        keyword for keyword in required_keywords if keyword not in page_text
    ]

    if missing_keywords:
        raise ValueError(
            f"{airline_name}页面校验失败，" f"缺少关键词：{missing_keywords}"
        )


@staticmethod
def _is_cabin_level(text: str) -> bool:

    normalized = re.sub(
        r"\s+",
        "",
        text,
    )

    if normalized in {
        "舱位等级",
        "订座舱位代码",
    }:
        return False

    return normalized.endswith("舱") or normalized.endswith("舱位")
