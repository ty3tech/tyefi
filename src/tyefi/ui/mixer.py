from typing import Literal, Callable
from tyefi.ui.__init__ import *
from tyefi.ui.main import *
from tyefi.ui.styling import *
from tyefi.ui.widgets import *
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tyefi.dsp.schema import *
from tyefi.ui.color import *
from tyefi.ui.meter import *

import matplotlib
matplotlib.use('TkAgg')

# from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from matplotlib.axes import Axes
import numpy as np
import matplotlib.pyplot as plt
from concurrent.futures import Future 
from PIL import ImageTk, Image





class MixerLayoutModes(Enum):
    GRID = 0,
    PACK = 1,
    DEFAULT = 0,

class MixerChannelType(Enum):
    LEVEL = "level"
    LIMIT = "limit"
    GAIN = "gain"
    EQ = "eq"
    CHANNEL = "channel"

class MixerCurve(Enum):
    LIN = "lin"
    LOG = "log"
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
    LABEL = "label"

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
    DELAY = "delay"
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


class ValueTextFormat(Enum):
    INCLUDE_UNIT = 0
    EXCLUDE_UNIT = 1
    SEPARATE_UNIT = 2
    ONLY_UNIT = 3


def get_mixer_value_text(value: float | int | bool | str | tk.Variable, unit: MixerUnit, unit_format=ValueTextFormat.INCLUDE_UNIT) -> str | tuple[str, str]:
    if value is None:
        return "N/A"
    elif isinstance(value, tk.Variable):
        value = value.get()

    value_str = None
    unit_str = None
    
    if unit == MixerUnit.DB:
        unit_str = "dB"
        value_str = f"{value:.2f}"
    elif unit == MixerUnit.PERCENT:
        unit_str = "%"
        value_str = f"{int(value * 100)}"
    elif unit == MixerUnit.FREQUENCY:
        if value < 1000:
            unit_str = "Hz"
            value_str = f"{value:.0f}"
        else:
            unit_str = "kHz"
            value_str = f"{value / 1000:.2f}"
    elif unit == MixerUnit.HERTZ:
        unit_str = "Hz"
        value_str = f"{value:.0f}"
    elif unit == MixerUnit.KILOHERTZ:
        unit_str = "kHz"
        value_str = f"{value:.0f}"

    if value_str is not None:
        if unit_format == ValueTextFormat.INCLUDE_UNIT and unit_str is not None:
            return f"{value_str} {unit_str}"
        elif unit_format == ValueTextFormat.EXCLUDE_UNIT:
            return value_str
        elif unit_format == ValueTextFormat.SEPARATE_UNIT and unit_str is not None:
            return (value_str, unit_str)
        elif unit_format == ValueTextFormat.ONLY_UNIT:
            return unit_str
        else:
            return value_str
    
    if isinstance(value, str):
        return value
    elif isinstance(value, float):
        return f"{value:.2f}"
    elif isinstance(value, int):
        return f"{value}"
    elif isinstance(value, bool):
        return "On" if value else "Off"
    else:
        warn(f"get_mixer_value_text: Unsupported value type {type(value)} for value text formatting.")
        return str(value)


class MixerComponent:
    def __init__(self, parent: "MixerComponent", *args, **kwargs):
        self.__parent = parent
        super().__init__(*args, **kwargs)
    
    @property
    def parent(self) -> "MixerComponent":
        if not hasattr(self, "_MixerComponent__parent"):
            raise ValueError(f"{self.__class__.__name__} has no parent set.")
        return self.__parent

    @property
    def mixer(self):
        return self.parent.mixer
    
    @property
    def schema(self):
        return self.parent.dspschema
    
    @property
    def dsprest(self):
        return self.parent.dsprest
    
    @property
    def orientation(self):
        return self.parent.orientation

    @property
    def ui(self):
        return self.parent.ui

    @property
    def schema(self):
        return self.parent.dspschema
    
    @property
    def dsprest(self):
        return self.parent.dsprest
    
    @property
    def dsp_profile(self):
        return self.parent.dsp_profile
    


class MixerControlParams(Params):
    def __init__(self, ctrl_type: MixerControlType = MixerControlType.UNKNOWN, name: str = None, names: list[str]=None, dsp_param: DspValueNode | DspParamRef = None,
                param_type: MixerParamType = MixerParamType.GENERIC, size: int = None, curve: MixerCurve = MixerCurve.LIN, on_change: callable = None, 
                bootstyle: str = DEFAULT, get_param_value: callable = None, value=None, unit: MixerUnit = MixerUnit.NONE, frame_params: dict = None, 
                pack_params: dict = None, use_dsp_param_value = True, sync_dsp_param = False, ctrl_index: int = -1, log: LogWriter = None, label: str=None, 
                show_field_label=True, is_visible: bool | Callable[["MixerControl"], bool]=True, require_transaction=False, update_dsp=True,
                refresh_channel=False, **kwargs):
        super().__init__(**kwargs)
        
        self.ctrl_type = ctrl_type
        self.dsp_param = dsp_param
        self.param_type = param_type
        self.name = name
        self.names = names
        self.on_change = on_change
        self.bootstyle = bootstyle
        self.size = size
        self.curve = curve
        self.frame_params = frame_params
        self.unit = unit
        self.get_param_value = get_param_value
        self.value = value
        self.pack_params = pack_params
        # if true, control will take it's initial value from the provided dsp_param instead of fetching it from the dsp api
        self.use_dsp_param_value = use_dsp_param_value
        # if true, the control will attempt to keep the dsp_param in sync with the control value, meaning 
        # if the dsp_param value changes externally, the control will update to reflect that change and vice-versa. 
        self.sync_dsp_param = sync_dsp_param
        self.ctrl_index = ctrl_index
        self.log = log
        self.label = label
        self.show_field_label = show_field_label
        self.is_visible = is_visible
        self.refresh_channel = refresh_channel
        self.require_transaction = require_transaction
        self.update_dsp = update_dsp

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
        

        
        
