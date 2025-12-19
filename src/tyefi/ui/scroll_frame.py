# from typing import Union, Tuple, Optional, Any
# try:
#     from typing import Literal
# except ImportError:
#     from typing_extensions import Literal
# import tkinter
# import sys
# from tyefi.ui.__init__ import *


# from customtkinter.windows.widgets.ctk_frame import CTkFrame
# from customtkinter.windows.widgets.ctk_scrollbar import CTkScrollbar
# from customtkinter.windows.widgets.appearance_mode import CTkAppearanceModeBaseClass
# from customtkinter.windows.widgets.scaling import CTkScalingBaseClass
# from customtkinter.windows.widgets.core_widget_classes import CTkBaseClass
# from customtkinter.windows.widgets.ctk_label import CTkLabel
# from customtkinter.windows.widgets.font import CTkFont
# from customtkinter.windows.widgets.theme import ThemeManager


# class ScrollFrame(tkinter.Frame, CTkAppearanceModeBaseClass, CTkScalingBaseClass, tkinter.XView, tkinter.YView):
#     def __init__(self,
#                  master: Any,
#                  width: int = 200,
#                  height: int = 200,
#                  corner_radius: Optional[Union[int, str]] = None,
#                  border_width: Optional[Union[int, str]] = None,

#                  bg_color: Union[str, Tuple[str, str]] = "transparent",
#                  fg_color: Optional[Union[str, Tuple[str, str]]] = None,
#                  border_color: Optional[Union[str, Tuple[str, str]]] = None,
#                  scrollbar_fg_color: Optional[Union[str, Tuple[str, str]]] = None,
#                  scrollbar_button_color: Optional[Union[str, Tuple[str, str]]] = None,
#                  scrollbar_button_hover_color: Optional[Union[str, Tuple[str, str]]] = None,
#                  label_fg_color: Optional[Union[str, Tuple[str, str]]] = None,
#                  label_text_color: Optional[Union[str, Tuple[str, str]]] = None,

#                  label_text: str = "",
#                  label_font: Optional[Union[tuple, CTkFont]] = None,
#                  label_anchor: str = "center",
#                  orientation: ScrollDir=ScrollDir.VERTICAL):

#         self._orientation = orientation

#         # dimensions independent of scaling
#         self._desired_width = width  # _desired_width and _desired_height, represent desired size set by width and height
#         self._desired_height = height

#         self._parent_frame = CTkFrame(master=master, width=0, height=0, corner_radius=corner_radius,
#                                       border_width=border_width, bg_color=bg_color, fg_color=fg_color, border_color=border_color)
#         self._parent_canvas = tkinter.Canvas(master=self._parent_frame, highlightthickness=0)
#         self._set_scroll_increments()

#         if self._orientation.is_horizontal:
#             self._hscrollbar = CTkScrollbar(master=self._parent_frame, orientation="horizontal", command=self._parent_canvas.xview,
#                                            fg_color=scrollbar_fg_color, button_color=scrollbar_button_color, button_hover_color=scrollbar_button_hover_color)
#             self._parent_canvas.configure(xscrollcommand=self._hscrollbar.set)
#         else:
#             self._hscrollbar = None

#         if self._orientation.is_vertical:
#             self._vscrollbar = CTkScrollbar(master=self._parent_frame, orientation="vertical", command=self._parent_canvas.yview,
#                                            fg_color=scrollbar_fg_color, button_color=scrollbar_button_color, button_hover_color=scrollbar_button_hover_color)
#             self._parent_canvas.configure(yscrollcommand=self._vscrollbar.set)
#         else:
#             self._vscrollbar = None
            
#         self._label_text = label_text
#         self._label = CTkLabel(self._parent_frame, text=label_text, anchor=label_anchor, font=label_font,
#                                corner_radius=self._parent_frame.cget("corner_radius"), text_color=label_text_color,
#                                fg_color=ThemeManager.theme["CTkScrollableFrame"]["label_fg_color"] if label_fg_color is None else label_fg_color)

#         tkinter.Frame.__init__(self, master=self._parent_canvas, highlightthickness=0)
#         CTkAppearanceModeBaseClass.__init__(self)
#         CTkScalingBaseClass.__init__(self, scaling_type="widget")

#         self._parent_canvas.configure(width=self._apply_widget_scaling(self._desired_width),
#                                       height=self._apply_widget_scaling(self._desired_height))

