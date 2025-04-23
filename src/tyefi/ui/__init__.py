from asyncio import AbstractEventLoop, CancelledError
import threading
import os
import time

from tyefi.__init__ import *

from beget.core.events import Event
from beget.core.fs import *
from beget.core.log import *
from tyefi.utils.linq import *

import tkinter
from tkinter import PhotoImage, ttk
import threading
from beget.core.types import *
from async_tkinter_loop import async_handler, async_mainloop
from ttkthemes import ThemedTk

from tyefi.video.x11 import X11_Manager
from tyefi.clients import UIClient


IMG_DIR = TYEFI_ROOT["resources/img"]


class UIPropType(Enum):
    STRING = 1
    INT = 2
    FLOAT = 3
    BOOL = 4


class UIProp:
    def __init__(self, root: tkinter.Tk, type: UIPropType, name: str, init_value=None):
        if type == UIPropType.STRING:
            self.__var = tkinter.StringVar(root, init_value, name)
        elif type == UIPropType.INT:
            self.__var = tkinter.IntVar(root, init_value, name)
        elif type == UIPropType.FLOAT:
            self.__var = tkinter.DoubleVar(root, init_value, name)
        elif type == UIPropType.BOOL:
            self.__var = tkinter.BooleanVar(root, init_value, name)
        else:
            self.__var = None
            error(f"unknown or unimplemented UIPropType: {type}")
        
        if init_value is not None:
            self.value = init_value

    @property
    def var(self) -> tkinter.Variable:
        return self.__var
    
    @property
    def value(self):
        return self.__var.get()

    @value.setter
    def value(self, val):
        self.__var.set(val)
        


