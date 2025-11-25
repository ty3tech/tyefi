from tyefi.ui.__init__ import *
from tyefi.ui.main import *


class LogsScene(TyefiScene):
    def __init__(self, ui: "TyefiUI"):
        super().__init__("logs", ui)
        
        self.__tree: ttk.Treeview = None
        self.__logs = []
        on_log_write_event.subscribe(self, self.__on_log_written)
    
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

        self.__tree.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)
        
        ttk.Scrollbar(self.__tree, orient=tk.VERTICAL, command=self.__tree.yview).pack(side=tk.RIGHT, fill=tk.Y)

        
        if len(self.__logs) > 0:
            for entry in self.__logs: 
                self.__add_log_entry(entry)
    
    def __load_logs(self):
        log_file_path = TYEFI_LOG_FILE.absolute
        # TODO: load tail of existing log file?
            
    def __on_log_written(self, eargs: EventArgs):
        entry: LogEntry = eargs.get(0)
        
        if entry is None:
            error("LogsScene.__on_log_written: received null log entry")
            return
        
        self.__logs.append(entry)
        
        while len(self.__logs) > self.ui.settings.max_log_entries:
            self.__logs.pop(0)
        
        self.__add_log_entry(entry)
    
    def __add_log_entry(self, entry: LogEntry):
        if self.__tree is not None:
            self.__tree.insert("", tk.END, tags=(entry.severity.name), values=(entry.severity, entry.timestamp, entry.msg))