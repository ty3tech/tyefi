import time
import psutil
from concurrent.futures import ThreadPoolExecutor
from tyefi.ui.__init__ import *
from tyefi.ui.styling import *
from tyefi.ipc import TyefiIpc
# from tkinter import *
# from ttkthemes import ThemedTk
from ty3.time import *

from ttkbootstrap.toast import ToastNotification
import tkinter.messagebox as mb
from tyefi.dsp.dsptoolkit import DspToolkit
from tyefi.dsp.dsprest import *
from tyefi.dsp.schema import DspSchema
import customtkinter as ctk
from tyefi.dsp.profile import DspProfile
# TODO: this module should be importing widgets, not the other way around and we should move
# the base Widget and Scene class into the widgets module, but for now we need to avoid circular imports 
# so we put the base Widget/Scene class here and import main from the widgets module
from tyefi.ui.widgets import *
from tyefi.ui.gestures import *
from tyefi.controls import TyefiControls



class TyefiMessageType(Enum):
    INFO = "info"
    ERROR = "error"
    QUESTION = "question"
    WARNING = "warning"

class TyefiMessageButtons(Enum):
    OK = "ok"
    OK_CANCEL = "okcancel"
    YES_NO = "yesno"
    YES_NO_CANCEL = "yesnocancel"
    RETRY_CANCEL = "retrycancel"
    ABORT_RETRY_IGNORE = "abortretryignore"


class TyefiSceneState(Enum):
    UNREGISTERED = 0,
    REGISTERED = 1,
    LOADED = 2,
    INACTIVE = 3,
    ACTIVE = 4,
    DESTROYED = 5




class TyefiWidget(TFWidget):
    def __init__(self, parent: "TyefiWidget | ttk.Widget", name: str=None, 
                 log: LogWriter = None, log_level=DEF_LOG_LEVEL, **kwargs):
        super().__init__(parent, name=name, log=log, log_level=log_level, **kwargs)
    
    @property
    def scene(self) -> "TyefiScene | None":
        """Get the TyefiScene instance associated with this widget."""
        current = self
        while current is not None:
            if isinstance(current, TyefiScene):
                return current
            if hasattr(current, "parent"):
                current = current.parent
            else:
                current = current.master  # fallback to master if no parent attribute
                # error("TyefiWidget.scene: parent has no 'parent' attribute, cannot traverse up to TyefiScene.")
                # current = None
        return None
    
    @property
    def ui(self) -> "TyefiUI | None":
        """Get the TyefiUI instance associated with this widget."""
        scene = self.scene
        if scene is not None:
            return scene.ui
        return None
    
# class TyefiWidget(tk.Frame):
#     @classmethod
#     def perform_layout(cls, widget: tk.Widget, layout_params: LayoutParams, forget_existing: bool=False):
#         if widget is None or layout_params is None:
#             raise ValueError("TyefiWidget.perform_layout: widget and layout_params are required.")

#         if forget_existing and widget.winfo_ismapped():
#             if widget.winfo_manager() == "pack":
#                 widget.pack_forget()
#             if widget.winfo_manager() == "grid":
#                 widget.grid_forget()
#             if widget.winfo_manager() == "place":
#                 widget.place_forget()

#         if layout_params.layout_type == LayoutType.PACK:
#             if not isinstance(layout_params, PackParams):
#                 raise ValueError(f"layout_params.layout_type is PACK but is not an instance of PackParams: {type(layout_params)}")
            
#             widget.pack(**layout_params.kwargs)
#         elif layout_params.layout_type == LayoutType.GRID:
#             if not isinstance(layout_params, PackParams):
#                 raise ValueError(f"layout_params.layout_type is GRID but is not an instance of GridParams: {type(layout_params)}")
            
#             widget.grid(**layout_params.kwargs)
#         elif layout_params.layout_type == LayoutType.PLACE:
#             if not isinstance(layout_params, PackParams):
#                 raise ValueError(f"layout_params.layout_type is PLACE but is not an instance of PlaceParams: {type(layout_params)}")
            
#             widget.place(**layout_params.kwargs)
#         else:
#             raise ValueError(f"Invalid or unknown LayoutType: {widget.layout_type}")
    
#     def __init__(self, parent: "TyefiWidget | ttk.Widget", name: str=None, 
#                  log: LogWriter = None, log_level=DEF_LOG_LEVEL, **kwargs):
#         self.__parent = parent
#         self.__log = log if log is not None else LogWriter(source=self, name=name, min_sev=log_level)
        
#         if is_null_or_empty(name):
#             name = f"widget_{id(self)}"
#         # elif name[0].isupper():
#         #     name = name[0].lower() + name[1:]
#         elif name[0].isnumeric():
#             name = f"widget_{name}"
            
#         self.__name = name.lower()
#         super().__init__(parent, name=self.__name, **kwargs)
        
#     @property
#     def parent(self) -> "TyefiWidget | ttk.Widget":
#         """Get the parent TyefiWidget instance."""
#         return self.__parent
    
#     @property
#     def log(self):
#         return self.__log

#     @property
#     def name(self) -> str | None:
#         """Get the name of the widget."""
#         return self.__name

#     @property
#     def scene(self) -> "TyefiScene | None":
#         """Get the TyefiScene instance associated with this widget."""
#         current = self
#         while current is not None:
#             if isinstance(current, TyefiScene):
#                 return current
#             if hasattr(current, "parent"):
#                 current = current.parent
#             else:
#                 current = current.master  # fallback to master if no parent attribute
#                 # error("TyefiWidget.scene: parent has no 'parent' attribute, cannot traverse up to TyefiScene.")
#                 # current = None
#         return None
    
#     @property
#     def ui(self) -> "TyefiUI | None":
#         """Get the TyefiUI instance associated with this widget."""
#         scene = self.scene
#         if scene is not None:
#             return scene.ui
#         return None

#     def event_emit(self, eargs: "TyefiEventArgs"):
#         """Emit an event to the TyefiUI event manager."""
#         ui = self.ui
#         if ui is not None:
#             ui.event_mgr.handle_event(eargs)
#         else:
#             self.log.error("TyefiWidget.event_emit: No TyefiUI instance found, cannot emit event.")



