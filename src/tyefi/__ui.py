from asyncio import CancelledError
from enum import Enum, auto
import tkinter
from tkinter import ttk
import threading
from beget.core.types import *
from beget.core.events import Event
from async_tkinter_loop import async_handler, async_mainloop
from ttkthemes import ThemedTk


from tyefi.__init__ import *
from tyefi.clients import UI_Client
from tyefi.video.x11 import X11_Manager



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
        

class UI(UI_Client):
    SHUTDOWN_CMD = "shutdown"
    CLOSE_ALL_CMD = "close_all"
    
    @staticmethod
    def __create_style(root: tkinter.Tk):
        bg_style = ttk.Style(root)
        bg_style.theme_settings("equilux", {
            "Title.TLabel": {
                "configure": {
                    "padding": 0,
                    "font": "helvetica 24"
                },
            },
            "BG.TFrame": {
                "configure": {
                    "padding": 0
                },
                "map": {
                    "background": "#000",
                    "fieldbackground": "#000",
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
                    "font": "helvetica 20",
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
        
    def __init__(self, x11: X11_Manager, auto_restart_on_error=True):
        # if threading.current_thread().ident != threading.main_thread().ident:
        #     raise Exception("UI must be created in the main thread")
        
        super().__init__(x11, TyefiUI.TYEFI)
        
        self.__thread: threading.Thread = None
        self.__async_task: aio.Task = None
        self.__auto_restart = auto_restart_on_error
        self.__root: tkinter.Tk = None
        self.ui_selected = Event("ui_selected")
        self.ui_cmd = Event("cmd_selected")
        
    
    def __init_ui(self):
        # if threading.current_thread().ident != threading.main_thread().ident:
        #     raise Exception("UI must be created in the main thread")
        info(f"initializing UI on thread: {threading.current_thread().name}")
        
        if self.__thread.ident != threading.current_thread().ident:
            raise Exception("UI must be initialized on the same thread it is run on")
        
        self.__root = ThemedTk(theme="equilux")
        self.__style = UI.__create_style(self.__root)
        self.__root.configure(background="#000")
        self.__root.title("Tyefi")
        self.__root.geometry("1024x600")
        self.__root.attributes('-zoomed', True)
        self.__root.attributes("-fullscreen", True)
        
        self.__bg = ttk.Frame(self.__root, width=1024, height=600)
        self.__bg.pack(expand=1, fill="both")

        self.__lbl_title = ttk.Label(self.__bg, 
                                           text="tyefi - car audio you can depend on*",
                                           font=("Arial", 24),
                                           style="Title.TLabel")
        self.__lbl_title.grid(row=0, columnspan=4, pady=20, sticky="ew")
        
        self.__prop_main_msg = UIProp(self.__root, UIPropType.STRING, "root.main_msg", "tyefi is loading...")
        self.__lbl_loading_msg = ttk.Label(self.__bg, 
                                           text="tyefi is loading...",
                                           style="Loading.TLabel")
        self.__lbl_loading_msg.grid(row=1, columnspan=4, pady=30, padx=50, sticky="n")
        # self.__lbl_loading_msg.configure(background="#000", foreground="#ddd")
        # self.__lbl_loading_msg.place(x=150, y=100)
        self.__prop_main_msg.value = "tyefi is loading..."
        # self.__lbl_loading_msg.pack()
        
        self.__btn_moode = ttk.Button(self.__bg, text="MOODE", command=self.__on_btn_moode_click, style="Primary.TButton")
        self.__btn_moode.configure(padding=20)
        self.__btn_moode.grid(row=2, column=0, padx=10, pady=50)

        self.__btn_carplay = ttk.Button(self.__bg, text="CARPLAY", command=self.__on_btn_carplay_click, style="Primary.TButton")
        self.__btn_carplay.configure(padding=20)
        self.__btn_carplay.grid(row=2, column=1, padx=10, pady=50)
        
        self.__btn_camera = ttk.Button(self.__bg, text="CAMERA", command=self.__on_btn_camera_click, style="Primary.TButton")
        self.__btn_camera.configure(padding=20)
        self.__btn_camera.grid(row=2, column=2, padx=10, pady=50)
        
        self.__btn_shutdown = ttk.Button(self.__bg, text="SHUTDOWN", command=self.__on_btn_shutdown_click, style="Danger.Secondary.TButton")
        self.__btn_shutdown.configure(padding=20)
        self.__btn_shutdown.grid(row=3, column=2, padx=10, pady=50)
        
        self.__btn_close = ttk.Button(self.__bg, text="CLOSE ALL", command=self.__on_btn_close_click, style="Secondary.TButton")
        self.__btn_close.configure(padding=20)
        self.__btn_close.grid(row=3, column=1, padx=10, pady=50)

        # self.__bg.pack()

    async def __run_async(self):
        while self._is_running:
            try:
                info("UI starting mainloop")
                async_mainloop(self.__root)
                # self.__root.mainloop()
            except CancelledError:
                info("UI thread received CancelledError, exiting")
                self._is_running = False
                self.__async_task = None
            except KeyboardInterrupt:
                info("UI thread received KeyboardInterrupt, exiting")
                self._is_running = False
                self.__async_task = None
            except threading.ThreadError as ex:
                error(f"UI thread failed: {ex}", ex)
                if self.__auto_restart:
                    warn("auto-restarting UI thread")
                else:
                    warn("UI.auto_restart is False, UI thread is exiting.")
                    self.__async_task = None
                    self._is_running = False
            except Exception as ex:
                error(f"UI thread failed: {ex}", ex)
                if self.__auto_restart:
                    warn("auto-restarting UI thread")
                else:
                    warn("UI.auto_restart is False, UI thread is exiting.")
                    self.__async_task = None
                    self._is_running = False

    def run_async(self):
        if self._is_running:
            if self.__async_task is None or self.__async_task.done():
                error("UI task is already running, but __async_task is None or not alive. starting new task")
                self.__async_task = None
            else:
                error("UI task is already running")
                return
        
        if self.__async_task is not None:
            if not self.__async_task.done():
                error("ui task is already running")
                return
            else:
                warn("UI.__async_task is not None, but is it not alive. starting a new thread.")
                self.__async_task = None
        
        if self.__async_task is None:
            self._is_running = True
            aio.run
            self.__async_task = aio.ensure_future(self.__run_async())
        else:
            error("failed to start UI task")
            
        return self._is_running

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
            self._is_running = True
            self.__thread = threading.Thread(target=self.__run)
            self.__thread.start()
        else:
            error("failed to start UI thread")
            
    def __run(self):
        try:
            self.__init_ui()
        except Exception as ex:
            error(f"failed to initialize UI: {ex}", ex)
            self._is_running = False
            return
        
        while self._is_running:
            try:
                info("UI starting mainloop")
                self.__root.mainloop()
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
    
    def _on_stop_ui(self):
        if self._is_running:
            info("UI stopping mainloop thread")
            
        self._is_running = False
        if self.__thread is not None:
            if self.__thread.is_alive():
                try:
                    self.__thread.join(5)
                except Exception as ex:
                    error(f"failed to join UI thread after 5 seconds: {ex}", ex)
            else:
                self.__thread = None
    
    def __on_btn_moode_click(self):
        info("MOODE BUTTON CLICKED")
        self.ui_selected.emit(ui=TyefiUI.MOODE)
        
    def __on_btn_carplay_click(self):
        info("CARPLAY BUTTON CLICKED")
        self.ui_selected.emit(ui=TyefiUI.CARPLAY)
        
    def __on_btn_camera_click(self):
        info("CAMERA BUTTON CLICKED")
        self.ui_selected.emit(ui=TyefiUI.CAMERA)
    
    def __on_btn_shutdown_click(self):
        info("TyefiUI: shutdown initiated")
        self.ui_cmd.emit(cmd=UI.SHUTDOWN_CMD)
    
    def __on_btn_close_click(self):
        info("TyefiUI: close all windows")
        self.ui_cmd.emit(cmd=UI.CLOSE_ALL_CMD)
        
    def _on_dispose(self):
        # try:
        #     self.stop()
        # except Exception as ex:
        #     error(f"failed to stop UI thread: {ex}", ex)
            
        try:
            self.__root.destroy()
        except Exception as ex:
            error(f"failed to destroy UI root: {ex}", ex)
    
    async def _on_dispose_async(self):
        self._on_dispose()
        return await super()._on_dispose_async()
    
    



def main():
    ui = TyefiUI()
    home = HomeScene(ui)
   
    ui.load_scene(home)
    ui.run()
    
    # if UI ends early, keep the loop running
    while tyefi.is_running:
        try:
            sleep(0.1)
        except KeyboardInterrupt:
            info("KeyboardInterrupt received, exiting...")
            break
    
    info("Main thread exiting, UI and service shutting down...")

if __name__ == "__main__":
    main()
    
    # asyncio.set_event_loop_policy(aiotkinter.TkinterEventLoopPolicy())
    # loop = asyncio.get_event_loop()
    # loop.run_forever()
    # ui = TyefiUI()
    
    # aio.run(main())