#         self.bind("<Configure>", lambda e: self._parent_canvas.configure(scrollregion=self._parent_canvas.bbox("all")))
#         self._parent_canvas.bind("<Configure>", self._fit_frame_dimensions_to_canvas)
#         self.bind_all("<MouseWheel>", self._mouse_wheel_all, add="+")
#         self.bind_all("<KeyPress-Shift_L>", self._keyboard_shift_press_all, add="+")
#         self.bind_all("<KeyPress-Shift_R>", self._keyboard_shift_press_all, add="+")
#         self.bind_all("<KeyRelease-Shift_L>", self._keyboard_shift_release_all, add="+")
#         self.bind_all("<KeyRelease-Shift_R>", self._keyboard_shift_release_all, add="+")
#         self._create_window_id = self._parent_canvas.create_window(0, 0, window=self, anchor="nw")

#         if self._parent_frame.cget("fg_color") == "transparent":
#             tkinter.Frame.configure(self, bg=self._apply_appearance_mode(self._parent_frame.cget("bg_color")))
#             self._parent_canvas.configure(bg=self._apply_appearance_mode(self._parent_frame.cget("bg_color")))
#         else:
#             tkinter.Frame.configure(self, bg=self._apply_appearance_mode(self._parent_frame.cget("fg_color")))
#             self._parent_canvas.configure(bg=self._apply_appearance_mode(self._parent_frame.cget("fg_color")))

#         self._shift_pressed = False
    
#     @property
#     def orientation(self) -> ScrollDir:
#         return self._orientation

#     @property
#     def vscrollbar(self):
#         return self._vscrollbar
    
#     @property
#     def hscrollbar(self):
#         return self._hscrollbar
    
#     @property
#     def scrollbars(self):
#         sb = []
#         if self._vscrollbar is not None:
#             sb.append(self._vscrollbar)
#         if self._hscrollbar is not None:
#             sb.append(self._hscrollbar)
#         return sb

#     def destroy(self):
#         tkinter.Frame.destroy(self)
#         CTkAppearanceModeBaseClass.destroy(self)
#         CTkScalingBaseClass.destroy(self)

#     def _create_grid(self):
#         border_spacing = self._apply_widget_scaling(self._parent_frame.cget("corner_radius") + self._parent_frame.cget("border_width"))

#         if self._orientation.is_horizontal:
#             self._parent_frame.grid_columnconfigure(0, weight=1)
#             self._parent_frame.grid_rowconfigure(1, weight=1)
#             self._parent_canvas.grid(row=1, column=0, sticky="nsew", padx=border_spacing, pady=(border_spacing, 0))
#             self._hscrollbar.grid(row=2, column=0, sticky="nsew", padx=border_spacing)

#             if self._label_text is not None and self._label_text != "":
#                 self._label.grid(row=0, column=0, sticky="ew", padx=border_spacing, pady=border_spacing)
#             else:
#                 self._label.grid_forget()

#         if self._orientation.is_vertical or self._orientation == "both":
#             self._parent_frame.grid_columnconfigure(0, weight=1)
#             self._parent_frame.grid_rowconfigure(1, weight=1)
#             self._parent_canvas.grid(row=1, column=0, sticky="nsew", padx=(border_spacing, 0), pady=border_spacing)
#             self._vscrollbar.grid(row=1, column=1, sticky="nsew", pady=border_spacing)

#             if self._label_text is not None and self._label_text != "":
#                 self._label.grid(row=0, column=0, columnspan=2, sticky="ew", padx=border_spacing, pady=border_spacing)
#             else:
#                 self._label.grid_forget()

#     def _set_appearance_mode(self, mode_string):
#         super()._set_appearance_mode(mode_string)

#         if self._parent_frame.cget("fg_color") == "transparent":
#             tkinter.Frame.configure(self, bg=self._apply_appearance_mode(self._parent_frame.cget("bg_color")))
#             self._parent_canvas.configure(bg=self._apply_appearance_mode(self._parent_frame.cget("bg_color")))
#         else:
#             tkinter.Frame.configure(self, bg=self._apply_appearance_mode(self._parent_frame.cget("fg_color")))
#             self._parent_canvas.configure(bg=self._apply_appearance_mode(self._parent_frame.cget("fg_color")))

#     def _set_scaling(self, new_widget_scaling, new_window_scaling):
#         super()._set_scaling(new_widget_scaling, new_window_scaling)

#         self._parent_canvas.configure(width=self._apply_widget_scaling(self._desired_width),
#                                       height=self._apply_widget_scaling(self._desired_height))

