from tyefi.ui.__init__ import *
from tyefi.ui.main import *
from ty3.proc import Proc
from systemd import journal
import select
import threading
from queue import Queue





class DspScene(TyefiScene):
    def __init__(self, ui: "TyefiUI", parent_scene: "TyefiSceneContainer"=None, root=None, subscribed_events: list[TyefiEvents]=None, 
                 icon_name: str=None, icon: ttk.PhotoImage=None):
        super().__init__("dsp", ui, parent_scene=parent_scene, root=root, subscribed_events=subscribed_events, icon_name=icon_name, icon=icon)

        self.__journal: journal.Reader = None
        self.__poll_thread: threading.Thread = None
        self.__polling_journal: bool = False
        self.__poll_queue: Queue = Queue()
        self.__journal_ix = 0
        
    def create_widgets(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        
        self.__back_icon = fa("chevron-left", fill="#ffffff", scale_to_height=BUTTON_ICON_SIZE)
        self.__back = ttk.Button(self, image=self.__back_icon, text="BACK", compound=ttk.LEFT, 
                                 bootstyle="PRIMARY", command=self.nav_back)
        self.__back.grid(row=0, column=0, columnspan=2, sticky=tk.W, padx=10, pady=10)

        self.__left_frame = ttk.Frame(self)
        self.__left_frame.grid(row=1, column=0, sticky=tk.NSEW, padx=10, pady=10)
        
        self.__profile_icon = fa("address-card", fill="#ffffff", scale_to_height=BUTTON_ICON_SIZE)
        self.__profile_btn = ttk.Button(self.__left_frame, image=self.__profile_icon, text="PROFILE", 
                                        compound=ttk.LEFT, bootstyle=SECONDARY, command=self.__get_profile)
        self.__profile_btn.pack(side=tk.TOP, anchor=tk.W, fill="x", padx=10, pady=10)

        self.__profile_change_icon = fa("user-pen", fill="#ffffff", scale_to_height=BUTTON_ICON_SIZE)
        self.__profile_change_btn = ttk.Button(self.__left_frame, image=self.__profile_change_icon, text="CHANGE", 
                                        compound=ttk.LEFT, bootstyle=SECONDARY, command=self.__change_profile)
        self.__profile_change_btn.pack(side=tk.TOP, anchor=tk.W, fill="x", padx=10, pady=10)
        
        self.__checksum_icon = fa("check-double", fill="#ffffff", scale_to_height=BUTTON_ICON_SIZE)
        self.__checksum_btn = ttk.Button(self.__left_frame, image=self.__checksum_icon, text="CHKSUM", 
                                        compound=ttk.LEFT, bootstyle=SECONDARY, command=self.__get_checksum)
        self.__checksum_btn.pack(side=tk.TOP, anchor=tk.W, fill="x", padx=10, pady=10)

        self.__filter_icon = fa("filter", fill="#ffffff", scale_to_height=BUTTON_ICON_SIZE)
        self.__get_filters_btn = ttk.Button(self.__left_frame, image=self.__filter_icon, text="FILTERS", 
                                        compound=ttk.LEFT, bootstyle="PRIMARY", command=self.__get_filters)
        self.__get_filters_btn.pack(side=tk.TOP, anchor=tk.W, fill="x", padx=10, pady=10)

        self.__restart_icon = fa("arrow-rotate-right", fill="#ffffff", scale_to_height=BUTTON_ICON_SIZE)
        self.__restart_btn = ttk.Button(self.__left_frame, image=self.__restart_icon, text="SERVICE", 
                                        compound=ttk.LEFT, bootstyle=SECONDARY, command=self.__restart_service)
        self.__restart_btn.pack(side=tk.TOP, anchor=tk.W, fill="x", padx=10, pady=10)

        self.__read_journal_icon = fa("book", fill="#ffffff", scale_to_height=BUTTON_ICON_SIZE)
        self.__read_journal_btn = ttk.Button(self.__left_frame, image=self.__read_journal_icon, text="JOURNAL", 
                                             compound=ttk.LEFT, bootstyle="PRIMARY", command=self.__read_sigma_journal)
        self.__read_journal_btn.pack(side=tk.TOP, anchor=tk.W, fill="x", padx=10, pady=10)

        self.__response_text = ttk.Text(self)
        self.__response_text.grid(row=1, column=1, rowspan=3, sticky=tk.NSEW, padx=10, pady=10)
        self.scroll_gesture(self.__response_text, yview=self.__response_text.yview_scroll)

    def __clear(self):
        self.__response_text.config(state="normal")
        self.__response_text.delete("1.0", tk.END)
        self.__response_text.config(state="disabled")
        
    def __overwrite(self, text: str):
        self.__response_text.config(state="normal")
        self.__response_text.delete("1.0", tk.END)
        self.__response_text.insert(tk.END, text + "\n")
        self.__response_text.config(state="disabled")

    def __write(self, text: str):
        self.__response_text.config(state="normal")
        self.__response_text.insert(tk.END, text + "\n")
        self.__response_text.see(tk.END)
        self.__response_text.config(state="disabled")

    def __write_rest_response(self, response: DspApiResult | None):
        if response is None:
            self.__overwrite("No response received.")
        else:
            self.__overwrite(json.dumps(response.rest_response, indent=4))

    def __get_filters(self):
        self.__stop_polling_journal()
        self.__write_rest_response(self.ui.dsprest.get_filters())

    def __get_profile(self):
        self.__stop_polling_journal()
        self.__write_rest_response(self.ui.dsprest.get_profile())
        
    def __restart_service(self):
        self.__stop_polling_journal()
        self.__clear()
        cmd = Proc([f"sudo", "systemctl", "restart", "sigmatcp.service"])
        cmd.run()
        if not is_null_or_empty(cmd.stderr):
            self.__write(f"STDERR------------------------\n{cmd.stderr}")
        if not is_null_or_empty(cmd.stdout):
            self.__write(f"STDOUT------------------------\n{cmd.stdout}")
            
        if cmd.return_code != 0:
            self.__write(f"Service restart command failed with exit code {cmd.return_code}.")
        else:
            self.__write("Service restart command executed successfully.")

    def __get_checksum(self):
        self.__stop_polling_journal()
        response = self.ui.dsprest.get_checksum()
        self.__write_rest_response(response)
        info(f"DSPScene: DSP checksum: {response}")
    
    def __change_profile(self):
        selected_profile = filedialog.askopenfilename(filetypes=[("XML Files", "*.xml")], initialdir=TYEFI_DSP_PROFILES_DIR.absolute, title="Select DSP Profile")
        
        if not is_null_or_empty(selected_profile):
            file = path(selected_profile)
            
            if not file.exists:
                error(f"DSPScene: Selected profile file does not exist: {selected_profile}")
                return
            elif not file.is_file:
                error(f"DSPScene: Selected profile path is not a file: {selected_profile}")
                return
            elif file.ext.lower() != ".xml":
                error(f"DSPScene: Selected profile file is not an XML file: {selected_profile}")
                return
            else:
                self.__write_rest_response(self.ui.dsprest.set_profile(selected_profile))
            
    def __stop_polling_journal(self):
        if self.__polling_journal:
            self.__polling_journal = False
            
            if not safe_while(2.0, lambda: self.__poll_thread is not None and self.__poll_thread.is_alive()):
                error("DSPScene: Timeout waiting for journal polling thread to stop.")
        
    def __poll_journal(self):
        try:
            self.__polling_journal = True
            
            while self.__polling_journal:
                try:
                    result = self.__journal.wait(.1)
                    
                    if result == journal.APPEND:
                        for entry in self.__journal:
                            self.__poll_queue.put(entry)
                except Exception as ex:
                    error(f"DSPScene: Exception while polling journal entries: {ex}")
        finally:
            self.__polling_journal = False
            self.__poll_thread = None
        
    def __read_sigma_journal(self):
        if self.__polling_journal:
            self.__stop_polling_journal()
            
        self.__response_text.config(state="normal")
        self.__response_text.delete("1.0", tk.END)
        
        self.__journal = journal.Reader()
        self.__journal.add_match(_SYSTEMD_UNIT="sigmatcp.service")
        self.__journal.this_boot()

        self.__journal_ix = 0
        
        for entry in self.__journal:
            msg = entry.get("MESSAGE", "")
            self.__response_text.insert("1.0", f"[{self.__journal_ix}] {msg}\n")
            self.__journal_ix += 1
        
        self.__response_text.config(state="disabled")
        
        self.__poll_thread = threading.Thread(target=self.__poll_journal, daemon=True)
        self.__poll_thread.start()
        
    def on_nav_from(self, to_scene):
        self.__stop_polling_journal()
        return super().on_nav_from(to_scene)
        
    def update_components(self, elapsed):
        if self.__poll_queue.qsize() > 0:
            self.__response_text.config(state="normal")
            
            while self.__poll_queue.qsize() > 0:
                entry = self.__poll_queue.get()
                msg = entry.get("MESSAGE", "")
                self.__response_text.insert("1.0", f"[{self.__journal_ix}] {msg}\n")
                
            self.__response_text.config(state="disabled")
            
        return super().update_components(elapsed)