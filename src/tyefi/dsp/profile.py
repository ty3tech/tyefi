from tyefi.dsp.__init__ import *


class DspProfile:
    def __init__(self, name: str=None, description: str=None):
        self.__name = name
        self.__description = description
        self.__params: dict[str, float] = {}    
    