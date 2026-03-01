from tyefi.ui.__init__ import *
from tyefi.ui.mixer import *
from tyefi.ui.main import *
from tkinter import Canvas
import ttkbootstrap as ttk
from tyefi.dsp.schema import *


class EqScene(TyefiScene):
    EQ_TARGET_MASTER = "master_eq.master_eq"
    EQ_TARGET_ROOM_COMP = "room_compensation.room_comp"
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
            filter_ch: DspFilterChannel = ch
            filter = filter_ch.filter
            ch_name = filter_ch.name
            
            if not filter_ch.is_enabled and self.ui.settings.hide_disabled_eq:
                is_visible = False
            else:
                is_visible = True
            
            # self.ui.dsp_profile.update_dsp_param(filter_ch)
            
            ctrl_params = []
            
            if filter_ch.filter_type == DspFilterType.GENERAL_HP_LP_BP_BS:
                if filter_ch.gen_type == DspGeneralFilterType.LOWPASS:
                    ch_name = "LPF"
                elif filter_ch.gen_type == DspGeneralFilterType.HIGHPASS:
                    ch_name = "HPF"
                elif filter_ch.gen_type == DspGeneralFilterType.BANDPASS:
                    ch_name = "BPF"
                elif filter_ch.gen_type == DspGeneralFilterType.BANDSTOP:
                    ch_name = "BSF"
                else:
                    raise ValueError(f"Unsupported general filter type: {filter_ch.gen_type}")
            elif filter_ch.filter_type == DspFilterType.SHELVING:
                if filter_ch.shelf_type == DspShelvingFilterType.HIGH_SHELF:
                    ch_name = "Hi-Shelf"
                elif filter_ch.shelf_type == DspShelvingFilterType.LOW_SHELF:
                    ch_name = "Lo-Shelf"
                else:
                    raise ValueError(f"Unsupported shelving filter type: {filter_ch.shelf_type}")
            elif filter_ch.filter_type == DspFilterType.PARAMETRIC:
                ch_name = "P-EQ"
            elif filter_ch.filter_type == DspFilterType.PEAKING:
                ch_name = "P-EQ"
            elif filter_ch.filter_type == DspFilterType.NOTCH:
                ch_name = "Notch"
            elif filter_ch.filter_type == DspFilterType.ALL_PASS:
                ch_name = f"APF"
            elif filter_ch.filter_type == DspFilterType.TONE_CONTROL:
                ch_name = "Tone"
            else:
                raise ValueError(f"Unsupported filter type: {filter_ch.filter_type}")

            ctrl_params.append(MixerKnobParams(
                base_params = MixerControlParams(
                    name=f"Frequency",
                    size=150, 
                    dsp_param=filter_ch.get_field("Frequency1"),
                    value=filter_ch.get_field_float("Frequency1", 500.0),
                    unit=MixerUnit.FREQUENCY,
                    show_field_label=False,
                    is_visible=lambda ctrl: ctrl.channel.filter.has_field(FilterFields.F1)
                ),
                meter_params=MeterParams(
                    bootstyle=ttk.SUCCESS, 
                    arcoffset=90,
                    # amountmin=20,
                    amounttotal=20000,
                    stepsize=1, 
                    amountused=filter_ch.get_field_float("Frequency1", 500.0),
                    textright="Hz"
                )
            ))
            ctrl_params.append(MixerSpinboxParams(
                min_value=-10, 
                max_value=10, 
                step=1.0,
                base_params = MixerControlParams(
                    name=f"Gain", 
                    unit=MixerUnit.DB,
                    dsp_param=filter_ch.get_field("Gain"),
                    value=filter_ch.get_field_float("Gain", 0.0),
                    is_visible=lambda ctrl: ctrl.channel.filter.has_field(FilterFields.GAIN)
                ),
            ))
            ctrl_params.append(MixerSpinboxParams(
                min_value=-10, 
                max_value=10, 
                step=1.0,
                base_params = MixerControlParams(
                    name=f"Boost", 
                    unit=MixerUnit.DB,
                    dsp_param=filter_ch.get_field("Boost1"),
                    value=filter_ch.get_field_float("Boost1", 0.0),
                    is_visible=lambda ctrl: ctrl.channel.filter.has_field(FilterFields.DB)
                ),
            ))
            ctrl_params.append(MixerKnobParams(
                base_params=MixerControlParams(
                    name=f"Slope",
                    unit=MixerUnit.NONE,
                    dsp_param=filter_ch.get_field("Slope"),
                    value=filter_ch.get_field_float("Slope", 1.0),
                    show_field_label=False,
                    is_visible=lambda ctrl: ctrl.channel.filter.has_field(FilterFields.SLOPE)
                ), 
                meter_params=MeterParams(
                    stepsize=0.01, 
                    amounttotal=2.0,
                    amountused=filter_ch.get_field_float("Slope"),
                    amountformat="{:.2f}"
                )
            ))
            ctrl_params.append(MixerKnobParams(
                base_params=MixerControlParams(
                    name=f"Q",
                    unit=MixerUnit.NONE,
                    dsp_param=filter_ch.get_field("Q"),
                    value=filter_ch.get_field_float("Q", 1.75),
                    show_field_label=False,
                    is_visible=lambda ctrl: ctrl.channel.filter.has_field(FilterFields.Q)
                ), 
                meter_params=MeterParams(
                    stepsize=0.01, 
                    amounttotal=10.0,
                    amountused=filter_ch.get_field_float("Q"),
                    amountformat="{:.2f}"
                )
            ))
            ctrl_params.append(MixerToggleParams(
                base_params = MixerControlParams(
                    name="Enabled",
                    dsp_param=filter_ch.get_field("FilterEnable"),
                    value=filter_ch.get_field_bool("FilterEnable"),
                    pack_params={"pady": 10},
                    sync_dsp_param=True,
                    refresh_channel=True
                )
            ))
            
            self.__mixer.create_channel(
                EqMixerChannelParams(
                    f"{ch_name}-{ich}", 
                    filter_ch,
                    base_params=MixerChannelParams(
                        is_visible=lambda ch: ch.filter_ch.is_enabled or ch.mixer.ui.settings.hide_disabled_eq == False) 
                    ), 
                ctrl_params,
                suppress_refresh=True)
            ich += 1
            
        self.__mixer.create_channel(
            MixerChannelParams(
                name="add_channel",
            ),
            [MixerButtonParams(
                base_params=MixerControlParams(
                    name="Add Filter",
                    pack_params={"pady": 20, "padx": 20, "fill": "x"},
                ),
                command=self.on_add_filter_clicked,
            )],
            suppress_refresh=True
        )

        self.__mixer.resize()
        self.__mixer.refresh()
        
    def on_add_filter_clicked(self, ctrl):
        # enable the first available filter channel that isn't already enabled
        for ch in self.__algo.channels:
            if not ch.is_enabled:
                self.dsprest.begin_transaction(mute_during=True)
                    
                self.log.info(f"Enabling EQ channel: {ch.name}")
                filter_ch: DspFilterChannel = ch
                filter_ch.set_param(DspFilterChannelField.FILTER_ENABLE, True)
                result = self.dsprest.set_filter_enabled(filter_ch, True)
                
                if not self.ui.handle_dsp_api_result(result, success_message=f"Enabled EQ channel: {ch.name}", failure_message=f"Failed to enable EQ channel: {ch.name}"):
                    self.log.warn(f"EqScene: on_add_filter_clicked: Failed to enable filter channel: {ch.name}")
                
                result = self.dsprest.commit_transaction()
                self.ui.handle_dsp_api_result(result, success_message=f"Committed transaction: {ch.name}", failure_message=f"Failed to commit transaction: {ch.name}")
            
                self.__mixer.resize()
                self.__mixer.refresh()
                self.update_idletasks()
                return
        
        # if all channels are enabled, show a message
        self.ui.show_message(message="All available filter channels are already enabled.", 
                            title="EQ Maxed", type=TyefiMessageType.INFO, detail_message="so sorry!")
