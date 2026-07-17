import re

from bs4 import BeautifulSoup

from models.cabin import AirlineSource, CabinMapping

from parsers.base_parser import BaseParser


class AirChinaParser(BaseParser):

    def parse(self, content: dict, source: AirlineSource) -> list[CabinMapping]:

        if not isinstance(content, dict):

            raise TypeError("国航解析器需要JSON对象")

        chapters = content.get("chapters", [])

        for chapter in chapters:

            title = chapter.get("title", "")

            if "奖励升舱兑换标准" in title:

                html = chapter.get("text", "")

                return self._parse_html(html, source)

        raise ValueError("未找到国航奖励升舱兑换标准")

    def _parse_html(self, html: str, source: AirlineSource) -> list[CabinMapping]:

        soup = BeautifulSoup(html, "html.parser")

        target_table = self._find_cabin_table(soup)

        if target_table is None:

            raise ValueError("未找到国航舱位等级表")

        mappings = []

        rows = target_table.find_all("tr")

        for row in rows:

            cells = [
                cell.get_text(" ", strip=True) for cell in row.find_all(["td", "th"])
            ]

            for cell in cells:

                result = self._parse_cabin_cell(cell)

                if not result:

                    continue

                cabin_level, classes = result

                for booking_class in classes:

                    mappings.append(
                        CabinMapping(
                            airline_code=source.airline_code,
                            airline_name=source.airline_name,
                            booking_class=booking_class,
                            cabin_level=cabin_level,
                            source_url=source.source_url,
                            source_type="OFFICIAL_WEBSITE",
                        )
                    )
        result = self._remove_duplicate(mappings)
        print(f"国航解析完成，共{len(result)}条")
        return result

    @staticmethod
    def _find_cabin_table(soup):

        for table in soup.find_all("table"):

            text = table.get_text(" ", strip=True)

            if "公务舱" in text and "经济舱" in text and "航程距离" in text:

                return table

        return None

    @staticmethod
    def _parse_cabin_cell(text: str):

        match = re.match(r"(.+?)([A-Z](?:\s+[A-Z])*)$", text)

        if not match:

            return None

        cabin_level = match.group(1).strip()

        classes = re.findall(r"[A-Z]", match.group(2))

        return cabin_level, classes

    @staticmethod
    def _remove_duplicate(mappings):

        result = []

        seen = set()

        for item in mappings:

            key = (item.airline_code, item.booking_class, item.cabin_level)

            if key not in seen:

                seen.add(key)

                result.append(item)

        return result
