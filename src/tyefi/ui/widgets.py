from tyefi.ui.__init__ import *
# TODO: this module shouldn't be importing main, it should be the other way around and we should move
# the base Widget and Scene class into this module, but for now we need to avoid circular imports 
# so we put the base Widget class here and import main at the end of this file
# from tyefi.ui.main import *
from tyefi.ui.gestures import *
from tyefi.ui.styling import *
import platform
from PIL import ImageTk, Image


# https://docs.python.org/3/library/tkinter.ttk.html#tkinter.ttk.Widget
# /usr/lib/python3.11/tkinter/constants.py


class HorizontalAlignment(Enum):
    LEFT = "left"
    CENTER = "center"
    RIGHT = "right"

class VerticalAlignment(Enum):
    TOP = "top"
    CENTER = "center"
    BOTTOM = "bottom"


class LayoutType(Enum):
    PACK = "pack"
    GRID = "grid"
    PLACE = "place"

class LayoutSide(Enum):
    LEFT='left'
    TOP='top'
    RIGHT='right'
    BOTTOM='bottom'

class LayoutFill(Enum):
    NONE='none'
    X='x'
    Y='y'
    BOTH='both'

class LayoutAnchor(Enum):
    N='n'
    S='s'
    W='w'
    E='e'
    NW='nw'
    SW='sw'
    NE='ne'
    SE='se'
    NS='ns'
    EW='ew'
    NSEW='nsew'
    CENTER='center'

class LayoutParams(Params):
    def __init__(self, layout_type: LayoutType = None, **kwargs):
        super().__init__(**kwargs)
        self.layout_type = layout_type

class PackParams(LayoutParams):
    """Pack a widget in the parent widget. Use as options:
    after=widget - pack it after you have packed widget
    anchor=NSEW (or subset) - position widget according to
                                given direction
    before=widget - pack it before you will pack widget
    expand=bool - expand widget if parent size grows
    fill=NONE or X or Y or BOTH - fill widget if widget grows
    in=master - use master to contain this widget
    in_=master - see 'in' option description
    ipadx=amount - add internal padding in x direction
    ipady=amount - add internal padding in y direction
    padx=amount - add padding in x direction
    pady=amount - add padding in y direction
    side=TOP or BOTTOM or LEFT or RIGHT -  where to add this widget.
    """
    def __init__(self, side: LayoutSide = None, fill: LayoutFill = None, expand: bool = None, padx: int=None, pady: int=None, **kwargs):
        
        super().__init__(LayoutType.PACK, **kwargs)
        self.side = side
        self.fill = fill
        self.expand = expand
        self.padx = padx
        self.pady = pady

class GridParams(LayoutParams):
    """Position a widget in the parent widget in a grid. Use as options:
    column=number - use cell identified with given column (starting with 0)
    columnspan=number - this widget will span several columns
    in=master - use master to contain this widget
    in_=master - see 'in' option description
    ipadx=amount - add internal padding in x direction
    ipady=amount - add internal padding in y direction
    padx=amount - add padding in x direction
    pady=amount - add padding in y direction
    row=number - use cell identified with given row (starting with 0)
    rowspan=number - this widget will span several rows
    sticky=NSEW - if cell is larger on which sides will this
                    widget stick to the cell boundary
    """
    def __init__(self, row: int=None, column: int=None, rowspan: int=None, columnspan: int=None, sticky: LayoutAnchor = None, padx: int=None, pady: int=None, **kwargs):
        super().__init__(LayoutType.GRID, **kwargs)
        tk.BOTTOM
        self.row = row
        self.column = column
        self.rowspan = rowspan
        self.columnspan = columnspan
        self.sticky = sticky
        self.padx = padx
        self.pady = pady

