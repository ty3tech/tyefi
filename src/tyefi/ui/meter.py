from tyefi.ui.__init__ import *
from tyefi.ui.main import TyefiWidget
from tyefi.ui.gestures import *
from tyefi.ui.styling import *
import platform
from typing import TypeAlias, Callable
from enum import Enum
import math

# meter imports
from PIL import Image, ImageTk, ImageDraw
from ttkbootstrap.style import Colors
from ttkbootstrap.colorutils import contrast_color
from ttkbootstrap import utility
from ttkbootstrap.style import Bootstyle, Style


M = 3  # meter image scale, higher number increases resolution


# start - start frequency
# stop - stop frequency
# n - the point which you wish to compute (zero based)
# N - the number of points over which to divide the frequency range.
# @staticmethod
# def logspace(start: float, stop: float, n: float, N: float):
#     return start * math.pow(stop/start, n/(N-1.0))

class MeterCurve(Enum):
    DEFAULT = 0,
    LINEAR = 1
    LOGARITHMIC = 2
    EXPONENTIAL = 3
    CUSTOM = 4


class MeterEvent:
    def __init__(self, event_name, handler, insert_before=False):
        self.event_name = event_name
        self.handler = handler
        self.insert_before = insert_before


"""
MeterText is a type alias that represents the different ways to specify the text that appears on the meter. 
This can be used for the center text, left text, right text, and subtext. 
The following options are available:
    - A string value will be displayed as the center text. This means the
        center text will not update based on the meter value unless the value 
        is updated again using configure or by setting the textcenter property again.
    - A function that takes the current amountused value, and an optional text format, 
        and returns a string that will be used to generate the label text. This allows for dynamic text
        that updates based on the meter value.
    - A `tk.StringVar` can be used to bind the center text to an external variable."""
MeterText: TypeAlias = str | Callable[[float | int, str | None], str] | tk.StringVar | None



class MeterParams(Params):
    def __init__(self,
            bootstyle=None, arcrange=None, arcoffset=None, amounttotal=None,
            amountused=None, amountformat:str=None, wedgesize:float=None, metersize=None, metertype=None,
            meterthickness=None, showtext:bool=None, interactive=None, stripethickness:float=None, textcenter:MeterText=None,
            textleft:MeterText=None, textright:MeterText=None, textfont=None, subtext:MeterText=None, subtextstyle=None,
            subtextfont=None, stepsize:float=None, update_on_press=None, update_on_move=None, update_on_release=None,
            curve: MeterCurve = None, custom_curve: Callable[[float], float] = None, 
            custom_events: list[MeterEvent] = None, **kwargs):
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
        self.textcenter = textcenter
        self.textleft = textleft
        self.textright = textright
        self.textfont = textfont
        self.subtext = subtext
        self.subtextstyle = subtextstyle
        self.subtextfont = subtextfont
        self.stepsize = stepsize
        self.update_on_press=update_on_press 
        self.update_on_move=update_on_move
        self.update_on_release=update_on_release
        self.curve=curve
        self.custom_curve=custom_curve
        self.custom_events= custom_events



