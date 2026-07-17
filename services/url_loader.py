from pathlib import Path
from os import PathLike

from models.cabin import AirlineSource


def load_airline_sources(filename: str | PathLike[str]) -> list[AirlineSource]:

    path = Path(filename)

    sources: list[AirlineSource] = []

    with path.open(mode="r", encoding="utf-8") as file:

        for line_number, raw_line in enumerate(file, start=1):

            line = raw_line.strip()

            # 跳过空行
            if not line:
                continue

            # 跳过注释
            if line.startswith("#"):
                continue

            parts = [part.strip() for part in line.split("|")]

            if len(parts) < 5:

                raise ValueError(
                    f"配置文件第 {line_number} 行格式错误：\n"
                    f"{line}\n"
                    "正确格式："
                    "航司代码|航司名称|collector|parser|网址"
                )

            airline_code = parts[0]

            airline_name = parts[1]

            collector_name = parts[2]

            parser_name = parts[3]

            source_url = parts[4]

            params = None

            if len(parts) >= 6 and parts[5]:
                params = {}

                param_items = parts[5].split("&")

                for item in param_items:
                    key, value = item.split("=")
                    params[key] = value

            if not airline_code:

                raise ValueError(f"第 {line_number} 行缺少航司代码")

            if not airline_name:

                raise ValueError(f"第 {line_number} 行缺少航司名称")

            if not collector_name:

                raise ValueError(f"第 {line_number} 行缺少collector")

            if not parser_name:

                raise ValueError(f"第 {line_number} 行缺少parser")

            if not source_url.startswith(("http://", "https://")):

                raise ValueError(f"第 {line_number} 行网址格式错误：" f"{source_url}")

            sources.append(
                AirlineSource(
                    airline_code=airline_code.upper(),
                    airline_name=airline_name,
                    collector_name=collector_name.lower(),
                    parser_name=parser_name.lower(),
                    source_url=source_url,
                    params=params,
                )
            )

    if not sources:

        raise ValueError("航司网址配置文件中没有有效数据")

    return sources
