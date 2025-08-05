from typing import Literal, Callable
from tyefi.__init__ import *
from tyefi.ui.main import *
import ttkbootstrap as ttk
from tyefi.dsp.schema import *



import ttkbootstrap as ttk
from ttkbootstrap.constants import *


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


class MixerControlType(Enum):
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
        
        
class MeterParams:
    def __init__(self,
            bootstyle=DEFAULT, arcrange=None, arcoffset=None, amounttotal=100,
            amountused=0, amountformat="{:.0f}", wedgesize=0, metersize=200, metertype=FULL,
            meterthickness=10, showtext=True, interactive=False, stripethickness=0, textleft=None,
            textright=None, textfont="-size 20 -weight bold", subtext=None, subtextstyle=DEFAULT,
            subtextfont="-size 10", stepsize=1, **kwargs):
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
        self.kwargs = kwargs


class ScaleParams:
    def __init__(self,
            bootstyle=DEFAULT, class_: str = "", command: str | Callable = None,
            cursor = "", from_: float = 0, length = 100, name: str = None,
            orient: Literal['horizontal', 'vertical'] = "horizontal", state: str = None,
            style: str = "", takefocus=None, to: float = 1, value: float = 0,
            variable: ttk.IntVar | ttk.DoubleVar = None, **kwargs):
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
        self.kwargs = kwargs


class MixerControlParams:
    def __init__(self, ctrl_type: MixerControlType, name: str = None, dsp_param: DspModuleParam | DspParamRef = None, 
                 param_type: MixerParamType = MixerParamType.GENERIC, size: int = None, on_change: callable = None, 
                 unit: MixerUnit = MixerUnit.NONE, frame_params: dict = None, **kwargs):
        self.ctrl_type = ctrl_type
        self.dsp_param = dsp_param
        self.param_type = param_type
        self.name = name
        self.on_change = on_change
        self.size = size
        self.frame_params = frame_params
        self.unit = unit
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
        

class MixerChannelParams:
    def __init__(self, name: str, dsp_params: list[DspModuleParam | DspParamRef]):
        self.name = name
        self.dsp_params = dsp_params
        
        
class MixerControl(ttk.Frame):
    def __init__(self, channel: "MixerChannel", ctrl_type: MixerControlType, dsp_param: DspModuleParam, param_type: MixerParamType, name:str=None, 
                 on_change: callable=None, use_dsp_param_value=False, log: LogWriter = None, get_param_value: callable=None, 
                 size: int = None, pack_args: dict = None, channel_index: int = None, unit: MixerUnit = MixerUnit.NONE, frame_params: dict = None):
        super().__init__(channel, **frame_params)
        self.__channel = channel
        self.__dsp_param = dsp_param
        self.__param_type = param_type
        self.__on_change_handler = on_change
        self.__name = name if name else self.dsp_param.parent.parent.name #.replace("_", " ").title()
        self._value = None
        self.__size = size
        
        if channel_index is not None:
            self.__name = f"{self.__name}_{channel_index}"
            
        self.__ctrl = MixerControlRef(channel, self.name, ctrl_type, self)
        self.__log = log
        
        self.pack(side=LEFT, fill=Y, padx=0, **(pack_args if pack_args else {}))

        if get_param_value:
            self._value = get_param_value(use_dsp_param_value=use_dsp_param_value)
        
        if not self._value:
            if use_dsp_param_value:
                self._value = int(self.__dsp_param.value)
            else:
                value = self.dsprest.read_memory_int(self.__dsp_param.address)
                if value is not None:
                    self._value = value
                else:
                    warn(f"Failed to read initial value for {self.__dsp_param.name}, defaulting to 0.")
                    self._value = 0
        
        if ctrl_type == MixerControlType.KNOB or ctrl_type == MixerControlType.SLIDER:
            self.__value_var = ttk.DoubleVar(self, value=self.value, name=self.name)
        elif ctrl_type == MixerControlType.OPTIONS:
            self.__value_var = ttk.IntVar(self, value=self.value, name=self.name)
        elif ctrl_type == MixerControlType.BUTTON or ctrl_type == MixerControlType.TOGGLE:
            self.__value_var = ttk.BooleanVar(self, value=self.value, name=self.name)
        else:
            raise ValueError(f"Unsupported control type: {ctrl_type}")
        
        self.value_var.trace_add("write", self.__on_value_changed)
        
    @property
    def name(self):
        return self.__name
    
    @property
    def ctrl(self):
        return self.__ctrl
    
    @property
    def channel(self):
        return self.__channel
    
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
    def on_change_handler(self):
        return self.__on_change_handler
    
    def __on_value_changed(self, *args):
        self._on_value_changed(*args)
    
    def _on_value_changed(self, *args):
        """Overridable. Handle changes to the radio button value."""
        new_value = self.value_var.get()
        if new_value == self.value:
            info(f"Option[{self.dsp_param.name}] value {new_value} unchanged, skipping update.")
            return True
        
        self._value = new_value
        self.log.info(f"Option[{self.dsp_param.name}] changed to {new_value}.")
        
        result = False
        if self.on_change_handler:
            result = self.on_change_handler(self)
            
        if not result:
            try:
                warn(f"MixerControl [{self.name}] update not handled by parent, writing to DSP.")
                self.dsprest.write_memory(self.dsp_param.address, new_value)
            except Exception as ex:
                warn(f"Failed to write DSP value {new_value} to {self.dsp_param.name}: {ex}")
    

