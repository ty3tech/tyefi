from tyefi.ui.__init__ import *


class Point:
    def __init__(self, x: float=0.0, y: float=0.0):
        self.x = x
        self.y = y


class Gesture:
    def __init__(self, widget: Widget, sensitivity: tuple[float, float] | float=1.0, enabled=True, 
                log: LogWriter=None, log_level=DEF_LOG_LEVEL):
        if widget is None:
            raise ValueError("widget cannot be None")
        
        self.__widget = widget
        self.__start_x = 0
        self.__start_y = 0
        self.__current_x = 0
        self.__current_y = 0
        self.__is_enabled = False
        self.__is_gesturing = False
        self.__is_moving = False
        self.__start_time = 0
        self.__end_time = 0
        self._delta_accum = (0, 0)
        self.__log = log if log is not None else LogWriter(self, name=f"{self.__class__.__name__}[{self.widget}]", min_sev=log_level)
        self.__move_frame = 0
        if isinstance(sensitivity, float):
            self.__sensitivity = (sensitivity, sensitivity)
        elif isinstance(sensitivity, tuple) and len(sensitivity) == 2:
            self.__sensitivity = sensitivity
        else:
            raise ValueError("sensitivity must be a float or a tuple of two floats")
        
        if enabled:
            self.enable()

    @property
    def widget(self):
        return self.__widget
    
    @property
    def sensitivity(self) -> tuple[float, float]:
        return self.__sensitivity
    
    @property
    def sensitivity_x(self) -> float:
        return self.__sensitivity[0]

    @property
    def sensitivity_y(self) -> float:
        return self.__sensitivity[1]

    @property
    def start_x(self):
        return self.__start_x

    @property
    def start_y(self):
        return self.__start_y

    @property
    def current_x(self):
        return self.__current_x

    @property
    def current_y(self):
        return self.__current_y
    
    @property
    def travel_x(self):
        return self.__current_x - self.__start_x
    
    @property
    def travel_y(self):
        return self.__current_y - self.__start_y

    @property
    def delta(self):
        return (self.__current_x - self.__start_x, self.__current_y - self.__start_y)

    @property
    def delta_accum(self) -> tuple[int, int]:
        return self._delta_accum

    @property
    def elapsed_time(self):
        if self.is_gesturing:
            return now() - self.__start_time
        else:
            return self.__end_time - self.__start_time
    
    @property
    def is_enabled(self):
        return self.__is_enabled

    @property
    def is_gesturing(self):
        return self.__is_gesturing
    
    @property
    def log(self):
        return self.__log
    
    def enable(self, enabled: bool=True):
        if enabled:
            if not self.is_enabled:
                self.widget.bind_all("<Button-1>", self.begin, add=False)
                self.widget.bind_all("<B1-Motion>", self.move, add=False)
                self.widget.bind_all("<ButtonRelease-1>", self.end, add=False)
                self.__is_enabled = True
        else:
            self.disable()
    
    def disable(self, disabled: bool=True):
        if disabled:
            if self.is_enabled:
                self.widget.unbind_all("<Button-1>")
                self.widget.unbind_all("<B1-Motion>")
                self.widget.unbind_all("<ButtonRelease-1>")
                self.__is_enabled = False
        else:
            self.enable()

    def __verify_enabled(self):
        if not self.is_enabled:
            self.log.error("Gesture is not enabled. Call enable() before using the gesture.")
            return False
        return True

    def begin(self, e: tk.Event):
        if not self.__verify_enabled():
            return
        
        self.log.info(f"Gesture[{self.widget}] begin: x={e.x}, y={e.y}, xroot={e.x_root}, yroot={e.y_root}")

        self._delta_accum = (0, 0)
        self.__start_x = e.x_root
        self.__start_y = e.y_root
        self.__current_x = e.x_root
        self.__current_y = e.y_root
        self.__is_gesturing = True
        self.__start_time = now()
        self._on_begin(e)
        
        return "break"
    
    def _on_begin(self, e: tk.Event):
        pass
    
    def __pause_move(self):
        self.widget.unbind_all("<B1-Motion>")
        self.__is_moving = True
    
    def __resume_move(self):
        self.widget.bind_all("<B1-Motion>", self.move, add=False)
        self.__is_moving = False
    
    def move(self, e: tk.Event):
        if not self.__verify_enabled():
            return "break"
        
        if not self.is_gesturing:
            return "break"
        
        if self.__is_moving:
            # prevent re-entrancy
            return "break"
        
        # if self.__move_frame == TyefiEngine.instance.frame:
        #     # prevent multiple moves in the same frame
        #     self.log.info(f"detected multiple move events on frame {self.__move_frame}, ignoring...")
        #     return "break"
        
        try:
            self.__pause_move()
            
            delta = ((e.x_root - self.__current_x) * self.sensitivity_x, (e.y_root - self.__current_y) * self.sensitivity_y)

            # TODO: this happens (at least in the ScrollFrame) when the canvas/viewport jumps, the movement amount
            # seems to be added to the delta, resulting in a large jump. For now, just ignore large deltas but need
            # to find a better solution.
            # if abs(delta[0]) > 10:
            #     self.log.warn(f"Large delta_x detected: {delta[0]}. Ignoring.")
            #     delta = (0, delta[1])
            # if abs(delta[1]) > 10:
            #     self.log.warn(f"Large delta_y detected: {delta[1]}. Ignoring.")
            #     delta = (delta[0], 0)

            self.log.info(f"Gesture[{self.widget}] move frame {TyefiEngine.instance.frame}: x={e.x}, y={e.y}, xroot={e.x_root}, yroot={e.y_root}, x_travel={self.travel_x}, y_travel={self.travel_y}, delta_x={delta[0]}, delta_y={delta[1]}")
            
            self.__current_x = e.x_root
            self.__current_y = e.y_root
            
            if delta[0] != 0 or delta[1] != 0:
                self.__move_frame = TyefiEngine.instance.frame
                self._delta_accum = (self._delta_accum[0] + delta[0], self._delta_accum[1] + delta[1])
                self._on_move(e, delta)
        finally:
            self.__resume_move()

        return "break"
    

    def _on_move(self, e: tk.Event, delta: tuple[float, float]):
        pass

    def end(self, e: tk.Event):
        if not self.__verify_enabled():
            return
        if not self.is_gesturing:
            self.log.error("Gesture end called but gesture is not active.")
            return
        
        self.log.info(f"Gesture[{self.widget}] end: x={e.x}, y={e.y}, xroot={e.x_root}, yroot={e.y_root}")
        
        self.__current_x = e.x_root
        self.__current_y = e.y_root
        self.__is_gesturing = False
        self.__end_time = now()
        self._on_end(e)

        return "break"
    
    def _on_end(self, e: tk.Event):
        pass
        
    def clear_delta_accum(self, clear_x=True, clear_y=True):
        self._delta_accum = (0 if clear_x else self._delta_accum[0], 0 if clear_y else self._delta_accum[1])
        
    def update(self, elapsed: float):
        if not self.__verify_enabled():
            return
        
        self._on_update(elapsed)
        
    def _on_update(self, elapsed: float):
        pass