class MixerControl(MixerComponent, TyefiWidget):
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
        self.__label = params.label if params.label else params.name
        self.__refresh_channel = params.refresh_channel
        self.__sync_dsp_param = params.sync_dsp_param
        self.__require_transaction = params.require_transaction
        self.__update_dsp = params.update_dsp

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
        
        super().__init__(channel, channel.body, **(params.frame_params if params.frame_params else {}))
        
        if isinstance(params.is_visible, bool):
            self.__is_visible = params.is_visible
            self.__is_visible_callback = None
        else:
            self.__is_visible_callback = params.is_visible
            self.__is_visible = self.__is_visible_callback(self)
            
        self.__on_visible_changed = Event("on_visible_changed")
        self.__on_value_changed_event = Event("on_value_changed")

        self.__ctrl = MixerControlRef(channel, self.name, self.ctrl_type, self)
        self.__log = params.log

        if params.get_param_value:
            self._value = params.get_param_value(use_dsp_param_value=params.use_dsp_param_value)

        if self._value is None and params.value is not None:
            self._value = params.value
            
        if self.dsp_param is not None and isinstance(self.dsp_param, DspParamRef):
            dsp_param = self.schema.find_module_param(self.dsp_param.module_name, self.dsp_param.param_name)
            if dsp_param is not None:
                self.__dsp_param = dsp_param
            else:
                self.log.warn(f"Failed to find DSP parameter {self.dsp_param.module_name}.{self.dsp_param.param_name}, defaulting to 0.")   
                self.__dsp_param = None 
                
        if self._value is None and self.dsp_param is not None:
            if params.use_dsp_param_value:
                self._value = self.dsp_param.value
            else:
                value = self.dsprest.read_memory_float(self.dsp_param.address)
                if value is not None:
                    self._value = value
                else:
                    self.log.warn(f"Failed to read initial value for {self.dsp_param.name}, defaulting to 0.")
                    self._value = 0

        if self._value is None:
            self._on_no_value_detected()
        else:
            if self.curve == MixerCurve.AMP:
                self._value = amplification2linear(self._value)
            elif self.curve == MixerCurve.LIN:
                self._value = float(self._value)
            elif self.curve == MixerCurve.INT:
                self._value = int(self._value)
            elif self.curve == MixerCurve.BOOL:
                self._value = bool(self._value)

            if self.dsp_param is not None:
                self.log.info(f"MixerControl[{self.name}]: DSP_PARAM[{self.dsp_param.name}]={self._value}")
            else:
                self.log.info(f"MixerControl[{self.name}]={self._value}")
        
        self.__value_var = None
        self.__update_value_var_from_dsp()
        
        if self.on_change_handler is None:
            self.__on_change_handler = self._on_value_changed
        
        if self.value_var is not None:
            self.value_var.trace_add("write", self.on_change_handler)
            
        self.__value_text_var = ttk.StringVar(self, value=self.value_text)
        
        if self.sync_dsp_param and self.dsp_param is not None and isinstance(self.dsp_param, DspValueNode):
            self.dsp_param.on_value_changed.subscribe(self, self.__on_dsp_param_changed)
            
        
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
    def log(self):
        return self.__log if self.__log else self.parent.log
    
    def __update_value_var_from_dsp(self, new_value=None):
        if new_value is None:
            new_value = self.value
        if new_value is None and self.dsp_param is not None:
            new_value = self.dsp_param.value
        
        if self.ctrl_type == MixerControlType.KNOB:
            # Knob uses the amountusedvar from the Meter widget for its value_var
            if self.value_var is None:
                self.__value_var = None
            else:
                self.value_var.set(float(new_value))
        elif self.ctrl_type == MixerControlType.SLIDER:
            if self.value_var is None:
                self.__value_var = ttk.DoubleVar(self, value=float(new_value))
            else:
                self.value_var.set(float(new_value))
        elif self.ctrl_type == MixerControlType.OPTIONS or self.ctrl_type == MixerControlType.TOGGLE:
            if self.value_var is None:
                self.__value_var = ttk.IntVar(self, value=int(new_value))
            else:
                self.value_var.set(int(new_value))
        elif self.ctrl_type == MixerControlType.BUTTON:
            if self.value_var is None:
                self.__value_var = ttk.BooleanVar(self, value=bool(new_value))
            else:
                self.value_var.set(bool(new_value))
        elif self.ctrl_type == MixerControlType.SPINBOX or self.ctrl_type == MixerControlType.LABEL:
            if self.value_var is None:
                self.__value_var = ttk.StringVar(self, value=str(new_value))
            else:
                self.value_var.set(str(new_value))
        else:
            raise ValueError(f"Unsupported control type: {self.ctrl_type}")
    
    def _on_no_value_detected(self):
        raise ValueError(f"Control [{self.name}] has no initial value set, and no dsp_param or value provided.")
    
    def __change_visibility(self, is_visible: bool, force=False):
        """Change the visibility of the control."""
        if is_visible == self.__is_visible and not force:
            return
        self.__is_visible = is_visible
        if self.on_visible_changed.has_subscribers:
            self.on_visible_changed.emit(source=self, old_value=not self.__is_visible, new_value=self.__is_visible)

        if is_visible:
            if self.parent.layout_mode == MixerLayoutModes.PACK:
                self.pack()
            elif self.parent.layout_mode == MixerLayoutModes.GRID:
                self.grid()
            else:
                self.log.warn(f"MixerControl[{self.name}]: Unknown layout mode {self.parent.layout_mode}, cannot change visibility.")
        else:
            if self.parent.layout_mode == MixerLayoutModes.PACK:
                self.pack_forget()
            elif self.parent.layout_mode == MixerLayoutModes.GRID:
                self.grid_forget()
            else:
                self.log.warn(f"MixerControl[{self.name}]: Unknown layout mode {self.parent.layout_mode}, cannot change visibility.")
    
    @property
    def is_visible(self):
        if self.__is_visible_callback is not None:
            return self.__is_visible_callback(self)
        else:
            return self.__is_visible
    @is_visible.setter
    def is_visible(self, value: bool):
        if isinstance(self.__is_visible, bool):
            self.__change_visibility(value)
        else:
            raise ValueError("Cannot set is_visible when it is a callable.")
            
    @property
    def on_visible_changed(self):
        return self.__on_visible_changed
    
    @property
    def on_value_changed(self) -> Event:
        return self.__on_value_changed_event
    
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
        
        # TODO: need to sort this out. if control uses value_var, should _value be omitted? 
        # or should the two stay in sync, or allow them to differ?? which is the source of truth???
        # if we're keeping them in sync, we need control type awareness here to determine how to
        # handle the value from the value_var (e.g. bool vs int vs float)
        # if self.value_var is not None:
        #     if self._value != self.value_var.get():
        #         self.log.warn(f"MixerControl[{self.name}] value mismatch between internal _value ({self._value}) and value_var ({self.value_var.get()}). Using value_var.")
        #         self._value = self.value_var.get()
        
        return self._value
    
    @property
    def value_var(self):
        return self.__value_var
    
    @property
    def value_text(self):
        return get_mixer_value_text(self.value, self.unit)
    
    @property
    def value_text_var(self):
        return self.__value_text_var
    
    @property
    def size(self):
        return self.__size if self.__size is not None else 0
    
    @property
    def sync_dsp_param(self):
        return self.__sync_dsp_param
    
    @property
    def unit(self):
        return self.__unit
    
    @property
    def on_change_handler(self):
        return self.__on_change_handler
    
    @property
    def require_transaction(self):
        return self.__require_transaction
    
    @property
    def update_dsp(self):
        return self.__update_dsp
    
    def refresh(self, force=False):
        # re-evaluate visibility
        # if self.sync_dsp_param and self.dsp_param is not None:
        #     if self.dsp_param.value != self.value or (self.value_var is not None and self.value_var.get() != self.dsp_param.value):
        #         self.log.info(f"MixerControl[{self.name}] detected external DSP param change, updating control value to {self.dsp_param.value}")
        #         self._value = self.dsp_param.value
        #         self.__update_value_var_from_dsp()
        self.__change_visibility(self.is_visible, force=force)
        
    def __on_dsp_param_changed(self, eargs):
        if self.sync_dsp_param and self.dsp_param is not None:
            if self.value_var is not None:
                self.__update_value_var_from_dsp(new_value=eargs.new_value)
            else:
                self._value = eargs.new_value
                            
            # a bit hackey but setting the value_var triggers an on_value_changed,
            # and if _value matches it, it will think the value didn't change and skip
            # the dsp update, so we need to either not set it, or make sure to set it last
            
            if self.__refresh_channel:
                self.channel.refresh()
            else:
                self.refresh()

            self.on_value_changed.emit(source=self, old_value=eargs.old_value, new_value=eargs.new_value)

    def _get_value_var(self):
        return self.value_var.get() if self.value_var is not None else None
    
    def _on_value_changed(self, *args):
        self.__on_value_changed()
    
    def __on_value_changed(self, old_value=None, new_value=None):
        """Overridable. Handle changes to the widget value."""
        if old_value is None:
            old_value = self._value
        
        if new_value is None:
            if self.value_var is not None:
                new_value = self._get_value_var()

        if new_value is None and self.dsp_param is not None:
            new_value = self.dsp_param.value
            
        if new_value is None:
            self.log.warn(f"Option[{self.name}] new value is None, skipping update.")
            return True
        
        if new_value == old_value:
            self.log.info(f"Option[{self.name}] value {new_value} unchanged, skipping update.")
            return True
    
        self._value = new_value

        self.log.info(f"{self.__class__.__name__}[{self.name}] changed to {self.value}.")

        result = False
        if self.on_change_handler is not None and self.on_change_handler != self._on_value_changed:
            result = self.on_change_handler(self)
            
        if not result and self.update_dsp:
            try:
                # if self.on_change_handler and self.on_change_handler != self.__on_value_changed:
                #     self.log.info(f"MixerControl [{self.name}] update not handled by on_change_handler, writing to DSP.")
                if self.mixer.update_value(self):
                    self.log.info(f"MixerControl [{self.name}] updated DSP successfully.")
                    
                    if self.sync_dsp_param and self.dsp_param is not None:
                        self.dsp_param.on_value_changed.suppress(self)
                        self.dsp_param.value = self.value
                        self.dsp_param.on_value_changed.release(self)

                    if self.__refresh_channel:
                        self.channel.refresh()
                    else:
                        self.refresh()
                else:
                    self.log.warn(f"MixerControl [{self.name}] failed to update DSP.")
            except Exception as ex:
                self.log.warn(f"Failed to write DSP value {new_value} to {self.dsp_param.name}: {ex}")

        self.value_text_var.set(self.value_text)
        
        self.on_value_changed.emit(source=self, old_value=old_value, new_value=self.value)
    
    def get_dsp_param_value(self, use_dsp_param_value=False, read_from_dsp=False):
        value = None
        
        if use_dsp_param_value and self.dsp_param is not None:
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
                value = int(value)
            elif self.curve == MixerCurve.BOOL:
                value = 1 if value else 0
            elif self.curve == MixerCurve.LIN:
                value = float(value)
        
        return value
    

    

def get_one(*args):
    """Get the first non-None argument."""
    if args is None:
        return None
    
    for arg in args:
        if arg is not None:
            return arg
    return None



class CheckbuttonParams(Params):
    def __init__(self, bootstyle: str=None, textvariable: ttk.StringVar=None, text: str=None, variable: ttk.BooleanVar=None, **kwargs):
        super().__init__(self, **kwargs)
        self.bootstyle = bootstyle
        self.textvariable=textvariable
        self.text = text
        self.variable = variable

class MixerToggleParams(MixerControlParams):
    def __init__(self, base_params: MixerControlParams = None, cb_params: CheckbuttonParams = None, active_text: str = None, inactive_text: str=None,
                invert_value=False):
        base_params = base_params if base_params else MixerControlParams()
        base_params.ctrl_type = MixerControlType.TOGGLE
        super().__init__(**base_params.kwargs)
        self.cb_params = cb_params
        self.active_text = active_text
        self.inactive_text = inactive_text
        self.invert_value = invert_value

class MixerToggle(MixerControl):
    def __init__(self, parent: "MixerChannel", params: MixerToggleParams):
        self.__active_text = params.active_text
        self.__inactive_text = params.inactive_text

        super().__init__(parent, params)
        
        # TODO: implement invert_value
        cb_params = params.cb_params.clone() if params.cb_params is not None else CheckbuttonParams()
        cb_params.set("textvariable", self.value_text_var if params.show_field_label else None)
        cb_params.set("variable", self.value_var)
        cb_params.set("bootstyle", "success-outline-toolbutton")
        
        self.__toggle_btn = ttk.Checkbutton(self, **cb_params.kwargs)
        self.__toggle_btn.pack(side=TOP, padx=5, pady=5)
    
    @property
    def value_text(self):
        if self.value and self.__active_text is not None:
            return self.__active_text
        elif not self.value and self.__inactive_text is not None:
            return self.__inactive_text
        else:
            return self.label if self.label else (self.name if self.name else "On" if self.value else "Off")