class TyefiScene(TyefiWidget):
    class Events(Enum):
        STATE_CHANGED = auto(),
        ACTIVATED = auto(),
        DEACTIVATED = auto(),
        DESTROYED = auto(),
        
    def __init__(self, name: str, ui: "TyefiUI", parent_scene: "TyefiSceneContainer"=None, root=None, subscribed_events: list[TyefiEvents]=None, 
                log: LogWriter = None, log_level=DEF_LOG_LEVEL, icon_name: str=None, icon: ttk.PhotoImage=None, **kwargs):
        self.__ui = ui
        self.__name = name
        self.__log = log if log is not None else LogWriter(source=self, name=f"scene_{name}", min_sev=log_level)
        self.__state = TyefiSceneState.UNREGISTERED
        self._subscribed_events: list[TyefiEvents] = subscribed_events if subscribed_events else []
        self.__icon = icon
        self.__events = EventManager()
        self.__parent_scene = parent_scene
        self.__gestures: list[Gesture] = []
        
        if self.__icon is None:
            if not is_null_or_empty(icon_name):
                self.__icon = fa(icon_name, fill="#ffffff", scale_to_width=32)
            else:
                self.__icon = None

        super().__init__(root if root else ui.root, name=self.__name, log=log, log_level=log_level, **kwargs)
        
        self.ui.register_scene(self)
        
        # TODO: would be nice to automatically do this here, but what if we want to add with a different title?
        # if self.parent_scene is not None:
        #     self.parent_scene.register_scene(self)
        
    @property
    def name(self):
        """Get the name of the scene."""
        return self.__name
    
    @property
    def icon(self):
        return self.__icon
    
    @property
    def log(self):
        return self.__log
    
    @property
    def state(self) -> TyefiSceneState:
        """Get the current state of the scene."""
        return self.__state
    
    @property
    def events(self):
        return self.__events
    
    @property
    def subscribed_events(self) -> list[TyefiEvents]:
        """Return a list of events this scene is interested in."""
        return self._subscribed_events

    @property
    def ui(self):
        """Get the TyefiUI instance associated with this scene."""
        return self.__ui
        
    @property
    def is_registered(self):
        return self.state.value >= TyefiSceneState.REGISTERED.value

    @property
    def is_loaded(self):
        return self.state.value >= TyefiSceneState.LOADED.value
    
    @property
    def is_active(self):
        """Check if the scene is currently active."""
        checks = 0
        if self.ui.current_scene == self or self.ui.current_scene == self.parent_scene:
            checks += 1
        if self.__state == TyefiSceneState.ACTIVE:
            checks += 1
        
        if checks == 0:
            return False
        elif checks == 2:
            return True
        elif checks == 1 and self.ui.current_scene == self.parent_scene:
            # valid state if parent container page (tabs, etc.) is active but this is not the selected tab, etc. in that container
            return False
        else:
            self.log.warn(f"Scene {self.name} is_active check inconsistent: ui.current_scene={self.ui.current_scene.name if self.ui.current_scene else 'None'}, state={self.__state.name}")
            return False
    
    @property
    def root(self):
        """get the root widget that contains this scene and should be used to add any
-        child widgets. this is typically the scene itself but can differ for more 
        advanced scene types."""
        return self
    
    @property
    def parent_scene(self):
        return self.__parent_scene
    
    @property
    def dsprest(self) -> DspRest:
        """Get the DspToolkit instance associated with this scene."""
        return self.__ui.dsprest
    
    @property
    def dspschema(self) -> DspSchema:
        """Get the DspSchema instance associated with this scene."""
        return self.__ui.dspschema
    
    @property
    def is_child_scene(self) -> bool:
        """Check if this scene is a child scene (i.e., is a tab within a TabScene, etc.)."""
        return self.parent_scene is not None
    
    @property
    def is_parent_scene(self) -> bool:
            return False
    
    def create_widgets(self):
        """Override this method to create widgets for the scene."""
        if not self.is_child_scene:
            raise NotImplementedError("Subclasses should implement this method.")

    def handle_event(self, event: TyefiEventArgs) -> bool:
        """Handle events specific to this scene.
        Return True if the event was handled, False otherwise.
        """
        return False
    
    def update_components(self, elapsed: float):
        """Called by the UI host on an interval to update any dynamic or time-based components in the scene."""
        for gesture in self.__gestures:
            gesture.update(elapsed)
    
    def nav_back(self):
        self.ui.nav_back()
        
    def nav_forward(self, scene: "TyefiScene"):
        self.ui.nav_forward(scene)

    def on_nav_to(self, from_scene: "TyefiScene"):
        pass
    
    def on_nav_from(self, to_scene: "TyefiScene"):
        pass
        
    def change_state(self, new_state: TyefiSceneState):
        if new_state == self.__state:
            self.log.warn(f"Scene {self.name} is already in state {self.__state.name}. No change made.")
            return False
        self.__state = new_state
        verbose(f"Scene {self.name} changed state to {self.__state.name}.")
        
        self.__events.emit(TyefiScene.Events.STATE_CHANGED, source=self, new_state=new_state)
        
        if new_state == TyefiSceneState.ACTIVE:
            self._on_activated()
        elif new_state == TyefiSceneState.INACTIVE:
            self._on_deactivated()
        elif new_state == TyefiSceneState.DESTROYED:
            self._on_destroyed()
        
        return True
        
    def _on_activated(self):
        """Called when the scene is activated."""
        self.log.info(f"Scene {self.name} activated.")
        for gesture in self.__gestures:
            gesture.enable()
        self.__events.emit(TyefiScene.Events.ACTIVATED, source=self)

    def _on_deactivated(self):
        """Called when the scene is deactivated."""
        self.log.info(f"Scene {self.name} deactivated.")
        for gesture in self.__gestures:
            gesture.disable()
        self.__events.emit(TyefiScene.Events.DEACTIVATED, source=self)

    def _on_destroyed(self):
        """Called when the scene is destroyed."""
        self.log.info(f"Scene {self.name} destroyed.")
        self.__events.emit(TyefiScene.Events.DESTROYED, source=self)
        
    def add_gesture(self, gesture: Gesture):
        if not gesture in self.__gestures:
            self.__gestures.append(gesture)
            gesture.enable()
        else:
            self.log.warn(f"Gesture for widget {gesture.widget} is already added to scene {self.name}.")
            
        return gesture

    def remove_gesture(self, gesture: Gesture):
        if gesture in self.__gestures:
            gesture.disable()
            self.__gestures.remove(gesture)
            return True
        return False

    def scroll_gesture(self, 
                    widget: Widget, 
                    scroll_dir: ScrollDir=ScrollDir.AUTO,
                    yview: Callable[[float, str], None]=None, 
                    xview: Callable[[float, str], None]=None, 
                    sensitivity: tuple[float, float] | float=1.0, 
                    velocity_decay: float = 0.9, 
                    velocity_magnitude: tuple[float, float] | float=1.0, 
                    use_delta_accum=False, 
                    delta_thresh=(1.0, 1.0), 
                    scroll_unit="units"):
        self.add_gesture(ScrollGesture(widget, scroll_dir=scroll_dir, yview_scroll=yview, xview_scroll=xview, 
                                        sensitivity=sensitivity, velocity_decay=velocity_decay, 
                                        velocity_magnitude=velocity_magnitude, use_delta_accum=use_delta_accum, 
                                        delta_thresh=delta_thresh, scroll_unit=scroll_unit))