class PlaceParams(LayoutParams):
    """Place a widget in the parent widget. Use as options:
    in=master - master relative to which the widget is placed
    in_=master - see 'in' option description
    x=amount - locate anchor of this widget at position x of master
    y=amount - locate anchor of this widget at position y of master
    relx=amount - locate anchor of this widget between 0.0 and 1.0
                    relative to width of master (1.0 is right edge)
    rely=amount - locate anchor of this widget between 0.0 and 1.0
                    relative to height of master (1.0 is bottom edge)
    anchor=NSEW (or subset) - position anchor according to given direction
    width=amount - width of this widget in pixel
    height=amount - height of this widget in pixel
    relwidth=amount - width of this widget between 0.0 and 1.0
                        relative to width of master (1.0 is the same width
                        as the master)
    relheight=amount - height of this widget between 0.0 and 1.0
                        relative to height of master (1.0 is the same
                        height as the master)
    bordermode="inside" or "outside" - whether to take border width of
                                        master widget into account
    """
    def __init__(self, x: int=None, y: int=None, relx: float=None, rely: float=None, anchor: LayoutAnchor = None, **kwargs):
        super().__init__(LayoutType.PLACE, **kwargs)
        self.x = x
        self.y = y
        self.relx = relx
        self.rely = rely
        self.anchor = anchor
        

class WidgetParams(Params):
    def __init__(self, name: str=None, **kwargs):
        super().__init__(**kwargs)
        self.name = name

class LabelParams(WidgetParams):
    def __init__(self, text: str=None, textvariable: ttk.StringVar=None, underline: int=None, 
                    image: str | ImageTk.PhotoImage=None, compound: str=None, width: int=None, **kwargs):
        super().__init__(**kwargs)

class RadiobuttonParams(WidgetParams):
    pass

class ButtonParams(WidgetParams):
    def __init__(self, bootstyle: str=None, textvariable: ttk.StringVar=None, text: str=None, variable: ttk.BooleanVar=None, **kwargs):
        super().__init__(**kwargs)
        self.bootstyle = bootstyle
        self.textvariable=textvariable
        self.text = text
        self.variable = variable


