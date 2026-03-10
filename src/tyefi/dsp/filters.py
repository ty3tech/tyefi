import json
import math
from termios import B0
import numpy as np
import cmath

from .biquad import Biquad
from tyefi.dsp.__init__ import *


class FilterFields(Enum):
    FS = "fs"
    TYPE = "type"
    SUBTYPE = "subtype"
    BIQUAD = "biquad"
    FREQ1 = "freq1"
    FREQ2 = "freq2"
    BOOST = "boost"
    GAIN_DB = "gain_db"
    Q = "q"
    SLOPE = "slope"
    ENABLED = "is_enabled"
    BYPASSED = "is_bypassed"
    B0 = "b0"
    B1 = "b1"
    B2 = "b2"
    A0 = "a0"
    A1 = "a1"
    A2 = "a2"
    
class FilterType(Enum):
    PEAKING_EQ = "PeakingEq"
    PARAMETRIC_EQ = "ParametricEq"
    BAND_PASS = "BandPass"
    BAND_STOP = "BandStop"
    NOTCH = "Notch"
    ALL_PASS = "AllPass"
    LOW_PASS = "LowPass"
    HIGH_PASS = "HighPass"
    LOW_SHELF = "LowShelf"
    HIGH_SHELF = "HighShelf"
    VOLUME = "Volume"
    GENERIC_BIQUAD = "GenericBiquad"
    
class FilterSubtype(Enum):
    LOW_PASS = "LowPass"
    HIGH_PASS = "HighPass"
    BAND_PASS = "BandPass"
    BAND_STOP = "BandStop"
    HIGH_SHELF = "HighShelf"
    LOW_SHELF = "LowShelf"

