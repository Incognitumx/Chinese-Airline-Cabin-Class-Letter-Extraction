from services.url_loader import load_airline_sources
from services.collectors import COLLECTOR_REGISTRY
from parsers import PARSER_REGISTRY
from pathlib import Path


def main():

    # 这里改你想测试的航司代码
    target_airline = "XX"
    BASE_DIR = Path(__file__).resolve().parent
    config_file = BASE_DIR / "航司座位代码等级对照表.txt"
    sources = load_airline_sources(config_file)

    source = None

    for item in sources:

        if item.airline_code == target_airline:

            source = item
            break

    if source is None:

        raise ValueError(f"没有找到航司: {target_airline}")

    print(f"测试航司: {source.airline_code} {source.airline_name}")

    # collector
    collector = COLLECTOR_REGISTRY.get(source.collector_name)

    if collector is None:

        raise ValueError(f"没有collector: {source.collector_name}")

    print("collector:", source.collector_name)

    if source.collector_name == "api":

        data = collector.fetch(source.source_url, source.params)

    else:

        data = collector.fetch(source.source_url)

    print("数据类型:", type(data))

    # parser

    parser = PARSER_REGISTRY.get(source.parser_name)

    if parser is None:

        raise ValueError(f"没有parser: {source.parser_name}")

    print("parser:", source.parser_name)

    result = parser.parse(data, source)

    print(f"\n完成，共 {len(result)} 条")

    for item in result:

        print(item.airline_code, item.booking_class, item.cabin_level)


if __name__ == "__main__":

    main()
