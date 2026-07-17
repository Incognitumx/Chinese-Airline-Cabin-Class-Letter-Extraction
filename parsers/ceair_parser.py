import re

from bs4 import BeautifulSoup

from models.cabin import AirlineSource, CabinMapping

from .base_parser import BaseParser


class CeairParser(BaseParser):

    def parse(self, content: str | bytes, source: AirlineSource) -> list[CabinMapping]:

        if not isinstance(content, str):
            raise TypeError("东航解析器需要HTML字符串")

        page_text = self._extract_page_text(content)
        '''
        with open("ceair_text_debug.txt", "w", encoding="utf-8") as file:
            file.write(page_text)
        '''
        mappings = self._parse_text(page_text, source)

        print(f"东航解析完成，共{len(mappings)}条")
        """
        for item in mappings:
            print(item.airline_code, item.booking_class, item.cabin_level)
        """
        return mappings

    @staticmethod
    def _extract_page_text(html: str) -> str:

        soup = BeautifulSoup(html, "html.parser")

        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()

        return soup.get_text("\n", strip=True)

    def _parse_text(self, page_text: str, source: AirlineSource) -> list[CabinMapping]:

        mappings: list[CabinMapping] = []

        lines = [line.strip() for line in page_text.splitlines() if line.strip()]

        # 找表格开始位置

        try:

            start_index = lines.index("服务等级")

        except ValueError:

            raise ValueError("未找到东航舱位表")

        # 从表头后开始

        table_lines = lines[start_index + 2:]

        current_cabin = None

        for line in table_lines:

            # 遇到舱等

            if self._is_cabin_level(line):

                current_cabin = line

                continue

            if current_cabin is None:

                continue

            # 去掉H后面的说明

            clean_line = re.sub(r"\(.*?\)|（.*?）", "", line).strip()

            # 判断是不是舱位

            if re.fullmatch(r"[A-Z](?:/[A-Z])+|[A-Z]", clean_line):

                classes = clean_line.split("/")

                for booking_class in classes:

                    mappings.append(
                        CabinMapping(
                            airline_code=(source.airline_code),
                            airline_name=(source.airline_name),
                            booking_class=(booking_class),
                            cabin_level=(current_cabin),
                            source_url=(source.source_url),
                            source_type=("OFFICIAL_WEBSITE"),
                        )
                    )

        return self._remove_duplicate(mappings)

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

    @staticmethod
    def _remove_duplicate(mappings: list[CabinMapping]) -> list[CabinMapping]:

        result = []

        seen = set()

        for item in mappings:

            key = (item.airline_code, item.booking_class, item.cabin_level)

            if key not in seen:

                seen.add(key)

                result.append(item)

        return result
