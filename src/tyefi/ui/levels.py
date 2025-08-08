from tyefi.__init__ import *
from tyefi.ui.__init__ import *
from tyefi.ui.mixer import *
from tyefi.ui.main import *
from tkinter import Canvas
import ttkbootstrap as ttk
from tyefi.dsp.schema import *


class LevelsScene(TyefiScene):
    def __init__(self, root: TyefiUI, *args, **kwargs):
        super().__init__("levels", root, subscribed_events = [TyefiEvents.VOLUME_CHANGED, TyefiEvents.MUTE_CHANGED], *args, **kwargs)
        
        self.__mixer: Mixer = None
        
    def create_widgets(self):
        self.__mixer = Mixer(self)
        
        # level_params = [("master_limits", "target"),
        #         ("master_level", "target"),
        #         ("speaker_levels", "target"),
        #         ("spdif1_level", "target"),
        #         ("spdif2_level", "target")]
        
        self.__mixer.create_channel("LIMIT", MixerControlParams(name="LIMIT", ctrl_type=MixerControlType.SLIDER, dsp_param=DspParamRef("master_limits", "target"), param_type=MixerParamType.LIMITER))
        self.__mixer.create_channel("MASTER", MixerControlParams(name="MASTER", ctrl_type=MixerControlType.SLIDER, dsp_param=DspParamRef("master_level", "target"), param_type=MixerParamType.VOLUME))
        self.__mixer.create_channel("SPEAKERS", MixerControlParams(name="SPEAKERS", ctrl_type=MixerControlType.SLIDER, dsp_param=DspParamRef("speaker_levels", "target"), param_type=MixerParamType.VOLUME))
        self.__mixer.create_channel("SUB", MixerControlParams(name="SUB", ctrl_type=MixerControlType.SLIDER, dsp_param=DspParamRef("spdif1_level", "target"), param_type=MixerParamType.VOLUME))
        self.__mixer.create_channel("MIDS", MixerControlParams(name="MIDS", ctrl_type=MixerControlType.SLIDER, dsp_param=DspParamRef("spdif2_level", "target"), param_type=MixerParamType.VOLUME))
        
        self.__mixer.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        # added = self.__mixer.add_bands(level_params, BandType.VOLUME)
        
        self.log.info("Successfully added volume channels to the equalizer.")
