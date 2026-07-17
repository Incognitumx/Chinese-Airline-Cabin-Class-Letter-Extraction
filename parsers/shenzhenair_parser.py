import re

from bs4 import BeautifulSoup

from models.cabin import AirlineSource, CabinMapping

from .base_parser import BaseParser


class ShenzhenAirParser(BaseParser):

    def parse(
        self,
        content: str | bytes,
        source: AirlineSource,
    ) -> list[CabinMapping]:

        if not isinstance(content, str):
            raise TypeError("深圳航空解析器需要HTML字符串")

        soup = BeautifulSoup(content, "html.parser")

        mappings: list[CabinMapping] = []

        tables = soup.find_all("table")

        for table in tables:

            table_text = table.get_text(" ", strip=True)

            # 只处理舱位累积映射表
            if "舱位等级" not in table_text or "订座舱位代码" not in table_text:
                continue

            table_mappings = self._parse_table(
                table=table,
                source=source,
            )

            mappings.extend(table_mappings)

        mappings = self._remove_duplicate(mappings)

        print(f"深圳航空解析完成，共{len(mappings)}条")

        return mappings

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
                cell.get_text(" ", strip=True) for cell in row.find_all(["th", "td"])
            ]

            if not cells:
                continue

            # 跳过表头
            row_text = " ".join(cells)

            if (
                "舱位等级" in row_text
                or "订座舱位代码" in row_text
                or "里程累积率" in row_text
            ):
                continue

            first_cell = cells[0].strip()

            # 第一列是舱室名称
            if self._is_cabin_level(first_cell):

                current_cabin = first_cell

                if len(cells) < 2:
                    continue

                booking_class_text = cells[1]

            else:

                # rowspan 合并后，后续行第一列直接是代码
                if current_cabin is None:
                    continue

                booking_class_text = first_cell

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

        # 统一不同分隔符
        normalized = (
            text.upper()
            .replace("，", ",")
            .replace("、", ",")
            .replace("/", ",")
            .replace("\\", ",")
        )

        parts = re.split(
            r"[,\s]+",
            normalized,
        )

        result: list[str] = []

        for part in parts:

            part = part.strip()

            if re.fullmatch(r"[A-Z]", part):
                result.append(part)

        return result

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
