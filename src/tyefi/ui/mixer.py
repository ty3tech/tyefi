from typing import Literal, Callable
from tyefi.__init__ import *
from tyefi.ui.main import *
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tyefi.dsp.schema import *
from tyefi.ui.color import *

import matplotlib
matplotlib.use('TkAgg')

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
from matplotlib.axes import Axes
from audio_dspy.plotting import PlotParams
import audio_dspy as adsp
import scipy.signal as signal

def create_custom_scale_style(style_obj, style_name, handle_size=30, track_size=20, colorname=None):
    """Create a style for the ttk.Scale widget.
    Parameters:
        colorname (str):
            The color label used to style the widget.
    """
    builder = style_obj._get_builder()
    images = builder.create_scale_assets(size=handle_size)
    STYLE = "TScale"

    if any([colorname == DEFAULT, colorname == ""]):
        h_ttkstyle = f"Horizontal.{STYLE}"
        v_ttkstyle = f"Vertical.{STYLE}"
    else:
        h_ttkstyle = f"{style_name}.Horizontal.{STYLE}"
        v_ttkstyle = f"{style_name}.Vertical.{STYLE}"

    # ( normal, pressed, hover, disabled, htrack, vtrack )
    images = builder.create_scale_assets(colorname, handle_size)

    # horizontal scale
    h_element = h_ttkstyle.replace(".TS", ".S")
    style_obj.element_create(
        f"{h_element}.slider",
        "image",
        images[0],
        ("disabled", images[3]),
        ("pressed", images[1]),
        ("hover", images[2]),
    )
    style_obj.element_create(f"{h_element}.track", "image", images[4])
    style_obj.layout(
        h_ttkstyle,
        [
            (
                f"{h_element}.focus",
                {
                    "expand": "1",
                    "sticky": NSEW,
                    "children": [
                        (f"{h_element}.track", {"sticky": EW}),
                        (
                            f"{h_element}.slider",
                            {"side": LEFT, "sticky": ""},
                        ),
                    ],
                },
            )
        ],
    )
    # vertical scale
    v_element = v_ttkstyle.replace(".TS", ".S")
    style_obj.element_create(
        f"{v_element}.slider",
        "image",
        images[0],
        ("disabled", images[3]),
        ("pressed", images[1]),
        ("hover", images[2]),
    )
    style_obj.element_create(f"{v_element}.track", "image", images[5])
    style_obj.layout(
        v_ttkstyle,
        [
            (
                f"{v_element}.focus",
                {
                    "expand": "1",
                    "sticky": NSEW,
                    "children": [
                        (f"{v_element}.track", {"sticky": NS}),
                        (
                            f"{v_element}.slider",
                            {"side": TOP, "sticky": ""},
                        ),
                    ],
                },
            )
        ],
    )
    # register ttkstyles
    style_obj._register_ttkstyle(h_ttkstyle)
    style_obj._register_ttkstyle(v_ttkstyle)
    
    

def from_rgb(rgb):
    """translates an rgb tuple of int to a tkinter friendly color code
    """
    return "#%02x%02x%02x" % rgb   


class MixerChannelType(Enum):
    LEVEL = "level"
    LIMIT = "limit"
    EQ = "eq"
    CHANNEL = "channel"


class MixerControlType(Enum):
    UNKNOWN = "unknown"
    KNOB = "knob"
    SLIDER = "slider"
    TOGGLE = "toggle"
    BUTTON = "button"
    OPTIONS = "options"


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
            cursor = None, from_: float = 0, length = 100, name: str = None,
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
    def __init__(self, ctrl_type: MixerControlType = MixerControlType.UNKNOWN, name: str = None, dsp_param: DspModuleParam | DspParamRef = None,
                 param_type: MixerParamType = MixerParamType.GENERIC, size: int = None, on_change: callable = None, bootstyle: str = DEFAULT,
                 get_param_value: callable = None, value=None, unit: MixerUnit = MixerUnit.NONE, frame_params: dict = None, pack_params: dict = None,
                 use_dsp_param_value = True, ctrl_index: int = -1, log: LogWriter = None, **kwargs):
        self.ctrl_type = ctrl_type
        self.dsp_param = dsp_param
        self.param_type = param_type
        self.name = name
        self.on_change = on_change
        self.bootstyle = bootstyle
        self.size = size
        self.frame_params = frame_params
        self.unit = unit
        self.get_param_value = get_param_value
        self.value = value
        self.pack_params = pack_params
        self.use_dsp_param_value = use_dsp_param_value
        self.ctrl_index = ctrl_index
        self.log = log
        self.kwargs = kwargs

        if kwargs is not None and len(kwargs) > 0:
            for key in kwargs:
                setattr(self, key, kwargs[key])
        
    def extract_dsp_params(self, schema: DspSchema) -> list[DspModuleParam]:
        """Extract DSP parameters from the schema based on the provided references."""
        if self.dsp_param is None:
            return []
        
        if isinstance(self.dsp_param, DspModuleParam):
            return [self.dsp_param]
        elif isinstance(self.dsp_param, DspParamRef):
            return schema.find_module_params(self.dsp_param.module_name, self.dsp_param.param_name, max_results=self.dsp_param.max_results)
        else:
            error(f"Unsupported dsp_param type: {type(self.dsp_param)}")
            return []
        

        
        
