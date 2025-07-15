from tyefi.__init__ import *
# from tkinter import *
import tkinter as tk
from tkinter import ttk
from ttkthemes import ThemedTk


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
        
    def create_widgets(self):
        """Override this method to create widgets for the scene."""
        raise NotImplementedError("Subclasses should implement this method.")
    
    def handle_event(self, event: TyefiEvents, *args, **kwargs) -> bool:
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
    def __init__(self):
        if os.environ.get('DISPLAY','') == '':
            print('no display found. Using :0.0')
            os.environ.__setitem__('DISPLAY', ':0.0')
        
        self.__is_running = False
        self.__root = ThemedTk(theme="equilux", screenName=":0.0")
        self.__root.configure(background="#000")
        self.__root.title("Tyefi")
        self.__root.geometry("1024x600")
        self.__root.attributes('-zoomed', True)
        self.__root.attributes("-fullscreen", True)
        self.__current_scene = None
        self.__scenes: dict[str, TyefiScene] = {}
        
    @property
    def root(self):
        return self.__root
    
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
        
    def handle_event(self, event: TyefiEvents, *args, **kwargs):
        if self.__current_scene is None:
            error("No current scene to handle event.")
            return
        
        if event in self.__current_scene.subscribed_events:
            self.__current_scene.handle_event(event, *args, **kwargs)
        
    def run(self):
        self.__is_running = True
        try:
            self.__root.mainloop()
        except Exception as ex:
            error(f"An error occurred within TyefiUI main loop: {ex}", ex)
        finally:
            self.__is_running = False
        