#     def _set_dimensions(self, width=None, height=None):
#         if width is not None:
#             self._desired_width = width
#         if height is not None:
#             self._desired_height = height

#         self._parent_canvas.configure(width=self._apply_widget_scaling(self._desired_width),
#                                       height=self._apply_widget_scaling(self._desired_height))

#     def configure(self, **kwargs):
#         if "width" in kwargs:
#             self._set_dimensions(width=kwargs.pop("width"))

#         if "height" in kwargs:
#             self._set_dimensions(height=kwargs.pop("height"))

#         if "corner_radius" in kwargs:
#             new_corner_radius = kwargs.pop("corner_radius")
#             self._parent_frame.configure(corner_radius=new_corner_radius)
#             if self._label is not None:
#                 self._label.configure(corner_radius=new_corner_radius)
#             self._create_grid()

#         if "border_width" in kwargs:
#             self._parent_frame.configure(border_width=kwargs.pop("border_width"))
#             self._create_grid()

#         if "fg_color" in kwargs:
#             self._parent_frame.configure(fg_color=kwargs.pop("fg_color"))

#             if self._parent_frame.cget("fg_color") == "transparent":
#                 tkinter.Frame.configure(self, bg=self._apply_appearance_mode(self._parent_frame.cget("bg_color")))
#                 self._parent_canvas.configure(bg=self._apply_appearance_mode(self._parent_frame.cget("bg_color")))
#             else:
#                 tkinter.Frame.configure(self, bg=self._apply_appearance_mode(self._parent_frame.cget("fg_color")))
#                 self._parent_canvas.configure(bg=self._apply_appearance_mode(self._parent_frame.cget("fg_color")))

#             for child in self.winfo_children():
#                 if isinstance(child, CTkBaseClass):
#                     child.configure(bg_color=self._parent_frame.cget("fg_color"))

#         if "scrollbar_fg_color" in kwargs:
#             if self._hscrollbar is not None:
#                 self._hscrollbar.configure(fg_color=kwargs.pop("scrollbar_fg_color"))
#             if self._vscrollbar is not None:
#                 self._vscrollbar.configure(fg_color=kwargs.pop("scrollbar_fg_color"))

#         if "scrollbar_button_color" in kwargs:
#             if self._hscrollbar is not None:
#                 self._hscrollbar.configure(button_color=kwargs.pop("scrollbar_button_color"))
#             if self._vscrollbar is not None:
#                 self._vscrollbar.configure(button_color=kwargs.pop("scrollbar_button_color"))

#         if "scrollbar_button_hover_color" in kwargs:
#             if self._hscrollbar is not None:
#                 self._hscrollbar.configure(button_hover_color=kwargs.pop("scrollbar_button_hover_color"))
#             if self._vscrollbar is not None:
#                 self._vscrollbar.configure(button_hover_color=kwargs.pop("scrollbar_button_hover_color"))

#         if "label_text" in kwargs:
#             self._label_text = kwargs.pop("label_text")
#             self._label.configure(text=self._label_text)
#             self._create_grid()

#         if "label_font" in kwargs:
#             self._label.configure(font=kwargs.pop("label_font"))

#         if "label_text_color" in kwargs:
#             self._label.configure(text_color=kwargs.pop("label_text_color"))

#         if "label_fg_color" in kwargs:
#             self._label.configure(fg_color=kwargs.pop("label_fg_color"))

#         if "label_anchor" in kwargs:
#             self._label.configure(anchor=kwargs.pop("label_anchor"))

#         self._parent_frame.configure(**kwargs)

#     def cget(self, attribute_name: str):
#         if attribute_name == "width":
#             return self._desired_width
#         elif attribute_name == "height":
#             return self._desired_height

#         elif attribute_name == "label_text":
#             return self._label_text
#         elif attribute_name == "label_font":
#             return self._label.cget("font")
#         elif attribute_name == "label_text_color":
#             return self._label.cget("_text_color")
#         elif attribute_name == "label_fg_color":
#             return self._label.cget("fg_color")
#         elif attribute_name == "label_anchor":
#             return self._label.cget("anchor")

#         elif attribute_name.startswith("scrollbar_fg_color"):
#             return (self._hscrollbar if self._hscrollbar else self._vscrollbar).cget("fg_color")
#         elif attribute_name.startswith("scrollbar_button_color"):
#             return (self._hscrollbar if self._hscrollbar else self._vscrollbar).cget("button_color")
#         elif attribute_name.startswith("scrollbar_button_hover_color"):
#             return (self._hscrollbar if self._hscrollbar else self._vscrollbar).cget("button_hover_color")