class MixerButtonParams(MixerControlParams):
    def __init__(self, base_params: MixerControlParams = MixerControlParams(ctrl_type=MixerControlType.BUTTON), 
                command: Callable[["MixerButton"], None]=None, btn_params: ButtonParams=None):
        base_params.ctrl_type = MixerControlType.BUTTON
        super().__init__(**base_params.kwargs)
        self.command = command
        self.btn_params = btn_params

class MixerButton(MixerControl):
    def __init__(self, parent: "MixerChannel", params: MixerButtonParams = MixerButtonParams()):
        super().__init__(parent, params)
        self.__command = params.command

        btn_params = params.btn_params.clone() if params.btn_params is not None else ButtonParams()
        btn_params.set("text", self.label if params.show_field_label else None)
        btn_params.set("textvariable", self.value_text_var if params.show_field_label else None)
        btn_params.set("bootstyle", "default")
        btn_params.set("command", self._on_btn_clicked)
        
        self.__button = ttk.Button(self, **btn_params.kwargs)
        self.__button.pack(side=TOP, padx=5, pady=5)
    
    def _on_btn_clicked(self, *args):
        if self.__command is not None:
            if self.__command(self) == "break":
                return

        if self.on_change_handler is not None:
            if self.on_change_handler(self):
                return

        if self.value_var is not None:
            # toggle boolean value if no handler provided
            current_value = self.value_var.get()
            if isinstance(current_value, bool):
                self.value_var.set(not current_value)

    def _on_no_value_detected(self):
        # button has no value, only an action so don't raise error here
        pass
    


class MixerLabelParams(MixerControlParams):
    def __init__(self, base_params: MixerControlParams = MixerControlParams(ctrl_type=MixerControlType.LABEL), 
                text: str = None, command: Callable[["MixerLabel"], None]=None, trigger_ctrl: MixerControl | list[MixerControl] | str | list[str] = None,
                trigger_event: Event | list[Event] = None, label_params: LabelParams = None):
        base_params.ctrl_type = MixerControlType.LABEL
        super().__init__(**base_params.kwargs)
        self.text = text
        self.command = command
        self.trigger_ctrl = trigger_ctrl
        self.trigger_event = trigger_event
        self.label_params = label_params

class MixerLabel(MixerControl):
    def __init__(self, parent: "MixerChannel", params: MixerLabelParams = MixerLabelParams()):
        # params.base_params.value = text
        self.__label = None
        self.__text = params.text
        self.__command = params.command
        self.__trigger_ctrl = params.trigger_ctrl
        self.__trigger_event = params.trigger_event
        
        super().__init__(parent, params)
        
        self.__label = ttk.Label(self, textvariable=self.value_var, bootstyle="success")
        self.__label.pack(side=TOP, padx=5, pady=5)
        
        # text = params.text
        # if not text and params.command:
        #     text = params.command(self)
        
        # if not text:
        #     text = params.base_params.label
        
        if self.__trigger_ctrl:
            if isinstance(self.__trigger_ctrl, (list, tuple)):
                for ctrl in self.__trigger_ctrl:
                    if isinstance(ctrl, str):
                        trig_ctrl = self.parent.get_control(ctrl)
                        if trig_ctrl is None:
                            raise ValueError(f"MixerLabel[{self.name}]: Trigger control '{ctrl}' not found in parent.")
                        trig_ctrl.on_value_changed.subscribe(self, self.__on_triggered)
                    else:
                        ctrl.on_value_changed.subscribe(self, self.__on_triggered)
            else:
                if isinstance(self.__trigger_ctrl, str):
                    trig_ctrl = self.parent.get_control(self.__trigger_ctrl)
                    if trig_ctrl is None:
                        raise ValueError(f"MixerLabel[{self.name}]: Trigger control '{self.__trigger_ctrl}' not found in parent.")
                    trig_ctrl.on_value_changed.subscribe(self, self.__on_triggered)
                else:
                    self.__trigger_ctrl.on_value_changed.subscribe(self, self.__on_triggered)
        if self.__trigger_event:
            self.__trigger_event.subscribe(self, self.__on_triggered)

    @property
    def value(self):
        if self.__label is not None:
            return self.__label.cget("text")
        elif self.__command is not None:
            return self.__command(self)
        elif self.__text is not None:
            return self.__text
        else:
            return None

    def __on_triggered(self, *args, **kwargs):
        if self.__command:
            new_text = self.__command(self)
            if new_text is not None:
                self.value_var.set(new_text)
    
    def _on_no_value_detected(self):
        # button has no value, only an action so don't raise error here
        if self.__command:
            new_text = self.__command(self)
            if new_text is not None:
                self.value_var.set(new_text)
        else:
            return super()._on_no_value_detected()



class MixerSpinboxParams(MixerControlParams):
    def __init__(self, base_params: MixerControlParams = None, 
                min_value: float = 0, max_value: float = 12, step=1.0):
        base_params = base_params if base_params else MixerControlParams()
        base_params.ctrl_type = MixerControlType.SPINBOX
        super().__init__(**base_params.kwargs)
        self.min_value = min_value
        self.max_value = max_value
        self.step = step
        
class MixerSpinbox(MixerControl):
    def __init__(self, parent: "MixerChannel", params: MixerSpinboxParams = None):
        params = params if params else MixerSpinboxParams()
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
        self.__number_entry = ttk.Entry(self, width=4, font=("Helvetica", 24), justify=CENTER, textvariable=self.value_var)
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
            self.log.warn(f"Failed to parse Spinbox value '{val_str}' as float: {ex}")
            return None
        
    def __modify_value(self, amount: float):
        current_value = self._get_value_var()
        if current_value is None:
            self.log.warn(f"Spinbox[{self.name}] current value is invalid, cannot modify.")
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
    def __init__(self, base_params: MixerControlParams = None, min_value: float = None, max_value: float = None,
                update_on_release=None, meter_params: MeterParams = None):
        base_params = base_params if base_params else MixerControlParams()
        base_params.ctrl_type = MixerControlType.KNOB
        super().__init__(**base_params.kwargs)
        self.meter_params = meter_params if meter_params else MeterParams()
        self.min_value = min_value
        self.max_value = max_value
        self.update_on_release = update_on_release
        
        
class MixerKnob(MixerControl):
    DEFAULT_SIZE = 100
    STYLE_NAME_VOLUME = "slider_volume"
    STYLE_NAME_EQ = "slider_eq"
    STYLE_NAME_LIMITER = "slider_limit"
    STYLE_NAME_GAIN = "slider_gain"
    STYLE_NAME_COMPRESSOR = "slider_comp"
    STYLE_NAME_GENERIC = "slider_generic"
    CUSTOM_STYLE: ttk.Style = None

    def __init__(self, parent: "MixerChannel", params: MixerKnobParams = None):
        params = params if params else MixerKnobParams()
        params.ctrl_type = MixerControlType.KNOB
        self.__meter: ttk.Meter = None
        super().__init__(parent, params)
        self.__min_value = params.min_value
        self.__max_value = params.max_value

        meter_params = params.meter_params.clone() if params.meter_params else MeterParams()
        # if self.min_value is not None and self.max_value is not None:
        #     meter_params.set("arcrange", (self.min_value, self.max_value))
        meter_params.set("bootstyle", ttk.SUCCESS)
        meter_params.set("amountused", self.value)
        meter_params.set("amountmin", self.min_value)
        meter_params.set("amounttotal", self.max_value)
        meter_params.set("interactive", True)
        meter_params.set("metersize", self.size)
        meter_params.set("meterthickness", 20)
        meter_params.set("textcenter", self.__get_meter_text)
        meter_params.set("textright", self.__get_meter_unit_text)
        
        update_on_release = params.update_on_release if params.update_on_release is not None else self.ui.settings.update_on_release
        if update_on_release:
            # if update_on_release is set, we want to delay the value update until the user releases the knob,
            # otherwise it will update in real-time as the user turns the knob which can be very choppy for 
            # some parameters
            custom_events = [
                MeterEvent("<Button-1>", self.__on_meter_press, insert_before=True),
                MeterEvent("<B1-Motion>", self.__on_meter_move, insert_before=True),
                MeterEvent("<ButtonRelease-1>", self.__on_meter_release, insert_before=True)
            ]

            meter_params.set("custom_events", custom_events)
            meter_params.set("update_on_release", True)

        self.__meter = TyefiMeter(self, **meter_params.kwargs)
        self.__meter.pack(side=TOP, fill=BOTH, expand=True)
        
        self.__is_activated = False
    
        self.value_var.trace_add("write", self._on_value_changed)
        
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
    
    def __get_meter_unit_text(self, value, format_str):
        return get_mixer_value_text(value, self.unit, unit_format=ValueTextFormat.ONLY_UNIT)

    def __get_meter_text(self, value, format_str):
        return get_mixer_value_text(value, self.unit, unit_format=ValueTextFormat.EXCLUDE_UNIT)
    
    def __on_meter_press(self, e: tk.Event):
        self.__is_activated = True
        self.mixer.activate_hud(self, self.__meter.amountusedvar)
    
    def __on_meter_move(self, e: tk.Event):
        # just in case the initial press event is missed, which seems to occasionally happen,
        # we want to make sure the control is activated so the value changes are processed correctly
        if not self.__is_activated:
            self.__is_activated = True
            self.mixer.activate_hud(self, self.__meter.amountusedvar)

    def __on_meter_release(self, e: tk.Event):
        self.__is_activated = False
        self.mixer.deactivate_hud(self)
        self._on_value_changed()
    
    def _on_value_changed(self, *args):
        if self.__is_activated:
            return
        
        super()._on_value_changed()



