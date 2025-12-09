from typing import Literal, Callable
from tyefi.ui.__init__ import *
from tyefi.ui.main import *
from tyefi.ui.styling import *
from tyefi.ui.widgets import *
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tyefi.dsp.schema import *
from tyefi.ui.color import *

import matplotlib
matplotlib.use('TkAgg')

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
from matplotlib.axes import Axes
from tyefi.audio_dspy.plotting import PlotParams
import tyefi.audio_dspy as adsp
import scipy.signal as signal
import librosa
    




class MixerChannelType(Enum):
    LEVEL = "level"
    LIMIT = "limit"
    GAIN = "gain"
    EQ = "eq"
    CHANNEL = "channel"

class MixerCurve(Enum):
    LIN = "lin"
    AMP = "amp"
    INT = "int"
    BOOL = "bool"

class MixerControlType(Enum):
    UNKNOWN = "unknown"
    KNOB = "knob"
    SLIDER = "slider"
    TOGGLE = "toggle"
    BUTTON = "button"
    SPINBOX = "spinbox"
    OPTIONS = "options"

class MixerChannelType(Enum):
    NORMAL = "normal"
    EQ = "eq"

class MixerParamType(Enum):
    VOLUME = "volume"
    GAIN = "gain"
    EQ = "equalizer"
    COMPRESSOR = "compressor"
    LIMITER = "limiter"
    CHANNEL = "channel"
    GENERIC = "generic"
    

class MixerUnit(Enum):
    NONE = "none"
    DB = "dB"
    PERCENT = "%"
    FREQUENCY = "Hz"
    HERTZ = "Hz"
    KILOHERTZ = "kHz"
    
    @staticmethod
    def from_param_type(param_type: MixerParamType) -> "MixerUnit":
        if param_type == MixerParamType.VOLUME or param_type == MixerParamType.GAIN:
            return MixerUnit.PERCENT
        elif param_type == MixerParamType.EQ:
            return MixerUnit.HERTZ
        elif param_type == MixerParamType.COMPRESSOR or param_type == MixerParamType.LIMITER:
            return MixerUnit.DB
        else:
            return MixerUnit.NONE



class DspParamRef:
    def __init__(self, module_name: str, param_name: str, max_results = None):
        self.module_name = module_name
        self.param_name = param_name
        self.max_results = max_results

        
class MeterParams(Params):
    def __init__(self,
            bootstyle=None, arcrange=None, arcoffset=None, amounttotal=100,
            amountused=0, amountformat="{:.0f}", wedgesize=0, metersize=None, metertype=FULL,
            meterthickness=10, showtext=True, interactive=None, stripethickness=0, textleft=None,
            textright=None, textfont="-size 16 -weight bold", subtext=None, subtextstyle=DEFAULT,
            subtextfont="-size 10", stepsize=1, **kwargs):
        super().__init__(**kwargs)
        self.bootstyle = bootstyle
        self.arcrange = arcrange
        self.arcoffset = arcoffset
        self.amounttotal = amounttotal
        self.amountused = amountused
        self.amountformat = amountformat
        self.wedgesize = wedgesize
        self.metersize = metersize
        self.metertype = metertype
        self.meterthickness = meterthickness
        self.showtext = showtext
        self.interactive = interactive
        self.stripethickness = stripethickness
        self.textleft = textleft
        self.textright = textright
        self.textfont = textfont
        self.subtext = subtext
        self.subtextstyle = subtextstyle
        self.subtextfont = subtextfont
        self.stepsize = stepsize


class ScaleParams(Params):
    def __init__(self,
            bootstyle=None, class_: str = None, command: str | Callable = None,
            cursor = None, from_: float = 0, length = None, name: str = None,
            orient: Literal['horizontal', 'vertical'] = "vertical", state: str = None,
            style: str = None, takefocus=None, to: float = 1, value: float = 0,
            variable: ttk.IntVar | ttk.DoubleVar = None, **kwargs):
        super().__init__(**kwargs)
        self.bootstyle = bootstyle
        self.class_ = class_
        self.command = command
        self.cursor = cursor
        self.from_ = from_
        self.length = length
        self.name = name
        self.orient = orient
        self.state = state
        self.style = style
        self.takefocus = takefocus
        self.to = to
        self.value = value
        self.variable = variable


class MixerControlParams(Params):
    def __init__(self, ctrl_type: MixerControlType = MixerControlType.UNKNOWN, name: str = None, names: list[str]=None, dsp_param: DspModuleParam | DspParamRef = None,
                 param_type: MixerParamType = MixerParamType.GENERIC, size: int = None, curve: MixerCurve = MixerCurve.LIN, on_change: callable = None, 
                 bootstyle: str = DEFAULT, get_param_value: callable = None, value=None, unit: MixerUnit = MixerUnit.NONE, frame_params: dict = None, 
                 auto_pack=False, pack_params: dict = None, use_dsp_param_value = True, ctrl_index: int = -1, log: LogWriter = None, label: str=None, show_field_label=True, **kwargs):
        self.ctrl_type = ctrl_type
        self.dsp_param = dsp_param
        self.param_type = param_type
        self.name = name
        self.names = names
        self.on_change = on_change
        self.bootstyle = bootstyle
        self.size = size
        self.curve = curve
        self.auto_pack = auto_pack
        self.frame_params = frame_params
        self.unit = unit
        self.get_param_value = get_param_value
        self.value = value
        self.pack_params = pack_params
        self.use_dsp_param_value = use_dsp_param_value
        self.ctrl_index = ctrl_index
        self.log = log
        self.label = label
        self.show_field_label = show_field_label
        self.kwargs = kwargs

        if kwargs is not None and len(kwargs) > 0:
            for key in kwargs:
                setattr(self, key, kwargs[key])
        
    def extract_dsp_params(self, schema: DspSchema) -> list[DspValueNode]:
        """Extract DSP parameters from the schema based on the provided references."""
        if self.dsp_param is None:
            return []
        
        if isinstance(self.dsp_param, DspModuleParam) or isinstance(self.dsp_param, DspModuleField):
            return [self.dsp_param]
        elif isinstance(self.dsp_param, DspParamRef):
            return schema.find_module_params(self.dsp_param.module_name, self.dsp_param.param_name, max_results=self.dsp_param.max_results)
        else:
            error(f"Unsupported dsp_param type: {type(self.dsp_param)}")
            return []
        

        
        