def get_one(*args):
    """Get the first non-None argument."""
    if args is None:
        return None
    
    for arg in args:
        if arg is not None:
            return arg
    return None


class MixerKnob(MixerControl):
    DEFAULT_SIZE = 50
    STYLE_NAME_VOLUME = "slider_volume"
    STYLE_NAME_EQ = "slider_eq"
    STYLE_NAME_LIMITER = "slider_limit"
    STYLE_NAME_GAIN = "slider_gain"
    STYLE_NAME_COMPRESSOR = "slider_comp"
    STYLE_NAME_GENERIC = "slider_generic"
    CUSTOM_STYLE: ttk.Style = None
    
    def __init__(self, parent: "Mixer", dsp_param: DspModuleParam = None, param_type: MixerParamType = MixerParamType.GENERIC, 
                 name:str=None, on_change: callable=None, size: int = None, min_value = 0.0, max_value = 1.0, unit: MixerUnit = MixerUnit.NONE, 
                 meter_params = MeterParams(), frame_params: dict = None):
        super().__init__(parent, MixerControlType.KNOB, dsp_param, param_type, name=name, on_change=on_change, size=size, frame_params = frame_params)
        self.__min_value = min_value
        self.__max_value = max_value

        self.__meter = ttk.Meter(self, 
                                 bootstyle=self.getvar("bootstyle"),
                                 metersize=size if size else MixerKnob.DEFAULT_SIZE, 
                                 variable=self.value_var,
                                 interactive=True,
                                 arcrange=(self.min_value, self.max_value),
                                 amountused=self.value,
                                 amounttotal=self.max_value,
                                **meter_params.__dict__)
        self.__meter.pack(side=TOP, fill=BOTH, expand=True)

    @property
    def dsp_param(self):
        return self.__dsp_param

    @property
    def value(self):
        return self._value
    
    @property
    def name(self):
        return self.__name
    
    @property
    def min_value(self):
        return self.__min_value
    
    @property
    def max_value(self):
        return self.__max_value


class MixerKnobParams(MixerControlParams):
    def __init__(self, name: str = None, dsp_param: DspModuleParam = None, param_type: MixerParamType = MixerParamType.GENERIC, 
                size: int = None, on_change: callable = None, unit: MixerUnit = MixerUnit.NONE,  frame_params: dict = None, 
                meter_params: MeterParams = MeterParams()):
        super().__init__(MixerControlType.KNOB, name=name, dsp_param=dsp_param, param_type=param_type, size=size, on_change=on_change, frame_params=frame_params)
        self.meter_params = meter_params