class Filter:
    def __init__(self, fs: int = None, is_enabled=True, is_bypassed=False, biquad: Biquad = None, **kwargs):
        self.params = kwargs
        self.__fs = fs if fs is not None else DEFAULT_SAMPLE_RATE
        self.__type = kwargs.get('type', None)
        self.params[FilterFields.ENABLED.value] = is_enabled
        self.params[FilterFields.BYPASSED.value] = is_bypassed
        self._biquad: Biquad = None
        if biquad is not None:
            if self.biquad != biquad:
                warn(f"Filter: biquad provided in constructor does not match biquad calculated from parameters. Using provided biquad. Provided: {biquad}, Calculated: {self.biquad}")
                self._biquad = biquad

    def toJSON(self):
        return json.dumps(self.params)
    
    def clone(self, copy_params=True):
        """create a clone of this filter, optionally deep-cloning parameters"""
        # should be implemented by subclasses
        return Filter.fromJSON(self.toJSON())
    
    def copy(self):
        """create a copy of this filter without copying parameters"""
        return self.clone(copy_params=False)
    
    def _clean_params(self):
        clean = self.params.copy()
        for key in self.filter_fields:
            if key.value in clean:
                del clean[key.value]
        return clean
    
    def to_dict(self, copy_params=False, copy_biquad=False):
        result = self.params.copy() if copy_params else {}

        for key in self.filter_fields:
            if key == FilterFields.BIQUAD:
                if copy_biquad:
                    result[FilterFields.BIQUAD.value] = self.biquad.coefficients_dict()
            else:
                result[key.value] = getattr(self, key.value, None)
        return result

    def from_dict(self, data: dict, invalidate_biquad: bool = True):
        for key in self.filter_fields:
            if key.value in data:
                setattr(self, key.value, data[key.value])
        if invalidate_biquad:
            self._biquad = None  # Invalidate biquad to force recalculation

    @property
    def fs(self):
        return self.__fs
    @fs.setter
    def fs(self, value: int):
        self.__fs = value
        self.params[FilterFields.FS.value] = value
        self._biquad = None  # Invalidate biquad to force recalculation
    
    @property
    def biquad(self):
        if not self.is_enabled:
            return Biquad.mute()
        else:
            if self._biquad is None:
                self.biquadCoefficients(self.fs)
        return self._biquad
    @biquad.setter
    def biquad(self, value: Biquad | dict):
        if isinstance(value, Biquad):
            self._biquad = value
        elif isinstance(value, dict):
            self._biquad = Biquad.from_dict(value)
        else:
            raise ValueError("biquad must be a Biquad object or a dict")
        self.params[FilterFields.BIQUAD.value] = self._biquad.coefficients_dict()

    @property
    def type(self):
        return self.__type
    @type.setter
    def type(self, value: str):
        self.__type = value
        self.params[FilterFields.TYPE.value] = value
    
    @property
    def is_enabled(self) -> bool:
        """ENABLED determines whether the filter is visible and configurable within
        the UI. It does not directly determine the DSP state of it, however when a 
        filter is disabled from the UI it will automatically be bypassed on the 
        DSP as well to prevent invisible filters from affecting the output."""
        return self.params.get(FilterFields.ENABLED.value, True)
    @is_enabled.setter
    def is_enabled(self, value: bool):
        self.params[FilterFields.ENABLED.value] = value

    @property
    def is_bypassed(self) -> bool:
        """BYPASSED determines whether the filter is applied within the dsp, it does
        not affect the visibility of it within the UI."""
        return self.params.get(FilterFields.BYPASSED.value, False)
    @is_bypassed.setter
    def is_bypassed(self, value: bool):
        self.params[FilterFields.BYPASSED.value] = value
    
    @property
    def gain_db(self):
        return self.params.get(FilterFields.GAIN_DB.value, 0)
    @gain_db.setter
    def gain_db(self, value: float):
        self.params[FilterFields.GAIN_DB.value] = value
        self._biquad = None  # Invalidate biquad to force recalculation
    
    @property
    def filter_fields(self) -> list[FilterFields]:
        return [FilterFields.FS, FilterFields.TYPE, FilterFields.BIQUAD, FilterFields.GAIN_DB, FilterFields.ENABLED] + self._filter_fields

    @property
    def _filter_fields(self) -> list[FilterFields]:
        return []
    
    def has_field(self, field: FilterFields | str) -> bool:
        if isinstance(field, str):
            try:
                field = FilterFields(field)
            except ValueError:
                return False
            
        return field in self.filter_fields
    
    def update_field(self, field: FilterFields | str, value):
        if isinstance(field, str):
            try:
                field = FilterFields(field)
            except ValueError:
                error(f"Invalid filter field: {field}")
                return False
        
        if self.has_field(field):
            setattr(self, field.value, value)
            self.params[field.value] = value
            self._biquad = None  # Invalidate biquad to force recalculation
            return True
        else:
            error(f"Filter does not have field: {field}")
            
        return False
    
    def get_field(self, field: FilterFields | str, default=None):
        if isinstance(field, str):
            try:
                field = FilterFields(field)
            except ValueError:
                error(f"Invalid filter field: {field}")
                return default
            
        if self.has_field(field):
            return getattr(self, field.value, default)
        else:
            error(f"Filter does not have field: {field}")
            return default
    
    def __eq__(self, other):
        if not isinstance(other, Filter):
            return False
        
        if type(self) != type(other):
            return False
        
        if self.fs != other.fs:
            return False
        
        if self.type != other.type:
            return False
        
        if self.is_enabled != other.is_enabled:
            return False
        
        if self.biquad != other.biquad:
            return False
        
        for field in self.filter_fields:
            if getattr(self, field.value, None) != getattr(other, field.value, None):
                return False
        
        return True

    @staticmethod
    def normalize_biquad(b0, b1, b2, a0, a1, a2):
        """
        Normalize biquad coefficients by dividing all coefficients by a0
        to ensure a0 equals 1.0
        
        Args:
            b0, b1, b2: Numerator coefficients
            a0, a1, a2: Denominator coefficients
            
        Returns:
            Tuple of normalized coefficients (b0, b1, b2, 1.0, a1', a2')
        """
        # Return early if a0 is already 1 or close to it
        if abs(a0 - 1.0) < 1e-10:
            return (b0, b1, b2, a0, a1, a2)
            
        # Prevent division by zero
        if abs(a0) < 1e-10:
            raise ValueError("Cannot normalize biquad: a0 is too close to zero")
            
        # Normalize coefficients by dividing by a0
        return (b0/a0, b1/a0, b2/a0, 1.0, a1/a0, a2/a0)

    def biquadCoefficients(self, fs):
        """
        Return biquad coefficients for the filter.
        Subclasses should implement this, but default implementation
        uses the internal Biquad object if available.
        """
        if self._biquad is not None:
            coeffs = self._biquad.coefficients_b_a(a0=True)
            return coeffs
        raise NotImplementedError("Subclasses must implement this method")

    def frequencyResponse(self, freq, fs):
        """
        Calculate the complex frequency response of the filter at a specific frequency
        
        Args:
            f: Frequency in Hz
            fs: Sample rate in Hz
            
        Returns:
            Complex number representing the filter response at frequency f
        """
        # Get biquad coefficients for the filter
        try:
            coeffs = self.biquadCoefficients(fs)
            if not coeffs:
                return complex(1, 0)  # Neutral response if no coefficients
                
            # Extract coefficients: [b0, b1, b2, a0, a1, a2]
            b0, b1, b2, a0, a1, a2 = coeffs
            
            # Use normalized coefficients for calculation
            b0, b1, b2, a0, a1, a2 = Filter.normalize_biquad(b0, b1, b2, a0, a1, a2)
            
            # Calculate z = e^(j*omega*T)
            omega = 2 * math.pi * freq / fs
            z = cmath.rect(1, -omega)  # z^-1
            z2 = z * z  # z^-2
            
            # Calculate H(z) = (b0 + b1*z^-1 + b2*z^-2) / (1 + a1*z^-1 + a2*z^-2)
            # Since a0 = 1 after normalization, we can simplify the calculation
            numerator = b0 + b1 * z + b2 * z2
            denominator = 1 + a1 * z + a2 * z2
            
            return numerator / denominator
            
        except NotImplementedError:
            # Default to neutral response if not implemented
            return complex(1, 0)

    def frequencyResponseDb(self, freq, fs):
        """
        Calculate the frequency response in decibels at a specific frequency
        
        Args:
            f: Frequency in Hz
            fs: Sample rate in Hz
            
        Returns:
            Amplitude response in decibels
        """
        response = self.frequencyResponse(freq, fs)
        magnitude = abs(response)
        
        # Convert to decibels, handling edge case
        if magnitude > 0:
            return 20 * math.log10(magnitude)
        else:
            return -120  # Very small value in dB for zero magnitude
    
    @staticmethod
    def getFrequencyResponse(fs, filters, frequencies=None):
        """
        Calculate the combined frequency response of a chain of filters
        
        Args:
            fs: Sample rate in Hz
            filters: List of Filter objects
            frequencies: List of frequencies in Hz (optional)
                        If not provided, uses logarithmic scale from 20Hz to 20kHz
                        
        Returns:
            Dictionary with 'frequencies' and 'response' keys
        """
        # Generate default frequencies if not provided
        if frequencies is None:
            frequencies = Filter.logspace_frequencies(20, 20000, 8)
        
        # Initialize the response array with zeros (0 dB is neutral)
        response = np.zeros(len(frequencies))
        
        # Calculate the combined response at each frequency
        for filter_obj in filters:
            for i, freq in enumerate(frequencies):
                response[i] += filter_obj.frequencyResponseDb(freq, fs)
        
        return {
            'frequencies': frequencies,
            'response': response.tolist()
        }
    
    @staticmethod
    def logspace_frequencies(fmin, fmax, points_per_octave):
        """
        Generate logarithmically spaced frequencies
        
        Args:
            fmin: Minimum frequency in Hz
            fmax: Maximum frequency in Hz
            points_per_octave: Number of points per octave
            
        Returns:
            List of frequencies in Hz
        """
        # Calculate number of octaves
        num_octaves = math.log2(fmax / fmin)
        
        # Calculate total number of points
        num_points = int(points_per_octave * num_octaves) + 1
        
        # Generate log-spaced points
        frequencies = []
        for i in range(num_points):
            # Calculate frequency using logarithmic spacing
            exponent = i / points_per_octave
            freq = fmin * (2 ** exponent)
            
            # Make sure we don't exceed fmax
            if freq <= fmax:
                frequencies.append(freq)
            else:
                break
        
        # Make sure fmax is included
        if frequencies[-1] < fmax:
            frequencies.append(fmax)
            
        return frequencies

    @staticmethod
    def fromJSON(json: str | dict):
        if isinstance(json, str):
            data = json.loads(json)
        else:
            data = json
            
        filter_type = data.get("type")
        if filter_type == FilterType.PEAKING_EQ.value:
            return PeakingEq(**data)
        elif filter_type == FilterType.PARAMETRIC_EQ.value:
            return ParametricEq(**data)
        elif filter_type == FilterType.LOW_PASS.value:
            return LowPass(**data)
        elif filter_type == FilterType.HIGH_PASS.value:
            return HighPass(**data)
        elif filter_type == FilterType.LOW_SHELF.value:
            return LowShelf(**data)
        elif filter_type == FilterType.HIGH_SHELF.value:
            return HighShelf(**data)
        elif filter_type == FilterType.VOLUME.value:
            return Volume(**data)
        elif filter_type == FilterType.GENERIC_BIQUAD.value:
            return GenericBiquad(**data)
        else:
            raise ValueError(f"Unknown filter type: {filter_type}")

