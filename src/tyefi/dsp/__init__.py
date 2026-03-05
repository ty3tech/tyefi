from tyefi.__init__ import *
from ty3.linq import *



DEFAULT_SAMPLE_RATE = 48000


class DspAlgoType(Enum):
    UNKNOWN = "UNKNOWN"
    GROWABLE_DELAY = "Growable Delay"
    MULTI_CHANNEL_SINGLE_PRECISION = "Multi-Channel - Single Precision"
    MONO = "Mono"
    STEREO = "Stereo"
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
    SUPER_BASS = "Super Bass SWSlewG3"
    PHAT_STEREO = "Phat Stereo"
    SUB_HARMONICS = "SubHarmonics"
    
class DspAlgoName(Enum):
    SUPER_BASS = "SuperBassAlgStereoS3001"
    PHAT_STEREO = "PhatStereoAlgS3001"
    SUB_HARMONICS = "SubHarmonicAlg3001"

class DspMuxType(Enum):
    MONO = "Mono"
    STEREO = "Stereo"
    MULTI_CHANNEL = "MultiChannel"
    
class DspRegisterAccessType(Enum):
    READ = "Read"
    WRITE = "Write"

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

class DspFilterSubType(Enum):
    pass

class DspShelvingFilterType(DspFilterSubType):
    LOW_SHELF = 0
    HIGH_SHELF = 1
    
class DspGeneralFilterType(DspFilterSubType):
    LOWPASS = 0
    HIGHPASS = 1
    BANDPASS = 2
    BANDSTOP = 3
    
class DspButterworthBesselType(DspFilterSubType):
    BESSEL_LOW_PASS = 0,
    BESSEL_HIGH_PASS = 1,
    BUTTERWORTH_LOW_PASS = 2,
    BUTTERWORTH_HIGH_PASS = 3
    
class DspFirstOrderFilterType(DspFilterSubType):
    LOWPASS = 0,
    HIGHPASS = 1,
    ALLPASS = 2
    
class DspChebyshevType(DspFilterSubType):
    LOWPASS = 0,
    HIGHPASS = 1


class DspFilterType(Enum):
    UNKNOWN = -1
    PARAMETRIC = 0
    SHELVING = 1
    GENERAL = 2
    BUTTERWORTH_BESSEL = 3
    TONE_CONTROL = 4
    IIR_COEFFICIENT = 5
    FIRST_ORDER_FILTERS = 6
    ALL_PASS = 7
    PEAKING = 8
    NOTCH = 9
    CHEBYSHEV = 10
    VOLUME = 11
    
    __INVALID_OPTIONS = None
    __VALID_OPTIONS = None
    
    @staticmethod
    def get_valid_options():
        if DspFilterType.__INVALID_OPTIONS is None:
            DspFilterType.__INVALID_OPTIONS = list([
                    DspFilterType.UNKNOWN,
                    DspFilterType.TONE_CONTROL,
                    DspFilterType.IIR_COEFFICIENT,
                    DspFilterType.FIRST_ORDER_FILTERS,
                    DspFilterType.UNKNOWN,
                ])

        if DspFilterType.__VALID_OPTIONS is None:
            DspFilterType.__VALID_OPTIONS = list([ft for ft in DspFilterType if ft not in DspFilterType.__INVALID_OPTIONS])
        
        return DspFilterType.__VALID_OPTIONS
    
    @staticmethod
    def get_name(filter_type: "DspFilterType", general_type: DspGeneralFilterType | DspButterworthBesselType = None, shelf_type: DspShelvingFilterType = None):
        if filter_type == DspFilterType.UNKNOWN:
            return "Unknown"
        elif filter_type == DspFilterType.PARAMETRIC:
            return "Peaking"
        elif filter_type == DspFilterType.SHELVING:
            if shelf_type is None:
                raise ValueError("Shelf type must be provided for shelving filter type.")
            elif shelf_type == DspShelvingFilterType.LOW_SHELF:
                return "LowShelf"
            elif shelf_type == DspShelvingFilterType.HIGH_SHELF:
                return "HighShelf"
            else:
                raise ValueError(f"Unknown shelving type: {shelf_type}")
        elif filter_type == DspFilterType.GENERAL:
            if general_type is None:
                raise ValueError("General type must be provided for general filter type.")
            elif general_type == DspGeneralFilterType.LOWPASS:
                return "LowPass"
            elif general_type == DspGeneralFilterType.HIGHPASS:
                return "HighPass"
            elif general_type == DspGeneralFilterType.BANDPASS:
                return "BandPass"
            elif general_type == DspGeneralFilterType.BANDSTOP:
                return "BandStop"
            else:
                raise ValueError(f"Unknown general type: {general_type}")
        elif filter_type == DspFilterType.BUTTERWORTH_BESSEL:
            if general_type is None:
                raise ValueError("General type must be a LOWPASS or HIGHPASS for Butterworth/Bessel filter type.")
            elif general_type == DspButterworthBesselType.BESSEL_LOWPASS or general_type == DspButterworthBesselType.BUTTERWORTH_LOWPASS:
                return "LowPass"
            elif general_type == DspButterworthBesselType.BESSEL_HIGHPASS or general_type == DspButterworthBesselType.BUTTERWORTH_HIGHPASS:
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
        elif filter_type == DspFilterType.ALL_PASS:
            return "AllPass"
        elif filter_type == DspFilterType.NOTCH:
            return "Notch"
        elif filter_type == DspFilterType.VOLUME:
            return "Volume"
        elif filter_type == DspFilterType.IIR_COEFFICIENT:
            return "IIR"
        elif filter_type == DspFilterType.FIRST_ORDER_FILTERS:
            return "FirstOrder"
        elif filter_type == DspFilterType.TONE_CONTROL:
            return "Tone"
        elif filter_type.value > DspFilterType.UNKNOWN.value and filter_type.value <= DspFilterType.CHEBYSHEV.value:
            return "GenericBiquad"
        else:
            raise ValueError(f"Unknown or invalid filter type: {filter_type}")