class MixerControl(tk.Frame):
    def __init__(self, channel: "MixerChannel", params: MixerControlParams):
        self.__channel = channel
        self.__dsp_param = params.dsp_param
        self.__param_type = params.param_type
        self.__on_change_handler = params.on_change
        self._value = None
        self.__size = params.size
        self.__curve = params.curve
        self.__ctrl_index = params.ctrl_index
        self.__ctrl_type = params.ctrl_type
        self.__unit = params.unit
        self.__auto_pack = params.auto_pack
        self.__label = params.label if params.label else params.name

        if self.ctrl_index is not None:
            if params.names is not None and len(params.names) > self.ctrl_index:
                self.__name = params.names[self.ctrl_index]
            elif params.name is not None:
                self.__name = f"{params.name}_{self.ctrl_index}"
            else:
                self.__name = f"{self.dsp_param.parent.parent.name}_{self.ctrl_index}" if self.dsp_param else f"<{self.__class__.__name__}_{self.ctrl_index}>"
        else:
            if params.name is not None:
                self.__name = params.name
            elif params.names is not None and len(params.names) > 0:
                self.__name = params.names[0]
            else:
                self.__name = self.dsp_param.parent.parent.name if self.dsp_param else f"<{self.__class__.__name__}>"


        if params.frame_params is None:
            params.frame_params = {}
        params.frame_params["name"] = self.name.lower()
        
        super().__init__(channel, **(params.frame_params if params.frame_params else {}))
            
        self.__ctrl = MixerControlRef(channel, self.name, self.ctrl_type, self)
        self.__log = params.log

        if self.auto_pack:
            if self.orientation == LayoutOrientation.VERTICAL:
                self.pack(side=LEFT, fill=Y, padx=0, pady=0, **(params.pack_params if params.pack_params else {}))
            else:
                self.pack(side=TOP, fill=X, padx=0, pady=0, **(params.pack_params if params.pack_params else {}))

        if params.get_param_value:
            self._value = params.get_param_value(use_dsp_param_value=params.use_dsp_param_value)

        if self._value is None and params.value is not None:
            self._value = params.value
            
        if self.dsp_param is not None and isinstance(self.dsp_param, DspParamRef):
            dsp_param = self.schema.find_module_param(self.dsp_param.module_name, self.dsp_param.param_name)
            if dsp_param is not None:
                self.__dsp_param = dsp_param
            else:
                warn(f"Failed to find DSP parameter {self.dsp_param.module_name}.{self.dsp_param.param_name}, defaulting to 0.")   
                self.__dsp_param = None 
        
        if self._value is None and self.dsp_param is not None:
            if params.use_dsp_param_value:
                self._value = self.dsp_param.value
            else:
                value = self.dsprest.read_memory_float(self.dsp_param.address)
                if value is not None:
                    self._value = value
                else:
                    warn(f"Failed to read initial value for {self.dsp_param.name}, defaulting to 0.")
                    self._value = 0

        if self._value is None:
            raise ValueError(f"Control [{self.__name}] has no initial value set, and no dsp_param or value provided.")
        else:
            if self.curve == MixerCurve.AMP:
                self._value = amplification2linear(self._value)
            elif self.curve == MixerCurve.INT:
                self._value = int(self._value)
            elif self.curve == MixerCurve.BOOL:
                self._value = bool(self._value)

            if self.dsp_param is not None:
                info(f"MixerControl[{self.name}]: DSP_PARAM[{self.dsp_param.name}]={self._value}")
            else:
                info(f"MixerControl[{self.name}]={self._value}")
                
        if self.ctrl_type == MixerControlType.KNOB:
            # Knob uses the amountusedvar from the Meter widget for its value_var
            self.__value_var = None
        elif self.ctrl_type == MixerControlType.SLIDER:
            # slider binds it's own events and updates value
            # self.__value_var = ttk.DoubleVar(self, value=self.value, name=self.name)
            self.__value_var = None
        elif self.ctrl_type == MixerControlType.OPTIONS:
            self.__value_var = ttk.IntVar(self, value=self.value, name=self.name)
        elif self.ctrl_type == MixerControlType.BUTTON or self.ctrl_type == MixerControlType.TOGGLE:
            self.__value_var = ttk.BooleanVar(self, value=self.value, name=self.name)
        elif self.ctrl_type == MixerControlType.SPINBOX:
            self.__value_var = ttk.StringVar(self, value=str(self.value), name=self.name)
        else:
            raise ValueError(f"Unsupported control type: {self.ctrl_type}")
        
        if self.on_change_handler is None:
            self.__on_change_handler = self.__on_value_changed
        
        if self.value_var is not None:
            self.value_var.trace_add("write", self.on_change_handler)
        
    @property
    def name(self):
        return self.__name
    
    @property
    def label(self):
        return self.__label
    
    @property
    def ctrl(self):
        return self.__ctrl
    
    @property
    def ctrl_type(self):
        return self.__ctrl_type
    
    @property
    def channel(self):
        return self.__channel

    @property
    def ctrl_index(self):
        return self.__ctrl_index
    
    @property
    def curve(self):
        return self.__curve
    
    @property
    def mixer(self):
        return self.channel.mixer
    
    @property
    def schema(self):
        return self.mixer.dspschema
    
    @property
    def dsprest(self):
        return self.mixer.dsprest
    
    @property
    def orientation(self):
        return self.mixer.orientation
    
    @property
    def auto_pack(self):
        return self.__auto_pack
    
    @property
    def parent(self):
        return self.channel
    
    @property
    def log(self):
        return self.__log if self.__log else self.parent.log
    
    @property
    def dsp_param(self):
        return self.__dsp_param
    
    @property
    def param_type(self) -> MixerParamType:
        return self.__param_type
    
    @property
    def value(self):
        # if self.curve == MixerCurve.AMP:
        #     return amplification2linear(self._value)
        # else:
        return self._value
    
    @property
    def value_var(self):
        return self.__value_var
    
    @property
    def value_text(self):
        if self.value is None:
            return "N/A"
        elif self.unit == MixerUnit.DB:
            return f"{self.value:.2f} dB"
        elif self.unit == MixerUnit.PERCENT:
            return f"{int(self.value * 100)}%"
        elif self.unit == MixerUnit.FREQUENCY:
            if self.value < 1000:
                return f"{self.value:.0f} Hz"
            else:
                return f"{self.value / 1000:.2f} kHz"
        elif self.unit == MixerUnit.HERTZ:
            return f"{self.value:.0f} Hz"
        elif self.unit == MixerUnit.KILOHERTZ:
            return f"{self.value:.0f} kHz"
        elif self.unit == MixerUnit.NONE:
            return f"{self.value:.2f}"
        else:
            warn(f"MixerSlider {self.name}: Unsupported unit {self.unit} for value text formatting.")
            return f"{self.value:.2f}"
    
    @property
    def size(self):
        return self.__size if self.__size is not None else 0
    
    @property
    def ui(self):
        return self.mixer.ui

    @property
    def schema(self):
        return self.ui.dspschema
    
    @property
    def dsprest(self):
        return self.ui.dsprest
    
    @property
    def unit(self):
        return self.__unit
    
    @property
    def on_change_handler(self):
        return self.__on_change_handler

    def _get_value_var(self):
        return self.value_var.get() if self.value_var is not None else None
    
    def __on_value_changed(self, *args):
        self._on_value_changed(*args)
    
    def _on_value_changed(self, *args):
        """Overridable. Handle changes to the widget value."""
        if self.value_var is not None:
            new_value = self._get_value_var()
            
            if new_value is None:
                warn(f"Option[{self.name}] new value is None, skipping update.")
                return True
            
            if new_value == self.value:
                info(f"Option[{self.name}] value {new_value} unchanged, skipping update.")
                return True
        
            self._value = new_value

        self.log.info(f"Option[{self.name}] changed to {self.value}.")

        result = False
        if self.on_change_handler:
            result = self.on_change_handler(self)
            
        if not result:
            try:
                if self.on_change_handler:
                    info(f"MixerControl [{self.name}] update not handled by on_change_handler, writing to DSP.")
                self.mixer.update_value(self)
            except Exception as ex:
                warn(f"Failed to write DSP value {new_value} to {self.dsp_param.name}: {ex}")
    
    def get_dsp_param_value(self, use_dsp_param_value=False, read_from_dsp=False):
        value = None
        
        if use_dsp_param_value:
            if read_from_dsp:
                value = self.dsprest.read_memory_float(self.dsp_param.address)
            else:
                value = self.dsp_param.value
        else:
            value = self.value
            
        if value is not None:
            if self.curve == MixerCurve.AMP:
                value = linear2amplification(value)
            elif self.curve == MixerCurve.INT:
                value = float(value)
            elif self.curve == MixerCurve.BOOL:
                value = 1.0 if value else 0.0
        
        return value


