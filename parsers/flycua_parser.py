from bs4 import BeautifulSoup

from models.cabin import CabinMapping


# 由于中国联合航空未找到特定的表格以读取舱室字母对应规则，但是依照过往经验，进行了大致的分类，具体以官方为准
class FlycuaParser:

    # 若中国联合航空更新了舱室规则或明确了舱室字母对应，请更新此处↓

    def get_cabin_level(self, code):
        if code in ["J", "C"]:
            return "公务舱"
        elif code == "W":
            return "超级经济舱"
        else:
            return "经济舱"

    def parse(self, html, source):

        soup = BeautifulSoup(html, "html.parser")

        results = []

        tables = soup.find_all("table")

        # print("发现table数量:", len(tables))

        for table in tables:

            rows = table.find_all("tr")

            if len(rows) < 2:
                continue

            first_row = [td.get_text(strip=True) for td in rows[0].find_all("td")]

            if "J" not in first_row:
                continue

            # print("找到舱位表:", first_row)

            for code in first_row:

                if len(code) == 1 and code.isalpha():

                    results.append(
                        CabinMapping(
                            airline_code=source.airline_code,
                            airline_name=source.airline_name,
                            booking_class=code,
                            cabin_level=self.get_cabin_level(code),
                            source_url=source.source_url,
                            source_type="OFFICIAL_WEBSITE",
                        )
                    )

            break

        print(f"中国联合航空解析完成，共{len(results)}条")

        return results
