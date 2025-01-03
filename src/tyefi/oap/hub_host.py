from uart import UartClient
from common.dto import *

class HubHost(UartClient):
    def _on_received(self, data: bytes):
        payload = super()._on_received(data)
        type = payload["dto_type"]
        
        if type == DtoTypes.media_action:
            dto = MediaAction(**payload)
            if dto["action"] == MediaActions.NextTrack:
                pass