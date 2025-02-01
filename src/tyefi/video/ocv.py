from time import sleep

from tyefi.__init__ import *
from tyefi.video.__init__ import *
import cv2
import imutils
from beget.core.types import IDisposable


class Cv2Camera(VideoCamera):
    def __init__(self, name="default_camera", width=1024, height=600):
        super().__init__()
        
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
        self.__camera_active = False
        self.width = width
        self.height = height
        self.__cur_frame = None

    def _on_open(self):
        info("Cv2Camera: opening video capture:0")
        if self.__camera == None:
            self.__camera = cv2.VideoCapture(0)
        elif not self.__camera.isOpened():
            self.__camera.open(0)
        else:
            error(f"camera {self.name} is already open")
            return False
        
        if self.__camera.isOpened():
            self.__camera.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
            self.__camera.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
            info("Cv2Camera: camera opened successfully")
            return True
        else:
            error(f"Cv2Camera: failed to open camera {self.name}")
            return False
    
    def _on_get_frame_jpeg(self):
        success, image = self.__camera.read()
        ret, jpeg = cv2.imencode('.jpg', image)
        return jpeg.tobytes()
    
    def _on_begin_stream(self):
        info("Cv2Camera: beginning stream")
        self.__camera_active = True
        self._is_streaming = True
        
        cv2.namedWindow(self.name, cv2.WINDOW_FREERATIO)
        # cv2.moveWindow(self.name, 0, 0)
        cv2.setWindowProperty(self.name, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
        cv2.setWindowProperty(self.name, cv2.WND_PROP_TOPMOST, 1)
        cv2.resizeWindow(self.name, self.width, self.height)
        frame_num = 0
        try:
            while self.is_streaming:
                success, self.__cur_frame = self.__camera.read()
                
                # ret, jpeg = cv2.imencode('.jpg', frame)
                if success and self.__cur_frame is not None:
                    # self.__cur_frame = imutils.resize(self.__cur_frame, width=self.width, height=self.height)
                    
                    cv2.imshow(self.name, self.__cur_frame)
                    # log(f"Cv2Camera: frame {frame_num} read from camera {self.name}")
                    frame_num += 1
                else:
                    error(f"Cv2Camera: failed to read frame from camera {self.name}")
                    break
                
                if not cv2.waitKey(1):
                    break
                sleep(.01)
        except Exception as ex:
            error("Cv2Camera: unhandled error in camera stream", ex)
        finally:
            info("Cv2Camera: stream is ending")
            self.__camera_active = False
            self.__cur_frame = None
            cv2.destroyAllWindows()

    def _on_end_stream(self):
        info("Cv2Camera: ending stream")
        if self.__camera == None or not self.__camera.isOpened():
            error(f"Cv2Camera: camera {self.name} is not currently streaming")
            
            if self.__camera_active:
                error(f"Cv2Camera: camera {self.name} is still active while not streaming!")            
                self.__camera_active = False
            return False
        
        self._is_streaming = False
        
        while self.__camera_active:
            sleep(0.1)
            
        log(f"Cv2Camera: camera {self.name} streaming ended")
        return True

    def _on_dispose(self):
        try:
            super()._on_dispose()
            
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
    