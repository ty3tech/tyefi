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


class TyefiSceneState(Enum):
    UNREGISTERED = 0,
    REGISTERED = 1,
    LOADED = 2,
    INACTIVE = 3,
    ACTIVE = 4,
    DESTROYED = 5


class TyefiScene(ttk.Frame):
    def __init__(self, name: str, ui: "TyefiUI", subscribed_events: list[TyefiEvents]=None):
        self.__ui = ui
        self.__name = name
        self.__log = LogWriter(source=self, name=f"scene_{name}")
        self.__state = TyefiSceneState.UNREGISTERED
        self._subscribed_events: list[TyefiEvents] = subscribed_events if subscribed_events else []
        super().__init__(ui.root)
        
    @property
    def name(self):
        """Get the name of the scene."""
        return self.__name
    
    @property
    def log(self):
        return self.__log
    
    @property
    def state(self) -> TyefiSceneState:
        """Get the current state of the scene."""
        return self.__state
    
    @property
    def subscribed_events(self) -> list[TyefiEvents]:
        """Return a list of events this scene is interested in."""
        return self._subscribed_events

    @property
    def ui(self):
        """Get the TyefiUI instance associated with this scene."""
        return self.__ui
    
    @property
    def dsprest(self) -> DspRest:
        """Get the DspToolkit instance associated with this scene."""
        return self.__ui.dsprest
    
    @property
    def dspschema(self) -> DspSchema:
        """Get the DspSchema instance associated with this scene."""
        return self.__ui.dspschema
    
    def change_state(self, new_state: TyefiSceneState):
        if new_state == self.__state:
            self.log.warn(f"Scene {self.name} is already in state {self.__state.name}. No change made.")
            return False
        self.__state = new_state
        verbose(f"Scene {self.name} changed state to {self.__state.name}.")
        return True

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
        self.env = Envars(f"{TYEFI_ROOT.absolute}/tyefi.env")
        self.__client_id = TyefiEventClient.UI
        self.__log = LogWriter(source=self, name="tyefi_ui")
        self.__event_mgr = TyefiEventManager(self.__client_id)
        self.__ipc = TyefiIpc(self.__client_id, event_mgr=self.__event_mgr)
        self.__is_running = False
        self.__timed_actions: list[TimedAction] = []
        self.__dsprest = DspRest()
        self.__dspschema = self.__dsprest.get_dsp_schema()
        self.__toast_count = 0
        self.__idle_tasks_timer = Stopwatch(duration=self.IDLE_TASK_UPDATE_INTERVAL, repeat=True)
        self.__user_tasks_timer = Stopwatch(duration=self.USER_TASK_UPDATE_INTERVAL, repeat=True)
        self.__tyefi_events_timer = Stopwatch(duration=self.TYEFI_EVENTS_UPDATE_INTERVAL, repeat=True)
        try:
            self.__last_volume = self.__dsprest.get_volume()
        except Exception as ex:
            self.log.error(f"Failed to get initial volume: {ex}", ex)
            self.__last_volume = None
        try:
            self.__last_muted = self.__dsprest.get_mute()
        except Exception as ex:
            self.log.error(f"Failed to get initial mute state: {ex}", ex)
            self.__last_muted = False
            
        if os.environ.get('DISPLAY','') == '':
            self.log.warn('no display found. Using :0.0')
            os.environ.__setitem__('DISPLAY', ':0.0')

        self.__current_scene = None
        self.__scenes: dict[str, TyefiScene] = {}
        
        self.__root = ttk.Window(themename="superhero", screenName=":0.0")
        self.__root.title("Tyefi")
        self.__root.geometry("1024x600")
        self.__root.attributes('-zoomed', True)
        self.__root.attributes("-fullscreen", True)
        self.__screen_width = self.__root.winfo_screenwidth()
        self.__screen_height = self.__root.winfo_screenheight()
        
        self.__style = ttk.Style()
        # self.__style.configure('.', font=('Helvetica', 20))
        self.__style.configure('TNotebook.Tab', font=('Helvetica', 32), padding_x=30, padding_y=30)

        self.__tabs = ttk.Notebook(self.__root)
        self.__tabs.pack(fill=tk.BOTH, expand=True)
        self.__tabs.bind("<<NotebookTabChanged>>", self.__on_tab_changed)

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
    def log(self):
        """Get the LogWriter instance associated with this UI."""
        return self.__log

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
    
    @property
    def current_scene(self) -> TyefiScene:
        """Get the currently active scene."""
        return self.__current_scene
    
    def __toast_elapsed(self):
        """Callback for when a toast notification has elapsed."""
        self.__toast_count -= 1
        if self.__toast_count < 0:
            self.__toast_count = 0
        self.log.info(f"Toast notification elapsed, remaining: {self.__toast_count}")
    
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

    def __change_current_scene(self, new_scene: TyefiScene):
        if new_scene is None:
            self.log.error("Cannot change to None scene.")
            return
        if self.__current_scene == new_scene:
            self.log.warn(f"Scene {new_scene.name} is already the current scene. No change made.")
            return
        
        if self.__current_scene is not None:
            if self.__current_scene.state == TyefiSceneState.ACTIVE:
                self.__current_scene.change_state(TyefiSceneState.INACTIVE)
                self.log.info(f"Deactivating current scene: {self.__current_scene.name}")
            else:
                self.log.warn(f"Current scene {self.__current_scene.name} is not active, cannot deactivate.")
        
        ix = self.__tabs.index(new_scene)
        if ix >= 0:
            current_tab_index = self.__tabs.index("current")
            if current_tab_index != ix:
                self.log.info(f"Changing current scene to: {new_scene.name} at index {ix}")
                self.__tabs.select(ix)
            else:
                self.log.info(f"Scene {new_scene.name} is already the current scene at index {ix}. No change made.")
        else:
            self.log.error(f"Scene {new_scene.name} not found in tabs, cannot change current scene.")
            return
        
        # self.__current_scene = new_scene
        # if self.__current_scene.state.value < TyefiSceneState.ACTIVE.value:
        #     self.__current_scene.change_state(TyefiSceneState.ACTIVE)
        #     self.log.info(f"Activating scene: {self.__current_scene.name}")
        
    def __on_tab_changed(self, *args):
        current_tab_index = self.__tabs.index("current")
        current_tab_name = self.__tabs.tab(current_tab_index, "text")
        if current_tab_name in self.__scenes:
            new_scene = self.__scenes[current_tab_name]
            
            if self.__current_scene is not None and self.__current_scene.name == new_scene.name:
                self.log.info(f"Current scene {self.__current_scene.name} is already the selected scene. No change made.")
                return
            
            self.log.info(f"tab changed to index={current_tab_index}, scene: {new_scene.name}")
            # self.load_scene(new_scene)
            self.__current_scene = new_scene

            if new_scene.state.value < TyefiSceneState.LOADED.value:
                self.log.info("loading scene: " + new_scene.name)
                new_scene.create_widgets()
                new_scene.change_state(TyefiSceneState.LOADED)
            
            if self.__current_scene.state.value < TyefiSceneState.ACTIVE.value:
                self.log.info(f"Activating scene: {self.__current_scene.name}")
                self.__current_scene.change_state(TyefiSceneState.ACTIVE)
                
            self.__root.update_idletasks()
        else:
            self.log.error(f"Current tab {current_tab_name} is not a registered scene. current_scene= {self.__current_scene.name if self.__current_scene else 'None'}")

    def register_scene(self, scene: TyefiScene):
        if scene.name in self.__scenes:
            self.log.error(f"Scene with name {scene.name} already registered.")
            return False
        else:
            self.__scenes[scene.name] = scene
            self.__tabs.add(scene, text=scene.name)
            self.log.info(f"Registered scene: {scene.name}")

            if scene.state.value > TyefiSceneState.UNREGISTERED.value:
                self.log.warn(f"Scene {scene.name} is already past a registered state: {scene.state.name}.")
            else:
                scene.change_state(TyefiSceneState.REGISTERED)
            return True
        
    def show_scene(self, scene_name: str):
        if scene_name in self.__scenes:
            self.load_scene(self.__scenes[scene_name])
        else:
            self.log.error(f"Scene {scene_name} not found in registered scenes.")
        
    def load_scene(self, scene: TyefiScene):
        """Load a scene into the UI and immediately show it."""
        # if self.__current_scene:
        #     self.__current_scene.destroy()
        if not scene.name in self.__scenes:
            self.log.warn(f"Scene {scene.name} was not registered before loading, call register_scene() first. registering now.")
            if not self.register_scene(scene):
                self.log.error(f"Failed to register scene {scene.name}. Cannot load it.")
                return

        self.__change_current_scene(scene)
        
        # if scene.state.value < TyefiSceneState.LOADED.value:
        #     self.log.info("loading scene: " + scene.name)
        #     scene.create_widgets()
        #     scene.change_state(TyefiSceneState.LOADED)
        
        # self.__root.update_idletasks()
        
    def __process_events(self):
        if self.__current_scene is None and self.__event_mgr.queue_size > 0:
            self.log.warn("No current scene to handle event.")
        
        event = self.__event_mgr.get_next_event()
        while event is not None:
            try:
                self.log.info(f"Handling event: {event}")
                if event.event_id == TyefiEvents.VOLUME_CHANGED:
                    volume: VolumeValues = event.get("volume")
                    if volume is None:
                        self.log.error("Volume changed event received with no volume data.")
                        volume = self.__dsprest.get_volume(VolumeFormat.ALL)
                        if volume is None:
                            self.log.error("Failed to get current volume after volume changed event.")
                    self.__last_volume = volume
                elif event.event_id == TyefiEvents.MUTE_CHANGED:
                    mute: bool = event.get_or_fail("is_muted")
                    self.__last_muted = mute
                
                
                if len(self.__scenes) == 0:
                    self.log.error("No registered scenes to handle events.")
                else:                
                    handled = False
                    for scene in self.__scenes.values():
                        if event.event_id in scene.subscribed_events:
                            if scene.handle_event(event):
                                handled = True
                                self.log.info(f"Event {event.event_id} handled by scene: {scene.name}")
                    if not handled:
                        self.log.warn(f"Event {event.event_id} not handled by any scene.")
            except Exception as ex:
                self.log.error(f"An error occurred while handling event {event}: {ex}", ex)
            finally:
                event = self.__event_mgr.get_next_event()
        
    def __send_ping(self):
        """Send a ping message to the SERVICE to keep it alive."""
        self.log.info("Sending ping to SERVICE...")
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
                                self.log.info(f"Removing expired TimedAction: {action.name}")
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
                    self.log.info("Keyboard interrupt received, shutting down TyefiUI...")
                    break
                except Exception as ex:
                    self.log.error(f"An error occurred within TyefiUI main loop: {ex}", ex)
        except Exception as ex:
            self.log.error(f"An error occurred outside TyefiUI main loop: {ex}", ex)
        finally:
            self.quit()
            
    def quit(self):
        """Quit the application."""
        if self.__is_running:
            self.__is_running = False
            
            try:
                self.__ipc.publish(TyefiEventArgs(self.__client_id, TyefiEvents.UI_EXIT))
            except Exception as ex:
                self.log.error(f"Failed to publish UI_EXIT event: {ex}", ex)
            
            try:
                self.__ipc.shutdown()
            except Exception as ex:
                self.log.error(f"Failed to shutdown IPC: {ex}", ex)
            
            try:
                self.__root.quit()
            except Exception as ex:
                self.log.error(f"Failed to quit root window: {ex}", ex)
            
            try:
                self.__root.destroy()
            except Exception as ex:
                self.log.error(f"Failed to destroy root window: {ex}", ex)
            self.log.info("TyefiUI has been quit successfully.")
        else:
            self.log.warn("TyefiUI is not running, nothing to quit.")
            
        
        

