from tyefi.__init__ import *
import tkinter as tk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkfontawesome import icon_to_image as fa
import json


class TyefiSettings:
    VOLUME = "volume"
    DSP_PROFILE_NAME = "dsp_profile_name"
    DEFAULT_SCENE = "default_scene"
    MAX_LOG_ENTRIES = "max_log_entries"
    
    @staticmethod
    def load() -> "TyefiSettings":
        settings_path = TYEFI_SETTINGS_FILE
        
        if settings_path.exists:
            with open(settings_path.absolute, "r") as f:
                data = json.load(f)
                settings = TyefiSettings(data)
                return settings
        else:
            return TyefiSettings()
    
    def __init__(self, data=None):
        self.__settings: dict[str, Any] = {}
        
        if data:
            self.__settings.update(data)
        else:
            # Default settings
            self.__settings = {
                TyefiSettings.VOLUME: 0.0,
                TyefiSettings.DSP_PROFILE_NAME: "default",
                TyefiSettings.DEFAULT_SCENE: "home",
                TyefiSettings.MAX_LOG_ENTRIES: 1000
            }
    
    @property
    def volume(self) -> float:
        return self.__settings[TyefiSettings.VOLUME]
    @volume.setter
    def volume(self, value: float):
        self.__settings[TyefiSettings.VOLUME] = value
        
    @property
    def dsp_profile_name(self) -> str:
        return self.__settings[TyefiSettings.DSP_PROFILE_NAME]
    @dsp_profile_name.setter
    def dsp_profile_name(self, value: str):
        self.__settings[TyefiSettings.DSP_PROFILE_NAME] = value

    @property
    def default_scene(self) -> str:
        return self.__settings[TyefiSettings.DEFAULT_SCENE]
    @default_scene.setter
    def default_scene(self, value: str):
        self.__settings[TyefiSettings.DEFAULT_SCENE] = value
        
    @property
    def max_log_entries(self) -> int:
        return self.__settings[TyefiSettings.MAX_LOG_ENTRIES]
    @max_log_entries.setter
    def max_log_entries(self, value: int):
        self.__settings[TyefiSettings.MAX_LOG_ENTRIES] = value

    def save(self):
        settings_path = TYEFI_SETTINGS_FILE.absolute
        with open(settings_path, "w") as f:
            json.dump(self.__settings, f, indent=4)