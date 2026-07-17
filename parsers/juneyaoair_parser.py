import re
import fitz

from models.cabin import CabinMapping
from .base_parser import BaseParser


class JuneyaoAirParser(BaseParser):

    def parse(self, content, source):

        print("开始解析吉祥航空PDF")

        pdf = fitz.open(stream=content, filetype="pdf")

        text = ""

        for page in pdf:
            text += page.get_text()

        lines = [line.strip() for line in text.splitlines() if line.strip()]

        mappings = []

        current_cabin = None

        # 用于避免把后面的表格数字误认为代码
        started = False

        for line in lines:

            # 找到目标表开始
            if line == "舱位等级":

                started = True
                continue

            if not started:
                continue

            # 舱室切换

            if self._is_cabin_level(line):
                current_cabin = line

            # 提取单个大写字母

            codes = re.findall(r"^[A-Z](?:/[A-Z])*$", line)

            if not codes:
                continue

            for group in codes:

                letters = group.split("/")

                for code in letters:

                    mappings.append(
                        CabinMapping(
                            airline_code=source.airline_code,
                            airline_name=source.airline_name,
                            booking_class=code,
                            cabin_level=current_cabin,
                            source_url=source.source_url,
                            source_type="OFFICIAL WEBSITE"
                        )
                    )

        # 去重

        result = []

        seen = set()

        for item in mappings:

            key = (item.airline_code, item.booking_class, item.cabin_level)

            if key not in seen:

                seen.add(key)

                result.append(item)

        print(f"吉祥航空解析完成，共{len(result)}条")
        '''
        for item in result:

            print(item.airline_code, item.booking_class, item.cabin_level)
        '''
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
