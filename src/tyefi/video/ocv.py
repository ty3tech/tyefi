from time import sleep
from tyefi.__init__ import *
import cv2
import imutils
from beget.core.types import IDisposable


class VideoCamera(IDisposable):
    def __init__(self, name="default_camera", width=1024, height=600):
        os.environ["QT_DEBUG_PLUGINS"] = "1"
        os.environ["DISPLAY"] = ":0"
        
        if 'QT_QPA_PLATFORM_PLUGIN_PATH' in os.environ:
            plugin_path = os.environ['QT_QPA_PLATFORM_PLUGIN_PATH']
            # os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"] = f"{plugin_path}/platform"
            os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"] = "/home/tye/src/tyefi/.venv/lib/python3.11/site-packages/opencv_python.libs"
            log(f"QT_QPA_PLATFORM_PLUGIN_PATH changed from {plugin_path} to {os.environ['QT_QPA_PLATFORM_PLUGIN_PATH']}")

        # path = os.environ["PATH"]
        # os.environ["PATH"] = f"/home/tye/src/tyefi/.venv/lib/python3.11/site-packages/opencv_python.libs"
        # log(f"PATH changed to {os.environ['PATH']}")
        # os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"] = f"{plugin_path}:/home/tye/src/tyefi/.venv/lib/python3.11/site-packages/opencv_python.libs"
        
        self.name = name
        self.__camera: cv2.VideoCapture = None
        self.__is_streaming = False
        self.__camera_active = False
        self.width = width
        self.height = height
        self.__cur_frame = None
        
    @property
    def is_streaming(self):
        return self.__is_streaming
        
    def open(self):
        if self.__camera == None:
            self.__camera = cv2.VideoCapture(0)
        elif not self.__camera.isOpened():
            self.__camera.open(0)
        else:
            error(f"camera {self.name} is already open")
            return False
        
        if self.__ensure_open():
            self.__camera.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
            self.__camera.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
            return True
        else:
            error(f"failed to open camera {self.name}")
            return False
    
    def get_frame_jpeg(self):
        success, image = self.__camera.read()
        ret, jpeg = cv2.imencode('.jpg', image)
        return jpeg.tobytes()
    
    async def begin_stream(self):
        if self.__is_streaming:
            error(f"camera {self.name} is already streaming")
            return False
        
        if not self.__ensure_open():
            error(f"failed to begin streaming for camera {self.name}")
            return False
        
        self.__is_streaming = True
        self.__camera_active = True
        
        cv2.namedWindow(self.name, cv2.WINDOW_FREERATIO)
        # cv2.moveWindow(self.name, 0, 0)
        cv2.setWindowProperty(self.name, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
        cv2.resizeWindow(self.name, self.width, self.height)
        frame_num = 0
        try:
            while self.__is_streaming:
                success, self.__cur_frame = self.__camera.read()
                
                # ret, jpeg = cv2.imencode('.jpg', frame)
                if success and self.__cur_frame is not None:
                    # self.__cur_frame = imutils.resize(self.__cur_frame, width=self.width, height=self.height)
                    
                    cv2.imshow(self.name, self.__cur_frame)
                    log(f"frame {frame_num} read from camera {self.name}")
                    frame_num += 1
                else:
                    error(f"failed to read frame from camera {self.name}")
                    break
                
                if not cv2.waitKey(1):
                    break
        except Exception as ex:
            error("unhandled error in camera stream", ex)
        finally:
            self.__camera_active = False
            self.__cur_frame = None
            cv2.destroyAllWindows()

    def end_stream(self):
        if self.__camera == None or not self.__camera.isOpened() or not self.__is_streaming:
            error(f"camera {self.name} is not currently streaming")
            
            if self.__camera_active:
                error(f"camera {self.name} is still active while not streaming!")            
                self.__camera_active = False
            return False
        
        self.__is_streaming = False
        
        while self.__camera_active:
            sleep(0.1)
            
        log(f"camera {self.name} streaming ended")
        return True
    
    def __ensure_open(self):
        if self.__camera == None or not self.__camera.isOpened():
            return self.open()
        return True
    
    def _on_dispose(self):
        try:
            self.__is_streaming = False
            elapsed = 0 
            while self.__camera_active and elapsed < 5:
                sleep(0.1)
                elapsed += 0.1

            if self.__camera != None:
                self.__camera.release()
                self.__camera = None
            if self.__cur_frame != None:
                self.__cur_frame = None
        except Exception as ex:
            error("failed to dispose camera", ex)
    