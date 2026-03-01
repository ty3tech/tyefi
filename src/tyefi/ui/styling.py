from tyefi.ui.__init__ import *


BUTTON_ICON_SIZE = 32
custom_styles = {}

def init_ui_styles(root: tk.Tk, style: ttk.Style) -> ttk.Style:
    style = style if style else ttk.Style()

    style.configure('.', font=('Helvetica', 20))

    style.configure('TNotebook.Tab', font=('Helvetica', 32), padding_x=30, padding_y=30)

    # style.configure('TEntry', font=('Helvetica', 32), padding_y=0)
    
    style.configure('TButton', font=('Helvetica', 32)) #, padding_y=15)

    style.configure("Treeview.Heading", font=(None, 24, "bold"), padding=5)
    style.configure("Treeview", rowheight=40,  font=(None, 24))

    style.configure('TCombobox', font=('Helvetica', 32), padding_y=10)

    style.configure('TCheckbutton', font=24)

    style.configure('TSpinbox', font=32)
    
    custom_font = ("Helvetica", 20)
    root.option_add("*TCombobox*Listbox.font", custom_font)
    
    return style



def create_custom_scale_style(style_name, orient: LayoutOrientation, style_obj = None, handle_size=40, track_size=20, colorname=None):
    """Create a style for the ttk.Scale widget.
    Parameters:
        colorname (str):
            The color label used to style the widget.
    """
    
    # https://github.com/israel-dryer/ttkbootstrap/discussions/220
    
    try:
        STYLE = "TScale"

        # if any([colorname is None, colorname == DEFAULT, colorname == ""]):
        if colorname is None or colorname == DEFAULT or colorname == "":
            colorname = DEFAULT
            h_ttkstyle = f"Horizontal.{STYLE}"
            v_ttkstyle = f"Vertical.{STYLE}"
        else:
            h_ttkstyle = f"{style_name}.Horizontal.{STYLE}"
            v_ttkstyle = f"{style_name}.Vertical.{STYLE}"

        if orient == LayoutOrientation.VERTICAL:
            if v_ttkstyle in custom_styles:
                return v_ttkstyle
        else:
            if h_ttkstyle in custom_styles:
                return h_ttkstyle
        
        if style_obj is None:
            style_obj = ttk.Style()
            
        builder = style_obj._get_builder()
        images = builder.create_scale_assets(size=handle_size)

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
        
        if orient == LayoutOrientation.VERTICAL:
            custom_styles[v_ttkstyle] = style_obj
            return v_ttkstyle
        else:
            custom_styles[h_ttkstyle] = style_obj
            return h_ttkstyle
    except Exception as ex:
        error("Failed to create custom scale style", ex)
        return None
    