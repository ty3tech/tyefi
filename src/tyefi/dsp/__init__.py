from tyefi.__init__ import *
from ty3.linq import *


class DspAlgoType(Enum):
    UNKNOWN = "UNKNOWN"
    GROWABLE_DELAY = "Growable Delay"
    MULTI_CHANNEL_SINGLE_PRECISION = "Multi-Channel - Single Precision"
    MONO = "Mono"
    INVERT = "Invert"
    SIGNAL_MIXER_C = "Signal MixerC"
    DC_INPUT = "DC-Input"
    DC_BLOCKING = "DC Blocking"
    ZERO_COMPARE = "ZeroCompare"
    ON_OFF_32_0_OUTPUT = "OnOff 32_0 Output"
    ON_OFF_8_24_OUTPUT = "OnOff 8_24 Output"
    L_BUFFER = "LBuffer"
    REGISTER_WRITE = "Register Write"
    REGISTER_READ = "Register Read"
    SIGNAL_DETECTION_ALGORITHM = "Signal Detection Algorihm"
    GAIN_HW_SLEW = "Gain (HW slew)"
    LOGIC_BIT = "LOGICbit"
    BIT_SHIFT = "BitShift"
    ROTARY_VOL = "RotaryVol"
    CHIME_FREQ_GAIN = "Chime Freq - Gain"
    SIN_TONE_INITIAL_PHASE = "Sin Tone with Initial Phase"
    SW_INTERFACE_INPUT = "SW Interface Input"
    DATA_REGISTER_READBACK = "Data/Register Readback"

    
class DspParamType(Enum):
    FIXED_POINT = "FixedPoint"
    HEX_ARRAY = "HexArray"


class DspSlewType(Enum):
    UNKNOWN = "Unknown"
    EXPONENTIAL1 = "Exponential1"
    EXPONENTIAL2 = "Exponential2"


class DspSlewMode(Enum):
    UNKNOWN = -1
    HARDWARE = 0
    SOFTWARE = 1

    
class DspShelvingFilterType(Enum):
    LOW_SHELF = 0
    HIGH_SHELF = 1
    
    
class DspGeneralFilterType(Enum):
    LOWPASS = 0
    HIGHPASS = 1
    BANDPASS = 2
    BANDSTOP = 3


class DspFilterType(Enum):
    UNKNOWN = -1
    PARAMETRIC = 0
    SHELVING = 1
    GENERAL_HP_LP_BP_BS = 2
    BUTTERWORTH_BESSEL = 3
    TONE_CONTROL = 4
    IIR_COEFFICIENT = 5
    FIRST_ORDER_FILTERS = 6
    ALL_PASS = 7
    PEAKING = 8
    NOTCH = 9
    CHEBYSHEV = 10
    VOLUME = 11
    
    @staticmethod
    def get_name(filter_type: "DspFilterType", general_type: DspGeneralFilterType = None, shelf_type: DspShelvingFilterType = None):
        if filter_type == DspFilterType.UNKNOWN:
            return "Unknown"
        elif filter_type == DspFilterType.PARAMETRIC:
            return "PeakingEq"
        elif filter_type == DspFilterType.SHELVING:
            if shelf_type is None:
                raise ValueError("Shelf type must be provided for shelving filter type.")
            elif shelf_type == DspShelvingFilterType.LOW_SHELF:
                return "LowShelf"
            elif shelf_type == DspShelvingFilterType.HIGH_SHELF:
                return "HighShelf"
            else:
                raise ValueError(f"Unknown shelving type: {shelf_type}")
        elif filter_type == DspFilterType.GENERAL_HP_LP_BP_BS:
            if general_type is None:
                raise ValueError("General type must be provided for general filter type.")
            elif general_type == DspGeneralFilterType.LOWPASS:
                return "LowPass"
            elif general_type == DspGeneralFilterType.HIGHPASS:
                return "HighPass"
            elif general_type == DspGeneralFilterType.BANDPASS:
                return "GenericBiquad"
            elif general_type == DspGeneralFilterType.BANDSTOP:
                return "GenericBiquad"
            else:
                raise ValueError(f"Unknown general type: {general_type}")
        elif filter_type == DspFilterType.BUTTERWORTH_BESSEL:
            if general_type is None or general_type == DspGeneralFilterType.BANDPASS or general_type == DspGeneralFilterType.BANDSTOP:
                raise ValueError("General type must be a LOWPASS or HIGHPASS for Butterworth/Bessel filter type.")
            elif general_type == DspGeneralFilterType.LOWPASS:
                return "LowPass"
            elif general_type == DspGeneralFilterType.HIGHPASS:
                return "HighPass"
            else:
                raise ValueError(f"Unknown general type: {general_type}")
        elif filter_type == DspFilterType.CHEBYSHEV:
            if general_type is None or general_type == DspGeneralFilterType.BANDPASS or general_type == DspGeneralFilterType.BANDSTOP:
                raise ValueError("General type must be a LOWPASS or HIGHPASS for Chebyshev filter type.")
            elif general_type == DspGeneralFilterType.LOWPASS:
                return "LowPass"
            elif general_type == DspGeneralFilterType.HIGHPASS:
                return "HighPass"
            else:
                raise ValueError(f"Unknown general type: {general_type}")
        elif filter_type == DspFilterType.VOLUME:
            return "Volume"
        elif filter_type.value > DspFilterType.UNKNOWN and filter_type.value <= DspFilterType.CHEBYSHEV:
            return "GenericBiquad"
        else:
            raise ValueError(f"Unknown or invalid filter type: {filter_type}")