class ScrollGesture(Gesture):
    def __init__(self, 
                widget: Widget, 
                scroll_dir: ScrollDir=ScrollDir.AUTO,
                xview_scroll: Callable[[float | int, str], None]=None,
                yview_scroll: Callable[[float | int, str], None]=None, 
                xview_moveto: Callable[[float], None]=None,
                yview_moveto: Callable[[float], None]=None,
                bbox: Callable[[], tuple[float, float, float, float]]=None,
                get_width: Callable[[], int]=None,
                get_height: Callable[[], int]=None,
                sensitivity: tuple[float, float] | float=1.0, 
                velocity_decay: float = 0.9, 
                velocity_magnitude: tuple[float, float] | float=1.0, 
                use_delta_accum=False, 
                delta_thresh=(1.0, 1.0), 
                scroll_unit="units",
                log: LogWriter=None, 
                log_level=DEF_LOG_LEVEL, 
                enabled=True):
        super().__init__(widget, sensitivity=sensitivity, log=log, log_level=log_level, enabled=enabled)
        
        self.__scroll_dir = scroll_dir
        self.__xview_scroll = xview_scroll
        self.__yview_scroll = yview_scroll
        self.__xview_moveto = xview_moveto
        self.__yview_moveto = yview_moveto
        self.__get_width = get_width if get_width is not None else widget.winfo_reqwidth
        self.__get_height = get_height if get_height is not None else widget.winfo_reqheight
        self.__bbox = bbox if bbox is not None else (lambda: widget.bbox() if hasattr(widget, "bbox") else (0, 0, widget.winfo_reqwidth(), widget.winfo_reqheight()))
        self.__velocity_decay = velocity_decay
        self.__velocity = (0, 0)
        self.__use_delta_accum = use_delta_accum
        self.__scroll_unit = scroll_unit
        self.__delta_thresh = delta_thresh
        self.__start_bbox = (0, 0, 0, 0)
        
        if self.scroll_dir.is_horizontal:
            if self.__xview_scroll is None and isinstance(widget, tk.XView) or hasattr(widget, "xview_scroll"):
                if scroll_dir != ScrollDir.AUTO or self.__yview_scroll is None:
                    # only auto-assign xview if no view is provided
                    self.__xview_scroll = widget.xview_scroll
            if self.__xview_moveto is None and isinstance(widget, tk.XView) or hasattr(widget, "xview_moveto"):
                if scroll_dir != ScrollDir.AUTO or self.__yview_scroll is None:
                    # only auto-assign xview if no view is provided
                    self.__xview_moveto = widget.xview_moveto
            if scroll_dir != ScrollDir.AUTO and (self.__xview_scroll is None and self.__xview_moveto is None):
                raise ValueError("ScrollGesture: widget does not support horizontal scrolling (missing xview method)")
            
        if self.scroll_dir.is_vertical:
            if self.__yview_scroll is None and isinstance(widget, tk.YView) or hasattr(widget, "yview_scroll"):
                if scroll_dir != ScrollDir.AUTO or self.__xview_scroll is None:
                    # only auto-assign yview if no view is provided
                    self.__yview_scroll = widget.yview_scroll
            if self.__yview_moveto is None and isinstance(widget, tk.YView) or hasattr(widget, "yview_moveto"):
                if scroll_dir != ScrollDir.AUTO or self.__xview_scroll is None:
                    # only auto-assign yview if no view is provided
                    self.__yview_moveto = widget.yview_moveto
            if scroll_dir != ScrollDir.AUTO and (self.__yview_scroll is None and self.__yview_moveto is None):
                raise ValueError("ScrollGesture: widget does not support vertical scrolling (missing yview method)")       
        
        if self.__xview_scroll is None and self.__yview_scroll is None and self.__xview_moveto is None and self.__yview_moveto is None:
            raise ValueError("ScrollGesture: widget does not support any scrolling (missing xview and yview methods)")
        
        if isinstance(velocity_magnitude, float):
            self.__velocity_magnitude = (velocity_magnitude, velocity_magnitude)
        elif isinstance(velocity_magnitude, int):
            self.__velocity_magnitude = (float(velocity_magnitude), float(velocity_magnitude))
        elif isinstance(velocity_magnitude, tuple) and len(velocity_magnitude) == 2:
            self.__velocity_magnitude = velocity_magnitude
        else:
            raise ValueError("velocity_magnitude must be a float or a tuple of two floats")
    
    @property
    def scroll_dir(self):
        return self.__scroll_dir
    
    @property
    def xview_scroll(self):
        return self.__xview_scroll
    
    @property
    def xview_moveto(self):
        return self.__xview_moveto
    
    @property
    def yview_scroll(self):
        return self.__yview_scroll
    
    @property
    def yview_moveto(self):
        return self.__yview_moveto

    @property
    def has_velocity(self, check_x=True, check_y=True):
        return (check_x and abs(self.__velocity[0]) > 2.0) or (check_y and abs(self.__velocity[1]) > 2.0)

    @property
    def velocity(self):
        return self.__velocity
    
    @property
    def use_delta_accum(self):
        return self.__use_delta_accum
    
    @property
    def velocity_decay(self):
        return self.__velocity_decay
    
    @property
    def velocity_magnitude(self):
        return self.__velocity_magnitude
    
    @property
    def velocity_magnitude_x(self):
        return self.__velocity_magnitude[0]

    @property
    def velocity_magnitude_y(self):
        return self.__velocity_magnitude[1]

    @property
    def scroll_unit(self):
        return self.__scroll_unit

    def __calc_velocity(self):
        if self.elapsed_time == 0:
            return (0, 0)
        if self.scroll_dir.is_horizontal:
            dx = self.travel_x # self.current_x - self.start_x
            vx = dx / self.elapsed_time
        else:
            vx = 0

        if self.scroll_dir.is_vertical:
            dy = self.travel_y # self.current_y - self.start_y
            vy = dy / self.elapsed_time
        else:
            vy = 0
            
        self.log.info(f"calculated velocity: vx={vx}, vy={vy}, travel_x={self.travel_x}, travel_y={self.travel_y}, elapsed_time={self.elapsed_time}")

        return (vx, vy)
    
    def _on_begin(self, e: tk.Event):
        self.__velocity = (0, 0)
        self.__start_bbox = self.__bbox()
        
    def __scroll_by(self, x: float | int, y: float | int):
        # if self.scroll_unit == "pixels":
        #     x = float(x)
        #     y = float(y)
        # else:
        #     x = int(x)
        #     y = int(y)
        
        x = int(x)
        y = int(y)
        
        if x != 0 and self.scroll_dir.is_horizontal and self.__xview_scroll is not None:
            self.__xview_scroll(x, self.scroll_unit)
        if y != 0 and self.scroll_dir.is_vertical and self.__yview_scroll is not None:
            self.__yview_scroll(y, self.scroll_unit)

    def _on_move(self, e: tk.Event, delta: tuple[float, float]):
        # info(f"ScrollGesture update: x={e.x}, y={e.y}, xroot={e.x_root}, yroot={e.y_root}, delta_x={delta[0]}, delta_y={delta[1]}")
        
        if delta[0] != 0:
            if self.scroll_dir.is_horizontal and self.__xview_moveto is not None:
                # if we have a moveto method, use it instead of scroll
                bbox = self.__bbox()
                width = bbox[2]# - self.widget.winfo_width()
                xstart = self.__start_bbox[0]
                xdist = self.travel_x
                xpos = xstart + xdist
                moveto = min(max(xpos / -width, 0), 1)
                wtravel = bbox[0] - xstart
                    
                # self.log.info(
                #             f"ScrollGesture xmove: \n" +
                #             f"                            mouse_start_x={self.start_x},\n" +
                #             f"                            mouse_x={self.current_x},\n" +
                #             f"                            xtravel={self.travel_x},\n" +
                #             f"                            widget_start_x={self.__start_bbox[0]}, \n" +
                #             f"                            widget_x={bbox[0]},\n" +
                #             f"                            wtravel={wtravel},\n" +
                #             f"                            xdist={xdist},\n" +
                #             f"                            xpos={xpos},\n" +
                #             f"                            width={width},\n" +
                #             f"                            moveto={moveto}")
                self.__xview_moveto(moveto)
            elif self.scroll_dir.is_horizontal and self.__xview_scroll is not None:
                if self.use_delta_accum:
                    if self.delta_accum[0] * self.sensitivity_x > self.__delta_thresh[0]:
                        self.__scroll_by(-1, 0)
                        self.clear_delta_accum()
                    elif self.delta_accum[0] * self.sensitivity_x < -self.__delta_thresh[0]:
                        self.__scroll_by(1, 0)
                        self.clear_delta_accum()
                else:
                    self.__scroll_by(-delta[0] * self.sensitivity_x, 0)

        if delta[1] != 0:
            if self.scroll_dir.is_vertical and self.__yview_moveto is not None:
                # if we have a moveto method, use it instead of scroll
                bbox = self.__bbox()
                height = bbox[3]
                self.__yview_moveto(self.current_y / height)
            elif self.scroll_dir.is_vertical and self.__yview_scroll is not None:
                if self.use_delta_accum:
                    if self.delta_accum[1] * self.sensitivity_y > self.__delta_thresh[1]:
                        self.__scroll_by(0, -1)
                        self.clear_delta_accum()
                    elif self.delta_accum[1] * self.sensitivity_y < -self.__delta_thresh[1]:
                        self.__scroll_by(0, 1)
                        self.clear_delta_accum()
                else:
                    self.__scroll_by(0, -delta[1] * self.sensitivity_y)

    def _on_end(self, e: tk.Event):
        self.__velocity = self.__calc_velocity()
    
    def consume_velocity(self, elapsed: float) -> tuple[float, float]:
        consumed = (self.__velocity[0] * self.__velocity_decay * elapsed, self.__velocity[1] * self.__velocity_decay * elapsed)
        # consumed = ((self.__velocity[0] - adjusted[0]) * self.__scroll_sensitivity, (self.__velocity[1] - adjusted[1]) * self.__scroll_sensitivity)
        self.__velocity = (self.__velocity[0] - consumed[0], self.__velocity[1] - consumed[1])

        # self.log.info(f"Applying velocity: vx={consumed[0]}, vy={consumed[1]}, remaining: vx={self.__velocity[0]}, vy={self.__velocity[1]}")

        if self.scroll_dir.is_horizontal:
            if self.use_delta_accum:
                self._delta_accum = (self._delta_accum[0] - (consumed[0] * self.velocity_magnitude_x), self._delta_accum[1])

                if abs(self._delta_accum[0]) > self.__delta_thresh[0]:
                    amt = self._delta_accum[0] // self.__delta_thresh[0]
                    self.__scroll_by(amt, 0)
                    self._delta_accum = (self._delta_accum[0] - (amt * self.__delta_thresh[0]), self._delta_accum[1])
                    self.clear_delta_accum(clear_x=True, clear_y=False)
                # if self._delta_accum[0] > self.__delta_thresh[0]:
                #     self.__scroll_by(-1, 0)
                #     self.clear_delta_accum(clear_x=True, clear_y=False)
            else:
                self.__scroll_by(-consumed[0] * self.velocity_magnitude_x, 0)

        if self.scroll_dir.is_vertical:
            if self.use_delta_accum:
                self._delta_accum = (self._delta_accum[0], self._delta_accum[1] - (consumed[1] * self.velocity_magnitude_y))

                if abs(self._delta_accum[1]) > self.__delta_thresh[1]:
                    amt = self._delta_accum[1] // self.__delta_thresh[1]
                    self.__scroll_by(0, amt)
                    self._delta_accum = (self._delta_accum[0], self._delta_accum[1] - (amt * self.__delta_thresh[1]))
                    self.clear_delta_accum(clear_x=False, clear_y=True)
            else:
                self.__scroll_by(0, -consumed[1] * self.velocity_magnitude_y)

        if not self.has_velocity:
            # Stop when velocity is negligible
            self.__velocity = (0, 0)

        return consumed
    
    def _on_update(self, elapsed: float):
        if self.has_velocity:
            self.consume_velocity(elapsed)