class MixerControl(ttk.Frame):
    def __init__(self, channel: "MixerChannel", params: MixerControlParams):
        super().__init__(channel, **(params.frame_params if params.frame_params else {}))
        self.__channel = channel
        self.__dsp_param = params.dsp_param
        self.__param_type = params.param_type
        self.__on_change_handler = params.on_change
        self.__name = params.name if params.name else self.dsp_param.parent.parent.name if self.dsp_param else "<Unnamed>"
        self._value = None
        self.__size = params.size
        self.__ctrl_index = params.ctrl_index
        self.__ctrl_type = params.ctrl_type
        self.__unit = params.unit

        if self.ctrl_index is not None:
            self.__name = f"{self.__name}_{self.ctrl_index}"
            
        self.__ctrl = MixerControlRef(channel, self.name, self.ctrl_type, self)
        self.__log = params.log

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
                self._value = int(self.__dsp_param.value)
            else:
                value = self.dsprest.read_memory_int(self.__dsp_param.address)
                if value is not None:
                    self._value = value
                else:
                    warn(f"Failed to read initial value for {self.__dsp_param.name}, defaulting to 0.")
                    self._value = 0

        if self._value is None:
            raise ValueError(f"Control [{self.__name}] has no initial value set, and no dsp_param or value provided.")
        
        if self.ctrl_type == MixerControlType.KNOB:
            # Knob uses the amountusedvar from the Meter widget for its value_var
            self.__value_var = None
        elif self.ctrl_type == MixerControlType.SLIDER:
            self.__value_var = ttk.DoubleVar(self, value=self.value, name=self.name)
        elif self.ctrl_type == MixerControlType.OPTIONS:
            self.__value_var = ttk.IntVar(self, value=self.value, name=self.name)
        elif self.ctrl_type == MixerControlType.BUTTON or self.ctrl_type == MixerControlType.TOGGLE:
            self.__value_var = ttk.BooleanVar(self, value=self.value, name=self.name)
        else:
            raise ValueError(f"Unsupported control type: {self.ctrl_type}")
        
        if self.value_var is not None:
            self.value_var.trace_add("write", self.__on_value_changed)
        
    @property
    def name(self):
        return self.__name
    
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
    def mixer(self):
        return self.channel.mixer
    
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
        return self._value
    
    @property
    def value_var(self):
        return self.__value_var
    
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
    
    def __on_value_changed(self, *args):
        self._on_value_changed(*args)
    
    def _on_value_changed(self, *args):
        """Overridable. Handle changes to the widget value."""
        new_value = self.value_var.get()
        if new_value == self.value:
            info(f"Option[{self.name}] value {new_value} unchanged, skipping update.")
            return True
        
        self._value = new_value
        self.log.info(f"Option[{self.name}] changed to {new_value}.")

        result = False
        if self.on_change_handler:
            result = self.on_change_handler(self)
            
        if not result:
            if self.dsp_param is not None:
                try:
                    warn(f"MixerControl [{self.name}] update not handled by parent, writing to DSP.")
                    self.dsprest.write_memory(self.dsp_param.address, new_value)
                except Exception as ex:
                    warn(f"Failed to write DSP value {new_value} to {self.dsp_param.name}: {ex}")
            else:
                warn(f"MixerControl [{self.name}] update not handled by parent and has no dsp_param, cannot write value {new_value}.")
    

def get_one(*args):
    """Get the first non-None argument."""
    if args is None:
        return None
    
    for arg in args:
        if arg is not None:
            return arg
    return None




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

        self.__meter = ttk.Meter(self, **meter_params.__dict__)
        self.__meter.pack(side=TOP, fill=BOTH, expand=True)
        
        self.value_var.trace_add("write", self._on_value_changed)
        
        # if self.min_value is None:
        #     self.__min_value = self.__meter.getvar("arcrange")[0]
        # if self.max_value is None:
        #     self.__max_value = self.__meter.getvar("arcrange")[1]
        
        if self.name:
            # header label
            self.__hdr_label = ttk.Label(self, text=self.name, anchor=CENTER)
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
        super().__init__(**base_params.__dict__)
        self.options = options if options else []


