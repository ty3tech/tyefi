from tyefi.__init__ import *
from tyefi.clients.__init__ import *
from tyefi.video import VideoCamera


class CameraClient(UIClient):
    def __init__(self, loop: aio.AbstractEventLoop, x11, camera: VideoCamera):
        super().__init__(loop, x11, TyefiClients.CAMERA)
        self.__camera = camera
        
    def _on_start_ui(self):
        info("CameraClient: starting camera stream")
        return self.__camera.begin_stream()
    
    def _on_stop_ui(self):
        return self.__camera.end_stream() and self.__camera.close()
    
    def _on_dispose(self):
        self.__camera.dispose()
        return super()._on_dispose()