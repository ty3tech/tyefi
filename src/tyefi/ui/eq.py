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
        
        self.__algo = dsp_mod.algo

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
            
            ctrl_params = []
            
            ctrl_params.append(MixerKnobParams(
                min_value=20,
                max_value=20000,
                base_params = MixerControlParams(
                    name=f"Frequency",
                    size=150,
                    dsp_param=filter_ch.get_field("Frequency1"),
                    value=filter_ch.get_field_float("Frequency1", 500.0),
                    unit=MixerUnit.FREQUENCY,
                    show_field_label=False,
                    sync_dsp_param=True,
                    is_visible=lambda ctrl: ctrl.parent.filter_ch.has_filter_field(DspFilterChannelField.FREQUENCY1)
                ),
                meter_params=MeterParams(
                    bootstyle=ttk.SUCCESS, 
                    arcoffset=90,
                    stepsize=1, 
                    subtext="Frequency",
                    subtextfont=("Helvetica", 10),
                    subtextstyle="info",
                    curve=MeterCurve.LOGARITHMIC,
                )
            ))
            ctrl_params.append(MixerSpinboxParams(
                min_value=-15, 
                max_value=15, 
                step=1.0,
                base_params = MixerControlParams(
                    name=f"Gain", 
                    unit=MixerUnit.DB,
                    dsp_param=filter_ch.get_field("Gain"),
                    value=filter_ch.get_field_float("Gain", 0.0),
                    sync_dsp_param=True,
                    is_visible=lambda ctrl: ctrl.parent.filter_ch.has_filter_field(DspFilterChannelField.GAIN)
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
                    sync_dsp_param=True,
                    is_visible=lambda ctrl: ctrl.parent.filter_ch.has_filter_field(DspFilterChannelField.BOOST1)
                ),
            ))
            ctrl_params.append(MixerKnobParams(
                base_params=MixerControlParams(
                    name=f"Slope",
                    size=150,
                    unit=MixerUnit.NONE,
                    dsp_param=filter_ch.get_field("Slope"),
                    value=filter_ch.get_field_float("Slope", 1.0),
                    show_field_label=False,
                    sync_dsp_param=True,
                    is_visible=lambda ctrl: ctrl.parent.filter_ch.has_filter_field(DspFilterChannelField.SLOPE)
                ), 
                meter_params=MeterParams(
                    arcoffset=90,
                    stepsize=0.01, 
                    amounttotal=2.0,
                    amountused=filter_ch.get_field_float("Slope"),
                    amountformat="{:.2f}",
                    subtext="Slope",
                    subtextfont=("Helvetica", 10),
                    subtextstyle="info"
                )
            ))
            ctrl_params.append(MixerKnobParams(
                base_params=MixerControlParams(
                    name=f"Ripple",
                    size=150,
                    unit=MixerUnit.NONE,
                    dsp_param=filter_ch.get_field("Ripple"),
                    value=filter_ch.get_field_float("Ripple", 0.1),
                    show_field_label=False,
                    sync_dsp_param=True,
                    is_visible=lambda ctrl: ctrl.parent.filter_ch.has_filter_field(DspFilterChannelField.RIPPLE)
                ), 
                meter_params=MeterParams(
                    arcoffset=90,
                    stepsize=0.01, 
                    amounttotal=10.0,
                    amountused=filter_ch.get_field_float("Ripple"),
                    amountformat="{:.2f}",
                    subtext="Ripple",
                    subtextfont=("Helvetica", 10),
                    subtextstyle="info"
                )
            ))
            ctrl_params.append(MixerKnobParams(
                base_params=MixerControlParams(
                    name=f"Q",
                    size=150,
                    unit=MixerUnit.NONE,
                    dsp_param=filter_ch.get_field("Q"),
                    value=filter_ch.get_field_float("Q", 1.41),
                    show_field_label=False,
                    sync_dsp_param=True,
                    is_visible=lambda ctrl: ctrl.parent.filter_ch.has_filter_field(DspFilterChannelField.Q)
                ), 
                meter_params=MeterParams(
                    arcoffset=90,
                    stepsize=0.01, 
                    # TODO: make this dynamic based on filter type
                    # when it is a normal Q it is generally 0-14
                    # when it is bandwidth (octaves) it is generally 0-10
                    amounttotal=14.0,
                    amountused=filter_ch.get_field_float("Q"),
                    amountformat="{:.2f}",
                    textright="",
                    subtext="Q",
                    subtextfont=("Helvetica", 10),
                    subtextstyle="info"
                )
            ))
            ctrl_params.append(MixerToggleParams(
                cb_params = CheckbuttonParams(
                    bootstyle="danger-outline-toolbutton"
                ),
                base_params = MixerControlParams(
                    name="Remove Filter",
                    dsp_param=filter_ch.get_field("FilterEnable"),
                    value=filter_ch.get_field_bool("FilterEnable"),
                    pack_params={"pady": 10},
                    sync_dsp_param=True,
                    refresh_channel=True
                )
            ))
            
            self.__mixer.create_channel(
                EqMixerChannelParams(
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
        self.__mixer.refresh(force=True)
        
    def on_add_filter_clicked(self, ctrl):
        # enable the first available filter channel that isn't already enabled
        # TODO: reset channel to a default state when enabling it, otherwise it might be in a weird state from before that could cause issues when applying the profile to the DSP
        ich = 0
        for ch in self.__algo.channels:
            if not ch.is_enabled:
                mixer_ch = self.__mixer.channels[ich]
                mixer_ch.suppress_changes = True
                transaction = self.dsprest.begin_transaction(mute_during=True)

                try:
                    self.log.info(f"Enabling EQ channel: {ch.name}")
                    filter_ch: DspFilterChannel = ch
                    filter_ch.set_param(DspFilterChannelField.FILTER_ENABLE, True)
                    result = self.dsprest.set_filter_enabled(filter_ch, True)
                    
                    if not self.ui.handle_dsp_api_result(result, success_msg=f"Enabled EQ channel: {ch.name}", failure_msg=f"Failed to enable EQ channel: {ch.name}"):
                        self.log.warn(f"EqScene: on_add_filter_clicked: Failed to enable filter channel: {ch.name}")
                    
                    result = self.dsprest.commit_transaction()
                    self.ui.handle_dsp_api_result(result, success_msg=f"Committed transaction: {ch.name}", failure_msg=f"Failed to commit transaction: {ch.name}")
                    self.__mixer.resize()
                    self.__mixer.refresh(force=True)
                except Exception as ex:
                    self.log.error(f"EqScene: on_add_filter_clicked: Exception while enabling filter channel: {ch.name}: {ex}")

                    if transaction is not None:
                        result = self.dsprest.rollback_transaction()
                        self.ui.handle_dsp_api_result(result, success_msg=f"Rolled back transaction: {ch.name}", failure_msg=f"Failed to roll back transaction: {ch.name}")
                finally:
                    mixer_ch.suppress_changes = False
                return
            
            ich += 1
        
        # if all channels are enabled, show a message
        self.ui.show_message(message="All available filter channels are already enabled.", 
                            title="EQ Maxed", type=TyefiMessageType.INFO, detail_message="so sorry!")
