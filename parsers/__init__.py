from .ceair_parser import CeairParser
from .airchina_parser import AirChinaParser
from .csair_parser import CsairParser
from .flycua_parser import FlycuaParser
from .hnair_parser import HnairParser
from .juneyaoair_parser import JuneyaoAirParser
from .shandongair_parser import ShandongAirParser
from .shenzhenair_parser import ShenzhenAirParser
from .capitalair_parser import CapitalAirParser
from .xiamenair_parser import XiamenAirParser
from .sichuanair_parser import SichuanAirParser
from .springair_parser import SpringAirParser

PARSER_REGISTRY = {
    "ceair": CeairParser(),
    "airchina": AirChinaParser(),
    "csair": CsairParser(),
    "flycua": FlycuaParser(),
    "hnair": HnairParser(),
    "juneyaoair": JuneyaoAirParser(),
    "shandongair": ShandongAirParser(),
    "shenzhenair": ShenzhenAirParser(),
    "capitalair": CapitalAirParser(),
    "xiamenair": XiamenAirParser(),
    "sichuanair": SichuanAirParser(),
    "springair": SpringAirParser(),
}
