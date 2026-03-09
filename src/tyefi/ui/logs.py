from tyefi.ui.__init__ import *
from tyefi.ui.main import *
from tyefi.ui.gestures import *




class LogsScene(TyefiScene):
    def __init__(self, ui: "TyefiUI"):
        super().__init__("logs", ui, subscribed_events=[TyefiEvents.LOG_WRITTEN])
        
        self.__tree: ttk.Treeview = None
        self.__logs = []

    def create_widgets(self):
        self.__back_icon = fa("chevron-left", fill="#ffffff", scale_to_height=BUTTON_ICON_SIZE)
        self.__back = ttk.Button(self, text="BACK", image=self.__back_icon, bootstyle=PRIMARY, command=self.nav_back)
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

        self.__tree.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)
        
        self.__tree_scroll = ttk.Scrollbar(self.__tree, orient=tk.VERTICAL, command=self.__tree.yview)
        self.__tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.add_gesture(ScrollGesture(
            self.__tree, 
            yview_scroll=self.__tree.yview_scroll, 
            use_delta_accum=True, 
            delta_thresh=(10.0, 10.0)))

        if len(self.__logs) > 0:
            for entry in self.__logs: 
                self.__add_log_entry(entry, update_scroll=False)
            self.__tree_scroll.update()
    
    def handle_event(self, event):
        if event.event_type == TyefiEvents.LOG_WRITTEN:
            self.__on_log_written(event.get(0))
            return True
        return super().handle_event(event)
    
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
