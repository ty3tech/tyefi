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


class DspParamRef:
    def __init__(self, module_name: str, param_name: str, max_results = None):
        self.module_name = module_name
        self.param_name = param_name
        self.max_results = max_results


class MixerControlParams:
    def __init__(self, name: str, ctrl_type: MixerControlType, dsp_param: DspModuleParam | DspParamRef, param_type: MixerParamType, size: int = None, on_change: callable = None, **kwargs):
        self.ctrl_type = ctrl_type
        self.dsp_param = dsp_param
        self.param_type = param_type
        self.name = name
        self.on_change = on_change
        self.size = size

        if kwargs is not None and len(kwargs) > 0:
            for key in kwargs:
                setattr(self, key, kwargs[key])
        
    def extract_dsp_params(self, schema: DspSchema) -> list[DspModuleParam]:
        """Extract DSP parameters from the schema based on the provided references."""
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
                 init_args: dict = None, pack_args: dict = None, channel_index: int = None):
        super().__init__(channel, **(init_args if init_args else {}))
        self.__channel = channel
        self.__dsp_param = dsp_param
        self.__param_type = param_type
        self.__on_change_handler = on_change
        self.__name = name if name else self.dsp_param.parent.parent.name #.replace("_", " ").title()
        self._value = None
        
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
    


class MixerKnob(ttk.Frame):
    def __init__(self, parent: "Mixer", dsp_param: DspModuleParam, param_type: MixerParamType, name:str=None, on_change: callable=None):
        super().__init__(parent)
        self.__parent = parent
        self.__type = param_type
        self.__dsp_param = dsp_param
        self._value = dsp_param.value
        self.__on_change_handler = on_change
        self.__name = name if name else self.dsp_param.parent.parent.name.replace("_", " ").title()

    @property
    def dsp_param(self):
        return self.__dsp_param

    @property
    def value(self):
        return self._value

