from tyefi.__init__ import *

import subprocess
import time
import asyncio as aio

from beget.core.types import IDisposable
from tyefi.video.x11 import X11_Manager


class UIClient(IDisposable):
    def __init__(self, x11: X11_Manager, client_name: TyefiClients, process_args: list[str]=None):
        self._x11 = x11
        self._win = None
        self.__client_name = client_name
        self._ui_proc: subprocess.Popen = None
        self._ui_start_time = None
        self._is_running = False
        self.__proc_args = process_args

    @property
    def client_name(self):
        return self.__client_name
    
    @property
    def is_running(self):
        return self._is_running
    
    def start_ui(self):
        # if self.__is_async:
        #     aio.ensure_future(self._on_start_ui_async(), self._loop)
        # else:
        self._on_start_ui()
        # if not self._x11.is_win_registered(self.client_name):
        #     info("UIClient: registering window...")
        #     start = time.time()
        #     while self._win is None:
        #         time.sleep(.2)
        #         try:
        #             self._win = self._x11.register_win(self.client_name)
        #         except Exception as ex:
        #             error(f"error registering ui: {self.client_name}", ex)
        #         if (time.time() - start) >= 6:
        #             error(f"failed to register UIClient: {self.client_name}")
        #             break
                
    
    def stop_ui(self):
        # if self._x11.is_win_registered(self.client_name):
        #     self._win = self._x11.unregister_win(self.client_name)
        self._on_stop_ui()
    
    # async def _on_start_ui_async(self):
    #     self._on_start_ui()
    #     return await aio.sleep(0)
    
    # OVERRIDABLE
    def _on_start_ui(self):
        if not self.__proc_args:
            error(f"UIClient._on_start_ui({self}) has no proc_args")
            return
        
        info(f"{self.client_name} starting ui process with args: {self.__proc_args}")
        self._ui_proc = subprocess.Popen(self.__proc_args)
        self._ui_start_time = time.time()
        self._is_running = True
        
        self._ui_proc.stdout = sys.stdout
        self._ui_proc.stderr = sys.stderr
        
    # async def _on_stop_ui_async(self):
    #     self._on_stop_ui()
    #     return await aio.sleep(0)
    
    def _on_stop_ui(self):
        try:
            if self._ui_proc != None:
                if self._ui_proc.poll() != None:
                    warn(f"{self.client_name} ui_proc is already terminated")
                    return
                
                info(f"{self.client_name} terminating ui_proc")
                self._ui_proc.terminate()
                self._ui_proc.wait(3)
                if self._ui_proc.poll() != None:
                    warn(f"{self.client_name} failed to gracefully terminate ui_proc after 3 seconds, sending kill signal")
                    self._ui_proc.kill()
                    self._ui_proc.wait(3)
                    
                    if self._ui_proc.poll() != None:
                        raise Exception(f"{self.client_name} failed to terminate ui process")
                    else:
                        info(f"{self.client_name} ui process terminated")
                
                self._ui_proc = None
            else:
                error(f"{self.client_name} has no ui_proc to terminate")
        except Exception as ex:
            error(f"{self.client_name} failed to terminate ui process", ex)   

    def hide_ui(self):
        if self._is_running:
            self._x11.hide_win(self.__client_name)
    
    def show_ui(self):
        if not self._is_running:
            self.start_ui()
        else:
            self._x11.show_win(self.__client_name)
            
    def update_volume(self, new_volume: float=None, step: float=None, is_muted: bool=None):
        pass
            
    def _on_update(self):
        pass
    
    def update(self):
        self._on_update()
    
    def _on_dispose(self):
        self.stop_ui()
        return super()._on_dispose()
