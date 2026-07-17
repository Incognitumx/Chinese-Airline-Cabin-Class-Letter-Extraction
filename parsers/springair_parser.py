import re

from bs4 import BeautifulSoup

from models.cabin import AirlineSource, CabinMapping
from .base_parser import BaseParser


class SpringAirParser(BaseParser):

    def parse(
        self,
        content: str | bytes,
        source: AirlineSource,
    ) -> list[CabinMapping]:

        if not isinstance(content, str):
            raise TypeError("春秋航空解析器需要HTML字符串")

        soup = BeautifulSoup(content, "html.parser")

        # 删除无关脚本和样式
        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()

        page_text = soup.get_text(
            "\n",
            strip=True,
        )

        target_text = self._find_target_text(page_text)

        booking_classes = self._extract_booking_classes(target_text)

        if not booking_classes:
            raise ValueError("未从春秋航空页面提取到舱位字母")

        mappings: list[CabinMapping] = []

        for booking_class in booking_classes:

            mappings.append(
                CabinMapping(
                    airline_code=source.airline_code,
                    airline_name=source.airline_name,
                    booking_class=booking_class,
                    cabin_level="经济舱",
                    source_url=source.source_url,
                    source_type="OFFICIAL WEBSITE",
                )
            )

        print(f"春秋航空解析完成，共{len(mappings)}条")

        return mappings

    @staticmethod
    def _find_target_text(
        page_text: str,
    ) -> str:

        # 舱位代码主要位于退改规则区域。
        # 截取该区域，避免从导航栏、版权信息等位置提取无关字母。
        start_keywords = [
            "商务经济座自愿手续费及时限",
            "普通座自愿手续费及时限",
        ]

        end_keywords = [
            "签转规定",
            "变更保留时限",
        ]

        start_indexes = []

        for keyword in start_keywords:

            index = page_text.find(keyword)

            if index != -1:
                start_indexes.append(index)

        if not start_indexes:
            raise ValueError("未找到春秋航空舱位规则正文")

        start_index = min(start_indexes)

        end_index = len(page_text)

        for keyword in end_keywords:

            index = page_text.find(
                keyword,
                start_index,
            )

            if index != -1:
                end_index = min(
                    end_index,
                    index,
                )

        return page_text[start_index:end_index]

    @staticmethod
    def _extract_booking_classes(
        text: str,
    ) -> list[str]:

        # 匹配以下形式：
        # Y/W
        # S/H/V/K/L/M
        # R1/R2/R3/R4
        # P/P1/P2/P3/P4/P5
        code_groups = re.findall(
            r"(?<![A-Z0-9])" r"(?:[A-Z]\d*)" r"(?:\s*/\s*[A-Z]\d*)+" r"(?![A-Z0-9])",
            text.upper(),
        )

        result: list[str] = []

        seen: set[str] = set()

        for group in code_groups:

            parts = re.split(
                r"\s*/\s*",
                group,
            )

            for part in parts:

                # R1 -> R
                # P5 -> P
                match = re.match(
                    r"([A-Z])",
                    part,
                )

                if not match:
                    continue

                booking_class = match.group(1)

                if booking_class in seen:
                    continue

                seen.add(booking_class)

                result.append(booking_class)

        return result