class PeakingEq(Filter):
    def __init__(self, freq1=1000.0, gain_db=0.0, q=1.41, fs: int = None, is_enabled=True, is_bypassed=False, biquad: Biquad = None, **kwargs):
        kwargs['type'] = FilterType.PEAKING_EQ.value
        self.freq1 = freq1
        self.q = q
        super().__init__(freq1=freq1, gain_db=gain_db, q=q, fs=fs, is_enabled=is_enabled, is_bypassed=is_bypassed, biquad=biquad, **kwargs)
        
    @property
    def _filter_fields(self) -> list[FilterFields]:
        return [FilterFields.FREQ1, FilterFields.Q]
        
    def biquadCoefficients(self, fs: int=None):
        # Create Biquad object for the filter if not already created
        fs = fs if fs is not None else self.fs
        if self._biquad is None:
            self._biquad = Biquad.peaking_eq(self.freq1, self.q, self.gain_db, fs)
        return self._biquad.coefficients_b_a(a0=True)

    def clone(self, copy_params=True):
        return PeakingEq(freq1=self.freq1, gain_db=self.gain_db, q=self.q, fs=self.fs, **self._clean_params() if copy_params else {})


class ParametricEq(Filter):
    def __init__(self, freq1=1000.0, boost=0.0, gain_db=0.0, q=1.41, fs: int = None, is_enabled=True, is_bypassed=False, biquad: Biquad = None, **kwargs):
        kwargs['type'] = FilterType.PARAMETRIC_EQ.value
        self.freq1 = freq1
        self.boost = boost
        self.q = q
        super().__init__(freq1=freq1, boost=boost, gain_db=gain_db, q=q, fs=fs, is_enabled=is_enabled, is_bypassed=is_bypassed, biquad=biquad, **kwargs)

    @property
    def _filter_fields(self) -> list[FilterFields]:
        return [FilterFields.FREQ1, FilterFields.BOOST, FilterFields.Q]
        
    def biquadCoefficients(self, fs: int=None):
        # Create Biquad object for the filter if not already created
        fs = fs if fs is not None else self.fs
        if self._biquad is None:
            self._biquad = Biquad.parametric_eq(self.freq1, self.q, self.boost, self.gain_db, fs)
        return self._biquad.coefficients_b_a(a0=True)

    def clone(self, copy_params=True):
        return ParametricEq(freq1=self.freq1, boost=self.boost, gain_db=self.gain_db, q=self.q, fs=self.fs, **self._clean_params() if copy_params else {})


