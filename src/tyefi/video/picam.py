from time import sleep
from tyefi.__init__ import *
from picamera2 import Picamera2, Preview
from libcamera import Transform
from picamera2.encoders import H264Encoder
import asyncio as aio


class VideoCamera:
    def __init__(self, name="default_camera", width=1024, height=600):
        self.name = name
        self.__is_streaming = False
        self.__camera_active = False
        self.width = width
        self.height = height
        self.__cur_frame = None
        self.__camera = None
        self.__config = None
        
        os.environ["DISPLAY"] = ":0"
        os.environ["QT_DEBUG_PLUGINS"] = "1"
        if "QT_QPA_PLATFORM_PLUGIN_PATH" in os.environ:
            plugin_path = os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"]
            log(f"QT_QPA_PLATFORM_PLUGIN_PATH={plugin_path}")
        
        
    @property
    def is_streaming(self):
        return self.__is_streaming
    
    @property
    def is_active(self):
        return self.__camera_active
    
    @property
    def is_open(self):
        return self.__camera != None
        
    def open(self):
        try:
            if self.__camera == None:
                self.__camera = Picamera2()
                
                if not self.__camera:
                    error(f"failed to open camera {self.name}: {self.__camera}")
                    return False
            elif not self.is_open:
                pass 
            else:
                error(f"camera {self.name} is already open")
                return False
            
            if self.__ensure_open():
                encoders = self.__camera.encoders
                log(f"camera {self.name} encoders: {encoders}")
                self.__config = self.__camera.create_preview_configuration()
                self.__camera.configure(self.__config)
                return True
            else:
                error(f"failed to open camera {self.name}")
                return False
        except Exception as ex:
            error(f"failed to open camera {self.name}", ex)
            return False
    
    def get_frame_jpeg(self):
        self.__camera.capture_file("test.jpg")
    
    async def begin_stream(self):
        if self.__is_streaming:
            error(f"camera {self.name} is already streaming")
            return False
        
        if not self.__ensure_open():
            error(f"failed to begin streaming for camera {self.name}")
            return False
        
        self.__is_streaming = True
        self.__camera_active = True
        
        log(f"camera {self.name} streaming started")
        
        try:
            # encoder = H264Encoder(qp=30)
            # Transform(hflip=1)
            self.__camera.start_preview(Preview.QTGL, x=0, y=0, width=self.width, height=self.height, transform=None)
            self.__camera.start()
            
            # while self.__is_streaming:
            #     aio.sleep(0.1)
        except Exception as ex:
            error("unhandled error in camera stream", ex)
        # finally:
        #     self.__camera_active = False

    def end_stream(self):
        if self.__camera == None or not self.is_open or not self.__is_streaming:
            error(f"camera {self.name} is not currently streaming")
            
            if self.__camera_active:
                error(f"camera {self.name} is still active while not streaming!")            
                self.__camera_active = False
            return False
        
        self.__camera.stop_preview()
        self.__is_streaming = False
        self.__camera_active = False
        # while self.__camera_active:
        #     sleep(0.1)
        
        log(f"camera {self.name} streaming ended")
        return True
    
    def __ensure_open(self):
        if self.__camera == None or not self.is_open:
            return self.open()
        return True
    
    def dispose(self):
        try:
            if self.__camera != None:
                # self.__camera.release()
                self.__camera = None
            if self.__cur_frame != None:
                self.__cur_frame = None
        except Exception as ex:
            error("failed to dispose camera", ex)
    
    def __del__(self):
        self.dispose()