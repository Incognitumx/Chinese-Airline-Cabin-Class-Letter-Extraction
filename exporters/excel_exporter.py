# from pathlib import Path

from openpyxl import Workbook

from models.cabin import CabinMapping


class ExcelExporter:

    def export(
        self, mappings: list[CabinMapping], filename: str = "cabin_mapping.xlsx"
    ):

        workbook = Workbook()

        sheet = workbook.active

        sheet.title = "Cabin Mapping"

        headers = ["航司代码", "航司名称", "舱位代码", "舱等", "来源URL", "来源类型"]

        sheet.append(headers)

        for item in mappings:

            sheet.append(
                [
                    item.airline_code,
                    item.airline_name,
                    item.booking_class,
                    item.cabin_level,
                    item.source_url,
                    item.source_type,
                ]
            )

        workbook.save(filename)

        print(f"Excel生成成功: {filename}")