class TyefiUI(UIClient):
    SHUTDOWN_CMD = "shutdown"
    CLOSE_ALL_CMD = "close_all"
    DEFAULT_THEME = "equilux"
    
        
    # def __init__(self, x11: X11_Manager, hw: HwInfo, car_acc_sw: IOButton, cam_trig: IOSwitch, cam_sw: IOSwitch, auto_restart_on_error=True):
    def __init__(self, x11: X11_Manager, initial_screen: "UIScreen" = None, async_loop: AbstractEventLoop=None, auto_restart_on_error=True):
        super().__init__(x11, TyefiClients.TYEFI)
        
        self.__thread: threading.Thread = None
        self.__async_task: aio.Task = None
        self.__auto_restart = auto_restart_on_error
        self.__current_screen: UIScreen = None
        self.__next_screen: UIScreen = initial_screen
        self.__registered_screens = {}
        self.__async_loop = async_loop
        self.theme = TyefiUI.DEFAULT_THEME
        self.ui_selected = Event("ui_selected")
        self.ui_cmd = Event("cmd_selected")
        self.default_screen: UIScreen = None
    
    def create_style(self, root: tkinter.Tk, theme: str = None):
        bg_style = ttk.Style(root)
        bg_style.theme_settings(theme if theme else self.theme, {
            "Title.TLabel": {
                "configure": {
                    "padding": [20, 10],
                    "font": "helvetica 24",
                    "background": "#05343a"
                },
            },
            "Subtext.TLabel": {
                "configure": {
                    "padding": [4, 4],
                    "font": "helvetica 8 italic",
                    "background": "#05343a"
                },
            },
            "HWStat.TLabel": {
                "configure": {
                    "font": "helvetica 16 bold",
                    "foreground": "#ddd",
                }  
            },
            "BG.TFrame": {
                "configure": {
                    "padding": 0
                },
                "map": {
                    "background": "#333",
                    "fieldbackground": "#333",
                    "foreground": "#ddd"
                }
            },
            "Primary.TButton": {
                "configure": {
                    "font": "helvetica 24",
                    "padding": [10, 50],
                }
            },
            "Secondary.TButton": {
                "configure": {
                    "font": "helvetica 16",
                    "padding": [10, 50],
                }
            },
            "Danger.Secondary.TButton": {
                "map": {
                    "background": [("active", "#c00"), ("!disabled", "#a00")],
                    "fieldbackground": [("active", "#c00"), ("!disabled", "#a00")],
                    "foreground": [("active", "#eee"), ("focus", "#fff"), ("!disabled", "#bbb")],
                }
            },
            "Warning.Secondary.TButton": {
                "map": {
                    "background": [("active", "#fde75f"), ("focus", "#fff56c")],
                    "fieldbackground": "#c00",
                    "foreground": "#fff"
                }
            },
            "Loading.TLabel": {
                "configure": {
                    "padding": 0,
                    "font": "helvetica 24"
                }
            }
        })
        
    # async def __run_async(self):
    #     try:
    #         if (self.__next_screen == None):
    #             if self.default_screen == None:
    #                 raise Exception("UI has no current_screen set")
    #             else:
    #                 self.__next_screen = self.default_screen

    #         info(f"initializing UI on thread: {threading.current_thread().name}")
            
    #         if self.__current_screen != None:
    #             warn("UI.__run is changing screens but __current_screen has not been unloaded yet.")
    #             self.__current_screen.unload_ui()
                
    #         self.__current_screen = self.__next_screen
    #         self.__next_screen = None
            
    #         # if self.__thread.ident != threading.current_thread().ident:
    #         #     raise Exception("UI must be initialized on the same thread it is run on")

    #         if not self.__current_screen.is_initialized:
    #             self.__current_screen.init_ui()
                
    #         self.__current_screen.load_ui()
    #     except Exception as ex:
    #         error(f"failed to initialize UI: {ex}", ex)
    #         self._is_running = False
    #         return
        
    #     while self._is_running:
    #         try:
    #             info("UI starting mainloop")
    #             async_mainloop(self.__current_screen.root)
    #         except CancelledError:
    #             info("UI thread received CancelledError, exiting")
    #             self._is_running = False
    #             self.__async_task = None
    #         except KeyboardInterrupt:
    #             info("UI thread received KeyboardInterrupt, exiting")
    #             self._is_running = False
    #             self.__async_task = None
    #         except threading.ThreadError as ex:
    #             error(f"UI thread failed: {ex}", ex)
    #             if self.__auto_restart:
    #                 warn("auto-restarting UI thread")
    #             else:
    #                 warn("UI.auto_restart is False, UI thread is exiting.")
    #                 self.__async_task = None
    #                 self._is_running = False
    #         except Exception as ex:
    #             error(f"UI thread failed: {ex}", ex)
    #             if self.__auto_restart:
    #                 warn("auto-restarting UI thread")
    #             else:
    #                 warn("UI.auto_restart is False, UI thread is exiting.")
    #                 self.__async_task = None
    #                 self._is_running = False

    # def run_async(self):
    #     if self._is_running:
    #         if self.__async_task is None or self.__async_task.done():
    #             error("UI task is already running, but __async_task is None or not alive. starting new task")
    #             self.__async_task = None
    #         else:
    #             error("UI task is already running")
    #             return
        
    #     if self.__async_task is not None:
    #         if not self.__async_task.done():
    #             error("ui task is already running")
    #             return
    #         else:
    #             warn("UI.__async_task is not None, but is it not alive. starting a new thread.")
    #             self.__async_task = None
        
    #     if self.__async_task is None:
    #         self._is_running = True
    #         self.__async_task = aio.ensure_future(self.__run_async())
    #     else:
    #         error("failed to start UI task")
            
    #     return self._is_running

    # async def _on_start_ui_async(self):
    #     if self._is_running:
    #         if self.__async_task is None or self.__async_task.done():
    #             error("UI thread is already running, but __thread is None or not alive. starting new thread")
    #             self.__async_task = None
    #         else:
    #             error("UI thread is already running")
    #             return
        
    #     if self.__async_task is not None:
    #         if not self.__async_task.done():
    #             error("ui thread is already running")
    #             return
    #         else:
    #             warn("UI.__thread is not None, but is it not alive. starting a new thread.")
    #             self.__async_task = None
        
    #     if self.__async_task is None:
    #         info("TyefiUI: starting UI task")
    #         self._is_running = True
    #         self.__async_task = aio.ensure_future(self.__run_async())
    #     else:
    #         error("failed to start UI task")
        
    #     return await aio.sleep(0)

    @property
    def is_on_ui_thread(self):
        if self.__thread is None:
            return False
        return self.__thread.ident == threading.current_thread().ident

    def _on_start_ui(self):
        if self._is_running:
            if self.__thread is None or not self.__thread.is_alive():
                error("UI thread is already running, but __thread is None or not alive. starting new thread")
                self.__thread = None
            else:
                error("UI thread is already running")
                return
        
        if self.__thread is not None:
            if self.__thread.is_alive():
                error("ui thread is already running")
                return
            else:
                warn("UI.__thread is not None, but is it not alive. starting a new thread.")
                self.__thread = None
        
        if self.__thread is None:
            info("TyefiUI: starting UI thread")
            self._is_running = True
            self.__thread = threading.Thread(target=self.__run)
            self.__thread.daemon = True
            self.__thread.start()
        else:
            error("failed to start UI thread")
            
    def __run(self):
        try:
            if not self.is_on_ui_thread:
                error("UI thread is not running on the UI thread")
                return
            
            if (self.__next_screen == None):
                if self.default_screen == None:
                    raise Exception("UI has no current_screen set")
                else:
                    self.__next_screen = self.default_screen

            info(f"initializing UI on thread: {threading.current_thread().name}")
            
            if self.__current_screen != None:
                warn("UI.__run is changing screens but __current_screen has not been unloaded yet.")
                self.__current_screen.unload_ui()
                
            self.__current_screen = self.__next_screen
            self.__next_screen = None
            
            if self.__thread.ident != threading.current_thread().ident:
                raise Exception("UI must be initialized on the same thread it is run on")

            if not self.__current_screen.is_initialized:
                self.__current_screen.init_ui()
                
            self.__current_screen.load_ui()
        except Exception as ex:
            error(f"failed to initialize UI: {ex}", ex)
            self._is_running = False
            return
        
        try:
            while self._is_running:
                try:
                    info("UI starting mainloop")
                    self.__current_screen.root.mainloop()
                except CancelledError:
                    info("UI thread received CancelledError, exiting")
                    self._is_running = False
                    self.__thread = None
                except KeyboardInterrupt:
                    info("UI thread received KeyboardInterrupt, exiting")
                    self._is_running = False
                    self.__thread = None
                except threading.ThreadError as ex:
                    error(f"UI thread failed: {ex}", ex)
                    if self.__auto_restart:
                        warn("auto-restarting UI thread")
                    else:
                        warn("UI.auto_restart is False, UI thread is exiting.")
                        self.__thread = None
                        self._is_running = False
                except Exception as ex:
                    error(f"UI thread failed: {ex}", ex)
                    if self.__auto_restart:
                        warn("auto-restarting UI thread")
                    else:
                        warn("UI.auto_restart is False, UI thread is exiting.")
                        self.__thread = None
                        self._is_running = False
        finally:
            if self.__current_screen != None:
                self.__current_screen.unload_ui()
        
    
    def _on_stop_ui(self):
        if self._is_running:
            warn("UI stopping mainloop thread")
            
        self._is_running = False
        if self.__thread is not None:
            if self.__thread.is_alive():
                try:
                    self.__thread.join(5)
                except Exception as ex:
                    error(f"failed to join UI thread after 5 seconds: {ex}", ex)
                    return False
            else:
                self.__thread = None
        return True
                
    # def exec_async(self, task):
    #     if self.__async_task is not None:
    #         return aio.ensure_future(task, loop=self.__async_task.get_loop())
                
    def register_screen(self, screen: "UIScreen"):
        if screen is None:
            error("cannot register None screen")
            return
        
        if screen.name in self.__registered_screens:
            warn(f"screen '{screen.name}' is already registered")
            return
        
        self.__registered_screens[screen.name] = screen
        return screen
                
    def change_screen(self, screen: "UIScreen | str"):
        if screen is None:
            error("cannot change to None screen")
            return
        
        try:
            if isinstance(screen, str):
                if screen in self.__registered_screens:
                    screen = self.__registered_screens[screen]
                else:
                    raise ValueError(f"screen '{screen}' is not registered")
            elif isinstance(screen, UIScreen):
                if screen not in self.__registered_screens.values():
                    warn(f"screen '{screen}' is not registered")
                    self.register_screen(screen)
            else:
                raise ValueError(f"screen '{screen}' is not a valid UIScreen or registered screen name")
                    
            if self.__next_screen != None:
                warn(f"UI.change_screen is overwriting __next_screen {self.__next_screen} with {screen}.")
            
            info(f"TyefiUI.change_screen: from {(self.__current_screen if self.__current_screen else '(none)')} to {screen}")
            
            if self._is_running:
                if self._on_stop_ui():
                    self.__next_screen = screen
                    # self.run_async()
                    self.__run()
                else:
                    error("failed to stop UI thread")
                    return False
            else:
                self.__next_screen = screen
        except Exception as ex:
            error(f"failed to change screen: {ex}", ex)

    def _on_dispose(self):
        # try:
        #     self.stop()
        # except Exception as ex:
        #     error(f"failed to stop UI thread: {ex}", ex)
            
        try:
            if self.__current_screen != None:
                self.__current_screen.unload_ui()
                self.__current_screen = None
        except Exception as ex:
            error(f"failed to destroy UI root: {ex}", ex)
    
    # async def _on_dispose_async(self):
    #     self._on_dispose()
    #     return await super()._on_dispose_async()
    
    


