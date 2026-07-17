from abc import ABC, abstractmethod


class ApiParser(ABC):

    def parse(
        self,
        data,
        source
    ):
        raise NotImplementedError