class MixerOptionsParams(MixerControlParams):
    def __init__(self, base_params: MixerControlParams = None, options: list[tuple[str,int]] = None):
        base_params = base_params if base_params else MixerControlParams()
        base_params.ctrl_type = MixerControlType.OPTIONS
        super().__init__(**base_params.kwargs)
        self.options = options if options else []


class MixerOptions(MixerControl):
    def __init__(self, channel: "MixerChannel", params: MixerOptionsParams = None):
        params = params if params else MixerOptionsParams()
        super().__init__(channel, params)

        self.__radio_buttons: list[ttk.Radiobutton] = []

        if params.options is None or len(params.options) == 0:
            raise ValueError("MixerOptions requires a list of options to be provided.")

        for opt in params.options:
            radio = ttk.Radiobutton(self, bootstyle="toolbutton", state="", text=opt[0], value=opt[1], variable=self.value_var)

            if self.orientation == LayoutOrientation.VERTICAL:
                radio.pack(side=TOP, fill=X, padx=10, pady=5)
            else:
                radio.pack(side=LEFT, fill=Y, pady=10, padx=5)

            self.__radio_buttons.append(radio)
            



    
class MixerSliderParams(MixerControlParams):
    def __init__(self, base_params: MixerControlParams = None, update_on_release=None,
                increase_dir_up=True, show_header_label=True, header_text: str=None, scale_params: ScaleParams = None):
        base_params = base_params if base_params else MixerControlParams(size="MixerSlider.DEFAULT_SIZE")
        base_params.ctrl_type = MixerControlType.SLIDER
        super().__init__(**base_params.kwargs)
        self.increase_dir_up = increase_dir_up
        self.scale_params = scale_params if scale_params else ScaleParams()
        self.show_header_label = show_header_label
        self.header_text = header_text
        self.update_on_release = update_on_release
    
    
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
    
    def __init__(self, channel: "MixerChannel", params: MixerSliderParams = None):
        params = params if params else MixerSliderParams()
        self.__increase_dir_up = params.increase_dir_up
        self.__scale = None
        self.__is_activated = False
        super().__init__(channel, params)
        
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

        scale_params = params.scale_params.clone() if params.scale_params else ScaleParams()
        scale_params.set("length", self.size)
        scale_params.set("orient", self.orientation)
        scale_params.set("to", 0.0 if self.__increase_dir_up else 1.0)
        scale_params.set("from_", 1.0 if self.__increase_dir_up else 0.0)
        scale_params.set("variable", self.value_var)

        self.__scale = TyefiScale(master=self, **scale_params.kwargs)
        self.__scale.pack(side=ttk.TOP, **(params.pack_params if params.pack_params else {}))

        update_on_release = params.update_on_release if params.update_on_release is not None else self.ui.settings.update_on_release

        self.__bind_ids = {}
        if update_on_release:
            # MeterEvent("<Button-1>", self.__on_meter_press, insert_before=True),
            # MeterEvent("<B1-Motion>", self.__on_meter_move, insert_before=True),
            # MeterEvent("<ButtonRelease-1>", self.__on_meter_release, insert_before=True)
            self.__bind_ids["<Button-1>"] = self.__scale.bind("<Button-1>", self.__on_scale_press, add="+")
            self.__bind_ids["<B1-Motion>"] = self.__scale.bind("<B1-Motion>", self.__on_scale_move, add="+")
            self.__bind_ids["<ButtonRelease-1>"] = self.__scale.bind("<ButtonRelease-1>", self.__on_scale_release, add="+")
        
        self.__val_label = ttk.Label(master=self, textvariable=self.value_text_var)
        self.__val_label.pack(side=ttk.TOP, pady=10)

    def __on_scale_press(self, *_):
        self.__is_activated = True
        self.mixer.activate_hud(self)
    
    def __on_scale_move(self, *_):
        if not self.__is_activated:
            self.__is_activated = True
            self.mixer.activate_hud(self)

    def __on_scale_release(self, *_):
        self.__is_activated = False
        self.mixer.deactivate_hud(self)
        self._on_value_changed()

    @property
    def increase_dir_up(self):
        return self.__increase_dir_up
    
    @property
    def scale(self):
        return self.__scale
    
    @property
    def value(self):
        if self.__is_activated and self.value_var is not None:
            return self.value_var.get()
        else:
            return super().value
    
    def get_style_name(self):
        return "mixer_slider"
    
    def _on_value_changed(self, *args):
        if self.__is_activated:
            #update value text while dragging, but don't trigger DSP updates until release
            self.value_text_var.set(self.value_text)
            return
        
        super()._on_value_changed()

    
    
    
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
            self.parent.log.error(f"Unsupported control instance type: {type(self.__ctrl_inst)}")
            return None




class MixerToolbuttonParams(Params):
    def __init__(self, name: str=None, icon: str | ImageTk.PhotoImage=None, command: Callable[["MixerToolbutton"], None]=None,
                    layout: LayoutParams=None):
        super().__init__()
        self.name = name
        self.icon = icon
        self.command = command
        self.layout = layout


class MixerToolbutton(TyefiWidget):
    def __init__(self, parent: "MixerChannel", params: MixerToolbuttonParams):
        super().__init__(parent, name=params.name)
        self.__icon = params.icon
        self.__command = params.command

        if params.icon is None:
            # default to a generic icon if none provided
            self.__icon = fa("cog", fill="white", scale_to_width=24)
        elif isinstance(params.icon, str):
            self.__icon = fa(params.icon, fill="white", scale_to_width=24)
        elif isinstance(params.icon, ImageTk.PhotoImage):
            self.__icon = params.icon
        else:
            raise ValueError(f"Invalid icon type for MixerToolbutton: {type(params.icon)}. Must be a string (FontAwesome icon name) or a PhotoImage.")
        
        self.__btn = ttk.Button(self, image=self.__icon, bootstyle="toolbutton", command=lambda: self.__command(self) if self.__command else None)
        self.__btn.pack(side=LEFT, padx=5, pady=5)


class MixerToolbarParams(Params):
    def __init__(self, align: HorizontalAlignment=None, buttons: list[WidgetParams]=None, layout: LayoutParams=None):
        super().__init__()
        self.align = align
        self.buttons = buttons
        self.layout = layout

class MixerToolbar(TyefiWidget):
    def __init__(self, parent: "MixerChannel | Mixer", params: MixerToolbarParams=None):
        super().__init__(parent)
        self.__align = params.align if params and params.align else HorizontalAlignment.RIGHT
        self.__buttons: list[MixerToolbutton] = []

        params = params.clone() if params else MixerToolbarParams()

        self.__frame = ttk.TyefiWidget(self)

        if params.layout:
            self.__frame.perform_layout(params.layout)
        else:
            # default layout
            pass

    def add_button(self, btn_params: MixerToolbuttonParams):
        pass



class MixerChannelParams(Params):
    def __init__(self, name: str=None, ctrl_orient: LayoutOrientation=None, header_bg: str = None, 
                body_bg: str = None, ctrl_spacing=0, ctrl_padding=0, dsp_ch: DspModuleChannel=None,
                scrollable=False, layout_mode=MixerLayoutModes.DEFAULT, size: int = None, 
                is_visible: bool | Callable[["MixerChannel"], bool]=True,
                ctrl_params: MixerControlParams | list[MixerControlParams] = None):
        super().__init__()
        self.name = name
        self.ctrl_orient = ctrl_orient
        self.header_bg = header_bg
        self.body_bg = body_bg
        self.ctrl_spacing = ctrl_spacing
        self.ctrl_padding = ctrl_padding
        self.dsp_ch = dsp_ch
        self.scrollable = scrollable
        self.ctrl_params = ctrl_params
        self.layout_mode = layout_mode
        self.size = size
        self.is_visible = is_visible



