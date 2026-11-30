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



class TyefiUISetting(TyefiSetting):
    def __init__(self, settings: "TyefiUISettings", name, getter, setter, readonly=None):
        super().__init__(settings, name, getter, setter, readonly)

    @property
    def settings(self) -> "TyefiUISettings":
        return self.__settings


class TyefiUISettings(TyefiSettings):
    INITIAL_VOLUME = "initial_volume"
    REMEMBER_VOLUME = "remember_volume"
    DSP_PROFILE_NAME = "dsp_profile_name"
    DEFAULT_SCENE = "default_scene"
    MAX_LOG_ENTRIES = "max_log_entries"
    COLOR_THEME = "color_theme"
    SHOW_EQ_RESPONSE = "show_eq_response"
    AUTO_SAVE_PROFILES = "auto_save_profiles"
    HIDE_DISABLED_EQ = "hide_disabled_eq"
    UPDATE_ON_RELEASE = "update_on_release"
    
    @staticmethod
    def load(auto_save=False, event_mgr: TyefiEventManager=None) -> "TyefiUISettings":
        settings_path = TYEFI_UI_SETTINGS_FILE
        
        if settings_path.exists:
            with open(settings_path.absolute, "r") as f:
                data = json.load(f)
                settings = TyefiUISettings(data=data, auto_save=auto_save, event_mgr=event_mgr)
                return settings
        else:
            return TyefiUISettings(auto_save=auto_save, event_mgr=event_mgr)

    def __init__(self, data=None, auto_save=False, event_mgr: TyefiEventManager=None):
        super().__init__(TYEFI_UI_SETTINGS_FILE, TyefiEventClient.UI, data, auto_save, event_mgr)
        self.__vars: dict[str, ttk.Variable] = {}

    def _init_settings(self):
        # Default settings
        return {
            TyefiUISettings.INITIAL_VOLUME: 0.0,
            TyefiUISettings.REMEMBER_VOLUME: False,
            TyefiUISettings.DSP_PROFILE_NAME: "default",
            TyefiUISettings.DEFAULT_SCENE: "home",
            TyefiUISettings.MAX_LOG_ENTRIES: 1000,
            TyefiUISettings.COLOR_THEME: "darkly",
            TyefiUISettings.SHOW_EQ_RESPONSE: False,
            TyefiUISettings.AUTO_SAVE_PROFILES: True,
            TyefiUISettings.HIDE_DISABLED_EQ: True,
            TyefiUISettings.UPDATE_ON_RELEASE: True,
        }

    def get_setting(self, key: str, readonly=False) -> TyefiUISetting | None:
        return super().get_setting(key, readonly=readonly)
    
    def get_int_var(self, key: str) -> ttk.IntVar:
        if key not in self.__vars:
            value = self.get_value(key)
            if not isinstance(value, int):
                try:
                    value = int(value)
                except Exception:
                    error(f"Value for key '{key}' is not an int: {value}. Defaulting to 0.")
                    value = 0
            self.__vars[key] = ttk.IntVar(value=value)
        self.__vars[key].trace_add("write", lambda *args, key=key: self.set_value(key, self.__vars[key].get()))
        return self.__vars[key]
    
    def get_float_var(self, key: str) -> ttk.DoubleVar:
        if key not in self.__vars:
            value = self.get_value(key)
            if not isinstance(value, float):
                try:
                    value = float(value)
                except Exception:
                    error(f"Value for key '{key}' is not a float: {value}. Defaulting to 0.")
                    value = 0
            self.__vars[key] = ttk.DoubleVar(value=value)
        self.__vars[key].trace_add("write", lambda *args, key=key: self.set_value(key, self.__vars[key].get()))
        return self.__vars[key]
    
    def get_bool_var(self, key: str) -> ttk.BooleanVar:
        if key not in self.__vars:
            value = self.get_value(key)
            if not isinstance(value, bool):
                try:
                    value = bool(value)
                except Exception:
                    error(f"Value for key '{key}' is not a bool: {value}. Defaulting to False.")
                    value = False
            self.__vars[key] = ttk.BooleanVar(value=value)
        self.__vars[key].trace_add("write", lambda *args, key=key: self.set_value(key, self.__vars[key].get()))
        return self.__vars[key]
    
    def get_str_var(self, key: str) -> ttk.StringVar:
        if key not in self.__vars:
            value = self.get_value(key)
            if not isinstance(value, str):
                try:
                    value = str(value)
                except Exception:
                    error(f"Value for key '{key}' is not a str: {value}. Defaulting to empty string.")
                    value = ""
            self.__vars[key] = ttk.StringVar(value=value)
        self.__vars[key].trace_add("write", lambda *args, key=key: self.set_value(key, self.__vars[key].get()))
        return self.__vars[key]
    
    @property
    def initial_volume(self) -> float:
        return self.get_value(TyefiUISettings.INITIAL_VOLUME)
    @initial_volume.setter
    def initial_volume(self, value: float):
        self.set_value(TyefiUISettings.INITIAL_VOLUME, value)

    @property
    def remember_volume(self) -> bool:
        return self.get_value(TyefiUISettings.REMEMBER_VOLUME)
    @remember_volume.setter
    def remember_volume(self, value: bool):
        self.set_value(TyefiUISettings.REMEMBER_VOLUME, value)

    @property
    def dsp_profile_name(self) -> str:
        return self.get_value(TyefiUISettings.DSP_PROFILE_NAME)
    @dsp_profile_name.setter
    def dsp_profile_name(self, value: str):
        self.set_value(TyefiUISettings.DSP_PROFILE_NAME, value)

    @property
    def default_scene(self) -> str:
        return self.get_value(TyefiUISettings.DEFAULT_SCENE)
    @default_scene.setter
    def default_scene(self, value: str):
        self.set_value(TyefiUISettings.DEFAULT_SCENE, value)
        
    @property
    def max_log_entries(self) -> int:
        return self.get_value(TyefiUISettings.MAX_LOG_ENTRIES)
    @max_log_entries.setter
    def max_log_entries(self, value: int):
        self.set_value(TyefiUISettings.MAX_LOG_ENTRIES, value)
        
    @property
    def color_theme(self) -> str:
        return self.get_value(TyefiUISettings.COLOR_THEME)
    @color_theme.setter
    def color_theme(self, value: str):
        self.set_value(TyefiUISettings.COLOR_THEME, value)
        
    @property
    def show_eq_response(self) -> bool:
        return self.get_value(TyefiUISettings.SHOW_EQ_RESPONSE)
    @show_eq_response.setter
    def show_eq_response(self, value: bool):
        self.set_value(TyefiUISettings.SHOW_EQ_RESPONSE, value)
        
    @property
    def auto_save_profiles(self) -> bool:
        return self.get_value(TyefiUISettings.AUTO_SAVE_PROFILES)
    @auto_save_profiles.setter
    def auto_save_profiles(self, value: bool):
        self.set_value(TyefiUISettings.AUTO_SAVE_PROFILES, value)
    
    @property
    def hide_disabled_eq(self) -> bool:
        return self.get_value(TyefiUISettings.HIDE_DISABLED_EQ)
    @hide_disabled_eq.setter
    def hide_disabled_eq(self, value: bool):
        self.set_value(TyefiUISettings.HIDE_DISABLED_EQ, value)
    
    @property
    def update_on_release(self) -> bool:
        return self.get_value(TyefiUISettings.UPDATE_ON_RELEASE)
    @update_on_release.setter
    def update_on_release(self, value: bool):
        self.set_value(TyefiUISettings.UPDATE_ON_RELEASE, value)
    