class TyefiMeter(ttk.Frame):
    """A radial meter that can be used to show progress of long
    running operations or the amount of work completed; can also be
    used as a dial when set to `interactive=True`.

    This widget is very flexible. There are two primary meter types
    which can be set with the `metertype` parameter: 'full' and
    'semi', which shows the arc of the meter in a full or
    semi-circle. You can also customize the arc of the circle with
    the `arcrange` and `arcoffset` parameters.

    The meter indicator can be displayed as a solid color or with
    stripes using the `stripethickness` parameter. By default, the
    `stripethickness` is 0, which results in a solid meter
    indicator. A higher `stripethickness` results in larger wedges
    around the arc of the meter.

    Various text and label options exist. The center text and
    meter indicator is formatted with the `meterstyle` parameter.
    You can set text on the left and right of this center label
    using the `textleft` and `textright` parameters. This is most
    commonly used for '$', '%', or other such symbols.

    If you need access to the variables that update the meter, you
    you can access these via the `amountusedvar`, `amounttotalvar`,
    and the `labelvar`. The value of these properties can also be
    retrieved via the `configure` method.

    ![](../../assets/widgets/meter.gif)

    Examples:

        ```python
        import ttkbootstrap as ttk
        from ttkbootstrap.constants import *

        app = ttk.Window()

        meter = ttk.Meter(
            metersize=180,
            padding=5,
            amountused=25,
            metertype="semi",
            subtext="miles per hour",
            interactive=True,
        )
        meter.pack()

        # update the amount used directly
        meter.configure(amountused = 50)

        # update the amount used with another widget
        entry = ttk.Entry(textvariable=meter.amountusedvar)
        entry.pack(fill=X)

        # increment the amount by 10 steps
        meter.step(10)

        # decrement the amount by 15 steps
        meter.step(-15)

        # update the subtext
        meter.configure(subtext="loading...")

        app.mainloop()
        ```
    """

    def __init__(
            self,
            master=None,
            bootstyle=DEFAULT,
            arcrange=None,
            arcoffset=None,
            amountmin=0,
            amounttotal=100,
            amountused=0,
            amountformat="{:.0f}",
            wedgesize=0,
            metersize=200,
            metertype=FULL,
            meterthickness=10,
            showtext=True,
            interactive=False,
            stripethickness=0,
            textcenter:MeterText=None,
            textleft:MeterText=None,
            textright:MeterText=None,
            textfont="-size 20 -weight bold",
            subtext:MeterText=None,
            subtextstyle=DEFAULT,
            subtextfont="-size 10",
            stepsize=1,
            update_on_press=True,
            update_on_move=True,
            update_on_release=False,
            curve: MeterCurve = MeterCurve.DEFAULT,
            custom_curve: Callable[[float], float] = None,
            custom_events: list[MeterEvent] = None,
            custom_text_handlers: dict[str, Callable[[str], str] | tk.StringVar] = None,
            **kwargs,
    ):
        """
        Parameters:

            master (Widget):
                The parent widget.

            arcrange (int | float):
                The range of the arc if degrees from start to end.

            arcoffset (int | float):
                The amount to offset the arc's starting position in degrees.
                0 is at 3 o'clock.
                
            amountmin (int | float):
                The minimum value of the meter. This is used in conjunction with `amounttotal` to determine the range of the meter. The default value is 0.

            amounttotal (int | float):
                The maximum value of the meter.

            amountused (int | float):
                The current value of the meter; displayed in a center label
                if the `showtext` property is set to True.

            amountformat (str):
                The format used to display the `amountused` value. Default is "{:.0f}"

            wedgesize (int):
                Sets the length of the indicator wedge around the arc. If
                greater than 0, this wedge is set as an indicator centered
                on the current meter value.

            metersize (int):
                The meter is square. This represents the size of one side
                if the square as measured in screen units.

            bootstyle (str):
                Sets the indicator and center text color. One of primary,
                secondary, success, info, warning, danger, light, dark.

            metertype ('full', 'semi'):
                Displays the meter as a full circle or semi-circle.

            meterthickness (int):
                The thickness of the indicator.

            showtext (bool):
                Indicates whether to show the left, center, and right text
                labels on the meter.

            interactive (bool):
                Indicates that the user may adjust the meter value with
                mouse interaction.

            stripethickness (int):
                The indicator can be displayed as a solid band or as
                striped wedges around the arc. If the value is greater than
                0, the indicator changes from a solid to striped, where the
                value is the thickness of the stripes (or wedges).

            textcenter (MeterText):
                By default, the center text will display the current amountused value
                and optionally format it using amountformat. If a MeterText value is
                provided, it will override that default behavior.

            textleft (MeterText):
                A short string inserted to the left of the center text.

            textright (MeterText):
                A short string inserted to the right of the center text.

            textfont (Union[str, Font]):
                The font used to render the center text.

            subtext (MeterText):
                Supplemental text that appears below the center text.

            subtextstyle (str):
                The bootstyle color of the subtext. One of primary,
                secondary, success, info, warning, danger, light, dark.
                The default color is Theme specific and is a lighter
                shade based on whether it is a 'light' or 'dark' theme.

            subtextfont (Union[str, Font]):
                The font used to render the subtext.

            stepsize (int):
                Sets the amount by which to change the meter indicator
                when incremented by mouse interaction.
            
            curve (MeterCurve):
                The curve type to apply to the meter value. This can be used
                to create non-linear meters.
                
            custom_curve (Callable[[float], float]):
                A custom curve function that takes a float between 0 and 1
                representing the linear meter value and returns a float
                between 0 and 1 representing the curved meter value. This
                is only used if `curve` is set to `MeterCurve.CUSTOM`, or
                left as `MeterCurve.DEFAULT` and this value is provided.
                
            update_on_press (bool):
                If `interactive` is True, this determines whether to update
                the meter value on mouse press, using the initial press location.
            
            update_on_move (bool):
                If `interactive` is True, this determines whether to 
                continuously update the meter value on mouse movement.
                
            update_on_release (bool):
                If `interactive` is True, this determines whether to update
                the meter value on mouse release, using the last location.
                
            custom_events (List[MeterEvent]):
                A list of custom events to bind to the meter's indicator widget.
                This can be used to add additional interactivity to the meter.
                Each `MeterEvent` in the list should specify the event name,
                the handler function, and whether to insert the event before
                existing events of the same type.
                
            custom_text_handlers (Dict[str, Callable[[str], str]] | tk.StringVar):
                A dictionary of custom handlers for the meter's text labels.
                The keys should be 'textleft', 'textcenter', 'textright', and 'subtext', 
                and the values should be either: 
                    - functions that take the current value, or text for non-value labels,
                        and return the updated text value. This can be used to create dynamic text labels that update based on the meter
                    - `tk.StringVar` instances that can be used to bind the text labels to external variables.

            **kwargs:
                Other keyword arguments that are passed directly to the
                `Frame` widget that contains the meter components.
        """
        super().__init__(master=master, **kwargs)

        # widget variables
        if isinstance(amountused, float) or isinstance(amounttotal, float) or isinstance(stepsize, float):
            var_class = tk.DoubleVar
            self.__supports_decimal = True
        else:
            var_class = tk.IntVar
            self.__supports_decimal = False

        self.amounttotalvar = var_class(value=amounttotal)
        self.amountminvar = var_class(value=amountmin)
        self.amountusedvar = var_class(value=amountused)
        self.amountusedvar.trace_add("write", self._update_meter)

        

        # misc settings
        self._amountformat = amountformat
        self._set_arc_offset_range(metertype, arcoffset, arcrange)
        self._towards_maximum = True
        self._metersize = utility.scale_size(self, metersize)
        self._meterthickness = utility.scale_size(self, meterthickness)
        self._stripethickness = stripethickness
        self._showtext = showtext
        self._wedgesize = wedgesize
        self._stepsize = stepsize
        self._textcenter = textcenter
        self._textleft = textleft
        self._textright = textright
        self._textfont = textfont
        self._subtext = subtext
        self._subtextfont = subtextfont
        self._subtextstyle = subtextstyle
        self._bootstyle = bootstyle
        self._interactive = interactive
        self._custom_curve = custom_curve
        self._update_on_press = update_on_press
        self._update_on_move = update_on_move
        self._update_on_release = update_on_release
        self._custom_events = {}
        self._custom_text_handlers = custom_text_handlers if custom_text_handlers is not None else {}
        if custom_events is not None and len(custom_events) > 0:
            for event in custom_events:
                self._custom_events[event.event_name] = event
            
        if curve == MeterCurve.DEFAULT:
            if custom_curve is not None:
                self._curve = MeterCurve.CUSTOM
            else:
                self._curve = MeterCurve.LINEAR
        else:
            self._curve = curve
        self._bindids: dict[str, list[str]] = {}

        self.amountuseddisplayvar: tk.StringVar = None
        # self.labelvar: tk.StringVar = None

        # if textcenter is not provided, default to showing the amountused value in the center text
        # if self._textcenter is None:
        #     self.amountuseddisplayvar = tk.StringVar(value=amountformat.format(amountused))
        # else:
        #     self.amountuseddisplayvar = None

        # if self._subtext is None:
        #     self.labelvar = tk.StringVar(value=subtext)
        # else:
        #     self.labelvar = None

        self._setup_widget()

    def _setup_widget(self):
        self.meterframe = ttk.Frame(
            master=self, width=self._metersize, height=self._metersize
        )
        self.indicator = ttk.Label(self.meterframe)
        self.textframe = ttk.Frame(self.meterframe)
        
        # amount_used = self.amountusedvar.get()

        self.textleft = ttk.Label(
            master=self.textframe,
            font=self._subtextfont,
            bootstyle=(self._subtextstyle, "metersubtxt"),
            anchor=tk.S,
            padding=(0, 5),
        )
        # self.__configure_label_text(self.textleft, self._textleft, amount_used, initial_config=True)
        
        self.textcenter = ttk.Label(
            master=self.textframe,
            bootstyle=(self._bootstyle, "meter"),
            font=self._textfont,
        )
        # self.__configure_label_text(self.textcenter, self._textcenter if self._textcenter else self.amountuseddisplayvar, amount_used, format_str=self._amountformat, initial_config=True)

        self.textright = ttk.Label(
            master=self.textframe,
            font=self._subtextfont,
            bootstyle=(self._subtextstyle, "metersubtxt"),
            anchor=tk.S,
            padding=(0, 5),
        )
        # self.__configure_label_text(self.textright, self._textright, amount_used, initial_config=True)
        
        self.subtext = ttk.Label(
            master=self.meterframe,
            bootstyle=(self._subtextstyle, "metersubtxt"),
            font=self._subtextfont,
        )
        # self.__configure_label_text(self.subtext, self._subtext if self._subtext else self.labelvar, amount_used, initial_config=True)

        self.bind("<<ThemeChanged>>", self._on_theme_change)
        self.bind("<<Configure>>", self._on_theme_change)
        self._set_interactive_bind()
        self._draw_base_image()
        self._draw_meter()

        # set widget geometery
        self.indicator.place(x=0, y=0)
        self.meterframe.pack()
        self._set_show_text()

    @property
    def supports_decimal(self):
        return self.__supports_decimal

    def _update_meter(self, *_):
        self._draw_meter()

        amount_used = self.amountusedvar.get()
        if self.amountuseddisplayvar is not None:
            self.amountuseddisplayvar.set(self._amountformat.format(amount_used))
        else:
            self.__configure_label_text(self.textcenter, self._textcenter, value=amount_used, format_str=self._amountformat)
            
        self.__configure_label_text(self.textleft, self._textleft, value=amount_used)
        self.__configure_label_text(self.textright, self._textright, value=amount_used)
        self.__configure_label_text(self.subtext, self._subtext, value=amount_used)
        
    def __configure_label_text(self, label: ttk.Label, text: MeterText, value: float | int | None=None, format_str: str=None, initial_config=False):
        result = None
        if text is None:
            if initial_config:
                # clear any existing setup such as StringVar bindings or static text
                label.configure(text=None, textvariable=None)
        else:
            if isinstance(text, tk.StringVar):
                if initial_config:
                    label.configure(textvariable=text)
            elif isinstance(text, str):
                if initial_config:
                    result = text
                    if result is not None and format_str is not None:
                        result = format_str.format(result)
            elif isinstance(text, Callable):
                result = text(value if value is not None else self.amountusedvar.get(), format_str)
                
        if result is not None:
            label.configure(text=result)
    
    def _set_widget_colors(self):
        bootstyle = (self._bootstyle, "meter", "label")
        ttkstyle = Bootstyle.ttkstyle_name(string="-".join(bootstyle))
        textcolor = self._lookup_style_option(ttkstyle, "foreground")
        background = self._lookup_style_option(ttkstyle, "background")
        troughcolor = self._lookup_style_option(ttkstyle, "space")
        self._meterforeground = textcolor
        self._meterbackground = Colors.update_hsv(background, vd=-0.1)
        self._metertrough = troughcolor

    def _set_meter_text(self):
        """Setup and pack the widget labels in the appropriate order"""
        self._set_show_text()
        self._set_subtext()

    def _set_show_text(self):
        self.textframe.pack_forget()
        self.textcenter.pack_forget()
        self.textleft.pack_forget()
        self.textright.pack_forget()
        self.subtext.pack_forget()

        if self._showtext:
            if self._subtext:
                self.textframe.place(relx=0.5, rely=0.45, anchor=tk.CENTER)
            else:
                self.textframe.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        self._set_text_left()
        self._set_text_center()
        self._set_text_right()
        self._set_subtext()

    def _set_text_left(self):
        self.__configure_label_text(self.textleft, self._textleft, initial_config=True)

        if self._showtext and self._textleft:
            self.textleft.pack(side=tk.LEFT, fill=tk.Y)
    
    def _set_text_center(self):
        # if textcenter is not provided, default to showing the amountused value in the center text
        if self._textcenter is None:
            if self.amountuseddisplayvar is None:
                self.amountuseddisplayvar = tk.StringVar(value=self._amountformat.format(self.amountusedvar.get()))
        else:
            if self.amountuseddisplayvar is not None:
                # TODO: any unbinding/disposing?
                self.amountuseddisplayvar = None
        
        self.__configure_label_text(self.textcenter, self.amountuseddisplayvar if self.amountuseddisplayvar is not None else self._textcenter, format_str=self._amountformat, initial_config=True)

        if self._showtext:
            self.textcenter.pack(side=tk.LEFT, fill=tk.Y)
    
    def _set_text_right(self):
        self.__configure_label_text(self.textright, self._textright, initial_config=True)

        if self._showtext and self._textright:
            self.textright.pack(side=tk.RIGHT, fill=tk.Y)

    def _set_subtext(self):
        # if self._subtext is None:
        #     if self.labelvar is not None:
        #         # TODO: any unbinding/disposing?
        #         self.labelvar = None
        # else:
        #     if isinstance(self._subtext, str):
        #         if self.labelvar is None:
        #             self.labelvar = tk.StringVar(value=self._subtext)
        #         else:
        #             self.labelvar.set(self._subtext)

        self.__configure_label_text(self.subtext, self._subtext, initial_config=True)

        if self._subtext is not None:
            self.subtext.place(relx=0.5, rely=0.6, anchor=tk.CENTER)
        else:
            self.subtext.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

    def _set_interactive_bind(self):
        seq1 = "<B1-Motion>"
        seq2 = "<Button-1>"
        seq3 = "<ButtonRelease-1>"
        seqs = []
        if self._update_on_move:
            seqs.append(seq1)
        if self._update_on_press:
            seqs.append(seq2)
        if self._update_on_release:
            seqs.append(seq3)
            
        for seq in seqs:
            for bindid in self._bindids.get(seq, []):
                self.indicator.unbind(seq, bindid)
        self._bindids.clear()
        
        if self._interactive:
            for seq in seqs:
                self._bindids[seq] = []
                
                ce = self._custom_events[seq] if seq in self._custom_events else None
                if ce is not None and ce.insert_before:
                    self._bindids[seq].append(self.indicator.bind(
                        seq, ce.handler, add="+"
                    ))
                self._bindids[seq].append(self.indicator.bind(
                    seq, self._on_dial_interact, add="+" if ce is not None and ce.insert_before else None
                ))
                if ce is not None and not ce.insert_before:
                    self._bindids[seq].append(self.indicator.bind(
                        seq, ce.handler, add="+"
                    ))

    def _set_arc_offset_range(self, metertype, arcoffset, arcrange):
        if metertype == SEMI:
            self._arcoffset = 135 if arcoffset is None else arcoffset
            self._arcrange = 270 if arcrange is None else arcrange
        else:
            self._arcoffset = -90 if arcoffset is None else arcoffset
            self._arcrange = 360 if arcrange is None else arcrange
        self._metertype = metertype

    def _draw_meter(self, *_):
        """Draw a meter"""
        img = self._base_image.copy()
        draw = ImageDraw.Draw(img)
        if self._stripethickness > 0:
            self._draw_striped_meter(draw)
        else:
            self._draw_solid_meter(draw)

        self._meterimage = ImageTk.PhotoImage(
            img.resize((self._metersize, self._metersize), Image.BICUBIC)
        )
        self.indicator.configure(image=self._meterimage)

    def _draw_base_image(self):
        """Draw base image to be used for subsequent updates"""
        self._set_widget_colors()
        self._base_image = Image.new(
            mode="RGBA", size=(self._metersize * M, self._metersize * M)
        )
        draw = ImageDraw.Draw(self._base_image)

        x1 = y1 = self._metersize * M - 20
        width = self._meterthickness * M
        # striped meter
        if self._stripethickness > 0:
            _from = self._arcoffset
            _to = self._arcrange + self._arcoffset
            _step = 2 if self._stripethickness == 1 else self._stripethickness
            for x in range(_from, _to, _step):
                draw.arc(
                    xy=(0, 0, x1, y1),
                    start=x,
                    end=x + self._stripethickness - 1,
                    fill=self._metertrough,
                    width=width,
                )
        # solid meter
        else:
            draw.arc(
                xy=(0, 0, x1, y1),
                start=self._arcoffset,
                end=self._arcrange + self._arcoffset,
                fill=self._metertrough,
                width=width,
            )

    def _draw_solid_meter(self, draw: ImageDraw.Draw):
        """Draw a solid meter"""
        x1 = y1 = self._metersize * M - 20
        width = self._meterthickness * M

        if self._wedgesize > 0:
            meter_value = self._meter_value()
            draw.arc(
                xy=(0, 0, x1, y1),
                start=meter_value - self._wedgesize,
                end=meter_value + self._wedgesize,
                fill=self._meterforeground,
                width=width,
            )
        else:
            draw.arc(
                xy=(0, 0, x1, y1),
                start=self._arcoffset,
                end=self._meter_value(),
                fill=self._meterforeground,
                width=width,
            )

    def _draw_striped_meter(self, draw: ImageDraw.Draw):
        """Draw a striped meter"""
        meter_value = self._meter_value()
        x1 = y1 = self._metersize * M - 20
        width = self._meterthickness * M

        if self._wedgesize > 0:
            draw.arc(
                xy=(0, 0, x1, y1),
                start=meter_value - self._wedgesize,
                end=meter_value + self._wedgesize,
                fill=self._meterforeground,
                width=width,
            )
        else:
            _from = self._arcoffset
            _to = meter_value - 1
            _step = self._stripethickness
            for x in range(_from, _to, _step):
                draw.arc(
                    xy=(0, 0, x1, y1),
                    start=x,
                    end=x + self._stripethickness - 1,
                    fill=self._meterforeground,
                    width=width,
                )

    def _meter_value(self) -> int:
        """Calculate the value to be used to draw the arc length of the
        progress meter."""
        amountused = self["amountused"]
        amounttotal = self["amounttotal"]
        amountmin = self.amountminvar.get()
        pct = None
        
        if self._curve == MeterCurve.LOGARITHMIC:
            pct = math.log(amountused / amountmin) / math.log(amounttotal / amountmin)
        elif self._curve == MeterCurve.EXPONENTIAL:
            # TODO: implement exponential meter
            amountused_exp = (math.pow(10, amountused / amounttotal) - 1) / 9 * amounttotal
            pct = (amountused_exp - amountmin) / (amountused_exp - amountmin)
        elif self._curve == MeterCurve.CUSTOM:
            if self._custom_curve is not None:
                amountused_cust = self._custom_curve(amountused / amounttotal) * amounttotal
                pct = (amountused_cust - amountmin) / (amountused_cust - amountmin)
            else:
                warn("Meter curve is set to CUSTOM but no custom_curve function provided. Defaulting to linear.")
        
        if pct is None:
            pct = (amountused - amountmin) / (amounttotal - amountmin)

        value = pct * self._arcrange + self._arcoffset
            
        if not self.supports_decimal:
            value = int(value)

        return value

    def _on_theme_change(self, *_):
        self._draw_base_image()
        self._draw_meter()

    def _on_dial_interact(self, e: tk.Event):
        """Callback for mouse drag motion on meter indicator"""
        dx = e.x - self._metersize / 2
        dy = e.y - self._metersize / 2
        rads = math.atan2(dy, dx)
        degs = math.degrees(rads)

        if degs > self._arcoffset:
            factor = degs - self._arcoffset
        else:
            factor = 360 + degs - self._arcoffset

        # clamp the value between 0 and `amounttotal`
        amounttotal = self.amounttotalvar.get()
        amountmin = self.amountminvar.get()
        lastused = self.amountusedvar.get()
        amountused = (amounttotal / self._arcrange * factor)
        step_size = self._stepsize
        
        if self._curve == MeterCurve.LOGARITHMIC:
            pct = (amountused - amountmin) / (amounttotal - amountmin)
            amountused = amountmin * math.pow((amounttotal / amountmin), pct)
            # TODO: adjust step_size based on log scale
            # step_size = self._stepsize * ((math.pow(10, amountused / amounttotal) - 1) / 9)
            # amountused = (math.pow(10, (amountused - amountmin) / (amounttotal - amountmin)) - 1) / 10 * (amounttotal - amountmin) + amountmin
        elif self._curve == MeterCurve.EXPONENTIAL:
            # TODO: implement exponential meter
            # TODO: adjust step_size based on exp scale
            step_size = self._stepsize * (math.log10(amountused + 1) / math.log10(amounttotal + 1))
            amountused = math.log10(amountused + 1) / math.log10(amounttotal + 1) * amounttotal
        elif self._curve == MeterCurve.CUSTOM:
            if self._custom_curve is not None:
                amountused = self._custom_curve(amountused / amounttotal) * amounttotal
            else:
                warn("Meter curve is set to CUSTOM but no custom_curve function provided. Defaulting to linear.")
                amountused = amountused
        else:
            step_size = self._stepsize
            
        if step_size > 0:
            # calculate amount used given stepsize
            if amountused > step_size / 2:
                amountused = amountused / step_size * step_size + step_size
            else:
                amountused = 0
        
        # if the number is the name, then do not redraw
        if lastused == amountused:
            return "break"
        # set the amount used variable
        if amountused < amountmin:
            self.amountusedvar.set(amountmin)
        elif amountused > amounttotal:
            self.amountusedvar.set(amounttotal)
        else:
            self.amountusedvar.set(amountused)
        
        return "break"  # prevent default handling of the event

    def _lookup_style_option(self, style: str, option: str):
        """Wrapper around the tcl style lookup command"""
        value = self.tk.call(
            "ttk::style", "lookup", style, "-%s" % option, None, None
        )
        return value

    def __get_label_text(self, label: ttk.Label, text: MeterText, format_str:str=None) -> str:
        if label is None or text is None:
            return ""
        if isinstance(text, tk.StringVar):
            return text.get()
        elif isinstance(text, str):
            return text
        elif isinstance(text, Callable):
            return text(self.amountusedvar.get(), format_str if format_str is not None else "{:.0f}")
        else:
            return ""

    def _configure_get(self, cnf):
        """Override the configuration get method"""
        if cnf == "arcrange":
            return self._arcrange
        elif cnf == "arcoffset":
            return self._arcoffset
        elif cnf == "amounttotal":
            return self.amounttotalvar.get()
        elif cnf == "amountused":
            return self.amountusedvar.get()
        elif cnf == "interactive":
            return self._interactive
        elif cnf == "subtextfont":
            return self._subtextfont
        elif cnf == "subtextstyle":
            return self._subtextstyle
        elif cnf == "subtext":
            return self.__get_label_text(self.subtext, self._subtext)
        elif cnf == "textcenter":
            return self.__get_label_text(self.textcenter, self._textcenter, self._amountformat)
        elif cnf == "metersize":
            return self._metersize
        elif cnf == "bootstyle":
            return self._bootstyle
        elif cnf == "metertype":
            return self._metertype
        elif cnf == "meterthickness":
            return self._meterthickness
        elif cnf == "showtext":
            return self._showtext
        elif cnf == "stripethickness":
            return self._stripethickness
        elif cnf == "textleft":
            return self.__get_label_text(self.textleft, self._textleft)
        elif cnf == "textright":
            return self.__get_label_text(self.textright, self._textright)
        elif cnf == "textfont":
            return self._textfont
        elif cnf == "wedgesize":
            return self._wedgesize
        elif cnf == "stepsize":
            return self._stepsize
        else:
            return super(ttk.Frame, self).configure(cnf)

    def _configure_set(self, **kwargs):
        """Override the configuration set method"""
        meter_text_changed = False

        if "arcrange" in kwargs:
            self._arcrange = kwargs.pop("arcrange")
        if "arcoffset" in kwargs:
            self._arcoffset = kwargs.pop("arcoffset")
        if "amounttotal" in kwargs:
            amounttotal = kwargs.pop("amounttotal")
            self.amounttotalvar.set(amounttotal)
        if "amountused" in kwargs:
            amountused = kwargs.pop("amountused")
            self.amountusedvar.set(amountused)
        if "interactive" in kwargs:
            self._interactive = kwargs.pop("interactive")
            self._set_interactive_bind()
        if "subtextfont" in kwargs:
            self._subtextfont = kwargs.pop("subtextfont")
            self.subtext.configure(font=self._subtextfont)
            self.textleft.configure(font=self._subtextfont)
            self.textright.configure(font=self._subtextfont)
        if "subtextstyle" in kwargs:
            self._subtextstyle = kwargs.pop("subtextstyle")
            self.subtext.configure(bootstyle=[self._subtextstyle, "meter"])
        if "metersize" in kwargs:
            self._metersize = utility.scale_size(kwargs.pop("metersize"))
            self.meterframe.configure(
                height=self._metersize, width=self._metersize
            )
        if "bootstyle" in kwargs:
            self._bootstyle = kwargs.pop("bootstyle")
            self.textcenter.configure(bootstyle=[self._bootstyle, "meter"])
        if "metertype" in kwargs:
            self._metertype = kwargs.pop("metertype")
        if "meterthickness" in kwargs:
            self._meterthickness = kwargs.pop("meterthickness")
        if "stripethickness" in kwargs:
            self._stripethickness = kwargs.pop("stripethickness")
        if "subtext" in kwargs:
            self._subtext = kwargs.pop("subtext")
            meter_text_changed = True
        if "textleft" in kwargs:
            self._textleft = kwargs.pop("textleft")
            meter_text_changed = True
        if "textcenter" in kwargs:
            self._textcenter = kwargs.pop("textcenter")
            meter_text_changed = True
        if "textright" in kwargs:
            self._textright = kwargs.pop("textright")
            meter_text_changed = True
        if "showtext" in kwargs:
            self._showtext = kwargs.pop("showtext")
            meter_text_changed = True
        if "textfont" in kwargs:
            self._textfont = kwargs.pop("textfont")
            self.textcenter.configure(font=self._textfont)
        if "wedgesize" in kwargs:
            self._wedgesize = kwargs.pop("wedgesize")
        if "stepsize" in kwargs:
            self._stepsize = kwargs.pop("stepsize")
        
        if meter_text_changed:
            self._set_meter_text()

        try:
            if self._metertype:
                self._set_arc_offset_range(
                    metertype=self._metertype,
                    arcoffset=self._arcoffset,
                    arcrange=self._arcrange,
                )
        except AttributeError:
            return

        self._draw_base_image()
        self._draw_meter()

        # pass remaining configurations to `ttk.Frame.configure`
        super(ttk.Frame, self).configure(**kwargs)

    def __getitem__(self, key: str):
        return self._configure_get(key)

    def __setitem__(self, key: str, value) -> None:
        self._configure_set(**{key: value})

    def configure(self, cnf=None, **kwargs):
        """Configure the options for this widget.

        Parameters:
            cnf (Dict[str, Any], optional):
                A dictionary of configuration options.

            **kwargs: Optional keyword arguments.
        """
        if cnf is not None:
            return self._configure_get(cnf)
        else:
            self._configure_set(**kwargs)

    def step(self, delta=1):
        """Increase the indicator value by `delta`

        The indicator will reverse direction and count down once it
        reaches the maximum value.

        Parameters:

            delta (int):
                The amount to change the indicator.
        """
        amount_used = self.amountusedvar.get()
        amount_total = self.amounttotalvar.get()

        if self._towards_maximum:
            amount_updated = amount_used + delta
        else:
            amount_updated = amount_used - delta

        if amount_updated >= amount_total:
            self._towards_maximum = False
            self.amountusedvar.set(amount_total - (amount_updated - amount_total))
        elif amount_updated < 0:
            self._towards_maximum = True
            self.amountusedvar.set(abs(amount_updated))
        else:
            self.amountusedvar.set(amount_updated)