class MixerChannel(MixerComponent, TyefiWidget):
    CH_SIZE = 240
    
    def __init__(self, parent: "Mixer", ch_params: MixerChannelParams = None):
        ch_params = ch_params if ch_params else MixerChannelParams()
        self.__parent = parent

        scroll_dir = ScrollDir.NONE
        width = ch_params.size if ch_params.size is not None else (MixerChannel.CH_SIZE if parent.orientation == LayoutOrientation.VERTICAL else None)
        height = None if parent.orientation == LayoutOrientation.VERTICAL else ch_params.size if ch_params.size is not None else MixerChannel.CH_SIZE

        super().__init__(parent, parent.body, name=ch_params.name, bg=ch_params.body_bg, 
                        width=width, height=height, borderwidth=2, relief=ttk.RIDGE)
        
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
        self.__layout_mode = ch_params.layout_mode
        self.__hdr_label = None
        self.__refresh_suppressed = False
        
        if isinstance(ch_params.is_visible, bool):
            self.__is_visible = ch_params.is_visible
            self.__is_visible_callback = None
        else:
            self.__is_visible_callback = ch_params.is_visible
            self.__is_visible = self.__is_visible_callback(self)
            
        self.__on_visible_changed = Event("on_visible_changed")
        
        if self.ctrl_orient is None:
            self.__ctrl_orient = parent.orientation
        
        scroll_dir = ScrollDir.NONE
        width = ch_params.size if ch_params.size is not None else (MixerChannel.CH_SIZE if parent.orientation == LayoutOrientation.VERTICAL else None)
        height = None if parent.orientation == LayoutOrientation.VERTICAL else ch_params.size if ch_params.size is not None else MixerChannel.CH_SIZE

        # if ch_params.scrollable:
        #     if parent.orientation == LayoutOrientation.VERTICAL:
        #         scroll_dir = ScrollDir.VERTICAL
        #     elif parent.orientation == LayoutOrientation.HORIZONTAL:
        #         scroll_dir = ScrollDir.HORIZONTAL

        # ph = parent.parent.winfo_height()
        # prh = parent.parent.winfo_reqheight()
        # height = ph

        # super().__init__(parent.body, name=ch_params.name, bg=ch_params.body_bg, show_scrollbar=False,
        #                 width=width, height=height, scroll_dir=scroll_dir, borderwidth=2, relief=ttk.RIDGE)
        
        # super().__init__(parent, parent.body, name=ch_params.name, bg=ch_params.body_bg, 
        #                 width=width, height=height, borderwidth=2, relief=ttk.RIDGE)
        self._create_header()
        
    @property
    def name(self):
        return self.__name
    @name.setter
    def name(self, value):
        self._update_name(value)
    
    @property
    def body(self):
        return self
    
    @property
    def ch_type(self):
        return MixerChannelType.NORMAL

    @property
    def ctrl_orient(self):
        return self.__ctrl_orient
    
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
    def ch_index(self):
        return self.mixer.channels.index(self) if self in self.mixer.channels else -1
    
    @property
    def visible_index(self):
        visible_channels = [ch for ch in self.mixer.channels if ch.is_visible]
        return visible_channels.index(self) if self in visible_channels else -1
    
    @property
    def log(self):
        return self.__log if self.__log else self.__parent.log

    @property
    def controls(self):
        return self.__ctrls
    
    @property
    def layout_mode(self):
        return self.__layout_mode
    
    def perform_layout(self, force=False):
        tk_visible = self.winfo_ismapped()
        
        if self.is_visible:
            if tk_visible and not force:
                (self.log.error if force else self.log.warn)(f"MixerControl[{self.name}]: Already visible in Tkinter, cannot change visibility to visible again.")
                return
            
            if self.mixer.layout_mode == MixerLayoutModes.PACK:
                self.pack(
                    side=tk.LEFT if self.orientation == LayoutOrientation.VERTICAL else tk.TOP,
                    anchor="nw",
                    # side=tk.LEFT if self.orientation == LayoutOrientation.VERTICAL else tk.TOP, 
                    fill=tk.BOTH,
                    # # fill=tk.Y if self.orientation == LayoutOrientation.VERTICAL else tk.X, 
                    expand=True)
            elif self.mixer.layout_mode == MixerLayoutModes.GRID:
                if self.orientation == LayoutOrientation.VERTICAL:
                    self.grid(row=0, column=self.ch_index, padx=self.mixer.channel_spacing, pady=0, sticky="nsew")
                    self.grid_columnconfigure(self.ch_index, weight=1)
                else:
                    self.grid(row=self.ch_index, column=0, padx=0, pady=self.mixer.channel_spacing, sticky="nsew")
                    self.grid_rowconfigure(self.ch_index, weight=1)
            else:
                self.log.warn(f"MixerControl[{self.name}]: Unknown layout mode {self.mixer.layout_mode}, cannot change visibility.")
        else:
            if not tk_visible and not force:
                (self.log.error if force else self.log.warn)(f"MixerControl[{self.name}]: Already hidden in Tkinter, cannot change visibility to hidden again.")
                return
            
            if self.mixer.layout_mode == MixerLayoutModes.PACK:
                self.pack_forget()
            elif self.mixer.layout_mode == MixerLayoutModes.GRID:
                self.grid_forget()
            else:
                self.log.warn(f"MixerControl[{self.name}]: Unknown layout mode {self.mixer.layout_mode}, cannot change visibility.")
    
    def __change_visibility(self, is_visible: bool, force=False):
        """Change the visibility of the control."""
        if is_visible == self.__is_visible and not force:
            return
        self.__is_visible = is_visible
        if self.on_visible_changed.has_subscribers:
            self.on_visible_changed.emit(source=self, old_value=not self.__is_visible, new_value=self.__is_visible)

        self.perform_layout(force=force)  
    
    @property
    def is_visible(self):
        if self.__is_visible_callback is not None:
            return self.__is_visible_callback(self)
        else:
            return self.__is_visible
    @is_visible.setter
    def is_visible(self, value: bool):
        if isinstance(self.__is_visible, bool):
            self.__change_visibility(value)
        else:
            raise ValueError("Cannot set is_visible when it is a callable.")
            
    @property
    def on_visible_changed(self):
        return self.__on_visible_changed
    
    def add_control(self, ctrl: MixerControl, params: MixerControlParams):
        self.__ctrls.append(ctrl)
        
        if self.layout_mode == MixerLayoutModes.GRID:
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
                if self.__hdr_label is not None:
                    self.__hdr_label.grid_configure(columnspan=ictrl + 1)
        elif self.layout_mode == MixerLayoutModes.PACK:
            if self.orientation == LayoutOrientation.VERTICAL:
                ctrl.pack(side=LEFT, fill=Y, padx=0, pady=0, **(params.pack_params if params.pack_params else {}))
            else:
                ctrl.pack(side=TOP, fill=X, padx=0, pady=0, **(params.pack_params if params.pack_params else {}))
        else:
            self.log.error(f"MixerChannel[{self.name}] unknown layout mode {self.layout_mode} during add_control.")                

    def get_control(self, name: str, index: int=None) -> MixerControl | None:
        for ctrl in self.__ctrls:
            if ctrl.name == name:
                return ctrl
        
        # if we don't find the named control, search for it by indexed name
        if index is None:
            index = 0
        
        name = f"{name}_{index}"
        for ctrl in self.__ctrls:
            if ctrl.name == name:
                return ctrl
            
        return None

    def _create_header(self):
        self.__hdr_label = ttk.Label(self.body, text=self.name, borderwidth=1, background=self.__header_bg, anchor=CENTER, font=("Helvetica", 14, "bold"), bootstyle="inverse-secondary")
        # self.__hdr_label.pack(side=TOP, fill=X, ipady=5)

        if self.layout_mode == MixerLayoutModes.GRID:
            if self.orientation == LayoutOrientation.VERTICAL:
                self.__hdr_label.grid(row=0, column=0, padx=0, ipady=5, sticky="new")
                self.grid_rowconfigure(0, weight=1)
                self.grid_columnconfigure(0, weight=1)
            else:
                self.__hdr_label.grid(row=0, column=0, padx=0, ipadx=5, sticky="nsw")
                self.grid_rowconfigure(0, weight=1)
                self.grid_columnconfigure(0, weight=1)
        elif self.layout_mode == MixerLayoutModes.PACK:
            if self.orientation == LayoutOrientation.VERTICAL:
                self.__hdr_label.pack(side=TOP, fill=X, ipady=5)
            else:
                self.__hdr_label.pack(side=LEFT, fill=Y, ipadx=5)
        else:
            self.log.error(f"MixerChannel[{self.name}] unknown layout mode {self.layout_mode} during header creation.")
    
    def _update_name(self, new_name: str):
        self.__name = new_name
        if self.__hdr_label is not None:
            self.__hdr_label.config(text=self.__name)
    
    def refresh(self, force=False):
        if self.__refresh_suppressed:
            self.log.info(f"MixerChannel[{self.name}] refresh is currently suppressed, skipping refresh.")
            return
        # re-evaluate visibility
        self.__change_visibility(self.is_visible, force=force)
        
        if self.is_visible:
            for ctrl in self.__ctrls:
                ctrl.refresh(force=force)
                
    def suppress_refresh(self):
        if not self.__refresh_suppressed:
            self.__refresh_suppressed = True
            return True
        return False
    
    def resume_refresh(self, force_refresh=False):
        if self.__refresh_suppressed:
            self.__refresh_suppressed = False
            if force_refresh:
                self.refresh()
            return True
        return False
    
    def update_value(self, ctrl: MixerControl):
        value = None
        transaction = None
        
        try:
            if ctrl.require_transaction:
                transaction = self.dsprest.begin_transaction()
                
            param = ctrl.dsp_param
            value = ctrl.get_dsp_param_value()
            
            self.log.info(f"[{ctrl.name}] update triggered, writing new value: {value} to DSP.")
            result = self.dsprest.write_param(param, value)
            
            if transaction is not None:
                result = self.dsprest.commit_transaction()
            
            if self.ui.handle_dsp_api_result(result, 
                    success_msg=f"Successfully updated DSP parameter {param.full_name} to {value} from control {ctrl.name}",
                    failure_msg=f"Failed to update DSP parameter {param.full_name} to {value} from control {ctrl.name}"):
                self.setvar(ctrl.name, value)
                return True
        except Exception as ex:
            self.log.error(f"Failed to write DSP value {ctrl.value} to {ctrl.name}: {ex}", ex)
            if transaction is not None:
                self.dsprest.rollback_transaction()
            
        return False
    



class EqMixerChannelParams(MixerChannelParams):
    def __init__(self, filter_ch: DspFilterChannel, name: str = None, show_response=None, base_params: MixerChannelParams = None):
        if base_params is None:
            base_params = MixerChannelParams(name)
            
        base_params.dsp_ch = filter_ch
        base_params.scrollable = True
            
        super().__init__(**base_params.kwargs)
        self.filter_ch = filter_ch
        self.show_response = show_response