class TyefiSceneContainer(TyefiScene):
    def __init__(self, name: str, ui: "TyefiUI", parent_scene: TyefiScene=None, root=None, subscribed_events: list[TyefiEvents]=None, 
                icon_name: str=None, icon: ttk.PhotoImage=None):
        super().__init__(name, ui, parent_scene=parent_scene, root=root, subscribed_events=subscribed_events, 
                        icon_name=icon_name, icon=icon)

    @property
    def child_scenes(self) -> dict[str, TyefiScene]:
        """Get the dictionary of scenes contained in this container."""
        raise NotImplementedError("Subclasses should implement this method.")
    
    @property
    def is_parent_scene(self) -> bool:
        return len(self.child_scenes) > 0
    
    @property
    def is_active(self):
        for scene in self.child_scenes.values():
            if scene.is_active:
                return True
        return super().is_active
    
    def register_scene(self, scene: TyefiScene, title: str=None):
        """Register a new scene in the container."""
        raise NotImplementedError("Subclasses should implement this method.")
    
    def show_scene(self, name: str | TyefiScene):
        """Show a scene by name."""
        raise NotImplementedError("Subclasses should implement this method.")
    
    def has_scene(self, name: str) -> TyefiScene | None:
        """Check if a scene with the given name exists in the container."""
        return name in self.child_scenes
    
    def get_scene(self, name: str) -> TyefiScene | None:
        """Get a scene by name."""
        return self.child_scenes.get(name, None)


class TyefiTabScene(TyefiSceneContainer):
    def __init__(self, name: str, ui: "TyefiUI", subscribed_events: list[TyefiEvents]=None, add_tab_for_self: bool=False):
        super().__init__(f"{name}_root" if add_tab_for_self else name, ui, subscribed_events=subscribed_events)

        self.__current_scene: TyefiScene = None
        self.__selectd_scene: TyefiScene = None
        self.__tab_scenes: dict[str, TyefiScene] = {}
        self.__tabs: ttk.Notebook = ttk.Notebook(self)
        self.__root_frame = self
        
        if add_tab_for_self:
            # self.__root_frame = TyefiScene(name, self.ui, subscribed_events=self.subscribed_events, icon_name=self.icon)
            self.__root_frame = TyefiWidget(self, name=name)
            self._subscribed_events = []
            # self.__root_frame.pack(fill=tk.BOTH, expand=True)
            self.add_tab(self.__root_frame)
        
    @property
    def child_scenes(self) -> dict[str, TyefiScene]:
        return self.__tab_scenes
    
    @property
    def root(self):
        """get the root widget that contains this scene and should be used to add any
        child widgets. this is typically the scene itself but can differ for more 
        advanced scene types."""
        return self.__root_frame
    
    @property
    def tabs(self):
        return self.__tabs
    
    @property
    def current_scene(self):
        """Get the currently active scene, according to the UI framework state.
        This may differ from selected_scene if the tab change event has not yet fired or been processed, 
        but under normal circumstances this should be the same as selected_scene."""
        return self.__current_scene
    
    @property
    def selected_scene(self):
        """Gets the scene associated with the currently selected tab, or None if no tabs are available.
        This may differ from current_scene if the tab change event has not yet fired or been processed,
        but under normal circumstances this should be the same as current_scene."""
        if self.__tabs is None:
            return None
        
        selected = self.__tabs.select()
        scene_name = selected.split(".")[-1]
        
        if is_null_or_empty(scene_name):
            return None
        
        return self.__tab_scenes.get(scene_name, None)

    @property
    def current_index(self) -> int:
        """Get the index of the currently selected tab."""
        if self.__tabs is not None:
            if self.__tabs.index("end") == 0:
                return -1
            
            return self.__tabs.index("current")
        else:
            return -1
        # if self.__tabs is not None:
        #     tab_ix = self.__tabs.index("current")
        #     if self.__current_index != tab_ix:
        #         self.log.error(f"Current tab index {tab_ix} does not match stored current_index {self.__current_index}, updating stored index.")
        #         self.__current_index = tab_ix
        # return self.__current_index
    
    def create_widgets(self):
        # if self.__add_tab_for_self:
        #     self.__root_frame = TyefiScene(self.__orig_name, self.ui, subscribed_events=self.subscribed_events, icon_name=self.icon)
        #     self._subscribed_events = []
        #     # self.__root_frame.pack(fill=tk.BOTH, expand=True)
        #     self.add_tab(self.__root_frame)
        #     self.__delattr__("__orig_name")
        #     self.__delattr__("__add_tab_for_self")
        
        if self.__tabs is None:
            self.__tabs: ttk.Notebook = ttk.Notebook(self)
            
        self.__tabs.pack(fill=tk.BOTH, expand=True)
        self.__tabs.bind("<<NotebookTabChanged>>", self.__on_tab_changed)
        
        if len(self.__tab_scenes) > 0:
            for title, tab_scene in self.__tab_scenes.items():
                self.__create_notebook_tab(tab_scene, title)

    def register_scene(self, scene: TyefiScene, title: str=None):
        self.add_tab(scene, title)
        
    def add_tab(self, tab_scene: TyefiScene, title: str=None):
        """Add a new tab to the scene."""
        if tab_scene.parent_scene != self:
            self.log.error(f"Cannot add tab scene {tab_scene.name} to tab scene {self.name} because its parent is {tab_scene.parent.name if tab_scene.parent else 'None'}.")
            return
        
        title = title if title else tab_scene.name
        
        if title in self.__tab_scenes:
            self.log.error(f"Tab with title {title} already exists in tab scene {self.name}.")
            return
        
        self.__tab_scenes[title] = tab_scene
        tab_scene.events.subscribe(self, TyefiScene.Events.ACTIVATED, self.__on_tab_activated)

        # ensure tabs is initialized, otherwise this will be called again inside create_widgets
        if self.is_loaded:
            self.__create_notebook_tab(tab_scene, title)
                
    def __create_notebook_tab(self, tab_scene: TyefiScene, title: str=None):
        if title is None:
            # search for existing tab scene to get its title
            # if it was added before we created the notebook
            for key, val in self.__tab_scenes.items():
                if val == tab_scene:
                    title = key
                    break
        
        if title is None:
            title = tab_scene.name

        self.__tabs.add(tab_scene, text=title, sticky="nsew")

        # if self.__tabs.index("end") == 1:  # auto-select first tab added
        #     # self.select_tab(0)
        #     self.__current_scene = tab_scene
        #     self.ui.activate_scene(tab_scene)
        
    def __on_tab_activated(self, eargs: TyefiEventArgs):
        tab_scene: TyefiScene = eargs.source
        
        if tab_scene == self.__current_scene:
            return
        
        ix = self.find_scene_index(tab_scene)
        
        if ix < 0:
            self.log.error(f"Activated tab scene {tab_scene.name} not found in tabs.")
            return
        elif ix == self.current_index:
            self.log.info(f"Tab scene {tab_scene.name} is already the current tab at index {ix}. No change made.")
            return
        
        self.log.info(f"Tab activated for scene: {tab_scene.name}, changing current tab to index {ix}")
        self.select_tab(ix)
        
        # if tab_scene.name in self.__tab_scenes:
        #     ix = self.__tabs.index(tab_scene)
        #     current_tab_index = self.__tabs.index("current")
        #     if current_tab_index != ix:
        #         self.log.info(f"Tab activated for scene: {tab_scene.name}, changing current tab to index {ix}")
        #         self.__tabs.select(ix)
        #     else:
        #         self.log.info(f"Scene {tab_scene.name} is already the current tab at index {ix}. No change made.")
        # else:
        #     self.log.error(f"Activated tab scene {tab_scene.name} not found in tab scenes.")
        
    def __on_tab_changed(self, *args):
        # current_tab_index = self.__tabs.index("current")
        # scene = self.find_scene_index(current_tab_index)
        
        # if current_tab_index == self.current_index:
        #     self.log.info(f"Tab changed event fired but current tab index {current_tab_index} is the same as stored current_index. No change made.")
        #     return
        
        if self.current_index < 0:
            self.log.error("Tab changed event fired but no tabs are available.")
            return
        
        current_tab_name = self.__tabs.tab(self.current_index, "text")
        
        if current_tab_name in self.__tab_scenes:
            new_scene = self.__tab_scenes[current_tab_name]
            from_scene = self.current_scene

            if from_scene is not None:
                if from_scene.name == new_scene.name:
                    self.log.info(f"Current scene {from_scene.name} is already the selected scene. No change made.")
                    return
                elif from_scene.is_active:
                    from_scene.change_state(TyefiSceneState.INACTIVE)
                
                from_scene.on_nav_from(new_scene)
            
            self.log.info(f"tab changed to index={self.current_index}, scene: {new_scene.name}")
            # self.load_scene(new_scene)
            self.__current_scene = new_scene
            self.ui.activate_scene(new_scene)
            
            new_scene.on_nav_to(from_scene)
            
            # self.__current_index = self.__tabs.index(new_scene)
            # if ix >= 0:
            #     current_tab_index = self.__tabs.index("current")
            #     if current_tab_index != ix:
            #         self.log.info(f"Changing current scene to: {new_scene.name} at index {ix}")
            #         self.__tabs.select(ix)
            #     else:
            #         self.log.info(f"Scene {new_scene.name} is already the current scene at index {ix}. No change made.")
            # else:
            #     self.log.error(f"Scene {new_scene.name} not found in tabs, cannot change current scene.")
            #     return
        else:
            self.log.error(f"Current tab {current_tab_name} is not a registered scene. current_scene= {self.__current_scene.name if self.__current_scene else 'None'}")

    def _on_activated(self):
        """Called when the scene is activated."""
        super()._on_activated()
        
        if self.current_scene is not None and self.selected_scene != self.__current_scene:
            self.select_tab(self.current_scene)
        elif self.current_scene is not None and not self.current_scene.is_active:
            self.ui.activate_scene(self.current_scene)

    def _on_deactivated(self):
        """Called when the scene is deactivated."""
        super()._on_deactivated()
        
        if self.current_scene is not None:
            self.current_scene.change_state(TyefiSceneState.INACTIVE)

    def show_scene(self, name: str | TyefiScene):
        scene: TyefiScene = None
        
        if isinstance(name, str):
            if self.has_scene(name):
                scene = self.get_scene(name)
        elif isinstance(name, TyefiScene):
            scene = name
        else:
            self.log.error(f"show_scene: Invalid scene identifier: {name}. Must be str or TyefiScene.")
            return

        if scene is None:
            self.log.error(f"Scene {name} not found in tab scene {self.name}.")
            return
        
        if self.is_active:
            self.select_tab(scene)
        else:
            # will be selected when this scene is activated next
            self.__current_scene = scene

    def select_tab(self, tab_id: TyefiScene | str | int):
        """Select a tab by name or index."""

        if isinstance(tab_id, TyefiScene):
            tab = tab_id
        else:
            tab = self.get_tab(tab_id)

        if tab is None:
            self.log.error(f"Tab {tab_id} not found.")
            return

        self.__tabs.select(tab)
        
        # if isinstance(tab, int):
        #     if 0 <= tab < len(self.__tab_scenes):
        #         self.__current_index = tab
        #         self.__tabs.select(tab)
        #         title = self.__tabs.select()
        #         if title in self.__tab_scenes:
        #             self.__current_scene = self.__tab_scenes[title]
        #         else:
        #             self.log.error(f"Selected tab title {title} not found in tab scenes.")
        #     else:
        #         self.log.error(f"Tab index {tab} is out of range.")
        # elif isinstance(tab, str):
        #     if tab in self.__tab_scenes:
        #         scene = self.__tab_scenes[tab]
        #         ix = self.__tabs.index(scene)
        #         if ix >= 0:
        #             self.__current_index = ix
        #             self.__tabs.select(ix)
        #         else:
        #             self.log.error(f"Scene {tab} not found in tabs, cannot select.")
        #     else:
        #         self.log.error(f"Tab name {tab} not found in tab scenes.")
        # else:
        #     self.log.error(f"Invalid tab identifier: {tab}. Must be str or int.")
        
    def find_scene_index(self, scene: TyefiScene) -> int:
        """Find the index of a scene in the tabs."""
        tabs = self.__tabs.tabs()
        for ix in range(len(tabs)):
            tab_scene = self.__tabs.nametowidget(tabs[ix])
            if tab_scene == scene:
                return ix
        return -1
    
    def get_tab(self, tab: str | int):
        if isinstance(tab, int):
            tabs = self.__tabs.tabs()
            if 0 <= tab < len(tabs):
                scene = tabs[tab]
                scene = self.__tabs.nametowidget(tabs[tab])
                return scene
            else:
                self.log.error(f"Tab index {tab} is out of range.")
        elif isinstance(tab, str):
            if tab in self.__tab_scenes:
                scene = self.__tab_scenes[tab]
                ix = self.__tabs.index(scene)
                if ix >= 0:
                    return scene
                else:
                    self.log.error(f"Scene {tab} not found in tabs, cannot select.")
            else:
                self.log.error(f"Tab name {tab} not found in tab scenes.")
        else:
            self.log.error(f"Invalid tab identifier: {tab}. Must be str or int.")

        return None
    
    def update_components(self, elapsed: float):
        super().update_components(elapsed)
        
        if self.current_scene is not None:
            self.current_scene.update_components(elapsed)
        else:
            for scene in self.__tab_scenes.values():
                scene.update_components(elapsed)
    

