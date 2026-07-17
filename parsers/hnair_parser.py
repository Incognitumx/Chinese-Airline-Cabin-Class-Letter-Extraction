from datetime import datetime
from typing import Any

from models.cabin import AirlineSource, CabinMapping
from .base_parser import BaseParser


class HnairParser(BaseParser):

    def parse(
        self,
        content: dict,
        source: AirlineSource,
    ) -> list[CabinMapping]:

        if not isinstance(content, dict):
            raise TypeError("海航系解析器需要JSON数据")

        data_list = content.get("data")

        if not isinstance(data_list, list):
            raise ValueError("海航系API返回数据格式异常：缺少data列表")

        active_data = self._select_current_rule(data_list)

        if active_data is None:
            raise ValueError(
                f"未找到{source.airline_name}当前生效的舱位规则"
            )

        mappings: list[CabinMapping] = []

        big_classes = active_data.get(
            "qpqsBigClassDtos",
            [],
        )

        for big_class in big_classes:

            cabin_level = big_class.get("bigClass")

            if not cabin_level:
                continue

            items = big_class.get(
                "qpQsItems",
                [],
            )

            for item in items:

                if not self._is_item_active(item):
                    continue

                booking_class = item.get("cabin")

                if not booking_class:
                    continue

                booking_class = str(
                    booking_class
                ).strip().upper()

                if not booking_class:
                    continue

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

        mappings = self._remove_duplicate(mappings)

        print(
            f"{source.airline_name}解析完成，"
            f"共{len(mappings)}条"
        )

        return mappings

    @classmethod
    def _select_current_rule(
        cls,
        data_list: list[dict[str, Any]],
    ) -> dict[str, Any] | None:

        now = datetime.now()

        active_records: list[
            tuple[datetime, dict[str, Any]]
        ] = []

        for record in data_list:

            start_date = cls._parse_date(
                record.get("startDate")
            )

            end_date = cls._parse_date(
                record.get("endDate")
            )

            if start_date is not None and now < start_date:
                continue

            if end_date is not None and now > end_date:
                continue

            # 没有开始日期时，使用最小时间，
            # 让有明确且更新开始日期的记录优先。
            sort_date = start_date or datetime.min

            active_records.append(
                (sort_date, record)
            )

        if not active_records:
            return None

        # 当前同时存在多套有效记录时，
        # 选择开始日期最新的一套。
        active_records.sort(
            key=lambda item: item[0],
            reverse=True,
        )

        selected_date, selected_record = (
            active_records[0]
        )

        print(
            "选中的规则开始日期:",
            (
                selected_date.strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
                if selected_date != datetime.min
                else "未提供"
            ),
        )

        return selected_record

    @classmethod
    def _is_item_active(
        cls,
        item: dict[str, Any],
    ) -> bool:

        now = datetime.now()

        start_date = cls._parse_date(
            item.get("startDate")
        )

        end_date = cls._parse_date(
            item.get("endDate")
        )

        if start_date is not None and now < start_date:
            return False

        if end_date is not None and now > end_date:
            return False

        return True

    @staticmethod
    def _parse_date(
        value: Any,
    ) -> datetime | None:

        if value is None:
            return None

        # API顶层日期可能是毫秒时间戳
        if isinstance(value, (int, float)):

            timestamp = float(value)

            # 13位通常为毫秒
            if timestamp > 10_000_000_000:
                timestamp /= 1000

            try:
                return datetime.fromtimestamp(
                    timestamp
                )

            except (
                ValueError,
                OSError,
                OverflowError,
            ):
                return None

        text = str(value).strip()

        if not text:
            return None

        date_formats = [
            "%Y-%m-%d %H:%M:%S.%f",
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%d",
        ]

        for date_format in date_formats:

            try:
                return datetime.strptime(
                    text,
                    date_format,
                )

            except ValueError:
                continue

        return None

    @staticmethod
    def _remove_duplicate(
        mappings: list[CabinMapping],
    ) -> list[CabinMapping]:

        result: list[CabinMapping] = []

        seen: set[
            tuple[str, str, str]
        ] = set()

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