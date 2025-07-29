from queue import Queue
import time
from tyefi.__init__ import *
from tyefi.ipc import TyefiIpc
# from tkinter import *
import tkinter as tk
# from tkinter import ttk
import ttkbootstrap as ttk
from ttkbootstrap.toast import ToastNotification
from ttkbootstrap.constants import *
# from ttkthemes import ThemedTk
from ty3.time import Stopwatch, TimedAction

from tyefi.dsp.dsptoolkit import DspToolkit
from tyefi.dsp.dsprest import DspRest, MemoryFormat, WriteResponse
from tyefi.dsp.schema import DspSchema


class TyefiScene(ttk.Frame):
    def __init__(self, name: str, ui: "TyefiUI"):
        self.__ui = ui
        self.__name = name
        super().__init__(ui.root)
        
    @property
    def name(self):
        """Get the name of the scene."""
        return self.__name
    
    @property
    def subscribed_events(self) -> list[TyefiEvents]:
        """Return a list of events this scene is interested in."""
        return []
        
    @property
    def ui(self):
        """Get the TyefiUI instance associated with this scene."""
        return self.__ui
    
    @property
    def dsptoolkit(self) -> DspToolkit:
        """Get the DspToolkit instance associated with this scene."""
        return self.__ui.dsptoolkit
        
    def create_widgets(self):
        """Override this method to create widgets for the scene."""
        raise NotImplementedError("Subclasses should implement this method.")

    def handle_event(self, event: TyefiEventArgs) -> bool:
        """Handle events specific to this scene.
        Return True if the event was handled, False otherwise.
        """
        return False

class TyefiController:
    def __init__(self, ui: "TyefiUI"):
        self.__ui = ui
        
    @property
    def ui(self):
        """Get the TyefiUI instance associated with this controller."""
        return self.__ui