class MixerOptions(MixerControl):
    def __init__(self, channel: "MixerChannel", dsp_param: DspModuleParam, options: list[tuple[str,int]], name:str=None, on_change: callable=None,
                 use_param_value=False, unit: MixerUnit = MixerUnit.NONE, frame_params: dict = None):
        super().__init__(channel, MixerControlType.OPTIONS, dsp_param, MixerParamType.CHANNEL, name=name, on_change=on_change, 
                         use_dsp_param_value=use_param_value, unit=unit, frame_params=frame_params)

        for opt in options:
            radio = ttk.Radiobutton(self, bootstyle="toolbutton", state="", text=opt[0], value=opt[1], variable=self.value_var, var=self.value_var)
            radio.pack(side=TOP, fill=X, padx=10, pady=5)
            

            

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
    
    def __init__(self, channel: "MixerChannel", dsp_param: DspModuleParam = None, param_type: MixerParamType = MixerParamType.GENERIC, name:str=None, on_change: callable=None, 
                 increase_dir_up=True, size=350, use_param_value=False, channel_index = None, frame_params: dict = None, scale_params: dict = None):
        super().__init__(channel, MixerControlType.SLIDER, dsp_param, param_type, name=name, on_change=on_change, 
                         use_dsp_param_value=use_param_value, get_param_value=self.__get_param_value, size=size, channel_index=channel_index, frame_params=frame_params)
        self.__increase_dir_up = increase_dir_up

        # header label
        self.__hdr_label = ttk.Label(self, text=self.name, anchor=CENTER)
        self.__hdr_label.pack(side=TOP, fill=X, pady=10)

        # volume scale
        if self.param_type == MixerParamType.VOLUME:
            bootstyle = SUCCESS
        else:
            bootstyle = INFO

        style_name = self.get_style_name()
        if MixerSlider.CUSTOM_STYLE is None:
            MixerSlider.CUSTOM_STYLE = ttk.Style()
            create_custom_scale_style(MixerSlider.CUSTOM_STYLE, style_name, 40, colorname=bootstyle)
            
        self.__scale = ttk.Scale(
            master=self,
            orient=VERTICAL,
            length=size,
            style=style_name,
            from_=1.0 if self.__increase_dir_up else 0,
            to=0.0 if self.__increase_dir_up else 1.0,
            variable=self.value_var,
            bootstyle=bootstyle,
            **scale_params
        )
        self.__scale.pack()

        self.__val_label = ttk.Label(master=self, text=self.value_text)
        self.__val_label.pack(pady=10)
        
    @property
    def value_text(self):
        if self.value is None:
            return "N/A"
        else:
            return f"{int(self.value * 100)}%"
        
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
    

class MixerSliderParams(MixerControlParams):
    def __init__(self, dsp_param: DspModuleParam = None, param_type: MixerParamType = MixerParamType.GENERIC, name:str=None, on_change: callable=None, 
                 increase_dir_up=True, size=MixerSlider.DEFAULT_SIZE, use_param_value=False, channel_index = None, unit: MixerUnit = MixerUnit.NONE,
                 frame_params: dict = None, scale_params: ScaleParams = ScaleParams()):
        super().__init__(MixerControlType.SLIDER, name=name, dsp_param=dsp_param, param_type=param_type, on_change=on_change, 
                         increase_dir_up=increase_dir_up, size=size, use_param_value=use_param_value, channel_index=channel_index, frame_params=frame_params)
        self.increase_dir_up = increase_dir_up
        self.scale_params = scale_params if scale_params else ScaleParams()
    
    
    
    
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


class MixerChannel(ttk.Frame):
    def __init__(self, parent: "Mixer", name: str):
        super().__init__(parent)
        self.__parent = parent
        self.__name = name
        self.__log = LogWriter(source=self, name=f"{parent.log.name}.{self.name}")
        self.__ctrls: list[MixerControl] = []
        
        self.__hdr_label = ttk.Label(self, text=self.__name, anchor=CENTER)
        self.__hdr_label.pack(side=TOP, fill=X, pady=5)
        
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
        # ctrl.ctrl_inst.pack(fill=BOTH, padx=5, pady=5)

    @property
    def controls(self):
        return self.__ctrls


