from tyefi.__init__ import *
from tyefi.ui.main import *
import ttkbootstrap as ttk
from tyefi.dsp.schema import *



import ttkbootstrap as ttk
from ttkbootstrap.constants import *


def create_custom_scale_style(style_obj, style_name, handle_size=30, track_size=20, colorname=DEFAULT):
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



class BandType(Enum):
    VOLUME = "volume"
    GAIN = "gain"
    EQ = "equalizer"
    COMPRESSOR = "compressor"
    LIMITER = "limiter"
    GENERIC = "generic"


class EqBand(ttk.Frame):
    STYLE_NAME_VOLUME = "eqband_volume"
    STYLE_NAME_EQ = "eqband_eq"
    __custom_styles: dict[str, ttk.Style] = {}
    
    def __init__(self, parent: "Equalizer", dsp_param: DspModuleParam, band_type: BandType, text:str=None, on_change: callable=None, padding=0, 
                 increase_dir_up=True, length=350, use_param_value=False):
        super().__init__(parent, padding=padding)
        self.__parent = parent
        self.__type = band_type
        self.__param = dsp_param
        self.__value = dsp_param.value
        self.__on_change_handler = on_change
        self.__increase_dir_up = increase_dir_up
        self.__text = text if text else self.param.parent.parent.name.replace("_", " ").title()

        container = self
        container.pack(side=LEFT, fill=Y, padx=10)

        # header label
        self.__hdr_label = ttk.Label(container, text=self.__text, anchor=CENTER)
        self.__hdr_label.pack(side=TOP, fill=X, pady=10)

        # volume scale
        if self.type == BandType.VOLUME:
            bootstyle = SUCCESS
        else:
            bootstyle = INFO

        if use_param_value:
            self.__value = amplification2percent(self.__param.value)
        else:
            value = self.dsprest.read_memory_float(self.__param.address)
            if value is not None:
                self.__value = amplification2percent(value) / 100
                
        style_name = self.get_style_name()
        if style_name not in EqBand.__custom_styles:
            style = ttk.Style()
            create_custom_scale_style(style, style_name, 40, colorname=bootstyle)
            EqBand.__custom_styles[style_name] = style
            
        self.__scale = ttk.Scale(
            master=container,
            orient=VERTICAL,
            length=length,
            style=style_name,
            from_=1.0 if self.__increase_dir_up else 0,
            to=0.0 if self.__increase_dir_up else 1.0,
            value=self.__value,
            command=self.__on_value_changed,
            bootstyle=bootstyle,
        )
        self.__scale.pack()

        self.__val_label = ttk.Label(master=container, text=self.value_text)
        self.__val_label.pack(pady=10)
        
    @property
    def name(self):
        return self.__text
    
    @property
    def param(self):
        return self.__param
    
    @property
    def value(self):
        return self.__value
    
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
    def type(self) -> BandType:
        return self.__type
    
    @property
    def value_text(self):
        if self.__value is None:
            return "N/A"
        else:
            return f"{self.__value:.2f}"
        
    def get_style_name(self):
        
        if self.type == BandType.VOLUME:
            return f"{EqBand.STYLE_NAME_VOLUME}.Vertical.TScale"
        elif self.type == BandType.EQ:
            return f"{EqBand.STYLE_NAME_EQ}.Vertical.TScale"
        elif self.type == BandType.GAIN:
            return f"{EqBand.STYLE_NAME_EQ}.Vertical.TScale"
        elif self.type == BandType.COMPRESSOR:
            return f"{EqBand.STYLE_NAME_EQ}.Vertical.TScale"
        elif self.type == BandType.LIMITER:
            return f"{EqBand.STYLE_NAME_EQ}.Vertical.TScale"
        elif self.type == BandType.GENERIC:
            return f"{EqBand.STYLE_NAME_EQ}.Vertical.TScale"
        else:
            error(f"Unsupported band type for style: {self.type}")
            return f"{EqBand.STYLE_NAME_VOLUME}.Vertical.TScale"
    
    def __on_value_changed(self, new_value: str):
        """Handle changes to the scale value."""
        value = float(new_value)
        self.__value = value
        
        self.__val_label.config(text=self.value_text)
        
        result = False
        if self.__on_change_handler:
            result = self.__on_change_handler(self)
            
        if not result:
            try:
                warn(f"EqBand[{self.__param.name}] update not handled by parent, writing to DSP.")
                self.dsprest.write_memory(self.__param.address, percent2amplification(self.__value * 100))
            except Exception as ex:
                warn(f"Failed to write DSP value {self.__value} to {self.__param.name}: {ex}")
    

class Equalizer(ttk.Frame):
    def __init__(self, parent: TyefiScene):
        super().__init__(parent, padding=20)
        self.__parent = parent
        self.__bands: list[EqBand] = []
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

    def add_band(self, param: DspModuleParam, band_type: BandType, text: str=None):
        """Create and pack an equalizer band"""
        band = EqBand(self, param, band_type, on_change=self.update_value, length=350)
        band.pack(fill=Y)
        
        self.setvar(band.name, band.value)
        
        self.__bands.append(band)
        
    def add_bands(self, param_keys: list[(str, str)], band_type: BandType) -> int:
        added = 0
        for key in param_keys:
            params = self.schema.find_module_params(key[0], key[1])
            if not params or len(params) == 0:
                warn(f"Parameter {key[0]} not found in schema.")
                continue
            
            for param in params:
                self.add_band(param, band_type)
                added += 1
        return added

    def update_value(self, band: EqBand):
        param = band.param
        
        cur_val = self.getvar(band.name)
        if cur_val == band.value:
            info(f"EqBand[{band.name}] value {cur_val} unchanged, skipping update.")
            return True
        
        try:
            info(f"EQ Band[{band.name}] update triggered, writing new value: {band.value} to DSP.")
            self.dsprest.write_memory(param.address, band.value)
            self.setvar(band.name, band.value)
            return True
        except Exception as ex:
            warn(f"Failed to write DSP value {band.value} to {band.name}: {ex}")
        return False
        