class UIScreen(IAsyncDisposable):
    def __init__(self, main: TyefiUI, theme: str = None):
        self.__main = main
        self.__theme = theme if theme else self.__main.theme
        self.__root: ThemedTk = None
        self.__is_initialized = False
        self.__is_loaded = False
        self.__main.register_screen(self)
    
    @property
    def main(self):
        return self.__main
    
    @property
    def root(self):
        return self.__root
    
    @property
    def is_initialized(self):
        return self.__is_initialized
    
    @property
    def is_loaded(self):
        return self.__is_loaded
    
    @property
    def name(self):
        warn(f"UIScreen.name is not implemented in subclass {self.__class__.__name__}")
        return "UIScreen"
    
    def init_ui(self):
        if not self.__is_initialized:
            if self.__root is None:
                self.__root = ThemedTk(screenName=self.main._x11.def_display_name, theme = self.__theme)
            else:
                error(f"UIScreen.init_ui: root is already initialized. destroying and reinitializing")
                self.__root.destroy()
                self.__root = ThemedTk(screenName=self.main._x11.def_display_name, theme = self.__theme)

            self.__style = self.main.create_style(self.root)
            self.root.configure(background="#444")
            self.root.title("Tyefi")
            self.root.geometry("1024x600")
            # self.root.attributes('-zoomed', True)
            self.root.attributes("-fullscreen", True)
            
            self._on_init_ui()
            self.__is_initialized = True
    
    def load_ui(self):
        self._on_enter_screen()
        self.__is_loaded = True
    
    def unload_ui(self):
        self._on_exit_screen()
        self._on_unload_ui()
        self.__is_loaded = False
        
    def _on_init_ui(self):
        raise NotImplementedError(f"UIScreen._on_init_ui is not implemented in subclass {self.__class__.__name__}")
    
    def _on_unload_ui(self):
        pass
    
    def _on_enter_screen(self):
        info(f"entering screen: {self}")
    
    def _on_exit_screen(self):
        info(f"exiting screen: {self}")
    
    def _on_dispose(self):
        # try:
        #     self.stop()
        # except Exception as ex:
        #     error(f"failed to stop UI thread: {ex}", ex)
            
        try:
            if self.root != None:
                self.root.destroy()
                self.root = None
        except Exception as ex:
            error(f"failed to destroy UI root: {ex}", ex)
    
    async def _on_dispose_async(self):
        self._on_dispose()
        return await super()._on_dispose_async()

    def __str__(self):
        return self.name
    

