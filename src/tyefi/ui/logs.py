from tyefi.ui.__init__ import *
from tyefi.ui.main import *


class Gesture:
    def __init__(self, widget: Widget):
        self.__widget = widget
        self.__start_x = 0
        self.__start_y = 0
        self.__current_x = 0
        self.__current_y = 0
        self.__is_gesturing = False
        self.__start_time = 0
        self.__end_time = 0
        self.__delta_accum = (0, 0)
        
    @property
    def widget(self):
        return self.__widget

    @property
    def delta(self):
        return (self.__current_x - self.__start_x, self.__current_y - self.__start_y)

    @property
    def delta_accum(self) -> tuple[int, int]:
        return self.__delta_accum

    @property
    def elapsed_time(self):
        if self.is_gesturing:
            return now() - self.__start_time
        else:
            return self.__end_time - self.__start_time

    @property
    def is_gesturing(self):
        return self.__is_gesturing
    
    @property
    def velocity(self):
        if self.elapsed_time == 0:
            return (0, 0)
        dx = self.__current_x - self.__start_x
        dy = self.__current_y - self.__start_y
        vx = dx / self.elapsed_time
        vy = dy / self.elapsed_time
        return (vx, vy)

    def begin(self, e: tk.Event):
        self.__start_x = e.x
        self.__start_y = e.y
        self.__current_x = e.x
        self.__current_y = e.y
        self.__is_gesturing = True
        self.__start_time = now()
        
    def update(self, e: tk.Event):
        if not self.is_gesturing:
            return (0, 0)
        delta = (e.x - self.__current_x, e.y - self.__current_y)
        self.__current_x = e.x
        self.__current_y = e.y
        self.__delta_accum = (self.__delta_accum[0] + delta[0], self.__delta_accum[1] + delta[1])
        return delta

    def end(self, e: tk.Event):
        self.__current_x = e.x
        self.__current_y = e.y
        self.__is_gesturing = False
        self.__end_time = now()
        
    def clear_delta_accum(self):
        self.__delta_accum = (0, 0)


class LogsScene(TyefiScene):
    def __init__(self, ui: "TyefiUI"):
        super().__init__("logs", ui, subscribed_events=[TyefiEvents.LOG_WRITTEN])
        
        self.__tree: ttk.Treeview = None
        self.__logs = []
        self.__gestures: dict[Widget, Gesture] = {}
        # on_log_write_event.subscribe(self, self.__on_log_written)
        
    def __begin_gesture(self, e: tk.Event):
        gesture = self.__gestures.get(e.widget)
        if gesture is not None:
            gesture.begin(e)
            self.log.info(f"Gesture begin: x={e.x}, y={e.y}, xroot={e.x_root}, yroot={e.y_root}")
            return "break"

    def __update_gesture(self, e: tk.Event):
        gesture = self.__gestures.get(e.widget)
        if gesture is not None:
            delta = gesture.update(e)
            self.log.info(f"Gesture update: x={e.x}, y={e.y}, xroot={e.x_root}, yroot={e.y_root}, delta_x={delta[0]}, delta_y={delta[1]}")
            if gesture.delta_accum[1] > 5:
                self.__tree.yview_scroll(-1, "units")
                gesture.clear_delta_accum()
            elif gesture.delta_accum[1] < -5:
                self.__tree.yview_scroll(1, "units")
                gesture.clear_delta_accum()
            return "break"

    def __end_gesture(self, e: tk.Event):
        gesture = self.__gestures.get(e.widget)
        if gesture is not None:
            gesture.end(e)
            self.log.info(f"Gesture end: x={e.x}, y={e.y}, xroot={e.x_root}, yroot={e.y_root}")
            return "break"

    def __finger_scroll(self, widget: Widget):
        self.__gestures[widget] = Gesture(widget)
        widget.bind("<Button-1>", self.__begin_gesture)
        widget.bind("<B1-Motion>", self.__update_gesture)
        widget.bind("<ButtonRelease-1>", self.__end_gesture)

    def create_widgets(self):
        self.__back = ttk.Button(self, text="BACK", image=fa("arrow-left", fill="#f0f0f0", scale_to_width=32), bootstyle=PRIMARY, command=self.nav_back)
        self.__back.pack(anchor=tk.W, padx=10, pady=10)
        
        
        self.__tree = ttk.Treeview(self, columns=("severity", "timestamp", "message"), show="headings")
        self.__tree.column("severity", width=30, anchor=tk.CENTER)
        self.__tree.column("timestamp", width=100, anchor=tk.W)
        self.__tree.column("message", width=400, anchor=tk.W)

        self.__tree.heading("severity", text="sev")
        self.__tree.heading("timestamp", text="time")
        self.__tree.heading("message", text="msg")

        self.__tree.tag_configure("DEBUG", background="#d3d3d3", foreground="#686868")
        self.__tree.tag_configure("INFO", background="#ffffff", foreground="#000000")
        self.__tree.tag_configure("WARNING", background="#fae3c3", foreground="#000000")
        self.__tree.tag_configure("ERROR", background="#fdbdbd", foreground="#000000", font=("Helvetica", 32, "bold"))
        self.__tree.tag_configure("CRITICAL", background="#ecc6fd", foreground="#000000", font=("Helvetica", 32, "bold"))

        self.__finger_scroll(self.__tree)

        self.__tree.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)
        
        self.__tree_scroll = ttk.Scrollbar(self.__tree, orient=tk.VERTICAL, command=self.__tree.yview)
        self.__tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        if len(self.__logs) > 0:
            for entry in self.__logs: 
                self.__add_log_entry(entry, update_scroll=False)
            self.__tree_scroll.update()
    
    def handle_event(self, event):
        if event.event_type == TyefiEvents.LOG_WRITTEN:
            self.__on_log_written(event.get(0))
            return True
        return super().handle_event(event)
    
    def update_components(self, elapsed):
        for gesture in self.__gestures.values():
            if gesture.is_gesturing:
                # process ongoing gesture if needed
                pass
        
        return super().update_components(elapsed)
    
    def __load_logs(self):
        log_file_path = TYEFI_LOG_FILE.absolute
        # TODO: load tail of existing log file?
            
    def __on_log_written(self, entry: LogEntry):
        if entry is None:
            error("LogsScene.__on_log_written: received null log entry")
            return
        
        self.__logs.append(entry)
        
        while len(self.__logs) > self.ui.settings.max_log_entries:
            self.__logs.pop(0)
        
        if self.is_loaded:
            self.__add_log_entry(entry)
    
    def __add_log_entry(self, entry: LogEntry, update_scroll=True):
        if self.__tree is not None:
            self.__tree.insert("", tk.END, tags=(entry.severity.name), values=(entry.severity, entry.timestamp, entry.msg))
        if update_scroll:
            self.__tree_scroll.update()
