from tyefi.ui.__init__ import *
from tyefi.ui.mixer import *
from tyefi.ui.main import *
from tyefi.dsp.schema import *


class LevelsScene(TyefiScene):
    def __init__(self, ui: TyefiUI, parent_scene: "TyefiSceneContainer"=None, root=None, *args, **kwargs):
        super().__init__("levels", ui, parent_scene=parent_scene, root=root, subscribed_events = [TyefiEvents.VOLUME_CHANGED, TyefiEvents.MUTE_CHANGED], *args, **kwargs)

        self.__mixer: Mixer = None
        
    def create_widgets(self):
        self.__mixer = Mixer(self)
        
        # level_params = [("master_limits", "target"),
        #         ("master_level", "target"),
        #         ("speaker_levels", "target"),
        #         ("spdif1_level", "target"),
        #         ("spdif2_level", "target")]
        
        padx = 40
        
        self.__mixer.create_channel(MixerChannelParams("LIMIT", header_bg="#2f5024", body_bg="#406c31"), 
                                        MixerSliderParams(show_header_label=False, base_params=
                                            MixerControlParams(
                                                name="LIMIT", 
                                                pack_params={ "padx": padx },
                                                curve=MixerCurve.AMP, 
                                                unit=MixerUnit.PERCENT,
                                                dsp_param=DspParamRef("master_limits", "target"), 
                                                param_type=MixerParamType.LIMITER)),
                                        suppress_refresh=True)

        self.__mixer.create_channel(MixerChannelParams("MASTER", header_bg="#661f1f", body_bg="#883232"), 
                                        MixerSliderParams(show_header_label=False, base_params=
                                            MixerControlParams(
                                                name="MASTER", 
                                                pack_params={ "padx": padx },
                                                curve=MixerCurve.AMP, 
                                                unit=MixerUnit.PERCENT,
                                                dsp_param=DspParamRef("master_level", "target"), 
                                                param_type=MixerParamType.VOLUME)),
                                        suppress_refresh=True)

        self.__mixer.create_channel(MixerChannelParams("SPEAKERS", ctrl_orient=LayoutOrientation.HORIZONTAL, header_bg="#60430f", body_bg="#926617"), 
                                        MixerSliderParams(show_header_label=True, base_params=
                                            MixerControlParams(
                                                name="SPEAKERS", 
                                                pack_params={ "padx": padx },
                                                names=["RR", "RL", "FR", "FL"], 
                                                curve=MixerCurve.AMP, 
                                                unit=MixerUnit.PERCENT,
                                                dsp_param=DspParamRef("speaker_levels", "target"), 
                                                param_type=MixerParamType.VOLUME)),
                                        suppress_refresh=True)

        self.__mixer.create_channel(MixerChannelParams("MIDS", header_bg="#11615e", body_bg="#1b9995"), 
                                        MixerSliderParams(show_header_label=False, base_params=
                                            MixerControlParams(
                                                name="MIDS", 
                                                pack_params={ "padx": padx },
                                                curve=MixerCurve.AMP, 
                                                unit=MixerUnit.PERCENT,
                                                dsp_param=DspParamRef("spdif2_level", "target"), 
                                                param_type=MixerParamType.VOLUME)),
                                        suppress_refresh=True)
        
        self.__mixer.create_channel(MixerChannelParams("SUB", header_bg="#601792", body_bg="#7d1ebd"), 
                                        MixerSliderParams(show_header_label=False, base_params=
                                            MixerControlParams(
                                                name="SUB", 
                                                pack_params={ "padx": padx },
                                                curve=MixerCurve.AMP, 
                                                unit=MixerUnit.PERCENT,
                                                dsp_param=DspParamRef("spdif1_level", "target"), 
                                                param_type=MixerParamType.VOLUME)),
                                        suppress_refresh=True)

        # self.__mixer.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        self.__mixer.refresh()
        
        # added = self.__mixer.add_bands(level_params, BandType.VOLUME)
        
        self.log.info("Successfully added volume channels to the equalizer.")