class MixerOptions(MixerControl):
    def __init__(self, channel: "MixerChannel", params: MixerOptionsParams):
        super().__init__(channel, params)

        if params.options is None:
            raise ValueError("MixerOptions requires a list of options to be provided.")

        for opt in params.options:
            radio = ttk.Radiobutton(self, bootstyle="toolbutton", state="", text=opt[0], value=opt[1], variable=self.value_var, var=self.value_var)
            radio.pack(side=TOP, fill=X, padx=10, pady=5)
            

            
            

class MixerSliderParams(MixerControlParams):
    def __init__(self, base_params: MixerControlParams = MixerControlParams(ctrl_type=MixerControlType.SLIDER, size="MixerSlider.DEFAULT_SIZE"), 
                 increase_dir_up=True, scale_params: ScaleParams = ScaleParams()):
        base_params.ctrl_type = MixerControlType.SLIDER
        super().__init__(**base_params.__dict__)
        self.increase_dir_up = increase_dir_up
        self.scale_params = scale_params if scale_params else ScaleParams()
    
    
class MixerSlider(MixerControl):
    DEFAULT_SIZE = 350
    STYLE_NAME_VOLUME = "slider_volume"
    STYLE_NAME_EQ = "slider_eq"
    STYLE_NAME_LIMITER = "slider_limit"
    STYLE_NAME_GAIN = "slider_gain"
    STYLE_NAME_COMPRESSOR = "slider_comp"
    STYLE_NAME_GENERIC = "slider_generic"
    CUSTOM_STYLES: dict[str, ttk.Style] = {}
    CUSTOM_STYLE: ttk.Style = None
    
    def __init__(self, channel: "MixerChannel", params: MixerSliderParams = MixerSliderParams()):
        super().__init__(channel, params)
        self.__increase_dir_up = params.increase_dir_up

        # header label
        self.__hdr_label = ttk.Label(self, text=self.name, anchor=CENTER)
        self.__hdr_label.pack(side=TOP, fill=X, pady=10)

        bootstyle = params.bootstyle

        if not bootstyle or bootstyle == DEFAULT:
            # volume scale
            if self.param_type == MixerParamType.VOLUME:
                bootstyle = SUCCESS
            else:
                bootstyle = INFO

        style_name = "mixer_slider"
        if MixerSlider.CUSTOM_STYLE is None:
            MixerSlider.CUSTOM_STYLE = ttk.Style()
            create_custom_scale_style(MixerSlider.CUSTOM_STYLE, style_name, 40, colorname=bootstyle)
        
        scale_params = params.scale_params
        scale_params.set("style", style_name)
        scale_params.rem("bootstyle")
        scale_params.set("length", self.size)
        scale_params.set("orient", VERTICAL)
        scale_params.set("from_", 1.0 if self.__increase_dir_up else 0)
        scale_params.set("to", 0.0 if self.__increase_dir_up else 1.0)
        scale_params.set("value", self.value)
        scale_params.set("variable", self.value_var)

        self.__scale = ttk.Scale(master=self, **scale_params.__dict__)
        self.__scale.pack()

        self.__val_label = ttk.Label(master=self, text=self.value_text)
        self.__val_label.pack(pady=10)
        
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

    def __get_param_value(self, use_dsp_param_value=False):
        if use_dsp_param_value:
            return amplification2percent(self.dsp_param.value)
        else:
            value = self.dsprest.read_memory_float(self.dsp_param.address)
            if value is not None:
                return amplification2percent(value) / 100
        return None
    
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
    def __init__(self, name: str, dsp_params: list[DspModuleParam | DspParamRef] = None):
        self.name = name
        self.dsp_params = dsp_params
        

class MixerChannel(ttk.Frame):
    def __init__(self, parent: "Mixer", name: str):
        super().__init__(parent, borderwidth=1, relief=ttk.RIDGE)
        self.__parent = parent
        self.__name = name
        self.__log = LogWriter(source=self, name=f"{parent.log.name}.{self.name}")
        self.__ctrls: list[MixerControl] = []
        
        self._create_header()

    @property
    def name(self):
        return self.__name
    
    @property
    def mixer(self):
        return self.__parent
    
    @property
    def log(self):
        return self.__log if self.__log else self.__parent.log
        
    def add_control(self, ctrl: MixerControl):
        self.__ctrls.append(ctrl)

    @property
    def controls(self):
        return self.__ctrls
    
    def _create_header(self):
        self.__hdr_label = ttk.Label(self, text=self.name, anchor=CENTER, font=("Helvetica", 14, "bold"), bootstyle="inverse-secondary")
        self.__hdr_label.pack(side=TOP, fill=X, ipady=5)
    
    
