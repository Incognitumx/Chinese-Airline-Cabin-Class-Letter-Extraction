from services.url_loader import load_airline_sources

from services.collectors import COLLECTOR_REGISTRY

from parsers import PARSER_REGISTRY

from exporters.excel_exporter import ExcelExporter

from pathlib import Path


def main():

    BASE_DIR = Path(__file__).resolve().parent

    config_file = BASE_DIR / "航司座位代码等级对照表.txt"

    sources = load_airline_sources(config_file)

    all_mappings = []

    for source in sources:

        print("\n正在处理:", source.airline_code, source.airline_name)

        collector = COLLECTOR_REGISTRY.get(source.collector_name)

        if collector is None:

            print("Collector不存在:", source.collector_name)

            continue

        parser = PARSER_REGISTRY.get(source.parser_name)

        if parser is None:

            print("Parser不存在:", source.parser_name)

            continue

        try:
            if source.collector_name == "api":
                raw_data = collector.fetch(source.source_url, source.params)
            else:
                raw_data = collector.fetch(source.source_url)

            mappings = parser.parse(raw_data, source)

            all_mappings.extend(mappings)

            print("成功:", len(mappings), "条")

        except Exception as e:

            print("失败:", type(e).__name__, e)

    print("\n=================")

    print("总映射:", len(all_mappings))

    for item in all_mappings:

        print(item.airline_code, item.booking_class, item.cabin_level)
    exporter = ExcelExporter()

    exporter.export(all_mappings)


if __name__ == "__main__":

    main()
