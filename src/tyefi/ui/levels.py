from tyefi.__init__ import *
from tyefi.ui.__init__ import *
from tyefi.ui.main import *
from tkinter import Canvas
# from tkinter import ttk
import ttkbootstrap as ttk
from ttkbootstrap.toast import ToastNotification
from tyefi.dsp.schema import *


class LevelsScene(TyefiScene):
    def __init__(self, root: TyefiUI, *args, **kwargs):
        super().__init__("levels", root, subscribed_events = [TyefiEvents.VOLUME_CHANGED, TyefiEvents.MUTE_CHANGED], *args, **kwargs)
        
        self.__eq: Equalizer = None
        
    def create_widgets(self):
        self.__eq = Equalizer(self)
        
        level_params = [("master_limits", "target"),
                ("master_level", "target"),
                ("speaker_levels", "target"),
                ("spdif1_level", "target"),
                ("spdif2_level", "target")]
        
        added = self.__eq.add_bands(level_params, BandType.VOLUME)
        
        info(f"Successfully added {added} volume bands to the equalizer.")
