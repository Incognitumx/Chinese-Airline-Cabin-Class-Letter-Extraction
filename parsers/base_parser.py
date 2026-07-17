from abc import ABC, abstractmethod

from models.cabin import AirlineSource, CabinMapping


class BaseParser(ABC):

    @abstractmethod
    def parse(self, content: str | bytes, source: AirlineSource) -> list[CabinMapping]:

        pass
