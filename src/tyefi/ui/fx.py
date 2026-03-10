from tyefi.ui.__init__ import *
from tyefi.ui.mixer import *
from tyefi.ui.main import *
from tyefi.dsp.schema import *


class FxScene(TyefiScene):
    def __init__(self, ui: TyefiUI, parent_scene: "TyefiSceneContainer"=None, root=None, *args, **kwargs):
        super().__init__("fx", ui, parent_scene=parent_scene, root=root, subscribed_events = [TyefiEvents.VOLUME_CHANGED, TyefiEvents.MUTE_CHANGED], *args, **kwargs)

        self.__mixer: Mixer = None
        
    def create_widgets(self):
        self.__mixer = Mixer(self)
        
        superbass_spk = self.dspschema.find_algo("super_bass_spk")
        spk12_stereo = self.dspschema.find_algo("spk12_stereo")
        spk34_stereo = self.dspschema.find_algo("spk34_stereo")
        phat_stereo_spk12 = self.dspschema.find_algo("phat_stereo_spk12")
        phat_stereo_spk34 = self.dspschema.find_algo("phat_stereo_spk34")

        superbass_spdif = self.dspschema.find_algo("super_bass_spdif")
        spdif1_subharm = self.dspschema.find_algo("bass.spdif1_subharm")
        spdif2_subharm = self.dspschema.find_algo("bass.spdif2_subharm")
        spdif1_dyn_bass = self.dspschema.find_algo("bass.spdif1_dyn_bass")
        spdif2_dyn_bass = self.dspschema.find_algo("bass.spdif2_dyn_bass")
        
        
        padx = 40
        

        # SPEAKER effects
        self.__mixer.create_channel(
            MixerChannelParams("SUPER BASS SPK", header_bg="#2f5024", body_bg="#406c31"), [
                MixerKnobParams(
                    min_value=1.0,
                    max_value=10.0,
                    base_params = MixerControlParams(
                        name="Decay",
                        dsp_param=superbass_spk.decay,
                        pack_params={"padx": padx, "pady": 10}
                )),
                MixerKnobParams(
                    min_value=0.0,
                    max_value=4.0,
                    base_params = MixerControlParams(
                        name="PostGain",
                        dsp_param=superbass_spk.post_gain,
                        curve=MixerCurve.AMP,
                        pack_params={"padx": padx, "pady": 10}
                )),
                MixerToggleParams(
                    active_text="BYPASSED",
                    inactive_text="ENABLED",
                    base_params = MixerControlParams(
                        name="Bypass",
                        dsp_param=superbass_spk.bypass,
                        pack_params={"pady": 10}
                )),
            ], suppress_refresh=True)

        self.__mixer.create_channel(
            MixerChannelParams("PHAT STEREO 1-2", header_bg="#2f5024", body_bg="#406c31"), [
                MixerKnobParams(
                    min_value=0.0,
                    max_value=1.0,
                    base_params = MixerControlParams(
                        name="Alpha",
                        dsp_param=phat_stereo_spk12.get_param("alpha_spread"),
                        pack_params={"padx": padx, "pady": 10}
                )),
                MixerKnobParams(
                    min_value=0.0,
                    max_value=1.0,
                    base_params = MixerControlParams(
                        name="Spread",
                        dsp_param=phat_stereo_spk12.get_param("spread_level"),
                        pack_params={"padx": padx, "pady": 10}
                )),
                MixerToggleParams(
                    active_text="ENABLED",
                    inactive_text="DISABLED",
                    base_params = MixerControlParams(
                        name="ENABLED",
                        dsp_param=spk12_stereo.selected_index,
                        pack_params={"pady": 10}
                )),
            ], suppress_refresh=True)
        
        self.__mixer.create_channel(
            MixerChannelParams("PHAT STEREO 3-4", header_bg="#2f5024", body_bg="#406c31"), [
                MixerKnobParams(
                    min_value=0.0,
                    max_value=1.0,
                    base_params = MixerControlParams(
                        name="Alpha",
                        dsp_param=phat_stereo_spk34.get_param("alpha_spread"),
                        pack_params={"padx": padx, "pady": 10}
                )),
                MixerKnobParams(
                    min_value=0.0,
                    max_value=1.0,
                    base_params = MixerControlParams(
                        name="Spread",
                        dsp_param=phat_stereo_spk34.get_param("spread_level"),
                        pack_params={"padx": padx, "pady": 10}
                )),
                MixerToggleParams(
                    active_text="ENABLED",
                    inactive_text="DISABLED",
                    base_params = MixerControlParams(
                        name="ENABLED",
                        dsp_param=spk34_stereo.selected_index,
                        pack_params={"pady": 10}
                )),
            ], suppress_refresh=True)

        # SPDIF effects
        self.__mixer.create_channel(
            MixerChannelParams("SUPER BASS SPDIF", header_bg="#2f5024", body_bg="#406c31"), [
                MixerKnobParams(
                    min_value=1.0,
                    max_value=10.0,
                    base_params = MixerControlParams(
                        name="Decay",
                        dsp_param=superbass_spdif.decay,
                        pack_params={"padx": padx, "pady": 10}
                )),
                MixerKnobParams(
                    min_value=0.0,
                    max_value=4.0,
                    base_params = MixerControlParams(
                        name="PostGain",
                        dsp_param=superbass_spdif.post_gain,
                        curve=MixerCurve.AMP,
                        pack_params={"padx": padx, "pady": 10}
                )),
                MixerToggleParams(
                    active_text="BYPASSED",
                    inactive_text="ENABLED",
                    base_params = MixerControlParams(
                        name="Bypass",
                        dsp_param=superbass_spdif.bypass,
                        pack_params={"pady": 10}
                )),
            ], suppress_refresh=True)
        
        self.__mixer.create_channel(
            MixerChannelParams("SUBHARM", header_bg="#2f5024", body_bg="#406c31"), [
                MixerToggleParams(
                    base_params = MixerControlParams(
                        name="MIDS",
                        dsp_param=spdif2_subharm.selected_index,
                        pack_params={"pady": 10}
                )),
                MixerToggleParams(
                    base_params = MixerControlParams(
                        name="SUB",
                        dsp_param=spdif1_subharm.selected_index,
                        pack_params={"pady": 10}
                )),
            ], suppress_refresh=True)

        self.__mixer.create_channel(
            MixerChannelParams("DYN BASS", header_bg="#2f5024", body_bg="#406c31"), [
                MixerToggleParams(
                    base_params = MixerControlParams(
                        name="MIDS",
                        dsp_param=spdif2_dyn_bass.selected_index,
                        pack_params={"pady": 10}
                )),
                MixerToggleParams(
                    base_params = MixerControlParams(
                        name="SUB",
                        dsp_param=spdif1_dyn_bass.selected_index,
                        pack_params={"pady": 10}
                )),
            ], suppress_refresh=True)
        
        
        self.__mixer.refresh()
        
        
