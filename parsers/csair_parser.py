from bs4 import BeautifulSoup

from models.cabin import AirlineSource, CabinMapping

from .base_parser import BaseParser

import re


class CsairParser(BaseParser):

    def parse(self, content: str | bytes, source: AirlineSource) -> list[CabinMapping]:

        if not isinstance(content, str):
            raise TypeError("南航解析器需要HTML字符串")

        soup = BeautifulSoup(content, "html.parser")

        mappings = []

        tables = soup.find_all("table")

        # print(f"发现表格数量: {len(tables)}")

        for table in tables:
            table_text = table.get_text("", strip=True)
            # print("TABLE:", table_text[:200])
            if "舱位累积比例" not in table_text:
                continue

            rows = table.find_all("tr")

            current_cabin = None

            for row in rows:

                cells = [
                    cell.get_text(" ", strip=True)
                    for cell in row.find_all(["td", "th"])
                ]

                # 无效行
                if len(cells) < 2:
                    continue

                first_cell = cells[0]

                if self._is_cabin_level(first_cell):

                    current_cabin = first_cell

                    class_text = cells[1]

                else:

                    class_text = first_cell

                # 还没有舱等，跳过
                if current_cabin is None:
                    continue

                booking_classes = self._extract_classes(class_text)

                for booking_class in booking_classes:

                    mappings.append(
                        CabinMapping(
                            airline_code=source.airline_code,
                            airline_name=source.airline_name,
                            booking_class=booking_class,
                            cabin_level=current_cabin,
                            source_url=source.source_url,
                            source_type="OFFICIAL_WEBSITE",
                        )
                    )

        result = self._remove_duplicate(mappings)

        print(f"南航解析完成，共{len(result)}条")
        """
        for item in result:

            print(item.airline_code, item.booking_class, item.cabin_level)
        """
        return result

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
    def _extract_classes(text: str) -> list[str]:
        """
        南航存在:

        F
        J
        PBMH
        KUALQ

        转换成:

        F
        J
        P B M H
        K U A L Q
        """

        result = []

        for char in text:

            if "A" <= char <= "Z":

                result.append(char)

        return result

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