def get_one(*args):
    """Get the first non-None argument."""
    if args is None:
        return None
    
    for arg in args:
        if arg is not None:
            return arg
    return None




class MixerSpinboxParams(MixerControlParams):
    def __init__(self, base_params: MixerControlParams = MixerControlParams(ctrl_type=MixerControlType.SPINBOX), 
                 min_value: float = 0, max_value: float = 12, step=1.0,
                meter_params: MeterParams = MeterParams()):
        base_params.ctrl_type = MixerControlType.SPINBOX
        super().__init__(**base_params.__dict__)
        self.meter_params = meter_params
        self.min_value = min_value
        self.max_value = max_value
        self.step = step
        
class MixerSpinbox(MixerControl):
    def __init__(self, parent: "MixerChannel", params: MixerSpinboxParams = MixerSpinboxParams()):
        super().__init__(parent, params)
        self.__min_value = params.min_value
        self.__max_value = params.max_value
        self.__step = params.step

        self.__sub_icon = fa("minus", fill="white", scale_to_width=24)
        self.__add_icon = fa("plus", fill="white", scale_to_width=24)
        
        if params.show_field_label and not is_null_or_empty(self.label):
            # header label
            self.__hdr_label = ttk.Label(self, text=self.label, anchor="nw")
            self.__hdr_label.pack(side=TOP, fill=X, pady=0)
        
        self.__sub_btn = ttk.Button(self, image=self.__sub_icon, bootstyle="toolbutton", command=self.__on_sub_clicked)
        self.__sub_btn.pack(side=LEFT, padx=5, pady=5)
        
        # self.value_var.set(str(self.value if self.value is not None else 0))
        self.__number_entry = ttk.Entry(self, width=5, justify=CENTER, textvariable=self.value_var)
        self.__number_entry.pack(side=LEFT, padx=5, pady=5)

        self.__add_btn = ttk.Button(self, image=self.__add_icon, bootstyle="toolbutton", command=self.__on_add_clicked)
        self.__add_btn.pack(side=LEFT, padx=5, pady=5)

        

    @property
    def step(self):
        return self.__step
    
    @property
    def min_value(self):
        return self.__min_value

    @property
    def max_value(self):
        return self.__max_value

    def _get_value_var(self):
        val_str = self.value_var.get() if self.value_var is not None else None
        try:
            val = float(val_str)
            return val
        except Exception as ex:
            warn(f"Failed to parse Spinbox value '{val_str}' as float: {ex}")
            return None
        
    def __modify_value(self, amount: float):
        current_value = self._get_value_var()
        if current_value is None:
            warn(f"Spinbox[{self.name}] current value is invalid, cannot modify.")
            return
        
        new_value = current_value + amount
        if new_value < self.min_value:
            new_value = self.min_value
        elif new_value > self.max_value:
            new_value = self.max_value
        
        self.value_var.set(str(new_value))
        self._on_value_changed()
        
    def __on_add_clicked(self):
        self.__modify_value(self.step)
        
    def __on_sub_clicked(self):
        self.__modify_value(-self.step)

class MixerKnobParams(MixerControlParams):
    def __init__(self, base_params: MixerControlParams = MixerControlParams(ctrl_type=MixerControlType.KNOB), min_value: float = None, max_value: float = None,
                meter_params: MeterParams = MeterParams()):
        base_params.ctrl_type = MixerControlType.KNOB
        super().__init__(**base_params.__dict__)
        self.meter_params = meter_params
        self.min_value = min_value
        self.max_value = max_value
        
        
class MixerKnob(MixerControl):
    DEFAULT_SIZE = 100
    STYLE_NAME_VOLUME = "slider_volume"
    STYLE_NAME_EQ = "slider_eq"
    STYLE_NAME_LIMITER = "slider_limit"
    STYLE_NAME_GAIN = "slider_gain"
    STYLE_NAME_COMPRESSOR = "slider_comp"
    STYLE_NAME_GENERIC = "slider_generic"
    CUSTOM_STYLE: ttk.Style = None

    def __init__(self, parent: "MixerChannel", params: MixerKnobParams = MixerKnobParams()):
        params.ctrl_type = MixerControlType.KNOB
        self.__meter: ttk.Meter = None
        super().__init__(parent, params)
        self.__min_value = params.min_value
        self.__max_value = params.max_value

        meter_params = params.meter_params
        # if self.min_value is not None and self.max_value is not None:
        #     meter_params.set("arcrange", (self.min_value, self.max_value))
        meter_params.set("bootstyle", ttk.SUCCESS)
        meter_params.set("amountused", self.value)
        meter_params.set("amounttotal", self.max_value)
        meter_params.set("interactive", True)
        meter_params.set("metersize", self.size)
        meter_params.set("meterthickness", 20)

        self.__meter = ttk.Meter(self, **meter_params.__dict__)
        self.__meter.pack(side=TOP, fill=BOTH, expand=True)
        
        self.value_var.trace_add("write", self._on_value_changed)
        
        # if self.min_value is None:
        #     self.__min_value = self.__meter.getvar("arcrange")[0]
        # if self.max_value is None:
        #     self.__max_value = self.__meter.getvar("arcrange")[1]
        
        if self.label and params.show_field_label:
            # header label
            self.__hdr_label = ttk.Label(self, text=self.label, anchor=CENTER)
            self.__hdr_label.pack(side=TOP, fill=X, pady=10)

    @property
    def min_value(self):
        return self.__min_value
    
    @property
    def max_value(self):
        return self.__max_value
    
    @property
    def meter(self):
        return self.__meter

    @property
    def value_var(self):
        return self.__meter.amountusedvar if self.meter else None

        
        

class MixerOptionsParams(MixerControlParams):
    def __init__(self, base_params: MixerControlParams = MixerControlParams(ctrl_type=MixerControlType.OPTIONS), options: list[tuple[str,int]] = None):
        base_params.ctrl_type = MixerControlType.OPTIONS
        super().__init__(**base_params.__dict__)
        self.options = options if options else []