class EqMixerChannel(MixerChannel):
    def __init__(self, parent: "Mixer", name: str):
        super().__init__(parent, name)
        self.__eq_bands: list[MixerControl] = []
        self.__hdr_label.config(text=f"EQ Channel: {name}")

    @property
    def eq_bands(self):
        return self.__eq_bands

    def add_eq_band(self, band: MixerControl):
        self.__eq_bands.append(band)
        band.pack(fill=BOTH, padx=5, pady=5)


class Mixer(ttk.Frame):
    ORIENTATION_VERTICAL = "vertical"
    ORIENTATION_HORIZONTAL = "horizontal"

    def __init__(self, parent: TyefiScene, orientation: Literal['horizontal', 'vertical'] = "vertical"):
        super().__init__(parent)
        self.__parent = parent
        self.__log = LogWriter(source=self, name=f"{parent.log.name}.mixer")
        self.__channels: dict[str, MixerChannel] = {}
        self.__orientation = orientation
        self.pack(side=TOP, fill=BOTH, expand=YES, padx=0, pady=0)
        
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
    def log(self):
        return self.__log if self.__log else self.__parent.log
    
    def add_channel(self, channel: MixerChannel, params: MixerControlParams | list[MixerControlParams]):
        if channel.mixer != self:
            error(f"Channel {channel.name} does not belong to this mixer instance.")
            return None
        
        if self.orientation == Mixer.ORIENTATION_VERTICAL:
            channel.pack(side=tk.LEFT, fill=tk.Y, padx=0, pady=0)
        else:
            channel.pack(side=tk.TOP, fill=tk.X, padx=0, pady=0)
            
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

    def create_channel(self, name: str, params: MixerControlParams | list[MixerControlParams]):
        if name is None:
            name = f"channel{len(self.__channels) + 1}"
        
        if isinstance(params, MixerControlParams):
            params = [params]

        channel = MixerChannel(self, name)
        self.add_channel(channel, params)
        
    def create_channels(self, channels: list[MixerChannelParams]):
        """Add multiple channels to the mixer."""
        for channel_params in channels:
            self.create_channel(channel_params.name, channel_params.dsp_params)

    def update_value(self, ctrl: MixerControl):
        param = ctrl.dsp_param
        
        # cur_val = self.getvar(ctrl.name)
        # if cur_val == ctrl.value:
        #     info(f"MixerControl[{ctrl.name}] value {cur_val} unchanged, skipping update.")
        #     return True
        
        try:
            info(f"EQ Band[{ctrl.name}] update triggered, writing new value: {ctrl.value} to DSP.")
            self.dsprest.write_memory(param.address, ctrl.value)
            self.setvar(ctrl.name, ctrl.value)
            return True
        except Exception as ex:
            warn(f"Failed to write DSP value {ctrl.value} to {ctrl.name}: {ex}")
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
        
        
class EqMixer(Mixer):
    def __init__(self, parent: TyefiScene, filters: list[DspFilterChannel] = None):
        super().__init__(parent, orientation=Mixer.ORIENTATION_HORIZONTAL)
        self.__filters = filters if filters else []
        self.__eq_channels: list[EqMixerChannel] = []
        
        self.__figure = Figure(figsize=(10, 6), dpi=100, frameon=False, linewidth=2, facecolor='white', edgecolor='black')
        self.__ax = self.__figure.add_axes(111, axes_class=EqAxes)
        self.__ax.margins(x=0, y=0)

        self.__canvas = FigureCanvasTkAgg(self.__figure, master=self)
        self.__canvas.draw()
        # self.__canvas.get_tk_widget().pack(side=ttk.TOP, fill=ttk.BOTH, expand=1)

        self.__toolbar = NavigationToolbar2Tk(self.__canvas, self.ui.root, pack_toolbar=True)
        self.__toolbar.update()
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
        
        
        self.__canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        # plt.show()
        c = self.__canvas.get_tk_widget()
        
        for filter in self.filters:
            if filter.is_filter_enabled():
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
                    
                coords = self.__ax.transData.transform((filter.Frequency1, filter.Gain))
                info(f"creating eq handle at: x={coords[0]}, y={coords[1]}")
                shape_id = c.create_oval(coords[0], coords[1], coords[0] + 50, coords[1] + 50, fill='red', outline='black')
                c.tag_bind(shape_id, '<Button-1>', self.__on_filter_changed)
            else:
                # TODO: draw disabled filter so it can at least be selected and enabled
                pass

        # self.ax.axvspan(0.0, 20000.0, facecolor='green', alpha=0.5)
        # self.draw_filter_response()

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
        
            