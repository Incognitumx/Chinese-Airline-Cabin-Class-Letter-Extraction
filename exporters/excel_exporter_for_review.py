from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from models.cabin import CabinMapping


class ExcelExporter:

    def export(
        self,
        mappings: list[CabinMapping],
        output_file: str = "cabin_mapping.xlsx",
    ) -> None:

        if not mappings:
            print("没有可导出的舱位映射")
            return

        # 保证同一个航司的数据连续，
        # 否则无法正确合并航司代码和航司名称。
        sorted_mappings = sorted(
            mappings,
            key=lambda item: (
                item.airline_code,
                item.booking_class,
                item.cabin_level,
            ),
        )

        workbook = Workbook()
        worksheet = workbook.active
        worksheet.title = "舱位映射"

        headers = [
            "航司代码",
            "航司名称",
            "订座舱位",
            "舱室等级",
            "来源网址",
            "来源类型",
        ]

        worksheet.append(headers)

        for mapping in sorted_mappings:
            worksheet.append(
                [
                    mapping.airline_code,
                    mapping.airline_name,
                    mapping.booking_class,
                    mapping.cabin_level,
                    mapping.source_url,
                    mapping.source_type,
                ]
            )

        self._format_header(worksheet)
        self._format_body(worksheet)
        self._merge_airline_cells(worksheet)
        self._set_column_widths(worksheet)
        self._add_borders(worksheet)

        worksheet.freeze_panes = "A2"
        worksheet.auto_filter.ref = worksheet.dimensions

        output_path = Path(output_file)
        workbook.save(output_path)

        print(f"Excel导出完成：{output_path.resolve()}")

    @staticmethod
    def _format_header(worksheet) -> None:

        header_fill = PatternFill(
            fill_type="solid",
            fgColor="D9EAF7",
        )

        header_font = Font(
            bold=True,
            size=11,
        )

        header_alignment = Alignment(
            horizontal="center",
            vertical="center",
        )

        for cell in worksheet[1]:
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment

        worksheet.row_dimensions[1].height = 24

    @staticmethod
    def _format_body(worksheet) -> None:

        center_alignment = Alignment(
            horizontal="center",
            vertical="center",
            wrap_text=True,
        )

        left_alignment = Alignment(
            horizontal="left",
            vertical="center",
            wrap_text=True,
        )

        for row in worksheet.iter_rows(
            min_row=2,
            max_row=worksheet.max_row,
        ):
            # 航司代码、航司名称、订座舱位、舱室等级
            for cell in row[:4]:
                cell.alignment = center_alignment

            # 来源网址、来源类型
            for cell in row[4:]:
                cell.alignment = left_alignment

    @staticmethod
    def _merge_airline_cells(worksheet) -> None:

        if worksheet.max_row < 2:
            return

        start_row = 2

        for current_row in range(
            3,
            worksheet.max_row + 2,
        ):
            previous_code = worksheet.cell(
                row=current_row - 1,
                column=1,
            ).value

            if current_row <= worksheet.max_row:
                current_code = worksheet.cell(
                    row=current_row,
                    column=1,
                ).value
            else:
                # 最后一组需要在循环结束时处理。
                current_code = None

            if current_code != previous_code:
                end_row = current_row - 1

                if end_row > start_row:
                    worksheet.merge_cells(
                        start_row=start_row,
                        start_column=1,
                        end_row=end_row,
                        end_column=1,
                    )

                    worksheet.merge_cells(
                        start_row=start_row,
                        start_column=2,
                        end_row=end_row,
                        end_column=2,
                    )

                # 即使只有一行，也统一设置对齐方式。
                worksheet.cell(
                    row=start_row,
                    column=1,
                ).alignment = Alignment(
                    horizontal="center",
                    vertical="center",
                    wrap_text=True,
                )

                worksheet.cell(
                    row=start_row,
                    column=2,
                ).alignment = Alignment(
                    horizontal="center",
                    vertical="center",
                    wrap_text=True,
                )

                start_row = current_row

    @staticmethod
    def _set_column_widths(worksheet) -> None:

        widths = {
            "A": 12,
            "B": 20,
            "C": 12,
            "D": 18,
            "E": 55,
            "F": 20,
        }

        for column, width in widths.items():
            worksheet.column_dimensions[column].width = width

    @staticmethod
    def _add_borders(worksheet) -> None:

        thin_side = Side(
            style="thin",
            color="B7B7B7",
        )

        border = Border(
            left=thin_side,
            right=thin_side,
            top=thin_side,
            bottom=thin_side,
        )

        for row in worksheet.iter_rows():
            for cell in row:
                cell.border = border