class MixerOptions(MixerControl):
    def __init__(self, channel: "MixerChannel", params: MixerOptionsParams):
        super().__init__(channel, params)

        self.__radio_buttons: list[ttk.Radiobutton] = []

        if params.options is None or len(params.options) == 0:
            raise ValueError("MixerOptions requires a list of options to be provided.")

        for opt in params.options:
            radio = ttk.Radiobutton(self, bootstyle="toolbutton", state="", text=opt[0], value=opt[1], variable=self.value_var, var=self.value_var)

            if self.orientation == LayoutOrientation.VERTICAL:
                radio.pack(side=TOP, fill=X, padx=10, pady=5)
            else:
                radio.pack(side=LEFT, fill=Y, pady=10, padx=5)

            self.__radio_buttons.append(radio)
            

class MixerSliderParams(MixerControlParams):
    def __init__(self, base_params: MixerControlParams = MixerControlParams(ctrl_type=MixerControlType.SLIDER, size="MixerSlider.DEFAULT_SIZE"), 
                 increase_dir_up=True, show_header_label=True, header_text: str=None, scale_params: ScaleParams = ScaleParams()):
        base_params.ctrl_type = MixerControlType.SLIDER
        super().__init__(**base_params.__dict__)
        self.increase_dir_up = increase_dir_up
        self.scale_params = scale_params if scale_params else ScaleParams()
        self.show_header_label = show_header_label
        self.header_text = header_text
    
    
class MixerSlider(MixerControl):
    DEFAULT_SIZE = 400
    STYLE_NAME_VOLUME = "slider_volume"
    STYLE_NAME_EQ = "slider_eq"
    STYLE_NAME_LIMITER = "slider_limit"
    STYLE_NAME_GAIN = "slider_gain"
    STYLE_NAME_COMPRESSOR = "slider_comp"
    STYLE_NAME_GENERIC = "slider_generic"
    CUSTOM_STYLE_NAME = "mixer_slider"
    CUSTOM_STYLES: dict[str, ttk.Style] = {}
    CUSTOM_STYLE: ttk.Style = None
    ACTIVE_SLIDER: "MixerSlider" = None
    
    @property
    def scale(self):
        return self.__scale
    
    def __init__(self, channel: "MixerChannel", params: MixerSliderParams = MixerSliderParams()):
        super().__init__(channel, params)
        self.__increase_dir_up = params.increase_dir_up
        
        # header label/spacer
        self.__hdr_label = ttk.Label(self, text=(params.header_text if params.header_text else self.name) if params.show_header_label else "", anchor=CENTER)
        self.__hdr_label.pack(side=TOP, fill=X, pady=10)

        bootstyle = params.bootstyle
        style_name = "mixer_slider"

        if not bootstyle or bootstyle == DEFAULT:
            # volume scale
            if self.param_type == MixerParamType.VOLUME:
                bootstyle = SUCCESS
                style_name = "volume_slider"
            if self.param_type == MixerParamType.LIMITER:
                bootstyle = DANGER
                style_name = "limiter_slider"
            else:
                bootstyle = INFO

        # if not style_name in MixerSlider.CUSTOM_STYLES:
        #     style_obj = create_custom_scale_style(style_name, colorname=bootstyle)
        #     if style_obj:
        #         MixerSlider.CUSTOM_STYLES[style_name] = style_obj
        #     else:
        #         error(f"Failed to create custom scale style for {bootstyle}")
                
        # style_name = "mixer_slider"
        # if MixerSlider.CUSTOM_STYLE is None:
        #     MixerSlider.CUSTOM_STYLE = ttk.Style()
        #     create_custom_scale_style(style_name, style_obj=MixerSlider.CUSTOM_STYLE, colorname=bootstyle)
        
        # style_name = f"{self.name}_mixer_slider"
        # self.__custom_style: ttk.Style = create_custom_scale_style(style_name, colorname=bootstyle)
        
        
        # style_obj = create_custom_scale_style(style_name, colorname=bootstyle)
        
        init_value = 1.0 - self.value if self.increase_dir_up else self.value
        # init_value = self.value
        
        # info(f"slider {self.name} trace_info: {self.value_var.trace_info()}")
        scale_params = params.scale_params
        # scale_params.set("style", create_custom_scale_style(self.name.lower(), self.orientation, colorname=bootstyle))
        # scale_params.set("bootstyle", bootstyle)
        # scale_params.rem("bootstyle")
        scale_params.set("length", self.size)
        scale_params.set("orient", tk.VERTICAL if self.orientation == LayoutOrientation.VERTICAL else tk.HORIZONTAL)
        # scale_params.set("from_", 0.0)
        # scale_params.set("to", 1.0)
        scale_params.set("to", 1.0 if self.__increase_dir_up else 0)
        scale_params.set("from_", 0.0 if self.__increase_dir_up else 1.0)
        scale_params.set("value", init_value)
        # scale_params.set("variable", self.value_var)
        scale_params.set("command", self._on_value_changed)

        self.__scale = TyefiScale(master=self, **scale_params.__dict__)
        self.__scale.set(init_value)
        self.__scale.pack(side=ttk.TOP)
        
        
        self.__val_label = ttk.Label(master=self, text=self.value_text)
        self.__val_label.pack(side=ttk.TOP, pady=10)

        self.__scale.bind("<Button-1>", self.__on_scale_click)
        self.__scale.bind("<ButtonRelease-1>", self.__on_scale_release)

    @property
    def increase_dir_up(self):
        return self.__increase_dir_up
        
    def __on_scale_click(self, *args, **kwargs):
        if MixerSlider.ACTIVE_SLIDER is not None:
            warn(f"Slider[{self.name}] click event but ACTIVE_SLIDER is {MixerSlider.ACTIVE_SLIDER.name}")
        
        MixerSlider.ACTIVE_SLIDER = self
        self.log.info(f"Slider[{self.name}] clicked")

    def __on_scale_release(self, *args, **kwargs):
        if MixerSlider.ACTIVE_SLIDER == self:
            MixerSlider.ACTIVE_SLIDER = None
        else:
            warn(f"Slider[{self.name}] release event but ACTIVE_SLIDER is {MixerSlider.ACTIVE_SLIDER.name if MixerSlider.ACTIVE_SLIDER else 'None'}")
        self.log.info(f"Slider[{self.name}] released")

    def _on_value_changed(self, *args, **kwargs):
        if MixerSlider.ACTIVE_SLIDER is not None:
            slider = MixerSlider.ACTIVE_SLIDER
            new_value = 1.0 - slider.__scale.get() if slider.increase_dir_up else slider.__scale.get()

            if new_value == slider.value:
                info(f"Slider[{slider.name}] value {new_value} unchanged, skipping update.")
                return True
            
            slider._value = new_value
            slider.__val_label.config(text=slider.value_text)
            slider.__val_label.pack(side=ttk.TOP, pady=10)
            
            return super()._on_value_changed(*args, **kwargs)
            
            # slider.log.info(f"Slider[{slider.name}] value changed to {slider.value}")
            # slider.mixer.update_value(slider)
            
            # return True
        else:
            warn("no MixerSlider.ACTIVE_SLIDER set during on_change event")
    
    def get_style_name(self):
        return "mixer_slider"
    

    
    
    