class ScaleParams(WidgetParams):
    def __init__(self,
            bootstyle=None, class_: str = None, command: str | Callable = None,
            cursor = None, from_: float = None, length = None, name: str = None,
            orient: LayoutOrientation = None, state: str = None,
            style: str = None, takefocus=None, to: float = None, value: float = None,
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
        
        
class LabelParams(WidgetParams):
    def __init__(self,  **kwargs):
        super().__init__(**kwargs)



class TFWidget(tk.Frame):
    @classmethod
    def perform_layout(cls, widget: tk.Widget, layout_params: LayoutParams, forget_existing: bool=False):
        if widget is None or layout_params is None:
            raise ValueError("TFWidget.perform_layout: widget and layout_params are required.")

        if forget_existing and widget.winfo_ismapped():
            if widget.winfo_manager() == "pack":
                widget.pack_forget()
            if widget.winfo_manager() == "grid":
                widget.grid_forget()
            if widget.winfo_manager() == "place":
                widget.place_forget()

        if layout_params.layout_type == LayoutType.PACK:
            if not isinstance(layout_params, PackParams):
                raise ValueError(f"layout_params.layout_type is PACK but is not an instance of PackParams: {type(layout_params)}")
            
            widget.pack(**layout_params.kwargs)
        elif layout_params.layout_type == LayoutType.GRID:
            if not isinstance(layout_params, PackParams):
                raise ValueError(f"layout_params.layout_type is GRID but is not an instance of GridParams: {type(layout_params)}")
            
            widget.grid(**layout_params.kwargs)
        elif layout_params.layout_type == LayoutType.PLACE:
            if not isinstance(layout_params, PackParams):
                raise ValueError(f"layout_params.layout_type is PLACE but is not an instance of PlaceParams: {type(layout_params)}")
            
            widget.place(**layout_params.kwargs)
        else:
            raise ValueError(f"Invalid or unknown LayoutType: {widget.layout_type}")
    
    def __init__(self, parent: "TyefiWidget | ttk.Widget", name: str=None, 
                 log: LogWriter = None, log_level=DEF_LOG_LEVEL, **kwargs):
        self.__parent = parent
        self.__log = log if log is not None else LogWriter(source=self, name=name, min_sev=log_level)
        
        if is_null_or_empty(name):
            name = f"widget_{id(self)}"
        # elif name[0].isupper():
        #     name = name[0].lower() + name[1:]
        elif name[0].isnumeric():
            name = f"widget_{name}"
            
        self.__name = name.lower()
        super().__init__(parent, name=self.__name, **kwargs)
        
    @property
    def parent(self) -> "TyefiWidget | ttk.Widget":
        """Get the parent TyefiWidget instance."""
        return self.__parent
    
    @property
    def log(self):
        return self.__log

    @property
    def name(self) -> str | None:
        """Get the name of the widget."""
        return self.__name

    def event_emit(self, eargs: "TyefiEventArgs"):
        """Emit an event to the TyefiUI event manager."""
        ui = self.ui
        if ui is not None:
            ui.event_mgr.handle_event(eargs)
        else:
            self.log.error("TyefiWidget.event_emit: No TyefiUI instance found, cannot emit event.")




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




class ScrollFrame(TFWidget):
    def __init__(self, parent: "TyefiWidget | ttk.Widget", name: str=None, 
                scroll_dir: ScrollDir = ScrollDir.VERTICAL, show_scrollbar=False, scroll_increment=1,
                log: LogWriter = None, log_level=DEF_LOG_LEVEL, **kwargs):
        super().__init__(parent=parent, name=name, log=log, log_level=log_level, **kwargs) # create a frame (self)

        pw = parent.winfo_width()
        prw = parent.winfo_reqwidth()

        self.canvas = tk.Canvas(self, 
                                width=kwargs.get("width", parent.winfo_width()), 
                                height=kwargs.get("height", parent.winfo_height()), 
                                borderwidth=0, 
                                background="#ffffff",
                                yscrollincrement=scroll_increment,
                                xscrollincrement=scroll_increment)          #place canvas on self
        self.viewport = tk.Frame(self.canvas, 
                                width=kwargs.get("width", parent.winfo_width()), 
                                height=kwargs.get("height", parent.winfo_height()), 
                                background="#ffffff")                    #place a frame on the canvas, this frame will hold the child widgets

        if show_scrollbar:
            if scroll_dir.is_vertical:
                self.vsb = tk.Scrollbar(self, orient="vertical", command=self.canvas.yview) #place a scrollbar on self 
                self.canvas.configure(yscrollcommand=self.vsb.set)                          #attach scrollbar action to scroll of canvas
                self.vsb.pack(side="right", fill="y")                                       #pack scrollbar to right of self
            if scroll_dir.is_horizontal:
                self.hsb = tk.Scrollbar(self, orient="horizontal", command=self.canvas.xview) #place a scrollbar on self 
                self.canvas.configure(xscrollcommand=self.hsb.set)                          #attach scrollbar action to scroll of canvas
                self.hsb.pack(side="bottom", fill="x")                                       #pack scrollbar to bottom of self
            
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)                     #pack canvas to left of self and expand to fil
        self.canvas_window = self.canvas.create_window((0, 0), window=self.viewport, anchor="nw",            #add view port frame to canvas
                                tags="self.viewport")
        
        self.viewport.bind("<Configure>", self.onFrameConfigure)                       #bind an event whenever the size of the viewport frame changes.
        self.canvas.bind("<Configure>", self.onCanvasConfigure)                       #bind an event whenever the size of the canvas frame changes.
            
        # self.viewport.bind('<Enter>', self.onEnter)                                 # bind wheel events when the cursor enters the control
        # self.viewport.bind('<Leave>', self.onLeave)                                 # unbind wheel events when the cursorl leaves the control
        
        self.onFrameConfigure(None)     
        #perform an initial stretch on render, otherwise the scroll region has a tiny border until the first resize
        self.__gesture = ScrollGesture(
            self.canvas, 
            yview_scroll=self.canvas.yview_scroll if scroll_dir.is_vertical else None,
            xview_scroll=self.canvas.xview_scroll if scroll_dir.is_horizontal else None,
            bbox = self.__viewport_bbox,
            get_width=self.viewport.winfo_reqwidth,
            get_height=self.viewport.winfo_reqheight,
            scroll_dir=scroll_dir,
            use_delta_accum=False)
        self.scene.add_gesture(self.__gesture)
        
    @property
    def body(self):
        return self.viewport
    
    def __viewport_bbox(self):
        return (self.viewport.winfo_rootx(), self.viewport.winfo_rooty(), self.viewport.winfo_reqwidth(), self.viewport.winfo_reqheight())

    def resize(self, width=None, height=None):
        if width is None and height is None:
            return
        
        if width is not None:
            self.log.info(f"resizing {self}.width to {width}px...")
            self.viewport.config(width=width)
            self.canvas.config(width=width)
        if height is not None:
            self.log.info(f"resizing {self}.height to {height}px...")
            self.viewport.config(height=height)
            self.canvas.config(height=height)

        self.onFrameConfigure(None)
        self.log.info(f"{self} resized to {self.winfo_width()}x{self.winfo_height()}px.")

    def onFrameConfigure(self, event):                                              
        '''Reset the scroll region to encompass the inner frame'''
        bbox = self.canvas.bbox("all")
        self.canvas.configure(scrollregion=bbox)                 #whenever the size of the frame changes, alter the scroll region respectively.
        self.onCanvasConfigure(None)
        self.log.info(f"{self} canvas bbox set to: {bbox}")

    def onCanvasConfigure(self, event):
        '''Reset the canvas window to encompass inner frame when required'''
        # if isinstance(event, tuple):
        #     canvas_width = event[0]
        # else:
        #     canvas_width = event.width
            
        # if canvas_width == 1020:
        #     info("canvas width is 1020px")
        
        kwargs = {}
        reqw = self.viewport.winfo_reqwidth()
        reqh = self.viewport.winfo_reqheight()
        
        w = self.canvas.winfo_reqwidth()
        h = self.canvas.winfo_reqheight()
        
        if reqw != w:
            kwargs["width"] = reqw
        if reqh != h:
            kwargs["height"] = reqh
            
        if len(kwargs) > 0:        
            self.canvas.itemconfig(self.canvas_window, **kwargs)            #whenever the size of the canvas changes alter the window region respectively.
            self.log.info(f"{self} canvas size set to: {reqw}x{reqh}px")

    def onMouseWheel(self, event):                                                  # cross platform scroll wheel event
        if platform.system() == 'Windows':
            self.canvas.yview_scroll(int(-1* (event.delta/120)), "units")
        elif platform.system() == 'Darwin':
            self.canvas.yview_scroll(int(-1 * event.delta), "units")
        else:
            if event.num == 4:
                self.canvas.yview_scroll( -1, "units" )
            elif event.num == 5:
                self.canvas.yview_scroll( 1, "units" )
    
    def onEnter(self, event):                                                       # bind wheel events when the cursor enters the control
        if platform.system() == 'Linux':
            self.canvas.bind_all("<Button-4>", self.onMouseWheel)
            self.canvas.bind_all("<Button-5>", self.onMouseWheel)
        else:
            self.canvas.bind_all("<MouseWheel>", self.onMouseWheel)

    def onLeave(self, event):                                                       # unbind wheel events when the cursorl leaves the control
        if platform.system() == 'Linux':
            self.canvas.unbind_all("<Button-4>")
            self.canvas.unbind_all("<Button-5>")
        else:
            self.canvas.unbind_all("<MouseWheel>")
