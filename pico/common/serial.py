from common.dto import Dto
from common.events import Event, EventArgs

class SerialException(Exception):
    def __init__(self, msg: str):
        super().__init__()
        self.msg = msg

class PayloadEventArgs(EventArgs):
    def __init__(self, payload):
        super().__init__(payload=payload)
        
    @property
    def payload(self):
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