class EqMixerChannel(MixerChannel):
    @staticmethod
    def __get_channel_name(filter_ch: DspFilterChannel):
        ch_name = f"EQ {filter_ch.index + 1}"
        
        if filter_ch.filter_type == DspFilterType.GENERAL:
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
        elif filter_ch.filter_type == DspFilterType.BUTTERWORTH_BESSEL:
            if filter_ch.butter_type == DspButterworthBesselType.BESSEL_LOWPASS:
                ch_name = "BELP"
            elif filter_ch.butter_type == DspButterworthBesselType.BESSEL_HIGHPASS:
                ch_name = "BEHP"
            elif filter_ch.butter_type == DspButterworthBesselType.BUTTERWORTH_LOWPASS:
                ch_name = "BWLP"
            elif filter_ch.butter_type == DspButterworthBesselType.BUTTERWORTH_HIGHPASS:
                ch_name = "BWHP"
            else:
                raise ValueError(f"Unsupported Butterworth/Bessel filter type: {filter_ch.butter_type}")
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

        return ch_name
    
    def __init__(self, parent: "Mixer", ch_params: EqMixerChannelParams):
        if ch_params.name is None:
            ch_params.name = EqMixerChannel.__get_channel_name(ch_params.filter_ch)
        
        self.__filter_ch: DspFilterChannel = ch_params.filter_ch
        name = ch_params.name if ch_params.name else f"EQ {self.filter_ch.index + 1}"
        self.__show_response = ch_params.show_response if ch_params.show_response is not None else parent.ui.settings.show_eq_response
        
        self.__hdr_frame: ttk.Frame = None
        self.__type_dropdown: ttk.Combobox = None
        self.__subtype_dropdown: ttk.Combobox = None
        self.__filter_response: EqFilterResponse = None
        self.__suppress_changes = False
        
        super().__init__(parent, ch_params)
        
        self.ui.settings.on_setting_changed.subscribe(self, self.__on_setting_changed)

    @property
    def filter_ch(self):
        return self.__filter_ch
    
    @property
    def filter(self):
        return self.__filter_ch.filter
    
    @property
    def ch_type(self):
        return MixerChannelType.EQ
    
    def __on_setting_changed(self, args: EventArgs):
        if args.setting == TyefiUISettings.SHOW_EQ_RESPONSE:
            self.__show_response = args.new_value
            self._create_header()
        elif args.setting == TyefiUISettings.HIDE_DISABLED_EQ:
            self.refresh()
            
    def __on_filter_type_changed(self, event):
        self.log.info(f"EQ MixerChannel[{self.name}] filter type changed to {self.__type_dropdown.get()}")
        self.suppress_changes = True
        self.suppress_refresh()
        
        try:
            old_value = self.filter_ch.filter_type
            new_value = DspFilterType[self.__type_dropdown.get()]
            self.filter_ch.change_filter_type(filter_type=new_value)
            self.name = EqMixerChannel.__get_channel_name(self.filter_ch)
            
            self.__subtype_dropdown.pack_forget()
            self.__subtype_dropdown.destroy()
            self.__subtype_dropdown = None
            
            tx = self.dsprest.begin_transaction(mute_during=True)
            if tx is None:
                raise RuntimeError("Failed to begin DSP transaction for filter type change.")
            
            self.dsprest.set_biquad(self.filter_ch)
            result = self.dsprest.commit_transaction()
            
            if self.ui.handle_dsp_api_result(result, 
                    success_msg=f"Successfully changed EQ filter_type for channel {self.filter_ch.full_name} from {old_value} to {self.filter_ch.filter_type}",
                    failure_msg=f"Failed to changed EQ filter_type for channel {self.filter_ch.full_name} from {old_value} to {self.filter_ch.filter_type}"):
                if self.__show_response and self.__filter_response is not None:
                    self.__filter_response.draw_filter_response()

                self._create_header()
                self.refresh()
        except Exception as ex:
            self.log.warn(f"Failed to change filter type: {ex}")
        finally:
            self.suppress_changes = False
            self.resume_refresh(force_refresh=True)

    def __on_filter_subtype_changed(self, event):
        self.log.info(f"EQ MixerChannel[{self.name}] filter subtype changed to {self.__subtype_dropdown.get()}")
        self.suppress_changes = True
        self.suppress_refresh()
        
        try:
            old_value = None
            if self.filter_ch.filter_type == DspFilterType.GENERAL:
                old_value = self.filter_ch.gen_type
                gen_type = DspGeneralFilterType[self.__subtype_dropdown.get()]
                self.filter_ch.change_filter_type(filter_sub_type=gen_type)
            elif self.filter_ch.filter_type == DspFilterType.SHELVING:
                old_value = self.filter_ch.shelf_type
                shelf_type = DspShelvingFilterType[self.__subtype_dropdown.get()]
                self.filter_ch.change_filter_type(filter_sub_type=shelf_type)
            else:
                raise ValueError(f"Unsupported filter type {self.filter_ch.filter_type} for subtype change.")
            
            tx = self.dsprest.begin_transaction(mute_during=True)
            if tx is None:
                raise RuntimeError("Failed to begin DSP transaction for filter type change.")
            
            self.dsprest.set_biquad(self.filter_ch)
            result = self.dsprest.commit_transaction()
            
            if self.ui.handle_dsp_api_result(result, 
                    success_msg=f"Successfully changed EQ filter_sub_type for channel {self.filter_ch.full_name} from {old_value} to {self.filter_ch.filter_type}",
                    failure_msg=f"Failed to changed EQ filter_sub_type for channel {self.filter_ch.full_name} from {old_value} to {self.filter_ch.filter_type}"):
                if self.__show_response and self.__filter_response is not None:
                    self.__filter_response.draw_filter_response()

                self.refresh()
        except Exception as ex:
            self.log.warn(f"Failed to change filter subtype: {ex}")
        finally:
            self.suppress_changes = False
            self.resume_refresh(force_refresh=True)

    def _create_header(self):
        if self.__hdr_frame is None:
            self.__hdr_frame = ttk.Frame(self.body)
            if self.layout_mode == MixerLayoutModes.GRID:
                self.__hdr_frame.grid(row=0, column=0, padx=0, pady=0, sticky="ew")
            elif self.layout_mode == MixerLayoutModes.PACK:
                self.__hdr_frame.pack(side=TOP, fill=X, padx=0, pady=0)
            else:
                self.log.error(f"MixerChannel[{self.name}] unknown layout mode {self.layout_mode} during header creation.")

        if self.__type_dropdown is None:
            self.__type_dropdown = ttk.Combobox(self.__hdr_frame, values=self.filter_ch.get_type_options(), state="readonly",
                                                height=200, font=("Helvetica", 16, "bold"))
            self.__type_dropdown.set(self.filter_ch.filter_type.name)
            self.__type_dropdown.bind("<<ComboboxSelected>>", self.__on_filter_type_changed)
            self.__type_dropdown.pack(side=TOP, fill=tk.X, expand=True, pady=0, padx=0)
            
        if self.__subtype_dropdown is None and self.filter_ch.has_subtype:
            self.__subtype_dropdown = ttk.Combobox(self.__hdr_frame, values=self.filter_ch.get_subtype_options(), state="readonly",
                                                    font=("Helvetica", 16, "bold"))
            self.__subtype_dropdown.set(self.filter_ch.subtype.name)
            self.__subtype_dropdown.bind("<<ComboboxSelected>>", self.__on_filter_subtype_changed)
            self.__subtype_dropdown.pack(side=TOP, fill=tk.X, expand=True, pady=0, padx=0)
        elif self.__subtype_dropdown is not None and not self.filter_ch.has_subtype:
            self.__subtype_dropdown.pack_forget()
            self.__subtype_dropdown.destroy()
            self.__subtype_dropdown = None
        
        # if self.__filter_response is not None:
        #     # we may be here because the show_eq_response setting changed, so clean up
        #     # any existing response widget
        #     self.__filter_response.pack_forget()
        #     self.__filter_response.destroy()
        #     self.__filter_response = None
        
        if self.__filter_response is None:
            self.__filter_response = EqFilterResponse(self.__hdr_frame, self, sample_rate=self.ui.dspschema.sample_rate)

        if self.__show_response:
            self.__filter_response.pack(side=TOP, fill=tk.X, expand=True)
        else:
            self.__filter_response.pack_forget()

    @property
    def suppress_changes(self):
        return self.__suppress_changes
    @suppress_changes.setter
    def suppress_changes(self, value: bool):
        self.__suppress_changes = value
            
    def update_value(self, ctrl: MixerControl):
        try:
            # suppress_changes indicates we are in the middle of a change that is already updating the DSP,
            # so we don't want to trigger another update from the control change event that 
            # is triggered when we update the control values to reflect the new filter settings. 
            # This can lead to redundant updates or an infinite loop of updates if not handled properly.
            if self.suppress_changes:
                return True
            
            if not self.filter_ch.set_param(ctrl.dsp_param.name, ctrl.value, regen_filter=True):
                self.log.error(f"EQ MixerChannel control {ctrl.name} has unsupported DSP parameter for update: {ctrl.dsp_param.name}")
                return False
            
            transaction = self.dsprest.begin_transaction(mute_during=True)

            try:
                if ctrl.dsp_param.name == DspFilterChannelField.FILTER_ENABLE.value:
                    is_enabled = bool(ctrl.value)
                    if not is_enabled:
                        # if we're disabling the filter, we need update the filter on our local profile,
                        # but to actually disable it we need to explicitely set the enabled param since
                        # the biquad API only handles changes to filter values, not the enabled state
                        result = self.dsprest.set_filter_enabled(self.filter_ch, enabled=False)
                        if not self.ui.handle_dsp_api_result(result, 
                            success_msg=f"Disabled EQ filter {self.filter_ch.full_name} through MixerChannel control {ctrl.name}",
                            failure_msg=f"Failed to disable EQ filter {self.filter_ch.full_name} through MixerChannel control {ctrl.name}"):
                            return False
                    else:
                        self.log.warn(f"Enabling EQ filter {self.filter_ch.full_name} through MixerChannel control {ctrl.name} may not work as expected because the biquad API does not handle enabling/disabling filters, only changes to filter parameters. You may need to manually set the filter parameters to re-enable the filter after it has been disabled.")
                else:
                    result = self.dsprest.set_biquad(self.filter_ch)
                    if not self.ui.handle_dsp_api_result(result, 
                            success_msg=f"update EQ filter {self.filter_ch.full_name} through MixerChannel control {ctrl.name}",
                            failure_msg=f"Failed to update EQ filter {self.filter_ch.full_name} through MixerChannel control {ctrl.name}"):
                        return False

                if transaction is not None:
                    result = self.dsprest.commit_transaction()
                    if not self.ui.handle_dsp_api_result(result, 
                        success_msg=f"Commit transaction to disable EQ filter {self.filter_ch.full_name} through MixerChannel control {ctrl.name}",
                        failure_msg=f"Failed to commit transaction to disable EQ filter {self.filter_ch.full_name} through MixerChannel control {ctrl.name}"):
                        return False
            except Exception as ex:
                self.log.error(f"Failed to write filter {self.filter_ch.full_name} DSP value {ctrl.value} to {ctrl.name}: {ex}", ex)
                if transaction is not None:
                    self.dsprest.rollback_transaction()
                    transaction.print_errors()
                    return False

            if self.__filter_response is not None:
                self.__filter_response.draw_filter_response()
            return True
        except Exception as ex:
            self.log.warn(f"Failed to update EQ MixerChannel control {ctrl.name}: {ex}")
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



