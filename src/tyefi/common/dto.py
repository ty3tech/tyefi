from beget.core.types import AutoEnum
import json

class DtoTypes(AutoEnum):
    ack = ()
    media_action = ()

class Dto(dict):
    def __init__(self, id):
        self.id = id
        self.dto_type = self.__class__.__name__
        
    @property
    def id(self) -> int:
        return self["id"]
    @id.setter
    def id(self, id: int) -> None:
        self["id"] = id
        
    @property
    def dto_type(self) -> int:
        return self["dto_type"]
    @dto_type.setter
    def dto_type(self, dto_type: str) -> None:
        self["dto_type"] = dto_type
        
    def serialize(self) -> bytes:
        return bytes(f"{json.dumps(self)}\n", "utf-8")

class Ack(Dto):
    def __init__(self, id):
        super().__init__(id)

class MediaActions(AutoEnum):
    NextTrack = ()

class MediaAction(Dto):
    def __init__(self, id: int, action: MediaActions):
        super().__init__(id)
        self.action = action
    
    @property
    def action(self) -> MediaActions:
        return self["action"]
    @action.setter
    def action(self, action: MediaActions) -> None:
        self["action"] = action