class BandPass(Filter):
    def __init__(self, freq1=1000.0, gain_db=0.0, q=1.41, fs: int = None, is_enabled=True, is_bypassed=False, biquad: Biquad = None, **kwargs):
        kwargs['type'] = FilterType.BAND_PASS.value
        kwargs['subtype'] = FilterSubtype.BAND_PASS.value
        self.freq1 = freq1
        self.q = q
        super().__init__(freq1=freq1, gain_db=gain_db, q=q, fs=fs, is_enabled=is_enabled, is_bypassed=is_bypassed, biquad=biquad, **kwargs)
        
    @property
    def _filter_fields(self) -> list[FilterFields]:
        return [FilterFields.SUBTYPE, FilterFields.FREQ1, FilterFields.Q]
        
    def biquadCoefficients(self, fs: int=None):
        fs = fs if fs is not None else self.fs
        if self._biquad is None:
            self._biquad = Biquad.band_pass(self.freq1, self.q, self.gain_db, fs)
        return self._biquad.coefficients_b_a(a0=True)

    def clone(self, copy_params=True):
        return BandPass(freq1=self.freq1, gain_db=self.gain_db, q=self.q, fs=self.fs, **self._clean_params() if copy_params else {})


class BandStop(Filter):
    def __init__(self, freq1=1000.0, gain_db=0.0, q=1.41, fs: int = None, is_enabled=True, is_bypassed=False, biquad: Biquad = None, **kwargs):
        kwargs['type'] = FilterType.BAND_STOP.value
        kwargs['subtype'] = FilterSubtype.BAND_STOP.value
        self.freq1 = freq1
        self.q = q
        super().__init__(freq1=freq1, gain_db=gain_db, q=q, fs=fs, is_enabled=is_enabled, is_bypassed=is_bypassed, biquad=biquad, **kwargs)
        
    @property
    def _filter_fields(self) -> list[FilterFields]:
        return [FilterFields.SUBTYPE, FilterFields.FREQ1, FilterFields.Q]
        
    def biquadCoefficients(self, fs: int=None):
        fs = fs if fs is not None else self.fs
        if self._biquad is None:
            self._biquad = Biquad.band_stop(self.freq1, self.q, self.gain_db, fs)
        return self._biquad.coefficients_b_a(a0=True)

    def clone(self, copy_params=True):
        return BandStop(freq1=self.freq1, gain_db=self.gain_db, q=self.q, fs=self.fs, **self._clean_params() if copy_params else {})


