from tyefi.ui.__init__ import *
from tyefi.ui.main import TyefiWidget
from tyefi.ui.gestures import *
from tyefi.ui.styling import *
import platform




        
class MeterParams(Params):
    def __init__(self,
            bootstyle=None, arcrange=None, arcoffset=None, amounttotal=None,
            amountused=None, amountformat:str=None, wedgesize:float=None, metersize=None, metertype=None,
            meterthickness=None, showtext:bool=None, interactive=None, stripethickness:float=None, textleft=None,
            textright=None, textfont=None, subtext=None, subtextstyle=None,
            subtextfont=None, stepsize:float=None, **kwargs):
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
        
        
class LabelParams(Params):
    def __init__(self,  **kwargs):
        super().__init__(**kwargs)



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




class ScrollFrame(TyefiWidget):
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
