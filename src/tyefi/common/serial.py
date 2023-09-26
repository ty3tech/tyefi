from typing import Any
from tyefi.common.dto import Dto
from beget.core.events import Event, EventArgs

class SerialException(Exception):
    def __init__(self, msg: str):
        super().__init__()
        self.msg = msg

class PayloadEventArgs(EventArgs):
    def __init__(self, payload: Any):
        super().__init__(payload=payload)
        
    @property
    def payload(self) -> Any:
        return self["paylaod"]

class ISerialClient:
    class Events:
        RECEIVED: int = 0
        
    def __init__(self):
        self._connect()
        
    received: Event = Event(Events.RECEIVED)
    
    def _connect(self):
        pass
    
    def send(self, dto: Dto) -> int:
        return -1