class Notch(BandStop):
    def __init__(self, freq1=1000.0, gain_db=0.0, q=1.41, fs: int = None, is_enabled=True, is_bypassed=False, biquad: Biquad = None, **kwargs):
        kwargs['type'] = FilterType.NOTCH.value
        super().__init__(freq1=freq1, db=0.0, q=q, fs=fs, is_enabled=is_enabled, is_bypassed=is_bypassed, biquad=biquad, **kwargs)
    
    def biquadCoefficients(self, fs: int=None):
        fs = fs if fs is not None else self.fs
        if self._biquad is None:
            self._biquad = Biquad.notch(self.freq1, self.q, self.gain_db, fs)
        return self._biquad.coefficients_b_a(a0=True)
    
    def clone(self, copy_params=True):
        return Notch(freq1=self.freq1, gain_db=self.gain_db, q=self.q, fs=self.fs, **self._clean_params() if copy_params else {})


class AllPass(Filter):
    def __init__(self, freq1=1000.0, gain_db=0.0, q=1.41, fs: int = None, is_enabled=True, is_bypassed=False, biquad: Biquad = None, **kwargs):
        kwargs['type'] = FilterType.ALL_PASS.value
        super().__init__(freq1=freq1, db=0.0, q=q, fs=fs, is_enabled=is_enabled, is_bypassed=is_bypassed, biquad=biquad, **kwargs)
    
    def biquadCoefficients(self, fs: int=None):
        fs = fs if fs is not None else self.fs
        if self._biquad is None:
            self._biquad = Biquad.all_pass(self.freq1, self.q, self.gain_db, fs)
        return self._biquad.coefficients_b_a(a0=True)
    
    def clone(self, copy_params=True):
        return AllPass(freq1=self.freq1, gain_db=self.gain_db, q=self.q, fs=self.fs, **self._clean_params() if copy_params else {})