class TyefiUI:
    IDLE_TASK_UPDATE_INTERVAL = 0.1
    USER_TASK_UPDATE_INTERVAL = 0.25
    TYEFI_EVENTS_UPDATE_INTERVAL = 0.05
    
    def __init__(self):
        if os.environ.get('DISPLAY','') == '':
            print('no display found. Using :0.0')
            os.environ.__setitem__('DISPLAY', ':0.0')
        
        self.env = Envars(f"{TYEFI_ROOT.absolute}/tyefi.env")
        self.__client_id = TyefiEventClient.UI
        self.__event_mgr = TyefiEventManager(self.__client_id)
        self.__ipc = TyefiIpc(self.__client_id, event_mgr=self.__event_mgr)
        self.__is_running = False
        self.__timed_actions: list[TimedAction] = []
        self.__dsprest = DspRest()
        self.__dspschema = self.__dsprest.get_dsp_schema()
        # self.__root = ThemedTk(theme="equilux", screenName=":0.0")
        self.__root = ttk.Window(themename="superhero", screenName=":0.0")
        # self.__root.configure(background="#000")
        self.__root.title("Tyefi")
        self.__root.geometry("1024x600")
        self.__root.attributes('-zoomed', True)
        self.__root.attributes("-fullscreen", True)
        self.__current_scene = None
        self.__scenes: dict[str, TyefiScene] = {}
        self.__screen_width = self.__root.winfo_screenwidth()
        self.__screen_height = self.__root.winfo_screenheight()
        self.__toast_count = 0
        self.__idle_tasks_timer = Stopwatch(duration=self.IDLE_TASK_UPDATE_INTERVAL, repeat=True)
        self.__user_tasks_timer = Stopwatch(duration=self.USER_TASK_UPDATE_INTERVAL, repeat=True)
        self.__tyefi_events_timer = Stopwatch(duration=self.TYEFI_EVENTS_UPDATE_INTERVAL, repeat=True)
        try:
            self.__last_volume = self.__dsprest.get_volume()
        except Exception as ex:
            error(f"Failed to get initial volume: {ex}", ex)
            self.__last_volume = None
        try:
            self.__last_muted = self.__dsprest.get_mute()
        except Exception as ex:
            error(f"Failed to get initial mute state: {ex}", ex)
            self.__last_muted = False

        self.__tabs = ttk.Notebook(self.__root)
        self.__tabs.pack(fill=tk.BOTH, expand=True)


    @property
    def root(self):
        return self.__root
    
    @property
    def screen_width(self):
        """Get the width of the screen."""
        return self.__screen_width
    
    @property
    def screen_height(self):
        """Get the height of the screen."""
        return self.__screen_height

    @property
    def dspschema(self) -> DspSchema:
        """Get the DspSchema instance associated with this UI."""
        return self.__dspschema
    
    @property
    def dsprest(self) -> DspRest:
        """Get the DspRest instance associated with this UI."""
        return self.__dsprest

    @property
    def last_volume(self) -> VolumeValues:
        """Get the last volume values."""
        return self.__last_volume
    
    @property
    def last_muted(self) -> bool:
        """Get the last mute state."""
        return self.__last_muted 
    
    def __toast_elapsed(self):
        """Callback for when a toast notification has elapsed."""
        self.__toast_count -= 1
        if self.__toast_count < 0:
            self.__toast_count = 0
        info(f"Toast notification elapsed, remaining: {self.__toast_count}")
    
    def toast(self, title: str, message: str, duration: float = 5.0, alert: bool = False, position: tuple[int, int, str] = None, bootstyle: str = "info", icon: str = None):
        """Display a toast notification."""
        pos = position if position else (30, 30 + (self.__toast_count * 100), 'ne')
        toast = ToastNotification(
            title=title,
            message=message,
            duration=duration,
            alert=alert,
            position=pos,
            bootstyle=bootstyle,
            icon=icon
        )
        toast.show_toast()
        self.__toast_count += 1
        self.__timed_actions.append(TimedAction(self.__toast_elapsed, duration, repeat=TimedAction.REPEAT_NONE))

    def register_scene(self, scene: TyefiScene):
        if scene.name in self.__scenes:
            error(f"Scene with name {scene.name} already registered.")
        else:
            self.__scenes[scene.name] = scene
        
    def show_scene(self, scene_name: str):
        if scene_name in self.__scenes:
            self.load_scene(self.__scenes[scene_name])
        else:
            error(f"Scene {scene_name} not found in registered scenes.")
        
    def load_scene(self, scene: TyefiScene):
        """Load a new scene into the UI."""
        if self.__current_scene:
            self.__current_scene.destroy()
            
        scene.create_widgets()
        
        self.__tabs.add(scene, text=scene.name)
            
        self.__current_scene = scene
        # self.__current_scene.pack(fill=tk.BOTH, expand=True)
        
        self.__root.update_idletasks()
        
    def __process_events(self):
        if self.__current_scene is None:
            error("No current scene to handle event.")
            return
        
        # TODO: should each scene have it's own queue?
        event = self.__event_mgr.get_next_event()
        while event is not None:
            try:
                info(f"Handling event: {event}")
                if event.event_id == TyefiEvents.VOLUME_CHANGED:
                    volume: VolumeValues = event.get("volume")
                    if volume is None:
                        error("Volume changed event received with no volume data.")
                        volume = self.__dsprest.get_volume(VolumeFormat.ALL)
                        if volume is None:
                            error("Failed to get current volume after volume changed event.")
                    self.__last_volume = volume
                elif event.event_id == TyefiEvents.MUTE_CHANGED:
                    mute: bool = event.get_or_fail("is_muted")
                    self.__last_muted = mute
                
                if event.event_id in self.__current_scene.subscribed_events:
                    info(f"Event {event.event_id} handled by current scene: {self.__current_scene.name}")
                    self.__current_scene.handle_event(event)
                else:
                    warn(f"Event {event} not handled by current scene: {self.__current_scene.name}")
            except Exception as ex:
                error(f"An error occurred while handling event {event}: {ex}", ex)
            finally:
                event = self.__event_mgr.get_next_event()
        
    # def handle_event(self, event: TyefiEvents, *args, **kwargs):
    #     self.__event_queue.put((event, time.monotonic(), args, kwargs))
        
    def __on_ipc_message_received(self, message: TyefiEventArgs):
        info(f"Received IPC message: {message.event_id.name}")
        if self.__current_scene is not None:
            if message.event_id in self.__current_scene.subscribed_events:
                if self.__current_scene.handle_event(message):
                    info(f"Event {message.event_id} handled by current scene: {self.__current_scene.name}")
                else:
                    warn(f"Event {message.event_id} not handled by current scene: {self.__current_scene.name}")
        else:
            warn("No current scene to handle IPC message.")
    
    def __send_ping(self):
        """Send a ping message to the SERVICE to keep it alive."""
        info("Sending ping to SERVICE...")
        self.__ipc.publish(TyefiEventArgs(TyefiEventClient.SERVICE, TyefiEvents.PING))
        
    def run(self):
        self.__is_running = True
        try:
            self.__ipc.subscribe(TyefiEventClient.SERVICE)
            self.__ipc.start_publishing()
        
            self.__ipc.publish(TyefiEventArgs(self.__client_id, TyefiEvents.UI_STARTED))
        
            now = time.monotonic()
            self.__idle_tasks_timer.start(now)
            self.__user_tasks_timer.start(now)
            self.__tyefi_events_timer.start(now)
            
            if self.env.get_bool("SEND_PING", default=False):
                self.__timed_actions.append(TimedAction(self.__send_ping, self.env.get_float("SEND_PING_INTERVAL", default=5.0)))

            while self.__is_running:
                try:
                    if len(self.__timed_actions) > 0:
                        # update all timed actions
                        for action in list(self.__timed_actions):
                            action.update()
                            if action.is_expired:
                                info(f"Removing expired TimedAction: {action.name}")
                                self.__timed_actions.remove(action)
                                                        
                    if self.__idle_tasks_timer.update(now):
                        self.__root.update_idletasks()
                    if self.__user_tasks_timer.update(now):
                        self.__root.update()
                    if self.__tyefi_events_timer.update(now):
                        self.__process_events()

                    time.sleep(0.01)
                    now = time.monotonic()
                except KeyboardInterrupt:
                    info("Keyboard interrupt received, shutting down TyefiUI...")
                    break
                except Exception as ex:
                    error(f"An error occurred within TyefiUI main loop: {ex}", ex)
        except Exception as ex:
            error(f"An error occurred outside TyefiUI main loop: {ex}", ex)
        finally:
            self.quit()
            
    def quit(self):
        """Quit the application."""
        if self.__is_running:
            self.__is_running = False
            
            try:
                self.__ipc.publish(TyefiEventArgs(self.__client_id, TyefiEvents.UI_EXIT))
            except Exception as ex:
                error(f"Failed to publish UI_EXIT event: {ex}", ex)
            
            try:
                self.__ipc.shutdown()
            except Exception as ex:
                error(f"Failed to shutdown IPC: {ex}", ex)
            
            try:
                self.__root.destroy()
            except Exception as ex:
                error(f"Failed to destroy root window: {ex}", ex)
            info("TyefiUI has been quit successfully.")
        else:
            warn("TyefiUI is not running, nothing to quit.")
            
        
        

