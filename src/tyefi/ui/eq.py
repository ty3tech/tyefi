from tyefi.__init__ import *
from tyefi.ui.__init__ import *
from tyefi.ui.mixer import *
from tyefi.ui.main import *
from tkinter import Canvas
import ttkbootstrap as ttk
from tyefi.dsp.schema import *


# <ModuleParameter>
#     <Name>EQS300MultiS4B2_1</Name>
#     <Type>FixedPoint</Type>
#     <Address>547</Address>
#     <Value>0.994764089584351</Value>
#     <Size>4</Size>
#     <Data>0x00, 0xFE, 0xA8, 0xDC, </Data>
# </ModuleParameter>
# <ModuleParameter>
#     <Name>EQS300MultiS4B1_1</Name>
#     <Type>FixedPoint</Type>
#     <Address>548</Address>
#     <Value>-1.98952823877335</Value>
#     <Size>4</Size>
#     <Data>0xFE, 0x02, 0xAE, 0x47, </Data>
# </ModuleParameter>
# <ModuleParameter>
#     <Name>EQS300MultiS4B0_1</Name>
#     <Type>FixedPoint</Type>
#     <Address>549</Address>
#     <Value>0.994764089584351</Value>
#     <Size>4</Size>
#     <Data>0x00, 0xFE, 0xA8, 0xDC, </Data>
# </ModuleParameter>
# <ModuleParameter>
#     <Name>EQS300MultiS4A2_1</Name>
#     <Type>FixedPoint</Type>
#     <Address>550</Address>
#     <Value>-0.989582777023315</Value>
#     <Size>4</Size>
#     <Data>0xFF, 0x02, 0xAA, 0xB4, </Data>
# </ModuleParameter>
# <ModuleParameter>
#     <Name>EQS300MultiS4A1_1</Name>
#     <Type>FixedPoint</Type>
#     <Address>551</Address>
#     <Value>1.98947364091873</Value>
#     <Size>4</Size>
#     <Data>0x01, 0xFD, 0x4E, 0x25, </Data>
# </ModuleParameter>
# <ModuleParameter>
#     <Name>EQS300MultiS4B2_2</Name>
#     <Type>FixedPoint</Type>
#     <Address>552</Address>
#     <Value>0</Value>
#     <Size>4</Size>
#     <Data>0x00, 0x00, 0x00, 0x00, </Data>
# </ModuleParameter>
# <ModuleParameter>
#     <Name>EQS300MultiS4B1_2</Name>
#     <Type>FixedPoint</Type>
#     <Address>553</Address>
#     <Value>0</Value>
#     <Size>4</Size>
#     <Data>0x00, 0x00, 0x00, 0x00, </Data>
# </ModuleParameter>

class EqScene(TyefiScene):
    EQ_TARGET_MASTER_LEFT = "master_eq.master_eq_left"
    EQ_TARGET_MASTER_RIGHT = "master_eq.master_eq_right"
    EQ_TARGET_ROOM_COMP_LEFT = "room_compensation.room_comp_left"
    EQ_TARGET_ROOM_COMP_RIGHT = "room_compensation.room_comp_right"
    EQ_TARGET_SPEAKER12_EQ = "speaker_eq.speaker12_eq"
    EQ_TARGET_SPEAKER34_EQ = "speaker_eq.speaker34_eq"
    EQ_TARGET_SPDIF1_EQ = "spdif_eq.spdif1_eq"
    EQ_TARGET_SPDIF2_EQ = "spdif_eq.spdif2_eq"
    
    def __init__(self, root: TyefiUI, name: str, eq_target: str, *args, **kwargs):
        super().__init__(name, root, subscribed_events=[TyefiEvents.VOLUME_CHANGED, TyefiEvents.MUTE_CHANGED], *args, **kwargs)
        self.__mixer: Mixer = None
        
        dsp_mod = self.dspschema.find_module(eq_target)
        if dsp_mod is None:
            raise ValueError(f"Invalid EQ target: {eq_target}")
        
        self.__algo = dsp_mod.algos["ALG0"]

        
    def create_widgets(self):
        self.__mixer = Mixer(self)
        
        # <Description>Multi-Channel - Single Precision( 16 ) : Frequency`lock[ False ],Gain[ 0 ],Q[ 1 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 7 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 80 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 1 ],BandPassType[ 0 ],Type[ 2 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 3 ],Q[ 1.43 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 120 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 2 ],Q[ 2 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 4 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 200 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 2 ],Q[ 4.8 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 300 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 2 ],Q[ 0.5 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 2 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 150 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 1 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 2 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 100 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 500 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 2 ],ChebyshevType[ 0 ];</Description>
        
        # master_eq.master_eq_left
        # master_eq.master_eq_right
        # room_compensation.room_comp_left
        # room_compensation.room_comp_right
        # speaker_eq.speaker12_eq
        # speaker_eq.speaker34_eq
        # spdif_eq.spdif1_eq
        # spdif_eq.spdif2_eq
        
        for ch in self.__algo.channels:
            filter: DspFilterChannel = ch
            # if filter.filter_type == DspFilterType.GENERAL_HP_LP_BP_BS:
                # if filter.gen_type == DspGeneralFilterType.LOWPASS:
            self.__mixer.add_channel(ch.name, [
                    MixerKnobParams(f"{filter.name}_freq", meter_params=MeterParams(
                        bootstyle=ttk.SUCCESS, arcrange=(20, 20000), arcoffset=90, 
                        amounttotal=20000, stepsize=1, amount_used=filter.get_field_float("Frequency1"),
                        textright="Hz")
                    ), 
                    MixerSliderParams(f"{filter.name}_gain", unit="dB", scale_params=ScaleParams(
                        from_=-10, to=10, value=filter.get_field_float("Gain"))
                    ),
                    MixerKnobParams(f"{filter.name}_q", meter_params=MeterParams(
                        arcrange=(0.0, 10), stepsize=0.01, value=filter.get_field_float("Q"))
                    ),
                    # MixerControlParams(f"{filter.name}_active", MixerControlType.TOGGLE, value=filter.get_field_bool("Active1"))
                ]
            )
            
        
        