class EqFilterResponse(TyefiWidget):
    def __init__(self, parent, channel: EqMixerChannel, sample_rate: int=None, async_draw=True):
        super().__init__(parent)
        self.__channel = channel
        self.__sample_rate = sample_rate if sample_rate is not None else self.mixer.schema.sample_rate
        self.__async_draw = async_draw
        self.__bg_task: Future = None
        self.__figure: Figure = None
        self.__ax: EqAxes = None
        self.__color = color_rand()
        self.__frequencies = Filter.logspace_frequencies(20, 20000, 3)
        
        # self.__create_figure()
        
        self.__img_path = TYEFI_CACHE_DIR[f"eq/{self.channel.filter_ch.full_name}.png"]
        self.__img_raw: Image = None
        self.__img: ImageTk.PhotoImage = None
        
        if self.img_path.exists:
            self.__img = ImageTk.PhotoImage(Image.open(self.img_path.absolute))
        
        self.__label = ttk.Label(self)
        if self.__img is not None:
            self.__label.configure(image=self.__img)
        else:
            self.draw_filter_response()
        self.__label.pack(side=TOP, fill=X)

    @property
    def channel(self):
        return self.__channel
    
    @property
    def mixer(self):
        return self.channel.mixer

    @property
    def fs(self):
        return self.__sample_rate

    @property
    def filter(self):
        return self.channel.filter
    
    @property
    def img_path(self):
        return self.__img_path
    
    def __create_figure(self):
        if self.__figure is not None:
            plt.close(self.__figure)

        self.__figure = Figure(figsize=(2.6, 1.4), dpi=100, frameon=True, layout="constrained", linewidth=10, facecolor='white', edgecolor='white')
        self.__ax: EqAxes = self.__figure.add_axes(111, axes_class=EqAxes)
        self.__ax.margins(x=0, y=0)
        self.__ax.set_xscale("log")
        self.__ax.set_xlim(20, 30000)
        self.__ax.set_xticks([20, 150, 1000, 5000, 20000], labels=["20", "150", "1K", "5K", "20K"])
    
    def __update_drawing(self, bg_task: Future):
        if self.__async_draw and bg_task != self.__bg_task:
            return
        
        try:
            if self.__img_raw is not None:
                self.__img = ImageTk.PhotoImage(self.__img_raw)
                self.__label.configure(image=self.__img)
        except Exception as ex:
            error("Unhandled exception during __update_drawing: {ex}", ex)
        finally:
            if self.__async_draw and bg_task == self.__bg_task:
                self.__bg_task = None
    
    def __prepare_draw(self):
        if not safe_while(1.0, lambda: self.__bg_task is None):
            error("EqFilterResponse.__prepare_draw: Background task has not been set after waiting for 1 second, aborting draw to prevent conflicts.")
            return
        
        bg_task = self.__bg_task
        
        try:
            self.__create_figure()
            
            response_data = Filter.getFrequencyResponse(self.__sample_rate, [self.filter], self.__frequencies)
            freqs = response_data['frequencies']
            responses = response_data["response"]
            max = int(np.max(responses)) + 1
            min = int(np.min(responses)) - 1
            
            if self.__async_draw and bg_task != self.__bg_task:
                return
            
            self.__ax.set_yticks([min, 0, max], labels=[str(min), "0", str(max)])
            self.__ax.set_ylim(min, max)
            self.__ax.plot(freqs, responses)
            self.__ax.fill_between(freqs, min, responses, facecolor=self.__color.to_rgba_hex(), alpha=0.5, interpolate=True)  # Fill below x-axis

            if self.__async_draw and bg_task != self.__bg_task:
                return
            
            self.__figure.savefig(self.img_path.absolute)
            plt.close(self.__figure)
            self.__figure = None
            self.__ax = None
            
            if self.img_path.exists:
                self.__img_raw = Image.open(self.img_path.absolute)
                
                if self.__async_draw:
                    self.ui.invoke(self.__update_drawing, bg_task)
                else:
                    self.__update_drawing(None)
            else:
                self.log.error(f"Failed to save EQ response image to {self.img_path.absolute}")
        except Exception as ex:
            error("Unhandled exception during __prepare_draw: {ex}", ex)
            self.__bg_task = None
        
    def draw_filter_response(self):
        if self.__async_draw:
            if self.__bg_task is not None:
                try:
                    self.__bg_task.cancel()
                except Exception:
                    pass
                
            self.__bg_task = self.ui.bg_task(self.__prepare_draw)
        else:
            self.__prepare_draw()