class MixerOptions(MixerControl):
    def __init__(self, channel: "MixerChannel", dsp_param: DspModuleParam, options: list[tuple[str,int]], name:str=None, on_change: callable=None,
                 use_param_value=False):
        super().__init__(channel, MixerControlType.OPTIONS, dsp_param, MixerParamType.CHANNEL, name=name, on_change=on_change, use_dsp_param_value=use_param_value)
        # self.__channel = channel
        # self.__dsp_param = dsp_param
        # self.__value = dsp_param.value
        # self.__on_change_handler = on_change
        # self.__name = name if name else self.dsp_param.parent.parent.name.replace("_", " ").title()
        # self.__ctrl = MixerControlRef(channel, self.name, MixerControlType.OPTIONS, self)

        # self.pack(side=LEFT, fill=Y, padx=10)

        # if use_param_value:
        #     self.__value = int(self.__dsp_param.value)
        # else:
        #     value = self.dsprest.read_memory_int(self.__dsp_param.address)
        #     if value is not None:
        #         self.__value = value
        #     else:
        #         warn(f"Failed to read initial value for {self.__dsp_param.name}, defaulting to 0.")
        #         self.__value = 0
        
        # self.__val_var = ttk.IntVar(self, value=self.value, name=self.name)

        for opt in options:
            radio = ttk.Radiobutton(self, bootstyle="toolbutton", state="", text=opt[0], value=opt[1], variable=self.value_var, var=self.value_var)
            radio.pack(side=TOP, fill=X, padx=10, pady=5)
            
        # self.value_var.trace_add("write", self.__on_value_changed)
            
    # @property
    # def name(self):
    #     return self.__name
    
    # @property
    # def ctrl(self):
    #     return self.__ctrl
    
    # @property
    # def dsp_param(self):
    #     return self.__dsp_param
    
    # @property
    # def channel(self):
    #     return self.__channel
    
    # @property
    # def mixer(self):
    #     return self.channel.mixer
    
    # @property
    # def parent(self):
    #     return self.__channel
    
    # @property
    # def log(self):
    #     return self.mixer.log if self.mixer.log else self.__channel.log
    
    # @property
    # def value(self):
    #     return self.__value
    
    # @property
    # def ui(self):
    #     return self.mixer.ui

    # @property
    # def dsprest(self):
    #     return self.ui.dsprest

    # @property
    # def schema(self):
    #     return self.ui.dspschema
    
    # def _on_value_changed(self, *args):
    #     """Handle changes to the radio button value."""
    #     new_value = self.value_var.get()
    #     if new_value == self.__value:
    #         info(f"Option[{self.__dsp_param.name}] value {new_value} unchanged, skipping update.")
    #         return True
        
    #     self.__value = new_value
    #     self.log.info(f"Option[{self.__dsp_param.name}] changed to {new_value}.")
        
    #     result = False
    #     if self.__on_change_handler:
    #         result = self.__on_change_handler(self)
            
    #     if not result:
    #         try:
    #             warn(f"Option[{self.__dsp_param.name}] update not handled by parent, writing to DSP.")
    #             self.dsprest.write_memory(self.__dsp_param.address, new_value)
    #         except Exception as ex:
    #             warn(f"Failed to write DSP value {new_value} to {self.__dsp_param.name}: {ex}")
    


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
    
    def __init__(self, channel: "MixerChannel", dsp_param: DspModuleParam, param_type: MixerParamType, name:str=None, on_change: callable=None, 
                 increase_dir_up=True, length=350, use_param_value=False, channel_index = None):
        super().__init__(channel, MixerControlType.SLIDER, dsp_param, param_type, name=name, on_change=on_change, 
                         use_dsp_param_value=use_param_value, get_param_value=self.__get_param_value, channel_index=channel_index)
        
        # self.__parent = channel
        # self.__param_type = param_type
        # self.__param = dsp_param
        # self.__value = dsp_param.value
        # self.__on_change_handler = on_change
        self.__increase_dir_up = increase_dir_up
        # self.__name = name if name else self.dsp_param.parent.parent.name.replace("_", " ").title()
        # self.__log = LogWriter(source=self, name=f"{channel.log.name}.{self.name}")
        # self.__ctrl = MixerControlRef(channel, self.name, MixerControlType.SLIDER, self)

        container = self
        # container.pack(side=LEFT, fill=Y, padx=10)

        # header label
        self.__hdr_label = ttk.Label(container, text=self.name, anchor=CENTER)
        self.__hdr_label.pack(side=TOP, fill=X, pady=10)

        # volume scale
        if self.param_type == MixerParamType.VOLUME:
            bootstyle = SUCCESS
        else:
            bootstyle = INFO

        # if use_param_value:
        #     self.__value = amplification2percent(self.__param.value)
        # else:
        #     value = self.dsprest.read_memory_float(self.__param.address)
        #     if value is not None:
        #         self.__value = amplification2percent(value) / 100
                
        style_name = self.get_style_name()
        if MixerSlider.CUSTOM_STYLE is None:
            MixerSlider.CUSTOM_STYLE = ttk.Style()
            create_custom_scale_style(MixerSlider.CUSTOM_STYLE, style_name, 40, colorname=bootstyle)
            # MixerSlider.CUSTOM_STYLES[style_name] = style
            
        self.__scale = ttk.Scale(
            master=container,
            orient=VERTICAL,
            length=length,
            style=style_name,
            from_=1.0 if self.__increase_dir_up else 0,
            to=0.0 if self.__increase_dir_up else 1.0,
            # value=self.__value,
            variable=self.value_var,
            # command=self.__on_value_changed,
            bootstyle=bootstyle,
        )
        self.__scale.pack()

        self.__val_label = ttk.Label(master=container, text=self.value_text)
        self.__val_label.pack(pady=10)
        
    # @property
    # def name(self):
    #     return self.__name
    
    # @property
    # def ctrl(self):
    #     return self.__ctrl
    
    # @property
    # def channel(self):
    #     return self.__parent
    
    # @property
    # def mixer(self):
    #     return self.__parent.mixer
    
    # @property
    # def parent(self):
    #     return self.__parent
    
    # @property
    # def log(self):
    #     return self.__log if self.__log else self.__parent.log
    
    # @property
    # def dsp_param(self):
    #     return self.__param
    
    # @property
    # def value(self):
    #     return self.__value
    
    # @property
    # def ui(self):
    #     return self.mixer.ui

    # @property
    # def schema(self):
    #     return self.ui.dspschema
    
    # @property
    # def dsprest(self):
    #     return self.ui.dsprest
    
    # @property
    # def param_type(self) -> MixerParamType:
    #     return self.__param_type
    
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
    
        if self.param_type == MixerParamType.VOLUME:
            return f"{MixerSlider.STYLE_NAME_VOLUME}.Vertical.TScale"
        elif self.param_type == MixerParamType.EQ:
            return f"{MixerSlider.STYLE_NAME_EQ}.Vertical.TScale"
        elif self.param_type == MixerParamType.GAIN:
            return f"{MixerSlider.STYLE_NAME_GAIN}.Vertical.TScale"
        elif self.param_type == MixerParamType.COMPRESSOR:
            return f"{MixerSlider.STYLE_NAME_COMPRESSOR}.Vertical.TScale"
        elif self.param_type == MixerParamType.LIMITER:
            return f"{MixerSlider.STYLE_NAME_LIMITER}.Vertical.TScale"
        elif self.param_type == MixerParamType.GENERIC:
            return f"{MixerSlider.STYLE_NAME_GENERIC}.Vertical.TScale"
        else:
            error(f"Unsupported band type for style: {self.param_type}")
            return f"{MixerSlider.STYLE_NAME_VOLUME}.Vertical.TScale"
    
    # def _on_value_changed(self, new_value: str):
    #     """Handle changes to the scale value."""
    #     value = float(new_value)
    #     self._value = value
        
    #     self.__val_label.config(text=self.value_text)
        
    #     result = False
    #     if self.on_change_handler:
    #         result = self.on_change_handler(self)
            
    #     if not result:
    #         try:
    #             warn(f"EqBand[{self.dsp_param.name}] update not handled by parent, writing to DSP.")
    #             self.dsprest.write_memory(self.dsp_param.address, percent2amplification(self.value * 100))
    #         except Exception as ex:
    #             warn(f"Failed to write DSP value {self.__value} to {self.dsp_param.name}: {ex}")
    
    
    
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
        self.__bands: list[MixerSlider] = []
        self.__sliders: list[MixerSlider] = []
        self.__knobs: list[MixerKnob] = []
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
        
        ictrl = 0
                    
        for ctrl_params in params:
            dsp_params = ctrl_params.extract_dsp_params(self.schema)
            
            if not dsp_params:
                self.log.error(f"No DSP parameters found for channel {name} control {ctrl_params.name}.")
                return None
            
            if dsp_param_count > 0 and len(dsp_params) != dsp_param_count:
                self.log.error(f"Channel {name} has inconsistent DSP parameters: expected {dsp_param_count}, found {len(dsp_params)} for control {ctrl_params.name}. If a channel has multiple params, they must correspond to the same number of controls, e.g. volume and pan, eq freq and gain, etc.")
                return None
                
            dsp_param_count = len(dsp_params)
            ich_index = 0 if dsp_param_count > 1 else None

            for dsp_param in dsp_params:
                ctrl: MixerControlRef = None
                if ctrl_params.ctrl_type == MixerControlType.KNOB:
                    pass
                elif ctrl_params.ctrl_type == MixerControlType.SLIDER:
                    ctrl = MixerSlider(channel, dsp_param, ctrl_params.param_type, on_change=self.update_value, length=ctrl_sizes[ictrl] if ctrl_sizes else MixerSlider.DEFAULT_SIZE, channel_index=ich_index)
                    # ctrl = MixerControl(channel, ctrl_param.name, ctrl_param.ctrl_type, slider)
                    # slider = self.__add_slider(channel, ctrl_params, dsp_param, ctrl_sizes[ictrl] if ctrl_sizes else None)
                elif ctrl_params.ctrl_type == MixerControlType.TOGGLE:
                    pass
                elif ctrl_params.ctrl_type == MixerControlType.OPTIONS:
                    ctrl = MixerOptions(channel, dsp_param, name=ctrl_params.name, options=ctrl_params.options, on_change=self.update_value, use_param_value=False)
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
        