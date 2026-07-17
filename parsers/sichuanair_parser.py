import re

from bs4 import BeautifulSoup

from models.cabin import AirlineSource, CabinMapping
from .base_parser import BaseParser


class SichuanAirParser(BaseParser):

    def parse(
        self,
        content: str | bytes,
        source: AirlineSource,
    ) -> list[CabinMapping]:

        if not isinstance(content, str):
            raise TypeError("四川航空解析器需要HTML字符串")

        soup = BeautifulSoup(content, "html.parser")

        target_table = self._find_target_table(soup)

        if target_table is None:
            raise ValueError("未找到四川航空舱位累积表")

        mappings = self._parse_table(
            table=target_table,
            source=source,
        )

        mappings = self._remove_duplicate(mappings)

        print(f"四川航空解析完成，共{len(mappings)}条")

        return mappings

    @staticmethod
    def _find_target_table(soup):

        for table in soup.find_all("table"):

            table_text = re.sub(
                r"\s+",
                "",
                table.get_text(" ", strip=True),
            )

            if (
                "舱位序列" in table_text
                and "舱位" in table_text
                and "基本累积率" in table_text
                and "定级航段" in table_text
                and "公务舱" in table_text
                and "经济舱" in table_text
            ):
                return table

        return None

    def _parse_table(
        self,
        table,
        source: AirlineSource,
    ) -> list[CabinMapping]:

        mappings: list[CabinMapping] = []

        current_cabin: str | None = None

        rows = table.find_all("tr")

        for row in rows:

            cells = [
                cell.get_text(" ", strip=True)
                for cell in row.find_all(
                    ["th", "td"],
                    recursive=False,
                )
            ]

            if not cells:
                continue

            normalized_cells = [self._normalize_text(cell) for cell in cells]

            row_text = "".join(normalized_cells)

            # 跳过表头
            if (
                "舱位序列" in row_text
                or "基本累积率" in row_text
                or "定级航段" in row_text
                or "级别累积率" in row_text
            ):
                continue

            first_cell = normalized_cells[0]

            # 新舱室分组的第一行：
            # 公务舱 | C | 300% | 3
            # 经济舱 | Y | 150% | 2
            if self._is_cabin_level(first_cell):

                current_cabin = first_cell

                if len(cells) < 2:
                    continue

                booking_class_text = cells[1]

            else:

                # rowspan覆盖的后续行：
                # I | 225% | 2.5
                # J | 125%/200% | 1.5/2
                if current_cabin is None:
                    continue

                booking_class_text = cells[0]

            # 免票行不属于正常舱室映射
            if "免票" in booking_class_text or "免票" in row_text:
                continue

            booking_classes = self._extract_booking_classes(booking_class_text)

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

        return mappings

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
    def _extract_booking_classes(
        text: str,
    ) -> list[str]:

        # 去掉括号说明
        clean_text = re.sub(
            r"\([^)]*\)|（[^）]*）",
            "",
            text,
        )

        clean_text = (
            clean_text.upper()
            .replace("，", ",")
            .replace("、", ",")
            .replace("/", ",")
            .replace("\\", ",")
        )

        parts = re.split(
            r"[,\s]+",
            clean_text,
        )

        result: list[str] = []

        for part in parts:

            part = part.strip()

            if re.fullmatch(r"[A-Z]", part):
                result.append(part)

        return result

    @staticmethod
    def _normalize_text(text: str) -> str:

        return re.sub(
            r"\s+",
            "",
            text,
        )

    @staticmethod
    def _remove_duplicate(
        mappings: list[CabinMapping],
    ) -> list[CabinMapping]:

        result: list[CabinMapping] = []

        seen: set[tuple[str, str, str]] = set()

        for item in mappings:

            key = (
                item.airline_code,
                item.booking_class,
                item.cabin_level,
            )

            if key in seen:
                continue

            seen.add(key)
            result.append(item)

        return result