class LowPass(Filter):
    def __init__(self, freq1=1000.0, gain_db=0.0, q=1.41, fs: int = None, biquad: Biquad = None, is_enabled=True, is_bypassed=False, **kwargs):
        kwargs['type'] = FilterType.LOW_PASS.value
        kwargs['subtype'] = FilterSubtype.LOW_PASS.value
        self.freq1 = freq1
        self.q = q
        super().__init__(freq1=freq1, gain_db=gain_db, q=q, fs=fs, biquad=biquad, is_enabled=is_enabled, is_bypassed=is_bypassed, **kwargs)
    
    @property
    def _filter_fields(self) -> list[FilterFields]:
        return [FilterFields.SUBTYPE, FilterFields.FREQ1, FilterFields.Q]
        
    def biquadCoefficients(self, fs: int=None):
        fs = fs if fs is not None else self.fs
        if self._biquad is None:
            self._biquad = Biquad.low_pass(self.freq1, self.q, self.gain_db, fs)
        return self._biquad.coefficients_b_a(a0=True)

    def clone(self, copy_params=True):
        return LowPass(freq1=self.freq1, gain_db=self.gain_db, q=self.q, fs=self.fs, **self._clean_params() if copy_params else {})


class HighPass(Filter):
    def __init__(self, freq1=1000.0, gain_db=0.0, q=1.41, fs: int = None, is_enabled=True, is_bypassed=False, biquad: Biquad = None, **kwargs):
        kwargs['type'] = FilterType.HIGH_PASS.value
        kwargs['subtype'] = FilterSubtype.HIGH_PASS.value
        self.freq1 = freq1
        self.q = q
        super().__init__(freq1=freq1, gain_db=gain_db, q=q, fs=fs, is_enabled=is_enabled, is_bypassed=is_bypassed, biquad=biquad, **kwargs)
        
    @property
    def _filter_fields(self) -> list[FilterFields]:
        return [FilterFields.SUBTYPE, FilterFields.FREQ1, FilterFields.Q]
        
    def biquadCoefficients(self, fs: int=None):
        fs = fs if fs is not None else self.fs
        if self._biquad is None:
            self._biquad = Biquad.high_pass(self.freq1, self.q, self.gain_db, fs)
        return self._biquad.coefficients_b_a(a0=True)

    def clone(self, copy_params=True):
        return HighPass(freq1=self.freq1, gain_db=self.gain_db, q=self.q, fs=self.fs, **self._clean_params() if copy_params else {})


class LowShelf(Filter):
    def __init__(self, freq1=1000.0, boost=0.0, gain_db=0.0, slope=1.0, fs: int = None, is_enabled=True, is_bypassed=False, biquad: Biquad = None, **kwargs):
        kwargs['type'] = FilterType.LOW_SHELF.value
        kwargs['subtype'] = FilterSubtype.LOW_SHELF.value
        self.freq1 = freq1
        self.boost = boost
        self.slope = slope
        super().__init__(freq1=freq1, boost=boost, gain_db=gain_db, slope=slope, fs=fs, is_enabled=is_enabled, is_bypassed=is_bypassed, biquad=biquad, **kwargs)
        
    @property
    def _filter_fields(self) -> list[FilterFields]:
        return [FilterFields.SUBTYPE, FilterFields.FREQ1, FilterFields.BOOST, FilterFields.SLOPE]
        
    def biquadCoefficients(self, fs: int=None):
        fs = fs if fs is not None else self.fs
        if self._biquad is None:
            # The Biquad.low_shelf uses db gain directly, pass gain as db
            self._biquad = Biquad.low_shelf(self.freq1, self.slope, self.boost, self.gain_db, fs)
        return self._biquad.coefficients_b_a(a0=True)

    def clone(self, copy_params=True):
        return LowShelf(self.freq1, boost=self.boost, gain_db=self.gain_db, slope=self.slope, fs=self.fs, **self._clean_params() if copy_params else {})