class Mixer(ttk.Frame):
    def __init__(self, parent: TyefiScene):
        super().__init__(parent, padding=20)
        self.__parent = parent
        self.__log = LogWriter(source=self, name=f"{parent.log.name}.mixer")
        self.__channels: dict[str, MixerChannel] = {}
        self.pack(fill=BOTH, expand=YES)
        
    @property
    def ui(self):
        return self.__parent.ui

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
    def log(self):
        return self.__log if self.__log else self.__parent.log
    
    def add_channel(self, name: str, params: MixerControlParams | list[MixerControlParams]):
        if name is None:
            name = f"channel{len(self.__channels) + 1}"
        
        if isinstance(params, MixerControlParams):
            params = [params]

        channel = MixerChannel(self, name)
        channel.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)
        dsp_param_count = 0
        
        ctrl_sizes = None
        
        if len(params) > 1:
            # calculate space for each control so they fit nicely in one stack
            ctrl_sizes = []
            
            for ctrl_params in params:
                if ctrl_params.ctrl_type == MixerControlType.KNOB:
                    ctrl_sizes.append(50)
                elif ctrl_params.ctrl_type == MixerControlType.SLIDER:
                    ctrl_sizes.append(MixerSlider.DEFAULT_SIZE)
                elif ctrl_params.ctrl_type == MixerControlType.TOGGLE:
                    ctrl_sizes.append(40)
                elif ctrl_params.ctrl_type == MixerControlType.BUTTON:
                    ctrl_sizes.append(40)
                elif ctrl_params.ctrl_type == MixerControlType.OPTIONS:
                    ctrl_sizes.append(100)
                else:
                    error(f"Unsupported MixerControlType: {ctrl_params.ctrl_type} for parameter {ctrl_params.dsp_param.name}")
                    return None
        
        ictrl = 0
                    
        for ctrl_params in params:
            dsp_params = ctrl_params.extract_dsp_params(self.schema)
            
            if not dsp_params:
                dsp_params = [None]
                
            dsp_param_count = len(dsp_params)
            ich_index = 0 if dsp_param_count > 1 else None

            for dsp_param in dsp_params:
                ctrl: MixerControlRef = None
                if ctrl_params.ctrl_type == MixerControlType.KNOB:
                    ctrl = MixerKnob(channel, dsp_param=dsp_param, param_type=ctrl_params.param_type, name=ctrl_params.name, on_change=self.update_value, **ctrl_params.kwargs)
                elif ctrl_params.ctrl_type == MixerControlType.SLIDER:
                    ctrl = MixerSlider(channel, dsp_param=dsp_param, param_type=ctrl_params.param_type, on_change=self.update_value, size=ctrl_sizes[ictrl] if ctrl_sizes else MixerSlider.DEFAULT_SIZE, channel_index=ich_index, **ctrl_params.kwargs)
                elif ctrl_params.ctrl_type == MixerControlType.TOGGLE:
                    pass
                elif ctrl_params.ctrl_type == MixerControlType.OPTIONS:
                    ctrl = MixerOptions(channel, dsp_param=dsp_param, name=ctrl_params.name, options=ctrl_params.options, on_change=self.update_value, use_param_value=False, **ctrl_params.kwargs)
                elif ctrl_params.ctrl_type == MixerControlType.BUTTON:
                    pass
                else:
                    error(f"Unsupported MixerControlType: {ctrl_params.ctrl_type} for parameter {ctrl_params.dsp_param.name}")
            
                if ctrl is not None:
                    self.setvar(ctrl.name, str(ctrl.value))
                    channel.add_control(ctrl)
                    ictrl += 1
                    if ich_index is not None:
                        ich_index += 1
                else:
                    self.log.error(f"Failed to create control for channel {name} with DSP parameter {dsp_param.name}.")

    def add_channels(self, channels: list[MixerChannelParams]):
        """Add multiple channels to the mixer."""
        for channel_params in channels:
            self.add_channel(channel_params.name, channel_params.dsp_params)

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
        