from tyefi.ui.__init__ import *
from tyefi.ui.mixer import *
from tyefi.ui.main import *
from tyefi.dsp.schema import *


class DelayScene(TyefiScene):
    def __init__(self, ui: TyefiUI, parent_scene: "TyefiSceneContainer"=None, root=None, *args, **kwargs):
        super().__init__("delay", ui, parent_scene=parent_scene, root=root, subscribed_events = [TyefiEvents.VOLUME_CHANGED, TyefiEvents.MUTE_CHANGED], *args, **kwargs)

        self.__mixer: Mixer = None
        
    def create_widgets(self):
        self.__mixer = Mixer(self)
        
        # level_params = [("master_limits", "target"),
        #         ("master_level", "target"),
        #         ("speaker_levels", "target"),
        #         ("spdif1_level", "target"),
        #         ("spdif2_level", "target")]
        
        padx = 40
        
        sr = self.ui.dspschema.sample_rate
        
        spk1 = self.ui.dspschema.find_module("speaker1_delay").algo.channel
        max_samples = spk1.get_field_float("DelaySamples.max")
        ms_max = (max_samples / sr) * 1000
        
        self.__mixer.create_channel(MixerChannelParams("SPK1", header_bg="#2f5024", body_bg="#406c31"), [
                                        MixerSpinboxParams(min_value=0, max_value=max_samples, step=10, base_params=
                                            MixerControlParams(
                                                name="spk1_delay_samples", 
                                                pack_params={ "padx": padx },
                                                curve=MixerCurve.INT, 
                                                dsp_param=DspParamRef("speaker1_delay", "delay"),
                                                use_dsp_param_value=True,
                                                require_transaction=True,
                                                param_type=MixerParamType.DELAY)),
                                        MixerLabelParams(
                                            base_params=MixerControlParams(
                                                name="spk1_delay_ms",
                                                pack_params={ "padx": padx },
                                                dsp_param=DspParamRef("speaker1_delay", "delay"),
                                                use_dsp_param_value=True,
                                                update_dsp=False,
                                                param_type=MixerParamType.DELAY),
                                            trigger_ctrl="spk1_delay_samples",
                                            command=lambda ctrl: f"{(ctrl.get_dsp_param_value(use_dsp_param_value=True) / sr) * 1000:.2f} ms"
                                        )],
                                        suppress_refresh=True)
        
        self.__mixer.create_channel(MixerChannelParams("SPK2", header_bg="#2f5024", body_bg="#406c31"), [
                                        MixerSpinboxParams(min_value=0, max_value=max_samples, step=10, base_params=
                                            MixerControlParams(
                                                name="spk2_delay_samples", 
                                                pack_params={ "padx": padx },
                                                curve=MixerCurve.INT, 
                                                dsp_param=DspParamRef("speaker2_delay", "delay"),
                                                use_dsp_param_value=True,
                                                require_transaction=True,
                                                param_type=MixerParamType.DELAY)),
                                        MixerLabelParams(
                                            base_params=MixerControlParams(
                                                name="spk2_delay_ms",
                                                pack_params={ "padx": padx },
                                                dsp_param=DspParamRef("speaker2_delay", "delay"),
                                                use_dsp_param_value=True,
                                                update_dsp=False,
                                                param_type=MixerParamType.DELAY),
                                            trigger_ctrl="spk2_delay_samples",
                                            command=lambda ctrl: f"{(ctrl.get_dsp_param_value(use_dsp_param_value=True) / sr) * 1000:.2f} ms"
                                        )],
                                        suppress_refresh=True)
        
        self.__mixer.create_channel(MixerChannelParams("SPK3", header_bg="#661f1f", body_bg="#883232"), [
                                        MixerSpinboxParams(min_value=0, max_value=max_samples, step=10, base_params=
                                            MixerControlParams(
                                                name="spk3_delay_samples", 
                                                pack_params={ "padx": padx },
                                                curve=MixerCurve.INT, 
                                                dsp_param=DspParamRef("speaker3_delay", "delay"),
                                                use_dsp_param_value=True,
                                                require_transaction=True,
                                                param_type=MixerParamType.DELAY)),
                                        MixerLabelParams(
                                            base_params=MixerControlParams(
                                                name="spk3_delay_ms",
                                                pack_params={ "padx": padx },
                                                dsp_param=DspParamRef("speaker3_delay", "delay"),
                                                use_dsp_param_value=True,
                                                update_dsp=False,
                                                param_type=MixerParamType.DELAY),
                                            trigger_ctrl="spk3_delay_samples",
                                            command=lambda ctrl: f"{(ctrl.get_dsp_param_value(use_dsp_param_value=True) / sr) * 1000:.2f} ms"
                                        )],
                                        suppress_refresh=True)

        self.__mixer.create_channel(MixerChannelParams("SPK4", header_bg="#661f1f", body_bg="#883232"), [
                                        MixerSpinboxParams(min_value=0, max_value=max_samples, step=10, base_params=
                                            MixerControlParams(
                                                name="spk4_delay_samples", 
                                                pack_params={ "padx": padx },
                                                curve=MixerCurve.INT, 
                                                dsp_param=DspParamRef("speaker4_delay", "delay"),
                                                use_dsp_param_value=True,
                                                require_transaction=True,
                                                param_type=MixerParamType.DELAY)),
                                        MixerLabelParams(
                                            base_params=MixerControlParams(
                                                name="spk4_delay_ms",
                                                pack_params={ "padx": padx },
                                                dsp_param=DspParamRef("speaker4_delay", "delay"),
                                                use_dsp_param_value=True,
                                                update_dsp=False,
                                                param_type=MixerParamType.DELAY),
                                            trigger_ctrl="spk4_delay_samples",
                                            command=lambda ctrl: f"{(ctrl.get_dsp_param_value(use_dsp_param_value=True) / sr) * 1000:.2f} ms"
                                        )],
                                        suppress_refresh=True)
        
        self.__mixer.create_channel(MixerChannelParams("MID", header_bg="#60430f", body_bg="#926617"), [
                                        MixerSpinboxParams(min_value=0, max_value=max_samples, step=10, base_params=
                                            MixerControlParams(
                                                name="mid_delay_samples", 
                                                pack_params={ "padx": padx },
                                                curve=MixerCurve.INT, 
                                                dsp_param=DspParamRef("spdif1_delay", "delay"),
                                                use_dsp_param_value=True,
                                                require_transaction=True,
                                                param_type=MixerParamType.DELAY)),
                                        MixerLabelParams(
                                            base_params=MixerControlParams(
                                                name="mid_delay_ms",
                                                pack_params={ "padx": padx },
                                                dsp_param=DspParamRef("spdif1_delay", "delay"),
                                                use_dsp_param_value=True,
                                                update_dsp=False,
                                                param_type=MixerParamType.DELAY),
                                            trigger_ctrl="mid_delay_samples",
                                            command=lambda ctrl: f"{(ctrl.get_dsp_param_value(use_dsp_param_value=True) / sr) * 1000:.2f} ms"
                                        )],
                                        suppress_refresh=True)
        
        self.__mixer.create_channel(MixerChannelParams("SUB", header_bg="#601792", body_bg="#7d1ebd"), [
                                        MixerSpinboxParams(min_value=0, max_value=max_samples, step=10, base_params=
                                            MixerControlParams(
                                                name="sub_delay_samples", 
                                                pack_params={ "padx": padx },
                                                curve=MixerCurve.INT, 
                                                dsp_param=DspParamRef("spdif2_delay", "delay"),
                                                use_dsp_param_value=True,
                                                require_transaction=True,
                                                param_type=MixerParamType.DELAY)),
                                        MixerLabelParams(
                                            base_params=MixerControlParams(
                                                name="sub_delay_ms",
                                                pack_params={ "padx": padx },
                                                dsp_param=DspParamRef("spdif2_delay", "delay"),
                                                use_dsp_param_value=True,
                                                update_dsp=False,
                                                param_type=MixerParamType.DELAY),
                                            trigger_ctrl="sub_delay_samples",
                                            command=lambda ctrl: f"{(ctrl.get_dsp_param_value(use_dsp_param_value=True) / sr) * 1000:.2f} ms"
                                        )],
                                        suppress_refresh=True)


        # self.__mixer.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        self.__mixer.refresh()
        
        # added = self.__mixer.add_bands(level_params, BandType.VOLUME)
        
        self.log.info("Successfully added volume channels to the equalizer.")