class MixerControlRef:
    def __init__(self, parent: "MixerChannel", name: str, ctrl_type: MixerControlType, ctrl_inst):
        self.__parent = parent
        self.__name = name
        self.__ctrl_type = ctrl_type
        self.__ctrl_inst = ctrl_inst

    @property
    def parent(self):
        return self.__parent
    
    @property
    def name(self):
        return self.__name
    
    @property
    def ctrl_type(self):
        return self.__ctrl_type

    @property
    def ctrl_inst(self):
        return self.__ctrl_inst
    
    @property
    def value(self):
        if hasattr(self.__ctrl_inst, 'value'):
            return self.__ctrl_inst.value
        elif hasattr(self.__ctrl_inst, 'get_value'):
            return self.__ctrl_inst.get_value()
        elif isinstance(self.__ctrl_inst, MixerSlider):
            return self.__ctrl_inst.value
        elif isinstance(self.__ctrl_inst, MixerKnob):
            return self.__ctrl_inst.value
        elif isinstance(self.__ctrl_inst, MixerOptions):
            return self.__ctrl_inst.value
        else:
            error(f"Unsupported control instance type: {type(self.__ctrl_inst)}")
            return None




class MixerChannelParams(Params):
    def __init__(self, name: str, ctrl_orient: LayoutOrientation=None, header_bg: str = None, 
                 body_bg: str = None, ctrl_spacing=0, ctrl_padding=0, dsp_ch: DspModuleChannel=None,
                 scrollable=False, ctrl_params: MixerControlParams | list[MixerControlParams] = None):
        self.name = name
        self.ctrl_orient = ctrl_orient
        self.header_bg = header_bg
        self.body_bg = body_bg
        self.ctrl_spacing = ctrl_spacing
        self.ctrl_padding = ctrl_padding
        self.dsp_ch = dsp_ch
        self.scrollable = scrollable
        self.ctrl_params = ctrl_params



class MixerChannel(TyefiWidget):
    def __init__(self, parent: "Mixer", ch_params: MixerChannelParams):
        super().__init__(parent, name=ch_params.name, bg=ch_params.body_bg, borderwidth=1, relief=ttk.RIDGE)

        self.__parent = parent
        self.__name = ch_params.name
        self.__ctrl_orient = ch_params.ctrl_orient
        self.__log = LogWriter(source=self, name=f"{parent.log.name}.{self.name}")
        self.__ctrls: list[MixerControl] = []
        self.__header_bg = ch_params.header_bg
        self.__body_bg = ch_params.body_bg
        self.__ctrl_spacing = ch_params.ctrl_spacing
        self.__ctrl_padding = ch_params.ctrl_padding
        self.__ctrl_params = ch_params.ctrl_params
        self.__dsp_ch = ch_params.dsp_ch
        self.__scrollable = ch_params.scrollable
        
        if self.ctrl_orient is None:
            self.__ctrl_orient = self.orientation

        self._create_header()
        
        if self.__scrollable:
            if self.orientation == LayoutOrientation.VERTICAL:
                self.scene.scroll_gesture(self, yview=self.yview_scroll)

    @property
    def name(self):
        return self.__name
    
    @property
    def ch_type(self):
        return MixerChannelType.NORMAL

    @property
    def ctrl_orient(self):
        return self.__ctrl_orient

    @property
    def mixer(self):
        return self.__parent
    
    @property
    def schema(self):
        return self.mixer.dspschema
    
    @property
    def dsprest(self):
        return self.mixer.dsprest

    @property
    def orientation(self):
        return self.mixer.orientation
    
    @property
    def ctrl_spacing(self):
        return self.__ctrl_spacing
    
    @property
    def ctrl_padding(self):
        return self.__ctrl_padding
    
    @property
    def header_bg(self):
        return self.__header_bg

    @property
    def body_bg(self):
        return self.__body_bg

    @property
    def dsp_ch(self):
        return self.__dsp_ch
    
    @property
    def log(self):
        return self.__log if self.__log else self.__parent.log

    @property
    def controls(self):
        return self.__ctrls
    
    def add_control(self, ctrl: MixerControl):
        self.__ctrls.append(ctrl)
        
        if not ctrl.auto_pack:
            if self.ctrl_orient == LayoutOrientation.VERTICAL:
                ictrl = len(self.__ctrls) # +1 for the header label row (starting at ix 1)
                ctrl.grid(row=ictrl, column=0, pady=self.ctrl_spacing, padx=0,
                            ipadx=self.ctrl_padding, sticky="nsew")
                self.grid_rowconfigure(ictrl, weight=1)
            else:
                ictrl = len(self.__ctrls) - 1 # -1 because we're on a different row than the header (starting at ix 0)
                ctrl.grid(row=1, column=ictrl, pady=0, padx=self.ctrl_spacing,
                            ipady=self.ctrl_padding, sticky="nsew")
                self.grid_columnconfigure(ictrl, weight=1)
                self.__hdr_label.grid_configure(columnspan=ictrl + 1)

    def _create_header(self):
        self.__hdr_label = ttk.Label(self, text=self.name, borderwidth=1, background=self.__header_bg, anchor=CENTER, font=("Helvetica", 14, "bold"), bootstyle="inverse-secondary")
        # self.__hdr_label.pack(side=TOP, fill=X, ipady=5)

        if self.orientation == LayoutOrientation.VERTICAL:
            self.__hdr_label.grid(row=0, column=0, padx=0, ipady=5, sticky="new")
            self.grid_rowconfigure(0, weight=1)
            self.grid_columnconfigure(0, weight=1)
        else:
            self.__hdr_label.grid(row=0, column=0, padx=0, ipadx=5, sticky="nsw")
            self.grid_rowconfigure(0, weight=1)
            self.grid_columnconfigure(0, weight=1)
    
    def update_value(self, ctrl: MixerControl):
        value = None
        
        try:
            param = ctrl.dsp_param
            value = ctrl.get_dsp_param_value()
            
            info(f"[{ctrl.name}] update triggered, writing new value: {value} to DSP.")
            self.dsprest.write_memory(param.address, value)
            self.setvar(ctrl.name, value)
            self.event_emit(TyefiEventArgs(TyefiEventClient.UI, TyefiEvents.DSP_PARAM_CHANGED, 
                                           sender=self, value=value, dsp_param=param, source_ctrl=ctrl))
            return True
        except Exception as ex:
            warn(f"Failed to write DSP value {ctrl.value} to {ctrl.name}: {ex}")
        return False
    


