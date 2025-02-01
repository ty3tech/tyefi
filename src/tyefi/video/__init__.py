from time import sleep

from tyefi.__init__ import *
from tyefi.__init__ import *
import cv2
import imutils
from beget.core.types import IAsyncDisposable


class VideoCamera(IAsyncDisposable):
    def __init__(self):
        self._is_open = False
        self._is_streaming = False
        
    @property
    def is_streaming(self):
        return self._is_streaming
    
    @property
    def is_open(self):
        return self._is_open
    
    def _on_open(self):
        return False
    
    def open(self):
        if self.is_open:
            error("camera is already open")
            return False
        info("VideoCamera: opening camera")
        if self._on_open():
            self._is_open = True
            return True
        return False
    
    def _on_close(self):
        return False
    
    def close(self):
        if not self.is_open:
            error("camera is already closed")
            return False
        if self.is_streaming:
            if not self.end_stream():
                error("failed to close camera stream")
                return False
        info("VideoCamera: closing camera")
        if self._on_close():
            self._is_open = False
            return True
        return False
    
    def _on_get_frame_jpeg(self):
        return None
    
    def get_frame_jpeg(self):
        if self._ensure_open():
            return self._on_get_frame_jpeg()
    
    def _on_begin_stream(self):
        return False
    
    def begin_stream(self):
        if self.is_streaming:
            error("camera is already streaming")
            return False
        if self._ensure_open():
            info("VideoCamera: beginning stream")
            if self._on_begin_stream():
                self._is_streaming = True
                return True
        return False
    
    def _on_end_stream(self):
        return False

    def end_stream(self):
        if not self.is_streaming:
            error("camera is not currently streaming")
            return False
        info("VideoCamera: ending stream")
        if self._on_end_stream():
            self._is_streaming = False
            return True
        return False
    
    def _ensure_open(self):
        if not self.is_open:
            return self.open()
        return True
    
    def _ensure_closed(self):
        if self.is_open:
            return self.close()
        return True
    
    def _on_dispose(self):
        try:
            self._ensure_closed()
            self._is_streaming = False
        except Exception as ex:
            error("failed to dispose camera", ex)
    
    async def _on_dispose_async(self):
        self._on_dispose()
            
            