class HighShelf(Filter):
    def __init__(self, freq1=1000.0, boost=0.0, gain_db=0.0, slope=1.0, fs: int = None, is_enabled=True, is_bypassed=False, biquad: Biquad = None, **kwargs):
        kwargs['type'] = FilterType.HIGH_SHELF.value
        kwargs['subtype'] = FilterSubtype.HIGH_SHELF.value
        self.freq1 = freq1
        self.boost = boost
        self.slope = slope
        super().__init__(freq1=freq1, boost=boost, gain_db=gain_db, slope=slope, fs=fs, is_enabled=is_enabled, is_bypassed=is_bypassed, biquad=biquad, **kwargs)
    
    @property
    def _filter_fields(self) -> list[FilterFields]:
        return [FilterFields.SUBTYPE, FilterFields.FREQ1, FilterFields.BOOST, FilterFields.SLOPE]
        
    def biquadCoefficients(self, fs: int=None):
        fs = fs if fs is not None else self.fs
        if self._biquad is None:
            # The Biquad.high_shelf uses db gain directly, pass gain as db
            self._biquad = Biquad.high_shelf(self.freq1, self.slope, self.boost, self.gain_db, fs)
        return self._biquad.coefficients_b_a(a0=True)

    def clone(self, copy_params=True):
        return HighShelf(self.freq1, boost=self.boost, gain_db=self.gain_db, slope=self.slope, fs=self.fs, **self._clean_params() if copy_params else {})


# TODO: 
# class FirstOrder(Filter):
#     class FirstOrderFilter:
#         def __init__(self, f: float, type: DspFirstOrderFilterType, gain: float, active: bool):
#             self.freq1 = freq1
#             self.type = type
#             self.gain = gain
#             self.active = active
            
#     def __init__(self, f1: float, f2: float, type1: DspFirstOrderFilterType, type2: DspFirstOrderFilterType, 
#                 gain1: float, gain2: float, active1: bool, active2: bool, fs: int = None, 
#                 is_enabled=True, is_bypassed=False, biquad: Biquad = None, **kwargs):
#         self.filter1 = FirstOrder.FirstOrderFilter(f1, type1, gain1, active1)
#         self.filter2 = FirstOrder.FirstOrderFilter(f2, type2, gain2, active2)
#         self.f1 = f1
#         self.f2 = f2
#         self.type1 = type1
#         self.type2 = type2
#         self.gain1 = gain1
#         self.gain2 = gain2
#         self.active1 = active1
#         self.active2 = active2
#         kwargs['type'] = 'FirstOrder'
#         super().__init__(f1=f1, f2=f2, type1=type1, type2=type2, gain1=gain1, gain2=gain2, 
#                         active1=active1, active2=active2, fs=fs, is_enabled=is_enabled, is_bypassed=is_bypassed, biquad=biquad, **kwargs)
    
#     def biquadCoefficients(self, fs: int=None):
#         # First order filters can be represented as biquads with certain coefficients
#         fs = fs if fs is not None else self.fs
#         if self._biquad is None:
#             bqs = []
#             filters = [self.filter1, self.filter2]
            
#             for i in range(len(filters)):
#                 filter = filters[i]
                
#                 if filter.active:
#                     if filter.type == DspFirstOrderFilterType.LOW_PASS:
#                         bqs[i] = Biquad.low_pass_firstorder(filter.f, fs)
#                     elif filter.type == DspFirstOrderFilterType.HIGH_PASS:
#                         bqs[i] = Biquad.high_pass_firstorder(filter.f, fs)
#                     elif filter.type == DspFirstOrderFilterType.ALL_PASS:
#                         bqs[i] = Biquad.all_pass_firstorder(filter.f, fs)
#                     else:
#                         raise ValueError(f"Unsupported first order filter type: {filter.type}")

#             if len(bqs) == 0:
#                 self._biquad = Biquad.mute()
#             elif len(bqs) == 1:
#                 self._biquad = bqs[0]
#             else:
#                 # If both filters are active, we can cascade them by convolving their coefficients
                
                
#             self._biquad = Biquad.first_order(
#                 f1=self.f1, f2=self.f2, 
#                 type1=self.type1, type2=self.type2, 
#                 gain1=self.gain1, gain2=self.gain2, 
#                 active1=self.active1, active2=self.active2, 
#                 fs=fs
#             )
#         return self._biquad.coefficients_b_a(a0=True)