class Mixer(ttk.Canvas):
    def __init__(self, parent: TyefiScene, orientation: LayoutOrientation = LayoutOrientation.VERTICAL,
                 channel_padding=10, channel_spacing=0):
        super().__init__(parent)
        self.__parent = parent
        self.__log = LogWriter(source=self, name=f"{parent.log.name}.mixer")
        self.__channels: dict[str, MixerChannel] = {}
        self.__orientation = orientation
        self.__channel_padding = channel_padding
        self.__channel_spacing = channel_spacing
        
        self.layout_channels()

    @property
    def ui(self):
        return self.__parent.ui
    
    @property
    def parent(self):
        return self.__parent

    @property
    def schema(self):
        return self.ui.dspschema
    
    @property
    def dsprest(self):
        return self.ui.dsprest
    
    @property
    def channels(self):
        return self.__channels
    
    @property
    def orientation(self):
        return self.__orientation
    
    @property
    def channel_padding(self):
        return self.__channel_padding

    @property
    def channel_spacing(self):
        return self.__channel_spacing

    @property
    def log(self):
        return self.__log if self.__log else self.__parent.log
    
    def add_channel(self, channel: MixerChannel, params: MixerControlParams | list[MixerControlParams]):
        if channel.mixer != self:
            error(f"Channel {channel.name} does not belong to this mixer instance.")
            return None
        elif channel.name in self.channels:
            error(f"Channel {channel.name} is already added to this mixer.")
            return None
        else:
            self.channels[channel.name] = channel
            

        dsp_param_count = 0
        ctrl_sizes = None
        
        if isinstance(params, MixerControlParams):
            params = [params]
        
        # calculate space for each control so they fit nicely in one stack
        ctrl_sizes = []
        
        for ctrl_params in params:
            if ctrl_params.ctrl_type == MixerControlType.SLIDER:
                ctrl_sizes.append(MixerSlider.DEFAULT_SIZE)
            elif ctrl_params.ctrl_type == MixerControlType.KNOB:
                ctrl_sizes.append(MixerKnob.DEFAULT_SIZE)
            elif ctrl_params.ctrl_type == MixerControlType.TOGGLE:
                ctrl_sizes.append(40)
            elif ctrl_params.ctrl_type == MixerControlType.BUTTON:
                ctrl_sizes.append(40)
            elif ctrl_params.ctrl_type == MixerControlType.OPTIONS:
                ctrl_sizes.append(100)
            elif ctrl_params.ctrl_type == MixerControlType.SPINBOX:
                ctrl_sizes.append(100)
            else:
                error(f"Unsupported MixerControlType: {ctrl_params.ctrl_type}")
                return None
            
        ictrl = 0

        for ctrl_params in params:
            dsp_params = ctrl_params.extract_dsp_params(self.schema)
            
            if not dsp_params:
                dsp_params = [None]
                
            dsp_param_count = len(dsp_params)
            ich_index = 0 if dsp_param_count > 1 else None

            for dsp_param in dsp_params:
                dsp_param_name = dsp_param.name if dsp_param else '(none)'
                ctrl: MixerControlRef = None
                ctrl_params.ctrl_index = ictrl
                if ctrl_params.size is None and ictrl < len(ctrl_sizes):
                    ctrl_params.size = ctrl_sizes[ictrl]

                if ctrl_params.ctrl_type == MixerControlType.KNOB:
                    ctrl_params = ctrl_params if isinstance(ctrl_params, MixerKnobParams) else MixerKnobParams(base_params=ctrl_params)
                    ctrl = MixerKnob(channel, ctrl_params)
                elif ctrl_params.ctrl_type == MixerControlType.SLIDER:
                    ctrl_params = ctrl_params if isinstance(ctrl_params, MixerSliderParams) else MixerSliderParams(base_params=ctrl_params)
                    ctrl = MixerSlider(channel, ctrl_params)
                elif ctrl_params.ctrl_type == MixerControlType.TOGGLE:
                    pass
                elif ctrl_params.ctrl_type == MixerControlType.OPTIONS:
                    ctrl_params = ctrl_params if isinstance(ctrl_params, MixerOptionsParams) else MixerOptionsParams(base_params=ctrl_params)
                    ctrl = MixerOptions(channel, ctrl_params)
                elif ctrl_params.ctrl_type == MixerControlType.BUTTON:
                    pass
                elif ctrl_params.ctrl_type == MixerControlType.SPINBOX:
                    ctrl_params = ctrl_params if isinstance(ctrl_params, MixerSpinboxParams) else MixerSpinboxParams(base_params=ctrl_params)
                    ctrl = MixerSpinbox(channel, ctrl_params)
                else:
                    error(f"Unsupported MixerControlType: {ctrl_params.ctrl_type} for parameter {dsp_param_name}")

                if ctrl is not None:
                    self.setvar(ctrl.name, str(ctrl.value))
                    channel.add_control(ctrl)
                    ictrl += 1
                    if ich_index is not None:
                        ich_index += 1
                else:
                    self.log.error(f"Failed to create control for channel {channel.name} with DSP parameter {dsp_param_name}.")

        ich = len(self.channels) - 1
            
        if self.orientation == LayoutOrientation.VERTICAL:
            channel.grid(row=0, column=ich, padx=self.channel_spacing, pady=0,
                         ipadx=self.channel_padding, ipady=0, sticky="nsew")
        else:
            channel.grid(row=ich, column=0, padx=0, pady=self.channel_spacing,
                         ipadx=0, ipady=self.channel_padding, sticky="nsew")

        # skew weight by the number of controls in the channel? or only if they are of the opposite orientation?
        # i.e. vertical mixer with horizontal channel with multiple controls (like speaker levels)
        self.grid_columnconfigure(ich, weight=1 + ictrl)

        return channel
            
    def create_channel(self, ch_params: MixerChannelParams, params: MixerControlParams | list[MixerControlParams]):
        if ch_params.name is None:
            ch_params.name = f"channel{len(self.__channels) + 1}"

        if isinstance(ch_params, EqMixerChannelParams):
            channel = self.add_channel(EqMixerChannel(self, ch_params), params)
        else:
            channel = self.add_channel(MixerChannel(self, ch_params), params)

        return channel
        
    def create_channels(self, ch_params: list[MixerChannelParams]):
        """Add multiple channels to the mixer."""
        channels: list[MixerChannel] = []
        for ch_param in ch_params:
            channel = self.create_channel(ch_param, ch_param.ctrl_params)
            if channel:
                channels.append(channel)
        
        return channels
    
    def layout_channels(self):
        if self.orientation == LayoutOrientation.VERTICAL:
            self.pack(side=TOP, fill=BOTH, expand=YES, padx=self.channel_spacing, pady=0,
                      ipadx=self.channel_padding, ipady=0)
            self.parent.scroll_gesture(self, yview=self.yview_scroll)
        else:
            self.pack(side=TOP, fill=BOTH, expand=YES, padx=0, pady=0,
                      ipadx=0, ipady=0)
            self.parent.scroll_gesture(self, xview=self.xview_scroll)

    def update_value(self, ctrl: MixerControl):
        # cur_val = self.getvar(ctrl.name)
        # if cur_val == ctrl.value:
        #     info(f"MixerControl[{ctrl.name}] value {cur_val} unchanged, skipping update.")
        #     return True
        value = None
        
        try:
            if ctrl.parent.update_value(ctrl):
                self.setvar(ctrl.name, value)
                self.event_emit(TyefiEventArgs(TyefiEventClient.UI, TyefiEvents.DSP_PARAM_CHANGED, 
                                            sender=self, value=value, dsp_param=ctrl.dsp_param, source_ctrl=ctrl))
                return True
            else:
                warn(f"Failed to write DSP value {ctrl.value} to {ctrl.name}: {ex}")
                
            return False
                
            # param = ctrl.dsp_param
            # value = ctrl.get_dsp_param_value()
            
            # info(f"[{ctrl.name}] update triggered, writing new value: {value} to DSP.")
            # self.dsprest.write_memory(param.address, value)
            # self.setvar(ctrl.name, value)
            # self.event_emit(TyefiEventArgs(TyefiEventClient.UI, TyefiEvents.DSP_PARAM_CHANGED, 
            #                                sender=self, value=value, dsp_param=param, source_ctrl=ctrl))
            return True
        except Exception as ex:
            warn(f"Failed to write DSP value {ctrl.value} to {ctrl.name}: {ex}")
        return False
    
    


