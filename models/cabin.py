from dataclasses import dataclass


@dataclass
class AirlineSource:

    airline_code: str

    airline_name: str

    collector_name: str

    parser_name: str

    source_url: str

    params: dict = None


@dataclass
class CabinMapping:

    airline_code: str

    airline_name: str

    booking_class: str

    cabin_level: str

    source_url: str

    source_type: str