class Volume(Filter):
    def __init__(self, gain_db=0.0, fs: int = None, is_enabled=True, is_bypassed=False, biquad: Biquad = None, **kwargs):
        kwargs['type'] = FilterType.VOLUME.value
        super().__init__(gain_db=gain_db, fs=fs, is_enabled=is_enabled, is_bypassed=is_bypassed, biquad=biquad, **kwargs)
        
    @property
    def _filter_fields(self) -> list[FilterFields]:
        return []
        
    def biquadCoefficients(self, fs: int=None):
        fs = fs if fs is not None else self.fs
        if self._biquad is None:
            self._biquad = Biquad.volume(self.gain_db)
        return self._biquad.coefficients_b_a(a0=True)

    def clone(self, copy_params=True):
        return Volume(gain_db=self.gain_db, fs=self.fs, **self._clean_params() if copy_params else {})


class GenericBiquad(Filter):
    def __init__(self, a0=1.0, a1=0.0, a2=0.0, b0=1.0, b1=0.0, b2=0.0, gain_db=0.0, fs: int=None, is_enabled=True, is_bypassed=False, biquad: Biquad = None, **kwargs):
        kwargs['type'] = FilterType.GENERIC_BIQUAD.value
        bq = biquad if biquad else Biquad(a0, a1, a2, b0, b1, b2, description="Generic Biquad", filtertype=DspFilterType.GENERAL)
        self.a0 = a0
        self.a1 = a1
        self.a2 = a2
        self.b0 = b0
        self.b1 = b1
        self.b2 = b2
        super().__init__(a0=a0, a1=a1, a2=a2, b0=b0, b1=b1, b2=b2, gain_db=gain_db, fs=fs, is_enabled=is_enabled, is_bypassed=is_bypassed, biquad=bq, **kwargs)
        
    @property
    def _filter_fields(self) -> list[FilterFields]:
        return [FilterFields.B0, FilterFields.B1, FilterFields.B2, FilterFields.A0, FilterFields.A1, FilterFields.A2]
        
    def biquadCoefficients(self, fs: int=None):
        # Return the coefficients directly if sample rate matches
        fs = fs if fs is not None else self.fs
        if self._biquad is None:
            self._biquad = Biquad(self.a0, self.a1, self.a2, self.b0, self.b1, self.b2, 
                                description="Generic Biquad", filtertype=DspFilterType.GENERAL)
        if fs == self.fs:
            return [self.b0, self.b1, self.b2, self.a0, self.a1, self.a2]
        
        # Apply frequency warping if the requested sample rate is different
        # from the sample rate the filter was designed for
        k = math.tan(math.pi * 0.5 * self.fs / fs) / math.tan(math.pi * 0.5)
        
        # Apply the warping to the coefficients
        # Formula based on bilinear transform frequency warping
        b0_w = self.b0
        b1_w = self.b1 * k
        b2_w = self.b2 * k * k
        a0_w = self.a0
        a1_w = self.a1 * k
        a2_w = self.a2 * k * k
        
        # Return the warped coefficients
        return [b0_w, b1_w, b2_w, a0_w, a1_w, a2_w]

    def clone(self, copy_params=True):
        return GenericBiquad(
            a0=self.a0,
            a1=self.a1,
            a2=self.a2,
            b0=self.b0,
            b1=self.b1,
            b2=self.b2,
            gain_db=self.gain_db,
            fs=self.fs,
            **self._clean_params() if copy_params else {}
        )
    
    @classmethod
    def from_biquad(cls, biquad, fs=48000):
        """
        Create a GenericBiquad from a Biquad object
        
        Args:
            biquad: Biquad object to convert
            fs: Sample rate in Hz that filter was designed for, default 48000
        """
        return cls(
            a0=biquad.a0,
            a1=biquad.a1,
            a2=biquad.a2,
            b0=biquad.b0,
            b1=biquad.b1,
            b2=biquad.b2,
            fs=fs,
            gain_db=0.0,
        )