class EqMixerChannelParams(MixerChannelParams):
    def __init__(self, name: str, filter_ch: DspFilterChannel, show_response=True, base_params: MixerChannelParams = None):
        if base_params is None:
            base_params = MixerChannelParams(name)
            
        base_params.dsp_ch = filter_ch
        base_params.scrollable = True
            
        super().__init__(**base_params.__dict__)
        self.filter_ch = filter_ch
        self.show_response = show_response


class EqMixerChannel(MixerChannel):
    def __init__(self, parent: "Mixer", ch_params: EqMixerChannelParams):
        self.__filter_ch: DspFilterChannel = ch_params.filter_ch
        self.__filter = self.__filter_ch.filter.clone()
        name = ch_params.name if ch_params.name else f"EQ {self.filter_ch.channel_index + 1}"
        self.__show_response = ch_params.show_response
        super().__init__(parent, ch_params)

    @property
    def filter_ch(self):
        return self.__filter_ch
    
    @property
    def filter(self):
        return self.__filter
    
    @property
    def ch_type(self):
        return MixerChannelType.EQ

    def _create_header(self):
        if self.__show_response:
            self.__hdr_frame = ttk.Frame(self)
            self.__hdr_frame.grid(row=0, column=0, padx=0, pady=0, sticky="ew")
            
            self.__hdr_label = ttk.Label(self.__hdr_frame, text=self.name, borderwidth=1, background=self.header_bg, anchor=CENTER, font=("Helvetica", 14, "bold"), bootstyle="inverse-secondary")

            if self.orientation == LayoutOrientation.VERTICAL:
                self.__hdr_label.grid(row=0, column=0, padx=0, ipady=0, sticky="new")
                self.grid_rowconfigure(0, weight=1)
                self.grid_columnconfigure(0, weight=1)
            else:
                self.__hdr_label.grid(row=0, column=0, padx=0, ipadx=0, sticky="nsw")
                self.grid_rowconfigure(0, weight=1)
                self.grid_columnconfigure(0, weight=1)
                
            self.__filter_response = EqFilterResponse(self.__hdr_frame, self.filter, sample_rate=self.ui.dspschema.sample_rate)
            self.__filter_response.grid(row=1, column=0, padx=0, pady=0, ipadx=0, ipady=0, sticky="nsew")
        else:
            super()._create_header()
            
    def update_value(self, ctrl: MixerControl):
        try:
            updated = False
            
            if ctrl.dsp_param.name == "Gain":
                updated = self.filter.update_field(FilterFields.GAIN, ctrl.value)
            elif ctrl.dsp_param.name == "Boost1":
                updated = self.filter.update_field(FilterFields.DB, ctrl.value)
            elif ctrl.dsp_param.name.startswith("Frequency"):
                updated = self.filter.update_field(FilterFields.F, ctrl.value)
            elif ctrl.dsp_param.name == "Slope":
                updated = self.filter.update_field(FilterFields.SLOPE, ctrl.value)
            elif ctrl.dsp_param.name == "Q":
                updated = self.filter.update_field(FilterFields.Q, ctrl.value)
            else:
                error(f"EQ MixerChannel control {ctrl.name} has unsupported DSP parameter for update: {ctrl.dsp_param.name}")
                return False
            
            if not updated:
                warn(f"EQ MixerChannel control {ctrl.name} value {ctrl.value} did not result in any filter update.")
                return False
            
            response = self.mixer.dsprest.set_biquad(self.filter_ch, self.filter)
            
            if hasattr(response, "error") or "error" in response:
                warn(f"Failed to update EQ MixerChannel control {ctrl.name}: {response.error}")
                return False
            else:
                self.log.info(f"EQ MixerChannel control {ctrl.name} updated successfully: {response}")
                self.__filter_response.draw_filter_response(force_redraw=True)
                return True
        except Exception as ex:
            warn(f"Failed to update EQ MixerChannel control {ctrl.name}: {ex}")
        return False

        
        
class EqAxes(Axes):
    def __init__(self, figure: Figure, *args, **kwargs):
        super().__init__(figure, *args, **kwargs)

        # x = np.array([20, 80, 200, 500, 1000, 3000, 8000, 20000])
        
        # self.set_title("EQ Response")
        
        # self.set_xscale("log")
        # self.set_xlim(20, 20000)
        # # self.set_xticks(x)
        # self.set_xlabel("Frequency (Hz)")
        
        # self.set_yscale("linear")
        # self.set_ylabel("Amplitude (dB)")
        # self.set_ylim(-10, 10)
        
        # self.grid(True, which='both', linestyle='--', linewidth=0.5)


import numpy as np
from scipy import signal
import matplotlib.pyplot as plt
from concurrent.futures import Future
        
class EqFilterResponse(TyefiWidget):
    def __init__(self, parent, filter: Filter, sample_rate: int=48000):
        super().__init__(parent)
        self.__filter = filter
        self.__sample_rate = sample_rate
        self.__figure = Figure(figsize=(2.0, 1.4), dpi=100, frameon=True, layout="constrained", linewidth=10, facecolor='white', edgecolor='white')
        
        self.__mp_canvas = FigureCanvasTkAgg(self.__figure, master=self)
        self.__mp_canvas.get_tk_widget().pack(side=ttk.TOP, fill=ttk.BOTH, expand=1)
        
        self.__bg_task: Future = None
        self.__lines: list[plt.Line2D] = []
        self.__polys: plt.FillBetweenPolyCollection = None
        self.__ax: EqAxes = self.__figure.add_axes(111, axes_class=EqAxes)
        self.__ax.margins(x=0, y=0)
        
        self.__color = color_rand()
        self.__frequencies = Filter.logspace_frequencies(20, 30000, 2)

        self.draw_filter_response()

    @property
    def fs(self):
        return self.__sample_rate

    @property
    def filter(self):
        return self.__filter
    
    def __update_drawing(self, bg_task: Future):
        if bg_task != self.__bg_task:
            return
        
        self.__mp_canvas.draw_idle()
        
        if bg_task == self.__bg_task:
            self.__bg_task = None
    
    def __prepare_draw(self, force_redraw=False):
        bg_task = self.__bg_task
        
        self.__ax.clear()
        self.__ax.set_xscale("log")
        self.__ax.set_xlim(20, 30000)
        self.__ax.set_xticks([20, 150, 1000, 5000, 20000], labels=["20", "150", "1K", "5K", "20K"])
        response_data = Filter.getFrequencyResponse(self.__sample_rate, [self.filter], self.__frequencies)
        freqs = response_data['frequencies']
        responses = response_data['response']
        max = int(np.max(responses)) + 1
        min = int(np.min(responses)) - 1
        
        if bg_task != self.__bg_task:
            return
        
        self.__ax.set_yticks([min, 0, max], labels=[str(min), "0", str(max)])
        self.__ax.set_ylim(min, max)
        self.__ax.plot(freqs, responses)
        self.__ax.fill_between(freqs, min, responses, facecolor=self.__color.to_rgba_hex(), alpha=0.5, interpolate=True)  # Fill below x-axis

        if bg_task != self.__bg_task:
            return
        
        if force_redraw:
            self.ui.invoke(self.__update_drawing, bg_task)
        
    def draw_filter_response(self, force_redraw=False):
        if self.__bg_task is not None:
            try:
                self.__bg_task.cancel()
            except Exception:
                pass
                
        self.__bg_task = self.ui.bg_task(self.__prepare_draw, force_redraw=force_redraw)

