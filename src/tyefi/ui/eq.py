from tyefi.ui.__init__ import *
from tyefi.ui.mixer import *
from tyefi.ui.main import *
from tkinter import Canvas
import ttkbootstrap as ttk
from tyefi.dsp.schema import *


class EqScene(TyefiScene):
    EQ_TARGET_MASTER_LEFT = "master_eq.master_eq_left"
    EQ_TARGET_MASTER_RIGHT = "master_eq.master_eq_right"
    EQ_TARGET_ROOM_COMP_LEFT = "room_compensation.room_comp_left"
    EQ_TARGET_ROOM_COMP_RIGHT = "room_compensation.room_comp_right"
    EQ_TARGET_SPEAKER12_EQ = "speaker_eq.speaker12_eq"
    EQ_TARGET_SPEAKER34_EQ = "speaker_eq.speaker34_eq"
    EQ_TARGET_SPDIF1_EQ = "spdif_eq.spdif1_eq"
    EQ_TARGET_SPDIF2_EQ = "spdif_eq.spdif2_eq"
    
    def __init__(self, ui: TyefiUI, name: str, eq_target: str, parent_scene: "TyefiSceneContainer"=None, root=None, *args, **kwargs):
        super().__init__(name, ui, parent_scene=parent_scene, root=root, subscribed_events=[TyefiEvents.VOLUME_CHANGED, TyefiEvents.MUTE_CHANGED], *args, **kwargs)
        self.__mixer: Mixer = None
        
        dsp_mod = self.dspschema.find_module(eq_target)
        if dsp_mod is None:
            raise ValueError(f"Invalid EQ target: {eq_target}")
        
        self.__algo = dsp_mod.algos["ALG0"]

    def __on_filter_param_changed(self, *args):
        info(f"Filter parameters changed: {args}")
        source_ctrl: MixerControl = args[0]
        filter: DspFilterChannel = source_ctrl.channel.dsp_ch
        
        self.event_emit(TyefiEventArgs(TyefiEventClient.UI, TyefiEvents.DSP_PARAM_CHANGED, 
                                       sender=self, dsp_param=filter, source_ctrl=source_ctrl))
        # self.event_emit(TyefiEventArgs(TyefiEventClient.UI, TyefiEvents.DSP_PARAM_CHANGED, sender=self, value=value, param=param, source_ctrl=ctrl))
        return True

    def create_widgets(self):
        # self.__mixer = EqMixer(self, self.__algo.channels)
        self.__mixer = Mixer(self)
        
        # <Description>Multi-Channel - Single Precision( 16 ) : 
        # Frequency`lock[ False ],
        # Gain[ 0 ],
        # Q[ 1 ],
        # Boost1`max[ 10 ],
        # Boost1`min[ -10 ],
        # Boost1`res[ 20 ],
        # Boost1[ 7 ],
        # Boost2`max[ 10 ],
        # Boost2`min[ -10 ],
        # Boost2`res[ 20 ],
        # Boost2[ 0 ],
        # Boost3`max[ 10 ],
        # Boost3`min[ -10 ],
        # Boost3`res[ 20 ],
        # Boost3[ 0 ],
        # Frequency1[ 80 ],
        # Frequency2[ 1000 ],
        # FilterEnable[ True ],
        # PhaseShifted[ False ],
        # Slope`res[ 20 ],
        # Slope[ 1 ],
        # Ripple[ 0.1 ],
        # Active1[ True ],
        # Active2[ True ],
        # LowPass1[ True ],
        # LowPass2[ False ],
        # AllPass1[ False ],
        # AllPass2[ False ],
        # ClassicEE_Filtering[ False ],
        # ShelvingType[ 0 ],
        # GeneralType[ 1 ],
        # BandPassType[ 0 ],
        # Type[ 2 ],
        # ChebyshevType[ 0 ];
        # Frequency`lock[ False ],Gain[ 3 ],Q[ 1.43 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 120 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 2 ],Q[ 2 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 4 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 200 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 2 ],Q[ 4.8 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 300 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 2 ],Q[ 0.5 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 2 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 150 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 1 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 2 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 100 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 500 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 2 ],ChebyshevType[ 0 ];</Description>
        
        # master_eq.master_eq_left
        # master_eq.master_eq_right
        # room_compensation.room_comp_left
        # room_compensation.room_comp_right
        # speaker_eq.speaker12_eq
        # speaker_eq.speaker34_eq
        # spdif_eq.spdif1_eq
        # spdif_eq.spdif2_eq
        
        # return
        
        ich = 0
        
        for ch in self.__algo.channels:
            filter: DspFilterChannel = ch
            ch_name = filter.name
            enabled = filter.get_field_bool("FilterEnable")
            
            if not enabled:
                continue
            
            if filter.filter_type == DspFilterType.GENERAL_HP_LP_BP_BS:
                if filter.gen_type == DspGeneralFilterType.LOWPASS:
                    ch_name = "LPF"
                elif filter.gen_type == DspGeneralFilterType.HIGHPASS:
                    ch_name = "HPF"
                elif filter.gen_type == DspGeneralFilterType.BANDPASS:
                    ch_name = "BPF"
                elif filter.gen_type == DspGeneralFilterType.BANDSTOP:
                    ch_name = "BSF"
                else:
                    raise ValueError(f"Unsupported general filter type: {filter.gen_type}")
            elif filter.filter_type == DspFilterType.SHELVING:
                if filter.shelf_type == DspShelvingFilterType.HIGH_SHELF:
                    ch_name = "Hi-Shelf"
                elif filter.shelf_type == DspShelvingFilterType.LOW_SHELF:
                    ch_name = "Lo-Shelf"
                else:
                    raise ValueError(f"Unsupported shelving filter type: {filter.shelf_type}")
            elif filter.filter_type == DspFilterType.PARAMETRIC:
                ch_name = "P-EQ"
            elif filter.filter_type == DspFilterType.PEAKING:
                ch_name = "P-EQ"
            elif filter.filter_type == DspFilterType.NOTCH:
                ch_name = "Notch"
            elif filter.filter_type == DspFilterType.ALL_PASS:
                ch_name = f"APF"
            elif filter.filter_type == DspFilterType.TONE_CONTROL:
                ch_name = "Tone"
            else:
                raise ValueError(f"Unsupported filter type: {filter.filter_type}")

            self.__mixer.create_channel(MixerChannelParams(f"{ch_name}_{ich}", dsp_ch=filter), [
                MixerKnobParams(
                    base_params = MixerControlParams(
                        name=f"freq",
                        size=150,
                        value=filter.get_field_float("Frequency1", 500.0),
                        on_change=self.__on_filter_param_changed,
                        unit=MixerUnit.FREQUENCY
                    ),
                    meter_params=MeterParams(
                        bootstyle=ttk.SUCCESS, 
                        arcoffset=90,
                        amounttotal=20000,
                        stepsize=1, 
                        amountused=filter.get_field_float("Frequency1", 500.0),
                        textright="Hz"
                    )
                ), 
                MixerSliderParams(
                    base_params = MixerControlParams(
                        name=f"gain", 
                        unit=MixerUnit.DB,
                        size=150,
                        value=filter.get_field_float("Gain", 0.0),
                        on_change=self.__on_filter_param_changed
                    ),
                    scale_params=ScaleParams(
                        from_=-10, to=10, value=filter.get_field_float("Gain")
                    ),
                ),
                MixerKnobParams(
                    base_params=MixerControlParams(
                        name=f"Q",
                        unit=MixerUnit.NONE,
                        value=filter.get_field_float("Q", 1.75),
                        on_change=self.__on_filter_param_changed
                    ), 
                    meter_params=MeterParams(
                        stepsize=0.01, 
                        amounttotal=10.0,
                        amountused=filter.get_field_float("Q"),
                        amountformat="{:.2f}"
                    )
                ),
                # MixerControlParams(f"{filter.name}_active", MixerControlType.TOGGLE, value=filter.get_field_bool("Active1"))
            ])
            
            ich += 1
            
        
        