class Mixer(MixerComponent, ScrollFrame):
    HUD_WIDTH = 400
    HUD_HEIGHT = 300

    def __init__(self, parent: TyefiScene, orientation: LayoutOrientation = LayoutOrientation.VERTICAL,
                layout_mode: MixerLayoutModes=MixerLayoutModes.DEFAULT, channel_padding=0, channel_spacing=0):
        self.__scene = parent
        super().__init__(
                        self,
                        parent, 
                        "mixer",
                        show_scrollbar=False,
                        scroll_dir=ScrollDir.BOTH,
                        # scroll_dir=ScrollDir.HORIZONTAL if orientation == LayoutOrientation.VERTICAL else ScrollDir.VERTICAL, 
                        borderwidth=0,
                        relief=ttk.RIDGE)
        # self.__parent = parent
        self.__channels: list[MixerChannel] = []
        self.__orientation = orientation
        self.__channel_padding = channel_padding
        self.__channel_spacing = channel_spacing
        self.__layout_mode = layout_mode
        
        self.log.info(f"mixer width: {self.scene.winfo_width()}px, height: {self.scene.winfo_height()}px")
        
        self.pack(
            anchor="nw",
            side=tk.LEFT if self.orientation == LayoutOrientation.VERTICAL else tk.TOP, 
            fill=tk.BOTH,
            # fill=tk.Y if self.orientation == LayoutOrientation.VERTICAL else tk.X, 
            expand=True, 
            padx=self.channel_spacing if self.orientation == LayoutOrientation.VERTICAL else 0, 
            pady=self.channel_spacing if self.orientation == LayoutOrientation.HORIZONTAL else 0,
            ipadx=self.channel_padding if self.orientation == LayoutOrientation.VERTICAL else 0, 
            ipady=self.channel_padding if self.orientation == LayoutOrientation.HORIZONTAL else 0)
                
        self.__hud_ctrl: MixerControl = None
        self.__hud_var: tk.Variable = None
        self.__hud_var_trace_id = None
        self.__hud_text_var = tk.StringVar(value="")

        self.__hud = ctk.CTkFrame(self, 
                                width=Mixer.HUD_WIDTH, height=Mixer.HUD_HEIGHT, corner_radius=20, bg_color="transparent", 
                                fg_color="#aaaaaa", border_width=5, border_color="#000000")
        
        self.__hud_name_label = ctk.CTkLabel(self.__hud, text="", 
                                    text_color="black", 
                                    font=("Helvetica", 32))
        self.__hud_name_label.place(relx=0.5, rely=0.2, anchor=CENTER)
        
        self.__hud_param_label = ctk.CTkLabel(self.__hud, text="", 
                                    text_color="black", 
                                    wraplength=Mixer.HUD_WIDTH - 40, 
                                    font=("Helvetica", 24))
        self.__hud_param_label.place(relx=0.5, rely=0.3, anchor=N)
        
        self.__hud_value_label = ctk.CTkLabel(self.__hud, textvariable=self.__hud_text_var, 
                                    text_color="black", 
                                    font=("Helvetica", 64, "bold"))
        self.__hud_value_label.place(relx=0.5, rely=0.7, anchor=CENTER)

    @property
    def scene(self):
        return self.__scene

    @property
    def mixer(self):
        return self

    @property
    def ui(self):
        return self.scene.ui
    
    @property
    def parent(self):
        return None

    @property
    def schema(self):
        return self.ui.dspschema
    
    @property
    def dsp_profile(self):
        return self.ui.dsp_profile
    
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
    def layout_mode(self):
        return self.__layout_mode
        
    def __on_hud_var_changed(self, *args):
        if self.__hud_var is None or self.__hud_ctrl is None:
            return
        value = get_mixer_value_text(self.__hud_var, self.__hud_ctrl.unit)
        self.__hud_text_var.set(value)
    
    def activate_hud(self, ctrl: MixerControl, var: tk.Variable = None):
        if self.__hud_ctrl is not None:
            if self.__hud_ctrl == ctrl:
                self.log.warn(f"Attempted to activate HUD for control {ctrl.name} but it is already active.")
                return
            else:
                self.log.warn(f"Attempted to activate HUD for control {ctrl.name} but another control {self.__hud_ctrl.name} is already active. Deactivating previous control's HUD.")
                self.deactivate_hud(self.__hud_ctrl)
        if var is None:
            var = ctrl.value_text_var
        elif isinstance(var, tk.Variable) and not isinstance(var, tk.StringVar):
            # wrap the value variable in a translation to a string
            self.__hud_var = var
            self.__hud_var_trace_id = var.trace_add("write", self.__on_hud_var_changed)
            var = self.__hud_text_var
        else:
            raise ValueError(f"Invalid var parameter to activate_hud: {var}")
        
        cx = ctrl.winfo_rootx()
        cy = ctrl.winfo_rooty()
        cw = ctrl.winfo_width()
        ch = ctrl.winfo_height()
        cr = cx + cw
        
        w = self.winfo_width()
        
        if cr < (w / 2):
            # place hud to the right of the control
            hud_x = cr + (Mixer.HUD_WIDTH / 2 + 50)
            # hud_x = 0.75
        else:
            # place hud to the left of the control
            hud_x = cx - (Mixer.HUD_WIDTH / 2 + 50)
            # hud_x = 0.25
        
        hud_y = cy
        if hud_y - (Mixer.HUD_HEIGHT / 2) < 50:
            hud_y = Mixer.HUD_HEIGHT / 2 + 50
        elif hud_y + (Mixer.HUD_HEIGHT / 2) > self.scene.winfo_screenheight() - 50:
            hud_y = self.scene.winfo_screenheight() - (Mixer.HUD_HEIGHT / 2) - 50
        
        self.__hud_ctrl = ctrl
        self.__hud_name_label.configure(text=f"{ctrl.label}")
        self.__hud_param_label.configure(text=f"{ctrl.dsp_param.full_name if ctrl.dsp_param else ''}")
        self.__hud_value_label.configure(textvariable=var)
        self.__hud.place(x=hud_x, y=hud_y, anchor=CENTER)

    def deactivate_hud(self, ctrl: MixerControl):
        if self.__hud_ctrl == ctrl:
            if self.__hud_var is not None:
                self.__hud_var.trace_remove("write", self.__hud_var_trace_id)
                self.__hud_var = None
                self.__hud_var_trace_id = None
                
            self.__hud.place_forget()
            self.__hud_name_label.configure(text="")
            self.__hud_param_label.configure(text="")
            self.__hud_value_label.configure(textvariable=None)
            self.__hud_ctrl = None
        else:
            self.log.error(f"Attempted to deactivate HUD for control {ctrl.name} but it is not the currently active HUD control.")

    def __on_control_visibility_changed(self, args: EventArgs):
        self.log.info(f"Mixer detected visibility change in control {args.source.name}, resizing mixer.")
        self.resize()
    
    def add_control(self, ctrl: MixerControl):
        super().add_control(ctrl)
        ctrl.on_visible_changed.subscribe(self, self.__on_control_visibility_changed)
    
    def __add_channel(self, channel: MixerChannel, params: MixerControlParams | list[MixerControlParams], suppress_resize=False):
        if channel.mixer != self:
            self.log.error(f"Channel {channel.name} does not belong to this mixer instance.")
            return None
        elif channel.name in self.channels:
            self.log.error(f"Channel {channel.name} is already added to this mixer.")
            return None
        else:
            self.channels.append(channel)
            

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
            elif ctrl_params.ctrl_type == MixerControlType.LABEL:
                ctrl_sizes.append(100)
            else:
                self.log.error(f"Unsupported MixerControlType: {ctrl_params.ctrl_type}")
                return None
            
        ictrl = 0
        
        for ctrl_params in params:
            dsp_params = ctrl_params.extract_dsp_params(self.schema)
            
            if not dsp_params:
                dsp_params = [None]
                
            dsp_param_count = len(dsp_params)
            ich_index = 0 if dsp_param_count > 1 else None
            
            dsp_param_revert = ctrl_params.dsp_param

            for dsp_param in dsp_params:
                dsp_param_name = dsp_param.name if dsp_param else '(none)'
                ctrl_params.dsp_param = dsp_param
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
                    ctrl = MixerToggle(channel, ctrl_params)
                elif ctrl_params.ctrl_type == MixerControlType.OPTIONS:
                    ctrl_params = ctrl_params if isinstance(ctrl_params, MixerOptionsParams) else MixerOptionsParams(base_params=ctrl_params)
                    ctrl = MixerOptions(channel, ctrl_params)
                elif ctrl_params.ctrl_type == MixerControlType.BUTTON:
                    ctrl_params = ctrl_params if isinstance(ctrl_params, MixerButtonParams) else MixerButtonParams(base_params=ctrl_params)
                    ctrl = MixerButton(channel, ctrl_params)
                elif ctrl_params.ctrl_type == MixerControlType.SPINBOX:
                    ctrl_params = ctrl_params if isinstance(ctrl_params, MixerSpinboxParams) else MixerSpinboxParams(base_params=ctrl_params)
                    ctrl = MixerSpinbox(channel, ctrl_params)
                elif ctrl_params.ctrl_type == MixerControlType.LABEL:
                    ctrl_params = ctrl_params if isinstance(ctrl_params, MixerLabelParams) else MixerLabelParams(base_params=ctrl_params)
                    ctrl = MixerLabel(channel, ctrl_params)
                else:
                    self.log.error(f"Unsupported MixerControlType: {ctrl_params.ctrl_type} for parameter {dsp_param_name}")

                if ctrl is not None:
                    self.setvar(ctrl.name, str(ctrl.value))
                    channel.add_control(ctrl, ctrl_params)
                    ictrl += 1
                    if ich_index is not None:
                        ich_index += 1
                else:
                    self.log.error(f"Failed to create control for channel {channel.name} with DSP parameter {dsp_param_name}.")

        ctrl_params.dsp_param = dsp_param_revert
        ich = len(self.channels) - 1
        
        if self.layout_mode == MixerLayoutModes.PACK:
            channel.perform_layout()
        elif self.layout_mode == MixerLayoutModes.GRID:
            if self.orientation == LayoutOrientation.VERTICAL:
                channel.grid(row=0, column=ich, padx=self.channel_spacing, pady=0, sticky="nsew")
                self.grid_columnconfigure(ich, weight=1)
            else:
                channel.grid(row=ich, column=0, padx=0, pady=self.channel_spacing, sticky="nsew")
                self.grid_rowconfigure(ich, weight=1)
        else:
            self.log.error(f"Mixer unknown layout mode {self.layout_mode} during add_channel.")

        return channel
            
    def create_channel(self, ch_params: MixerChannelParams, params: MixerControlParams | list[MixerControlParams], suppress_refresh=False):
        if ch_params.name is None:
            ch_params.name = f"channel{len(self.__channels) + 1}"

        if isinstance(ch_params, EqMixerChannelParams):
            channel = self.__add_channel(EqMixerChannel(self, ch_params), params)
        else:
            channel = self.__add_channel(MixerChannel(self, ch_params), params)

        if not suppress_refresh:
            self.refresh()
            self.resize()

        return channel
        
    def create_channels(self, ch_params: list[MixerChannelParams], suppress_refresh=False):
        """Add multiple channels to the mixer."""
        channels: list[MixerChannel] = []
        for ch_param in ch_params:
            channel = self.create_channel(ch_param, ch_param.ctrl_params, suppress_refresh=True)
            if channel:
                channels.append(channel)
        
        if not suppress_refresh:
            self.refresh()
            self.resize()
        
        return channels
    
    def refresh(self, force=False):
        for ch in self.channels:
            ch.refresh(force=force)
        self.update()

    def update_value(self, ctrl: MixerControl):
        # cur_val = self.getvar(ctrl.name)
        # if cur_val == ctrl.value:
        #     info(f"MixerControl[{ctrl.name}] value {cur_val} unchanged, skipping update.")
        #     return True
        value = None
        
        try:
            if ctrl.parent.update_value(ctrl):
                self.setvar(ctrl.name, value)
                # self.event_emit(TyefiEventArgs(TyefiEventClient.UI, TyefiEvents.DSP_PARAM_CHANGED, 
                #                             sender=self, value=value, dsp_param=ctrl.dsp_param, source_ctrl=ctrl))
                return True
            else:
                self.log.warn(f"Failed to write DSP value {ctrl.value} to {ctrl.name}: {ex}")
        except Exception as ex:
            self.log.warn(f"Failed to write DSP value {ctrl.value} to {ctrl.name}: {ex}")
        return False
    
    