class EqMixer(Mixer):
    def __init__(self, parent: TyefiScene, filters: list[DspFilterChannel] = None):
        super().__init__(parent, orientation=LayoutOrientation.HORIZONTAL)
        self.__filters = filters if filters else []
        self.__eq_channels: list[EqMixerChannel] = []
        
        # self.__tk_canvas = ttk.Canvas(self, borderwidth=0, highlightthickness=0)
        # self.__tk_canvas.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        self.__figure = Figure(figsize=(10, 6), dpi=100, frameon=False, linewidth=2, facecolor='white', edgecolor='black')
        

        self.__mp_canvas = FigureCanvasTkAgg(self.__figure, master=self)
        # self.__mp_canvas.draw()
        self.__mp_canvas.get_tk_widget().pack(side=ttk.TOP, fill=ttk.BOTH, expand=1)

        self.__ax = self.__figure.add_axes(111, axes_class=EqAxes)
        self.__ax.margins(x=0, y=0)

        # self.__eq_canvas = ttk.Canvas(self.__mp_canvas.get_tk_widget(), borderwidth=0, highlightthickness=0)
        # self.__eq_canvas.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        
        # self.__canvas.get_tk_widget().pack(side=ttk.TOP, fill=ttk.BOTH, expand=1)
        
        # plt.ioff()
        
        # self.__plots: list[Axes] = []
        # self.__ax = self.__create_subplot()
        
        # self.ax = self.figure.add_subplot(111)
        # self.ax.set_title(f"Filter Response")
        
        # x = np.array([20, 80, 200, 500, 1000, 3000, 8000, 20000])
        # log_x = np.log(x)
        # self.ax.set_xscale("log")
        # self.ax.set_xticks(x)
        # self.ax.set_xlabel("frequency")

        # self.ax.set_yscale("linear")
        # self.ax.set_ylim(-10, 10)
        # self.ax.set_ylabel("amplitude")
        
        fs = 44100 # sample rate
        worN = np.logspace(1, 3.3, num=1000, base=20) # frequencies to plot
        # eq = adsp.EQ(fs)
        # eq.add_LPF(10000, 0.707)
        # eq.plot_eq_curve(PlotParams(ax=self.__ax, fs=fs, worN=worN, lw=2, color='blue'))
        
        # eq = adsp.EQ(fs)
        # eq.add_lowshelf(200, 1.4, 2)
        # eq.plot_eq_curve(PlotParams(ax=self.__ax, fs=fs, worN=worN, lw=2, color='red'))
        
        # eq = adsp.EQ(fs)
        # eq.add_notch(880, 0.707)
        # eq.plot_eq_curve(PlotParams(ax=self.__ax, fs=fs, worN=worN, lw=2, color='green'))
        
        
        # plt.show()
        self.__tk_canvas = self.__mp_canvas.get_tk_widget()
        # c.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        # c = self.__tk_canvas
        
        # self.__toolbar = NavigationToolbar2Tk(self.__mp_canvas, self.ui.root, pack_toolbar=True)
        # self.__toolbar.update()
        
        
        
        for filter in self.filters:
            if filter.is_enabled:
                color = color_rand()
                eq = adsp.EQ(fs)
                eqf = adsp.Filter(2, fs)
                eqf.set_coefs(filter.biquad.coefficients_b(), filter.biquad.coefficients_a(True))
                eq.add_filter(eqf)
                lines = eq.plot_eq_curve(PlotParams(ax=self.__ax, fs=fs, worN=worN, lw=2, color=color.to_rgba_hex()))
                
                w, H = signal.freqz(filter.biquad.coefficients_b(), filter.biquad.coefficients_a(True), worN=worN, fs=fs)

                for line in lines:
                    ydata = line.get_ydata()
                    x = np.logspace(20.0, 20000.0, num=len(ydata), endpoint=True)
                    # plot = self.__ax.semilogx(w, 20 * np.log10(np.abs(H)), **params.plot_kwargs)
                    self.__ax.fill_between(w, -60, ydata, facecolor=color.to_rgba_hex(), alpha=0.5, interpolate=True)  # Fill below x-axis
            else:
                # TODO: draw disabled filter so it can at least be selected and enabled
                pass
            
        # self.__mp_canvas.draw()
            
        for filter in self.filters:
            if filter.is_enabled:
                coords = self.__ax.transData.transform((filter.Frequency1, filter.Gain))
                info(f"creating eq handle at: x={coords[0]}, y={coords[1]}")
                shape_id = self.__tk_canvas.create_oval(coords[0], coords[1], coords[0] + 50, coords[1] + 50, fill='red', outline='black')
                self.__tk_canvas.tag_bind(shape_id, '<Button-1>', self.__on_filter_changed)
            else:
                # TODO: draw disabled filter so it can at least be selected and enabled
                pass
        

        # self.ax.axvspan(0.0, 20000.0, facecolor='green', alpha=0.5)
        # self.draw_filter_response()
        
        
        # self.__tk_canvas.draw()


    @property
    def eq_channels(self):
        return self.__eq_channels
    
    @property
    def filters(self):
        return self.__filters
    
    def __on_filter_changed(self, e):
        info(f"filter changed: {e}")
    
    def create_eq_channel(self, name: str, filter: DspFilterChannel):
        eq_channel = EqMixerChannel(self, name)
        self.__eq_channels.append(eq_channel)
        self.add_channel(eq_channel, [])
        return eq_channel
    
    # def __create_subplot(self):
    #     ax: EqAxes = self.figure.add_subplot(111, axes_class=EqAxes)
        
    #     self.__plots.append(ax)
    #     return ax

    def plot_filter(self, filter: DspFilterChannel):
        ax = None # self.__ax if self.__ax else self.__create_subplot()
        lines = adsp.plot_magnitude_response(
            filter.biquad.coefficients_b(),
            filter.biquad.coefficients_a(True),
            params=PlotParams(ax=ax, fs=48000, lw=2, color='blue'))
        
        # y = np.sin(2 * np.pi * x)
        # ydata = lines[0].get_ydata()
        # x = np.logspace(20.0, 20000.0, num=len(ydata), endpoint=True)

        # plt.fill_between(x, ydata, 0, facecolor='blue', alpha=0.5, interpolate=True)  # Fill above x-axis
        # ax.fill_between(x, ydata, 0, facecolor='red', alpha=0.5, interpolate=True)  # Fill below x-axis
        # ax.fill(lines)
        # ax.set_title('Color below the x-axis')
        # ax.axvspan(20.0, 20000.0, facecolor='green', alpha=0.5)
        # ax.plot()
        
    # def draw_filter_response(self):
        # plt.legend()
        # plt.show()
        # self.canvas.draw()
        
            