#         else:
#             return self._parent_frame.cget(attribute_name)

#     def _fit_frame_dimensions_to_canvas(self, event):
#         if self._orientation.is_horizontal:
#             self._parent_canvas.itemconfig(self._create_window_id, height=self._parent_canvas.winfo_height())
#         if self._orientation.is_vertical:
#             self._parent_canvas.itemconfigure(self._create_window_id, width=self._parent_canvas.winfo_width())

#     def _set_scroll_increments(self):
#         if sys.platform.startswith("win"):
#             self._parent_canvas.configure(xscrollincrement=1, yscrollincrement=1)
#         elif sys.platform == "darwin":
#             self._parent_canvas.configure(xscrollincrement=4, yscrollincrement=8)

#     def _mouse_wheel_all(self, event):
#         if self.check_if_master_is_canvas(event.widget):
#             if sys.platform.startswith("win"):
#                 if self._shift_pressed:
#                     if self._parent_canvas.xview() != (0.0, 1.0):
#                         self._parent_canvas.xview("scroll", -int(event.delta / 6), "units")
#                 else:
#                     if self._parent_canvas.yview() != (0.0, 1.0):
#                         self._parent_canvas.yview("scroll", -int(event.delta / 6), "units")
#             elif sys.platform == "darwin":
#                 if self._shift_pressed:
#                     if self._parent_canvas.xview() != (0.0, 1.0):
#                         self._parent_canvas.xview("scroll", -event.delta, "units")
#                 else:
#                     if self._parent_canvas.yview() != (0.0, 1.0):
#                         self._parent_canvas.yview("scroll", -event.delta, "units")
#             else:
#                 if self._shift_pressed:
#                     if self._parent_canvas.xview() != (0.0, 1.0):
#                         self._parent_canvas.xview("scroll", -event.delta, "units")
#                 else:
#                     if self._parent_canvas.yview() != (0.0, 1.0):
#                         self._parent_canvas.yview("scroll", -event.delta, "units")

#     def _keyboard_shift_press_all(self, event):
#         self._shift_pressed = True

#     def _keyboard_shift_release_all(self, event):
#         self._shift_pressed = False

#     def check_if_master_is_canvas(self, widget):
#         if widget == self._parent_canvas:
#             return True
#         elif widget.master is not None:
#             return self.check_if_master_is_canvas(widget.master)
#         else:
#             return False

#     def pack(self, **kwargs):
#         self._parent_frame.pack(**kwargs)

#     def place(self, **kwargs):
#         self._parent_frame.place(**kwargs)

#     def grid(self, **kwargs):
#         self._parent_frame.grid(**kwargs)

#     def pack_forget(self):
#         self._parent_frame.pack_forget()

#     def place_forget(self, **kwargs):
#         self._parent_frame.place_forget()

#     def grid_forget(self, **kwargs):
#         self._parent_frame.grid_forget()

#     def grid_remove(self, **kwargs):
#         self._parent_frame.grid_remove()

#     def grid_propagate(self, **kwargs):
#         self._parent_frame.grid_propagate()

#     def grid_info(self, **kwargs):
#         return self._parent_frame.grid_info()

#     def lift(self, aboveThis=None):
#         self._parent_frame.lift(aboveThis)

#     def lower(self, belowThis=None):
#         self._parent_frame.lower(belowThis)
        
#     def xview(self, *args):
#         """Query and change the horizontal position of the view."""
#         return self._parent_canvas.xview(*args)

#     def xview_moveto(self, fraction):
#         """Adjusts the view in the window so that FRACTION of the
#         total width of the canvas is off-screen to the left."""
#         self._parent_canvas.xview_moveto(fraction)

#     def xview_scroll(self, number, what):
#         """Shift the x-view according to NUMBER which is measured in "units"
#         or "pages" (WHAT)."""
#         self._parent_canvas.xview_scroll(number, what)

#     def yview(self, *args):
#         """Query and change the vertical position of the view."""
#         return self._parent_canvas.yview(*args)

#     def yview_moveto(self, fraction):
#         """Adjusts the view in the window so that FRACTION of the
#         total height of the canvas is off-screen to the top."""
#         self._parent_canvas.yview_moveto(fraction)

#     def yview_scroll(self, number, what):
#         """Shift the y-view according to NUMBER which is measured in
#         "units" or "pages" (WHAT)."""
#         self._parent_canvas.yview_scroll(number, what)