class TyefiController:
    def __init__(self, ui: "TyefiUI"):
        self.__ui = ui
        
    @property
    def ui(self):
        """Get the TyefiUI instance associated with this controller."""
        return self.__ui


class PingStatus(Enum):
    RECEIVED = 0
    SENT = 1
    FAILED = 2


class TyefiStatusBar(ctk.CTkFrame):
    BG_COLOR = "#c3c3c3"
    HEIGHT = 48
    WIDTH = 50
    
    def __init__(self, root: "TyefiUI", **kwargs):
        super().__init__(root.root, width=TyefiStatusBar.WIDTH, height=TyefiStatusBar.HEIGHT, corner_radius=15, fg_color=TyefiStatusBar.BG_COLOR, bg_color="transparent", border_color="#04c7b6", border_width=3)
        
        self.__root = root
        
        img_size = 32
        img_space_x = 6
        img_space_y = 4
        
        # self.__ping_received_icon = fa("table-tennis-paddle-ball", fill="#00aa00", scale_to_width=img_size)
        # self.__ping_sent_icon = fa("table-tennis-paddle-ball", fill="#a6aa01", scale_to_width=img_size)
        # self.__ping_failed_icon = fa("table-tennis-paddle-ball", fill="#aa0000", scale_to_width=img_size)

        self.__saved_icon = fa("floppy-disk", fill="#3a3a41", scale_to_width=img_size)
        self.__unsaved_icon = fa("floppy-disk", fill="#cb2f2f", scale_to_width=img_size)

        self.__canvas = tk.Canvas(self, background=TyefiStatusBar.BG_COLOR, highlightthickness=0, width=TyefiStatusBar.WIDTH, height=TyefiStatusBar.HEIGHT)
        self.__canvas.create_rectangle(0, 0, TyefiStatusBar.WIDTH, TyefiStatusBar.HEIGHT, fill=TyefiStatusBar.BG_COLOR, outline=TyefiStatusBar.BG_COLOR)
        # self.__ping_image = self.__canvas.create_image(0, img_space_y + 3, image=self.__ping_received_icon, anchor="nw")
        self.__save_image = self.__canvas.create_image(img_space_x, img_space_y, image=self.__saved_icon, anchor="nw")
        self.__canvas.pack(side=tk.LEFT, fill=tk.BOTH, padx=10, pady=2, expand=True)
        
        self.__canvas.tag_bind(self.__save_image, "<Button-1>", self.__on_save_icon_clicked)
        
    def update_ping(self, status: PingStatus):
        if status == PingStatus.RECEIVED:
            self.__canvas.itemconfigure(self.__ping_image, image=self.__ping_received_icon)
        elif status == PingStatus.SENT:
            self.__canvas.itemconfigure(self.__ping_image, image=self.__ping_sent_icon)
        elif status == PingStatus.FAILED:
            self.__canvas.itemconfigure(self.__ping_image, image=self.__ping_failed_icon)
    
    def invalidate_saved_profile(self):
        self.__canvas.itemconfigure(self.__save_image, image=self.__unsaved_icon)
            
    def validate_saved_profile(self):
        self.__canvas.itemconfigure(self.__save_image, image=self.__saved_icon)
    
    def __on_save_icon_clicked(self, e):
        if self.__root.dsp_profile is not None:
            self.__root.dsp_profile.save_to_file()



