from queue import Queue
import time
from tyefi.__init__ import *
# from tkinter import *
import tkinter as tk
from tkinter import ttk
from ttkthemes import ThemedTk
from ty3.time import Stopwatch

from tyefi.dsp.dsptoolkit import DspToolkit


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
        
        self.__client_id = TyefiEventClient.UI
        self.__is_running = False
        self.__dsptoolkit: DspToolkit = None
        self.__root = ThemedTk(theme="equilux", screenName=":0.0")
        self.__root.configure(background="#000")
        self.__root.title("Tyefi")
        self.__root.geometry("1024x600")
        self.__root.attributes('-zoomed', True)
        self.__root.attributes("-fullscreen", True)
        self.__current_scene = None
        self.__scenes: dict[str, TyefiScene] = {}
        self.__screen_width = self.__root.winfo_screenwidth()
        self.__screen_height = self.__root.winfo_screenheight()
        self.__event_queue = Queue()
        self.__idle_tasks_timer = Stopwatch(duration=self.IDLE_TASK_UPDATE_INTERVAL, repeat=True)
        self.__user_tasks_timer = Stopwatch(duration=self.USER_TASK_UPDATE_INTERVAL, repeat=True)
        self.__tyefi_events_timer = Stopwatch(duration=self.TYEFI_EVENTS_UPDATE_INTERVAL, repeat=True)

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
    def dsptoolkit(self) -> DspToolkit:
        """Get the DspToolkit instance associated with this UI."""
        return self.__dsptoolkit
    
    def set_dsptoolkit(self, dsptoolkit: DspToolkit):
        """Set a new DspToolkit instance for this UI."""
        if not isinstance(dsptoolkit, DspToolkit):
            error("dsptoolkit must be an instance of DspToolkit.")
            return
        
        self.__dsptoolkit = dsptoolkit
        info("DspToolkit instance set successfully.")
    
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
            
        self.__current_scene = scene
        self.__current_scene.pack(fill=tk.BOTH, expand=True)
        
        self.__root.update_idletasks()
        
    def __process_events(self):
        if self.__current_scene is None:
            error("No current scene to handle event.")
            return
        
        # TODO: should each scene have it's own queue?
        event = TyefiEventManager.instance.get_next_event(self.__client_id)
        while event is not None:
            info(f"Handling event: {event}")
            if event.event_id in self.__current_scene.subscribed_events:
                info(f"Event {event.event_id} handled by current scene: {self.__current_scene.name}")
                self.__current_scene.handle_event(event)
            else:
                warn(f"Event {event} not handled by current scene: {self.__current_scene.name}")
            event = TyefiEventManager.instance.get_next_event(self.__client_id)
        
    # def handle_event(self, event: TyefiEvents, *args, **kwargs):
    #     self.__event_queue.put((event, time.monotonic(), args, kwargs))
        
    def run(self):
        self.__is_running = True
        try:
            now = time.monotonic()
            self.__idle_tasks_timer.start(now)
            self.__user_tasks_timer.start(now)
            self.__tyefi_events_timer.start(now)

            while self.__is_running:
                if self.__idle_tasks_timer.update(now):
                    self.__root.update_idletasks()
                if self.__user_tasks_timer.update(now):
                    self.__root.update()
                if self.__tyefi_events_timer.update(now):
                    self.__process_events()

                time.sleep(0.01)
                now = time.monotonic()
        except Exception as ex:
            error(f"An error occurred within TyefiUI main loop: {ex}", ex)
        finally:
            self.__is_running = False
            
    def quit(self):
        """Quit the application."""
        if self.__is_running:
            self.__is_running = False
            self.__root.quit()
            info("TyefiUI has been quit successfully.")
        else:
            warn("TyefiUI is not running, nothing to quit.")
        