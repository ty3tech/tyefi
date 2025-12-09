from tyefi.ui.__init__ import *
from tyefi.ui.styling import *



class TyefiScale(ttk.Scale):
    def __init__(self, master=None, orient: LayoutOrientation=LayoutOrientation.HORIZONTAL, style_name="tyefi", **kwargs):
        style = create_custom_scale_style(style_name, orient, colorname=kwargs.get("bootstyle", DEFAULT))
        
        if "style" in kwargs:
            if kwargs["style"] != style:
                warn(f"TyefiScale: Overriding style '{kwargs['style']}' with '{style}'")
            del kwargs["style"]
        
        if orient == LayoutOrientation.HORIZONTAL:
            ttk.Scale.__init__(self, master=master, orient=tk.HORIZONTAL, style=style, **kwargs)
        else:
            ttk.Scale.__init__(self, master=master, orient=tk.VERTICAL, style=style, **kwargs)


class BackButton(ttk.Button):
    def __init__(self, master=None, command: Callable[[], None]=None, **kwargs):
        back_icon = fa("arrow-left", fill="#f0f0f0", scale_to_width=32)
        ttk.Button.__init__(self, master=master, image=back_icon, text="BACK", compound=ttk.LEFT, bootstyle=PRIMARY, command=command, **kwargs)