class TyefiUI(TyefiEngine):
    IDLE_TASK_UPDATE_INTERVAL = 0.1
    USER_TASK_UPDATE_INTERVAL = 0.25
    TYEFI_EVENTS_UPDATE_INTERVAL = 0.05
    TYEFI_COMPONENTS_UPDATE_INTERVAL = 0.15
    TRANSPARENT = "#ff00ff"
    
    def __init__(self):
        super().__init__()
        
        self.__client_id = TyefiEventClient.UI
        self.__log = LogWriter(source=self, name="tyefi_ui")
        self.__event_mgr = TyefiEventManager(self.__client_id)
        self.__ipc = TyefiIpc(self.__client_id, event_mgr=self.__event_mgr) if ENV.get_bool("IPC_ENABLED", False) else None
        self.__is_running = False
        self.__settings = TyefiUISettings.load(auto_save=True, event_mgr=self.__event_mgr)
        self.__timed_actions: list[TimedAction] = []
        self.__dsprest = DspRest()
        checksum = self.__dsprest.get_checksum().value
        
        try:
            self.__dsp_profile = DspProfile(self.dsprest.schemas, checksum.length, self.__event_mgr, 
                                        self.__settings.get_setting(TyefiUISettings.AUTO_SAVE_PROFILES),
                                        name="default", description="Default DSP Profile", 
                                        file_path=TYEFI_DSP_SETTINGS_DIR["default.json"])
        except Exception as ex:
            self.log.error(f"Failed to load default DSP profile:\n{ex}", ex)
            self.__dsp_profile = None
            # self.__dsp_profile = DspProfile(self.dsprest.schemas, checksum, self.__event_mgr, 
            #                             self.__settings.get_setting(TyefiUISettings.AUTO_SAVE_PROFILES),
            #                             name="default", description="Default DSP Profile")
            self.show_message("Error", f"Failed to load default DSP profile:\n{ex}", type=TyefiMessageType.ERROR)
            
        if self.dsp_profile is not None:
            self.dsprest.apply_dsp_profile(self.dsp_profile)
            
        self.__executor = ThreadPoolExecutor(max_workers=4)
        self.__nav_stack = []
        self.__toast_count = 0
        self.__idle_tasks_timer = Stopwatch(duration=self.IDLE_TASK_UPDATE_INTERVAL, repeat=True)
        self.__user_tasks_timer = Stopwatch(duration=self.USER_TASK_UPDATE_INTERVAL, repeat=True)
        self.__tyefi_events_timer = Stopwatch(duration=self.TYEFI_EVENTS_UPDATE_INTERVAL, repeat=True)
        self.__tyefi_components_timer = Stopwatch(duration=self.TYEFI_COMPONENTS_UPDATE_INTERVAL, repeat=True)
        self.__dsp_profile_delayed_save_timer = Stopwatch(duration=ENV.get_float("DSP_PROFILE_AUTO_SAVE_DELAY", 1.0), repeat=False)
        self.__current_ping = None
        self.__frame = 0
        
        if self.settings.initial_volume > 0:
            self.log.info(f"setting initial volume to {self.settings.initial_volume}%")
            self.dsprest.set_volume(VolumeValue(VolumeFormat.PCT, self.settings.initial_volume))
        
        self.__controls = TyefiControls(self.__event_mgr, self.__dsprest, self.settings)
        
        # try:
        #     self.__last_volume = VolumeValues.from_pct(self.settings.initial_volume)
        #     dsp_volume = self.__dsprest.get_volume()
        #     if dsp_volume is None:
        #         self.log.warn("Failed to get initial volume from DSP.")
        #     elif self.__last_volume != dsp_volume:
        #         self.log.info(f"Syncing initial volume from DSP: {dsp_volume.pct}% (was {self.settings.initial_volume}%)")
        #         # TODO: set DSP volume to settings initial volume
        #     else:
        #         self.log.info(f"Initial volume from DSP matches settings: {dsp_volume.pct}%")
        # except Exception as ex:
        #     self.log.error(f"Failed to get initial volume: {ex}", ex)

            
        # try:
        #     self.__last_muted = self.__dsprest.get_mute()
        # except Exception as ex:
        #     self.log.error(f"Failed to get initial mute state: {ex}", ex)
        #     self.__last_muted = False
        
            
        if os.environ.get('DISPLAY','') == '':
            self.log.warn('no display found. Using :0.0')
            os.environ.__setitem__('DISPLAY', ':0.0')
        screen_name = os.environ.get('DISPLAY')
        screen_name = ENV.get_str("DISPLAY", screen_name)

        self.__current_scene = None
        self.__scenes: dict[str, TyefiScene] = {}

        try:
            self.log.info(f"Attempting to initialize tk using DISPLAY: {screen_name}")
            self.__root = ttk.Window(themename=self.settings.color_theme, screenName=screen_name)
        except Exception as ex:
            self.log.error(f"Failed to initialize ttk.Window using DISPLAY: {screen_name} with '{self.settings.color_theme}' theme: {ex}. Falling back to default theme and DISPLAY: :0.0.", ex)
            self.__root = ttk.Window(themename="darkly", screenName=":0.0")
            self.settings.color_theme = "darkly"
        
        self.__root.config(cursor="none")
        self.__root.title(" Tyefi")
        self.__root.geometry("1024x600")
        self.__root.attributes('-zoomed', True)
        self.__root.attributes("-fullscreen", True)
        self.__screen_width = self.__root.winfo_screenwidth()
        self.__screen_height = self.__root.winfo_screenheight()

        init_ui_styles(self.__root, self.__root.style)

        self.__status_bar = TyefiStatusBar(self)
        
        if not self.settings.auto_save_profiles:
            self.__status_bar.place(anchor="ne", x=1020, y=4, bordermode="outside") #, height=30, width=80)
        
        # self.__dsp_profile.apply_to_dsp()
        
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
    def env(self):
        return ENV
    
    @property
    def event_mgr(self):
        return self.__event_mgr
    
    @property
    def settings(self) -> TyefiUISettings:
        """Get the TyefiSettings instance associated with this UI."""
        return self.__settings
    
    @property
    def scenes(self):
        """Get the dictionary of registered scenes."""
        return self.__scenes

    @property
    def mb(self):
        """Get the MessageBox module."""
        return self.__mb

    @property
    def log(self):
        """Get the LogWriter instance associated with this UI."""
        return self.__log
    
    @property
    def style(self):
        return self.__root.style

    @property
    def dspschema(self) -> DspSchema:
        """Get the DspSchema instance associated with this UI."""
        return self.dsprest.schema
    
    @property
    def dspschemas(self) -> DspSchemas:
        """Get the DspSchemas instance associated with this UI."""
        return self.dsprest.schemas
    
    @property
    def dsprest(self) -> DspRest:
        """Get the DspRest instance associated with this UI."""
        return self.__dsprest

    @property
    def dsp_profile(self):
        return self.__dsp_profile

    # @property
    # def last_volume(self) -> VolumeValues:
    #     """Get the last volume values."""
    #     return self.__last_volume
    
    @property
    def volume(self) -> VolumeValues:
        return self.controls.volume
        # return VolumeValues.from_pct(self.settings.volume)
    # @volume.setter
    # def volume(self, vol: VolumeValues | float):
    #     if isinstance(vol, float):
    #         vol = VolumeValues.from_pct(vol)
    #     if self.settings.remember_volume:
    #         self.settings.initial_volume = vol.pct
    #     self.__last_volume = vol
    
    # @property
    # def last_muted(self) -> bool:
    #     """Get the last mute state."""
    #     return self.__last_muted 
    
    @property
    def is_muted(self) -> bool:
        return self.controls.is_muted
    
    @property
    def current_scene(self) -> TyefiScene:
        """Get the currently active scene."""
        if len(self.__nav_stack) > 0:
            return self.__nav_stack[-1]
        else:
            return None
        # return self.__current_scene
        
    @property
    def frame(self):
        return self.__frame
    
    @property
    def controls(self):
        return self.__controls
    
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
            # toast duration is in milliseconds, but we want to specify it in seconds for easier use, so we multiply by 1000
            duration=duration * 1000,
            alert=alert,
            position=pos,
            bootstyle=bootstyle,
            icon=icon
        )
        toast.show_toast()
        self.__toast_count += 1
        self.__timed_actions.append(TimedAction(self.__toast_elapsed, duration, repeat=TimedAction.REPEAT_NONE))
    
    def show_message(self, message: str, title: str="Tyefi", type: TyefiMessageType=TyefiMessageType.INFO, 
                    buttons=TyefiMessageButtons.OK, detail_message: str=None):
        mb.Message(master=self, message=message, title=title, icon=type, detail=detail_message, type=buttons)
        
    def load_theme(self, theme_name):
        """Load a new UI theme."""
        try:
            self.__root.style.theme_use(theme_name)
            init_ui_styles(self.__root, self.__root.style)
            self.settings.color_theme = theme_name
            self.log.info(f"Loaded UI theme: {theme_name}")
        except Exception as ex:
            self.log.error(f"Failed to load UI theme '{theme_name}': {ex}", ex)
    
    def nav_back(self):
        """Navigate back to the previous scene in the navigation stack."""
        if len(self.__nav_stack) == 0:
            self.log.warn("Navigation stack is empty, cannot navigate back.")
            return
        elif len(self.__nav_stack) == 1:
            if self.current_scene.name == "main":
                self.log.warn("Only one scene in navigation stack, cannot navigate back.")
            else:
                self.log.info("Only one scene in navigation stack, navigating back to main scene.")
                self.load_scene("main", add_to_nav_stack=True)
            return
        
        previous_scene = self.__nav_stack.pop()
        
        if self.current_scene is not None:
            self.log.info(f"Navigating back from scene {self.current_scene.name} to previous scene.")
            # self.current_scene.on_nav_from(previous_scene)
        else:
            self.log.info(f"Navigating back to previous scene: {previous_scene.name}")
            
        self.load_scene(self.current_scene, add_to_nav_stack=False)
        
    def nav_forward(self, scene: TyefiScene):
        """Navigate forward to the given scene, adding the current scene to the navigation stack."""
        if scene is None:
            self.log.error("Cannot navigate forward to None scene.")
            return
        
        if self.current_scene == scene:
            self.log.info(f"Scene {scene.name} is already the next scene in the navigation stack. No change made.")
            return
        
        # if self.__current_scene is not None:
        #     self.__nav_stack.append(self.__current_scene)
        #     self.log.info(f"Adding current scene to navigation stack: {self.__current_scene.name}")
        
        if self.current_scene is not None:
            self.log.info(f"Navigating forward from scene {self.current_scene.name} to scene: {scene.name}")
            # self.current_scene.on_nav_from(scene)
        else:
            self.log.info(f"Navigating forward to scene: {scene.name}")
            
        self.load_scene(scene, add_to_nav_stack=True)
    
    def activate_scene(self, scene: TyefiScene):
        """activates the given scene in preparation for displaying it. this will ensure all necessary widgets are created,
        the scene is in the ACTIVE state, and added to the navigation stack. 
        if another scene is currently active, it will be deactivated first."""
        if scene is None:
            self.log.error("Cannot activate None scene.")
            return False
        elif scene.state == TyefiSceneState.DESTROYED:
            self.log.error(f"Cannot activate destroyed scene: {scene.name}.")
            return False
        
        if scene.state.value < TyefiSceneState.LOADED.value:
            self.log.info("loading scene: " + scene.name)
            scene.create_widgets()
            scene.change_state(TyefiSceneState.LOADED)

        if scene.state.value < TyefiSceneState.ACTIVE.value:
            self.log.info(f"Activating scene: {scene.name}")
            scene.change_state(TyefiSceneState.ACTIVE)
        elif scene.state == TyefiSceneState.ACTIVE:
            self.log.warn(f"activate_scene: Scene {scene.name} is already active.")
        else:
            self.log.error(f"activate_scene: Scene {scene.name} is in invalid state {scene.state.name} for activation.")
            return False
        
        # self.__root.update_idletasks()
        return True
        
    def register_scene(self, scene: TyefiScene):
        if scene.name in self.__scenes:
            self.log.error(f"Scene with name {scene.name} already registered.")
            return False
        else:
            self.__scenes[scene.name] = scene
            self.log.info(f"Registered scene: {scene.name}")

            if scene.state.value > TyefiSceneState.UNREGISTERED.value:
                self.log.warn(f"Scene {scene.name} is already past a registered state: {scene.state.name}.")
            else:
                scene.change_state(TyefiSceneState.REGISTERED)
            return True
        
    def show_scene(self, scene_name: str, add_to_nav_stack=True):
        if scene_name in self.__scenes:
            self.load_scene(self.__scenes[scene_name], add_to_nav_stack=add_to_nav_stack)
        else:
            self.log.error(f"Scene {scene_name} not found in registered scenes.")
        
    def load_scene(self, scene: TyefiScene | str, add_to_nav_stack=True):
        """Load a scene into the UI and immediately show it."""
        if isinstance(scene, str):
            if scene in self.__scenes:
                scene = self.__scenes[scene]
            else:
                self.log.error(f"Scene {scene} not found in registered scenes.")
                return
            
        if not scene.name in self.__scenes:
            self.log.warn(f"Scene {scene.name} was not registered before loading, call register_scene() first. registering now.")
            if not self.register_scene(scene):
                self.log.error(f"Failed to register scene {scene.name}. Cannot load it.")
                return

        self.__change_current_scene(scene, add_to_nav_stack)
    
    def __change_current_scene(self, new_scene: TyefiScene, add_to_nav_stack: bool):
        if new_scene is None:
            self.log.error("Cannot change to None scene.")
            return
        
        from_scene = self.__current_scene
        
        if from_scene is not None:
            if from_scene == new_scene:
                self.log.info(f"Scene {new_scene.name} is already the current scene. No change made.")
                return False
            else:
                from_scene.on_nav_from(new_scene)
                
            if from_scene.state == TyefiSceneState.ACTIVE:
                self.log.info(f"Deactivating current scene: {from_scene.name}")
                from_scene.pack_forget()
                from_scene.change_state(TyefiSceneState.INACTIVE)
            else:
                self.log.warn(f"Current scene {self.__current_scene.name} is not active, cannot deactivate.")
        
        child_scene: TyefiScene = None
        
        if new_scene.is_child_scene:
            if new_scene.parent_scene is None:
                self.log.error(f"Scene {new_scene.name} is marked as a child scene but has no parent scene defined.")
            else:
                self.log.info(f"New scene {new_scene.name} is a child scene, activating parent scene: {new_scene.parent_scene.name}")
                # make sure the parent scene is activated first
                child_scene = new_scene
                new_scene = child_scene.parent_scene
        
        # if self.__current_scene is not None:
        #     if self.__current_scene.state == TyefiSceneState.ACTIVE:
        #         self.log.info(f"Deactivating current scene: {self.__current_scene.name}")
        #         self.__current_scene.pack_forget()
        #         self.__current_scene.change_state(TyefiSceneState.INACTIVE)
        #     else:
        #         self.log.warn(f"Current scene {self.__current_scene.name} is not active, cannot deactivate.")
        
        self.activate_scene(new_scene)
        self.__current_scene = new_scene
        self.__current_scene.pack(fill=tk.BOTH, expand=True)
        self.__status_bar.lift(self.__current_scene)
        
        if from_scene is not None:
            self.log.info(f"Navigating from scene {from_scene.name} to scene {new_scene.name}")
        else:
            self.log.info(f"Showing scene {new_scene.name}")
        new_scene.on_nav_to(from_scene)
        
        if add_to_nav_stack:
            if len(self.__nav_stack) == 0 or self.__nav_stack[-1] != new_scene:
                self.__nav_stack.append(new_scene)
                self.log.info(f"Added scene {new_scene.name} to navigation stack.")
            else:
                self.log.warn(f"Scene {new_scene.name} is already the last scene in navigation stack. No change made.")
        
        if child_scene is not None:
            # self.activate_scene(new_scene)
            child_scene.parent_scene.show_scene(child_scene)

        # self.__status_bar.place_forget()
        # self.__status_bar.place(anchor="ne", x=1020, y=4, bordermode="outside") #, height=30, width=80)
        
        # ix = self.__tabs.index(new_scene)
        # if ix >= 0:
        #     current_tab_index = self.__tabs.index("current")
        #     if current_tab_index != ix:
        #         self.log.info(f"Changing current scene to: {new_scene.name} at index {ix}")
        #         self.__tabs.select(ix)
        #     else:
        #         self.log.info(f"Scene {new_scene.name} is already the current scene at index {ix}. No change made.")
        # else:
        #     self.log.error(f"Scene {new_scene.name} not found in tabs, cannot change current scene.")
        #     return
        
    def handle_dsp_api_result(self, result: DspApiResult, success_msg: str = None, failure_msg: str = None):
        """Logs and displays API results in a consistent way. Returns True if the result is a success, False otherwise."""
        # TODO: should inform user when an API call fails and ideally provide the option to view error details, but for now just log the result
        if not success_msg:
            success_msg = "DSP API call succeeded."
        if not failure_msg:
            failure_msg = "DSP API call failed."
        
        if result.is_success:
            self.log.info(f"{success_msg} Result: {result}")
            if success_msg is not None:
                self.show_message(success_msg, type=TyefiMessageType.INFO)
            return True
        else:
            self.log.error(f"{failure_msg} Result: {result}")
            if failure_msg is not None:
                self.show_message(failure_msg, type=TyefiMessageType.ERROR)
            return False
    
    def add_timed_action(self, ta: TimedAction, run_on_ui_thread: bool = True):
        if ta in self.__timed_actions:
            self.log.warn(f"Timed action with callback {ta.callback} already exists. Not adding duplicate.")
            return False
        
        if not run_on_ui_thread:
            ta.executor = self.__executor
        
        self.__timed_actions.append(ta)
        return True
        
    def create_timed_action(self, action: TimedActionHandler | ActionHandler, interval: float, repeat=0, 
                run_immediately=False, name=None, run_on_ui_thread: bool = True, *args, **kwargs):
        """Add a timed action to be executed after a delay. If repeat is True, the action will be executed repeatedly at the given interval."""
        if run_on_ui_thread:
            executor = None
        else:
            executor = self.__executor
            
        ta = TimedAction(action, interval, repeat=repeat, run_immediately=run_immediately, name=name, 
                         executor=executor, *args, **kwargs)
        if self.add_timed_action(ta):
            return ta
        return None
    
    def remove_timed_action(self, ta: TimedAction):
        """Remove a timed action."""
        if ta in self.__timed_actions:
            self.__timed_actions.remove(ta)
            return True
        else:
            self.log.warn(f"Timed action {ta} not found in timed actions list.")
            return False
    
    def __process_events(self):
        if self.__current_scene is None and self.__event_mgr.queue_size > 0:
            self.log.warn("No current scene to handle event.")
        
        event = self.__event_mgr.get_next_event()
        while event is not None:
            try:
                if event.event_type == TyefiEvents.PING:
                    if self.__ipc is None:
                        raise Exception(f"Received PING event but IPC is not enabled!")
                    pong = TyefiEventArgs(event.source_client, TyefiEvents.PONG, response_id=event.id)
                    self.__event_mgr.log.info(f"Received PING[{event.id}] event from {event.source_client.name}, sending PONG[{pong.id}] response.")
                    self.__ipc.publish(pong)
                elif event.event_type == TyefiEvents.PONG:
                    if event.response_id == self.__current_ping.id:
                        self.__event_mgr.log.info(f"Received PONG[{event.id}] response to PING[{self.__current_ping.id}] from {event.source_client.name}.")
                        self.__status_bar.update_ping(PingStatus.RECEIVED)
                        self.__current_ping = None
                    else:
                        self.__event_mgr.log.error(f"PONG[{event.id}] response_id[{event.response_id}] from {event.source_client.name} does not match current PING[{self.__current_ping.id}]. Ignoring.")
                elif event.event_type == TyefiEvents.VOLUME_CHANGED:
                    if self.settings.remember_volume:
                        self.settings.initial_volume = self.volume.pct
                elif event.event_type == TyefiEvents.MUTE_CHANGED:
                    mute: bool = event.get_or_fail("is_muted")
                    self.settings.muted = mute
                elif event.event_type == TyefiEvents.DSP_PARAM_CHANGED:
                    self.__status_bar.invalidate_saved_profile()
                    if self.__dsp_profile_delayed_save_timer.is_running:
                        self.__dsp_profile_delayed_save_timer.stop()
                    if self.dsp_profile.auto_save:
                        self.__dsp_profile_delayed_save_timer.start()
                elif event.event_type == TyefiEvents.DSP_PROFILE_SAVED:
                    self.__status_bar.validate_saved_profile()
                    profile_path = event.get("profile_path", "unknown")
                    self.log.info(f"DSP profile successfully saved to: {profile_path}.")
                elif event.event_type == TyefiEvents.SETTINGS_CHANGED:
                    setting = event.get_or_fail("setting")
                    old_value = event.get("old_value")
                    new_value = event.get("new_value")
                    self.log.info(f"Settings changed event received for setting: {setting}, old_value: {old_value}, new_value: {new_value}")
                elif event.event_type == TyefiEvents.SETTINGS_SAVED:
                    self.log.info("settings saved")
                elif event.event_type == TyefiEvents.UI_INVOKE:
                    func: Callable = event.get_or_fail("func")
                    args = event.get("args", ())
                    kwargs = event.get("kwargs", {})
                    del kwargs["func"]
                    self.log.verbose(f"Invoking function {func} on UI thread with args: {args}, kwargs: {kwargs}")
                    func(*args, **kwargs)
                
                if len(self.__scenes) == 0:
                    self.log.error("No registered scenes to handle events.")
                elif self.__current_scene is None:
                    self.log.warn("No current scene to handle event.")
                else:                
                    handled = False
                    for scene in self.__scenes.values():
                        if event.event_type in scene.subscribed_events:
                            if scene.handle_event(event):
                                handled = True
                    if not handled:
                        # TODO: Enable logging of unhandled events if needed
                        # self.log.warn(f"Event {event.event_id} not handled by any scene.")
                        pass
            except Exception as ex:
                self.log.error(f"An error occurred while handling event {event}: {ex}", ex)
            finally:
                event = self.__event_mgr.get_next_event()
        
    def __send_ping(self):
        """Send a ping message to the SERVICE to keep it alive."""
        if self.__ipc is None:
            error("send_ping: IPC is not enabled")
            return
        if self.__current_ping is not None:
            self.log.warn("Previous ping still outstanding, not sending another ping.")
            return
        self.__current_ping = TyefiEventArgs(TyefiEventClient.SERVICE, TyefiEvents.PING)
        # self.log.info(f"Sending PING[{self.__current_ping.id}] to SERVICE...")
        self.__status_bar.update_ping(PingStatus.SENT)
        self.__ipc.publish(self.__current_ping)
        
    def bg_task(self, func: Callable, *args, **kwargs):
        """Run a background task in the thread pool executor."""
        return self.__executor.submit(func, *args, **kwargs)
    
    def invoke(self, func: Callable, *args, **kwargs):
        """Invoke a function on the main UI thread."""
        self.event_mgr.handle_event(TyefiEventArgs(self.__client_id, TyefiEvents.UI_INVOKE, *args, func=func, **kwargs))
        
    def run(self):
        self.__is_running = True
        try:
            self.event_mgr.subscribe(on_log_write_event, TyefiEvents.LOG_WRITTEN, TyefiEventClient.UI)
            
            if self.__ipc is not None:
                self.__ipc.subscribe(TyefiEventClient.SERVICE)
                self.__ipc.start_publishing()
            
                self.__ipc.publish(TyefiEventArgs(self.__client_id, TyefiEvents.UI_STARTED))

                if self.env.get_bool("SEND_PING", default=False):
                    self.__timed_actions.append(TimedAction(self.__send_ping, self.env.get_float("SEND_PING_INTERVAL", default=5.0), executor=self.__executor))

            now_time = now()
            prev_frame = now_time
            self.__idle_tasks_timer.start(now_time)
            self.__user_tasks_timer.start(now_time)
            self.__tyefi_events_timer.start(now_time)
            self.__tyefi_components_timer.start(now_time)
            
            if self.__current_scene is None:
                try:
                    self.load_scene(self.__scenes.get(self.settings.default_scene))
                except Exception as ex:
                    self.log.error(f"Failed to load initial scene '{self.settings.default_scene}': {ex}", ex)
                    self.load_scene("main")

            while self.__is_running:
                try:
                    self.__frame += 1
                    now_time = now()
                    elapsed = now_time - prev_frame
                    prev_frame = now_time
                    timed_action_expired=None
                    
                    if len(self.__timed_actions) > 0:
                        # update all timed actions
                        for action in self.__timed_actions:
                            action.update() 
                            if action.is_expired:
                                if timed_action_expired is None:
                                    timed_action_expired = []
                                timed_action_expired.append(action)
                                
                    self.__process_events()
                    self.__root.update()
                    
                    if self.current_scene is not None:
                        self.current_scene.update_components(elapsed)
                        
                    if self.__current_ping is not None:
                        # check for ping timeout
                        if now_time - self.__current_ping.timestamp >= self.env.get_float("PING_TIMEOUT", default=2.0):
                            self.log.warn(f"PING[{self.__current_ping.id}] to SERVICE timed out.")
                            self.__status_bar.update_ping(PingStatus.FAILED)
                            self.__current_ping = None
                    
                    if self.__dsp_profile_delayed_save_timer.update(now_time):
                        self.dsp_profile.save_to_file()
                        
                    if timed_action_expired is not None:
                        for action in timed_action_expired:
                            if action in self.__timed_actions:
                                self.log.info(f"removing expired TimedAction: {action}")
                                self.__timed_actions.remove(action)
                    
                    if DEBUG:
                        time.sleep(0.01)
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
                psutil.Popen([f"{TYEFI_ROOT.absolute}/bin/kill_ui.sh", "tyefi_ui"])
            except Exception as ex:
                self.log.error(f"Failed to run shutdown script, shutting down manually: {ex}", ex)
                
                if self.__ipc is not None:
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
            
        
        

