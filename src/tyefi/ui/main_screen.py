from tyefi.ui.__init__ import *
from beget.pi.hw import HwInfo, HwMeasurement
from beget.pi.io import IOButton, IOSwitch


class MainScreen(UIScreen):
    def __init__(self, main: TyefiUI, hw: HwInfo, car_acc_sw: IOButton, cam_trig: IOSwitch, cam_sw: IOSwitch):
        super().__init__(main)
        
        self.__hw = hw
        main_msg_changed.on(self.__change_msg)
        hw.temp.on_value_changed.subscribe(self, self.__update_hw_labels)
        hw.v_psu.on_value_changed.subscribe(self, self.__update_hw_labels)
        self.__car_acc_sw = car_acc_sw
        self.__cam_trig = cam_trig
        self.__cam_sw = cam_sw
        car_acc_sw.changed.subscribe(self, self.__update_car_acc)
        cam_trig.changed.subscribe(self, self.__update_cam_trig)
        cam_sw.changed.subscribe(self, self.__update_cam_sw)
        self.ui_selected = Event("ui_selected")
        self.ui_cmd = Event("cmd_selected")
    
    @property
    def name(self):
        return "main"
        
    def _on_init_ui(self):
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(0, weight=1)
        # self.__style = self.main.create_style(self.root)
        # self.root.configure(background="#444")
        # self.root.title("Tyefi")
        # self.root.geometry("1024x600")
        # # self.root.attributes('-zoomed', True)
        # self.root.attributes("-fullscreen", True)
        
        
        self.__lbl_title = ttk.Label(self.root, 
                                           text="tyefi - car audio you can depend on*",
                                           style="Title.TLabel")
        self.__lbl_title.grid(row=0, column=0, sticky="ew")

        
        self.__prop_main_msg = UIProp(self.root, UIPropType.STRING, "root.main_msg", "tyefi is loading...")
        self.__lbl_main_msg = ttk.Label(self.root, 
                                           textvariable=self.__prop_main_msg.var,
                                           style="Loading.TLabel")
        self.__lbl_main_msg.grid(row=1, column=0, pady=20, padx=30, sticky="n")
        self.__lbl_main_msg.bind("<Button>", self.__on_main_msg_click)
        self.__prop_main_msg.value = "tyefi is loading..."
        

        self.__btn_frame = ttk.Frame(self.root)
        self.__btn_frame.grid(row=2, column=0, padx=140, sticky="ew")
        
        self.__moode_img = PhotoImage(file=IMG_DIR["moode.png"].absolute)
        self.__carplay_img = PhotoImage(file=IMG_DIR["carplay.png"].absolute)
        self.__camera_img = PhotoImage(file=IMG_DIR["camera.png"].absolute)
        
        self.__btn_moode = ttk.Button(self.__btn_frame, text="MOODE", image=self.__moode_img, compound=tkinter.TOP, command=self.__on_btn_moode_click, style="Primary.TButton")
        self.__btn_moode.configure(padding=20)
        self.__btn_moode.grid(row=2, column=0, padx=10, pady=40)

        self.__btn_carplay = ttk.Button(self.__btn_frame, text="CARPLAY", image=self.__carplay_img, compound=tkinter.TOP, command=self.__on_btn_carplay_click, style="Primary.TButton")
        self.__btn_carplay.configure(padding=20)
        self.__btn_carplay.grid(row=2, column=1, padx=10, pady=40)
        
        self.__btn_camera = ttk.Button(self.__btn_frame, text="CAMERA", image=self.__camera_img, compound=tkinter.TOP, command=self.__on_btn_camera_click, style="Primary.TButton")
        self.__btn_camera.configure(padding=20)
        self.__btn_camera.grid(row=2, column=2, padx=10, pady=40)
        

        self.__attr_frame = ttk.Frame(self.root)
        self.__attr_frame.grid_rowconfigure([0, 1, 2], weight=1)
        self.__attr_frame.grid_columnconfigure([0, 1, 2], weight=1)
        self.__attr_frame.grid(row=3, column=0, padx=10, sticky="nsew")
        
        self.__img_temp = PhotoImage(file=IMG_DIR["thermostat.png"].absolute)
        self.__img_volts = PhotoImage(file=IMG_DIR["volts.png"].absolute)
        
        self.__prop_temp = UIProp(self.root, UIPropType.STRING, "root.temp", "TEMP")
        self.__prop_v_psu = UIProp(self.root, UIPropType.STRING, "root.v_psu", "V_PSU")
        
        self.__lbl_temp = ttk.Label(self.__attr_frame, textvariable=self.__prop_temp.var, image=self.__img_temp, compound=tkinter.LEFT, style="HWStat.TLabel")
        self.__lbl_temp.configure(padding=(10, 0))
        self.__lbl_temp.grid(row=0, column=0, padx=10, pady=(0, 10), sticky="w")
        
        self.__lbl_v_psu = ttk.Label(self.__attr_frame, textvariable=self.__prop_v_psu.var, image=self.__img_volts, compound=tkinter.LEFT, style="HWStat.TLabel")
        self.__lbl_v_psu.configure(padding=(10, 0))
        self.__lbl_v_psu.grid(row=1, column=0, padx=10, pady=10, sticky="w")
        
        self.__lbl_acc_pwr = ttk.Label(self.__attr_frame, text=f"ACC: {'ON' if self.__car_acc_sw.is_pressed else 'OFF'}", style="HWStat.TLabel")
        self.__lbl_acc_pwr.configure(padding=(10, 0))
        self.__lbl_acc_pwr.grid(row=0, column=1, padx=10, pady=10, sticky="w")
        
        self.__lbl_cam_pwr = ttk.Label(self.__attr_frame, text=f"CAM: {'ON' if (self.__cam_trig.is_active or self.__cam_sw.is_active) else 'OFF'}", style="HWStat.TLabel")
        self.__lbl_cam_pwr.configure(padding=(10, 0))
        self.__lbl_cam_pwr.grid(row=1, column=1, padx=10, pady=10, sticky="w")
        
        self.__btn_logs = ttk.Button(self.__attr_frame, text="LOGS", command=self.__on_btn_logs_click, style="Secondary.TButton")
        self.__btn_logs.configure(padding=20)
        self.__btn_logs.grid(row=0, column=2, padx=10, pady=10, sticky="e")
        
        self.__btn_shutdown = ttk.Button(self.__attr_frame, text="SHUTDOWN", command=self.__on_btn_shutdown_click, style="Danger.Secondary.TButton")
        self.__btn_shutdown.configure(padding=20)
        self.__btn_shutdown.grid(row=1, column=2, padx=10, pady=10, sticky="e")
        
        
        self.__lbl_subtext = ttk.Label(self.__attr_frame, 
                                    text="*tyefi is highly unstable and should not be used by anyone. nobody should depend on it, especially not while driving. it will kill you.",
                                    style="Subtext.TLabel")
        self.__lbl_subtext.grid(row=2, columnspan=3, sticky="ew")
        
        
    def load_ui(self):
        return super().load_ui()
    
    def __on_main_msg_click(self, event):
        # self.__main.change_screen("logs")
        pass

    def __on_btn_logs_click(self, event):
        # self.__main.change_screen("logs")
        pass

    def __update_hw_labels(self, sender: HwMeasurement):
        if self.is_initialized:
            self.__prop_temp.value = f"{self.__hw.temp.value:.3f} C"
            self.__prop_v_psu.value = f"{self.__hw.v_psu.value:.3f} V"
        else:
            warn("__update_hw_labels: UI is not yet initialized")
    
    def __update_car_acc(self, sender: IOButton):
        if self.is_initialized:
            self.__lbl_acc_pwr.configure(text=f"ACC: {'ON' if sender.is_pressed else 'OFF'}")
            self.__lbl_acc_pwr.configure(foreground="#ffcc00" if sender.is_pressed else "#cccccc")
        else:
            warn("__update_car_acc: UI is not yet initialized")
    
    def __update_cam_lbl(self):
        if self.is_initialized:
            state = 'BOTH' if (self.__cam_trig.is_active and self.__cam_sw.is_active) else \
                    'TRIG' if self.__cam_trig.is_active else \
                    'SW' if self.__cam_sw.is_active else 'OFF'
            self.__lbl_cam_pwr.configure(text=f"CAM: {state}")
            if state != 'OFF':
                self.__lbl_cam_pwr.configure(foreground="#ffcc00")
            else:
                self.__lbl_cam_pwr.configure(foreground="#cccccc")
        else:
            warn("__update_cam_trig: UI is not yet initialized")
    
    def __update_cam_trig(self, sender: IOSwitch):
        self.__update_cam_lbl()
            
    def __update_cam_sw(self, sender: IOSwitch):
        self.__update_cam_lbl()
        
    def __change_msg(self, msg: str, severity: LogSeverities):
        if self.is_initialized:
            self.__prop_main_msg.value = msg
            if (severity == LogSeverities.ERROR):
                self.__lbl_main_msg.configure(foreground="#ff0000")
            elif (severity == LogSeverities.WARN):
                self.__lbl_main_msg.configure(foreground="#ffcc00")
            elif (severity == LogSeverities.INFO):
                self.__lbl_main_msg.configure(foreground="#00ff00")
            elif severity == LogSeverities.VERBOSE:
                self.__lbl_main_msg.configure(foreground="#ffffff")
            elif severity == LogSeverities.DEBUG:
                self.__lbl_main_msg.configure(foreground="#cccccc")
            else:
                self.__lbl_main_msg.configure(foreground="#ffffff") 
        # else:
        #     warn("__change_msg: UI is not yet initialized")
        # return await aio.sleep(0)
        
    # async def __change_msg(self, msg: str, severity: LogSeverities):
    #     self.main.exec_async(self.__call_change_msg(msg, severity))
    
    def __on_btn_moode_click(self):
        info("MOODE BUTTON CLICKED")
        self.ui_selected.emit(ui=TyefiClients.MOODE)
    
    def __on_btn_carplay_click(self):
        info("CARPLAY BUTTON CLICKED")
        self.ui_selected.emit(ui=TyefiClients.CARPLAY)
        
    def __on_btn_camera_click(self):
        info("CAMERA BUTTON CLICKED")
        self.ui_selected.emit(ui=TyefiClients.CAMERA)
    
    def  __on_btn_shutdown_click(self):
        info("TyefiClient: shutdown initiated")
        self.ui_cmd.emit(cmd=TyefiUI.SHUTDOWN_CMD)
    
    def __on_btn_close_click(self):
        info("TyefiClient: close all windows")
        self.ui_cmd.emit(cmd=TyefiUI.CLOSE_ALL_CMD)
        
    
        