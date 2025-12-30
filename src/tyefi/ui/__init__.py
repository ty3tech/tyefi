from tyefi.__init__ import *
import tkinter as tk
import tkinter.filedialog as filedialog
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkfontawesome import icon_to_image as fa
from tkinter.ttk import Widget
import json


def from_rgb(rgb):
    """translates an rgb tuple of int to a tkinter friendly color code
    """
    return "#%02x%02x%02x" % rgb   


class ScrollDir(Enum):
    VERTICAL = "vertical"
    HORIZONTAL = "horizontal"
    BOTH = "both"
    AUTO = "auto"
    NONE = "none"
    
    @property
    def is_vertical(self) -> bool:
        return self in (ScrollDir.VERTICAL, ScrollDir.BOTH, ScrollDir.AUTO)

    @property
    def is_horizontal(self) -> bool:
        return self in (ScrollDir.HORIZONTAL, ScrollDir.BOTH, ScrollDir.AUTO)


class LayoutOrientation(Enum):
    VERTICAL = "vertical"
    HORIZONTAL = "horizontal"
    
    
class TyefiSettings:
    INITIAL_VOLUME = "initial_volume"
    REMEMBER_VOLUME = "remember_volume"
    DSP_PROFILE_NAME = "dsp_profile_name"
    DEFAULT_SCENE = "default_scene"
    MAX_LOG_ENTRIES = "max_log_entries"
    COLOR_THEME = "color_theme"
    SHOW_EQ_RESPONSE = "show_eq_response"
    
    @staticmethod
    def load(auto_save=False, event_mgr: TyefiEventManager=None) -> "TyefiSettings":
        settings_path = TYEFI_SETTINGS_FILE
        
        if settings_path.exists:
            with open(settings_path.absolute, "r") as f:
                data = json.load(f)
                settings = TyefiSettings(data=data, auto_save=auto_save, event_mgr=event_mgr)
                return settings
        else:
            return TyefiSettings(auto_save=auto_save, event_mgr=event_mgr)

    def __init__(self, data=None, auto_save=False, event_mgr: TyefiEventManager=None):
        self.__settings: dict[str, Any] = {}
        self.__auto_save = auto_save
        self.__events = event_mgr
        self.__on_setting_changed: Event = Event("on_setting_changed")
        
        # Default settings
        self.__settings = {
            TyefiSettings.INITIAL_VOLUME: 0.0,
            TyefiSettings.REMEMBER_VOLUME: False,
            TyefiSettings.DSP_PROFILE_NAME: "default",
            TyefiSettings.DEFAULT_SCENE: "home",
            TyefiSettings.MAX_LOG_ENTRIES: 1000,
            TyefiSettings.COLOR_THEME: "darkly",
            TyefiSettings.SHOW_EQ_RESPONSE: True,
        }
        
        if data:
            self.__settings.update(data)

    def has_setting(self, key: str) -> bool:
        return key in self.__settings

    def get_value(self, key: str) -> Any:
        if self.has_setting(key):
            return self.__settings[key]
        return None

    def set_value(self, key: str, value: Any):
        if not self.has_setting(key):
            error(f"TyefiSettings: attempted to set unknown setting '{key}'")
            return
        
        old_value = self.get_value(key)
        
        if old_value == value:
            return
        
        self.__settings[key] = value

        if self.__events is not None:
            self.__events.handle_event(TyefiEventArgs(TyefiEventClient.UI, TyefiEvents.SETTINGS_CHANGED, sender=self, setting=key, old_value=old_value, new_value=value))

        self.on_setting_changed.emit(source=self, setting=key, old_value=old_value, new_value=value)

        if self.__auto_save:
            self.save()
            
    @property
    def on_setting_changed(self) -> Event:
        return self.__on_setting_changed
    
    @property
    def initial_volume(self) -> float:
        return self.__settings[TyefiSettings.INITIAL_VOLUME]
    @initial_volume.setter
    def initial_volume(self, value: float):
        self.set_value(TyefiSettings.INITIAL_VOLUME, value)

    @property
    def remember_volume(self) -> bool:
        return self.__settings[TyefiSettings.REMEMBER_VOLUME]
    @remember_volume.setter
    def remember_volume(self, value: bool):
        self.set_value(TyefiSettings.REMEMBER_VOLUME, value)

    @property
    def dsp_profile_name(self) -> str:
        return self.__settings[TyefiSettings.DSP_PROFILE_NAME]
    @dsp_profile_name.setter
    def dsp_profile_name(self, value: str):
        self.set_value(TyefiSettings.DSP_PROFILE_NAME, value)

    @property
    def default_scene(self) -> str:
        return self.__settings[TyefiSettings.DEFAULT_SCENE]
    @default_scene.setter
    def default_scene(self, value: str):
        self.set_value(TyefiSettings.DEFAULT_SCENE, value)
        
    @property
    def max_log_entries(self) -> int:
        return self.__settings[TyefiSettings.MAX_LOG_ENTRIES]
    @max_log_entries.setter
    def max_log_entries(self, value: int):
        self.set_value(TyefiSettings.MAX_LOG_ENTRIES, value)
        
    @property
    def color_theme(self) -> str:
        return self.__settings[TyefiSettings.COLOR_THEME]
    @color_theme.setter
    def color_theme(self, value: str):
        self.set_value(TyefiSettings.COLOR_THEME, value)
        
    @property
    def show_eq_response(self) -> bool:
        return self.__settings[TyefiSettings.SHOW_EQ_RESPONSE]
    @show_eq_response.setter
    def show_eq_response(self, value: bool):
        self.set_value(TyefiSettings.SHOW_EQ_RESPONSE, value)
    
    def save(self):
        settings_path = TYEFI_SETTINGS_FILE.absolute
        with open(settings_path, "w") as f:
            json.dump(self.__settings, f, indent=4)
        if self.__events is not None:
            self.__events.handle_event(TyefiEventArgs(TyefiEventClient.UI, TyefiEvents.SETTINGS_SAVED, sender=self))