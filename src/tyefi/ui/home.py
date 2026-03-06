from tyefi.ui.__init__ import *
from tyefi.ui.main import *
from tkinter import Canvas
# from tkinter import ttk
import ttkbootstrap as ttk
from ttkbootstrap.toast import ToastNotification
from tyefi.dsp.schema import *
from tyefi.ui.widgets import *
from tyefi.ui.meter import *


# speakers
# <DetailedName>EQS300MultiS5</DetailedName>

# spdif
# <DetailedName>EQS300MultiS3</DetailedName>

# room comp
# <CellName>room_compensation.room_comp_left</CellName>
# <DetailedName>EQS300MultiS17</DetailedName>

# EQ module prefix
# EQS300Multi

# class VolumeBar(Canvas):
#     GREEN_RANGE = .5
#     YELLOW_RANGE = .8
    
#     def __init__(self, parent, width=200, height=20, **kwargs):
#         super().__init__(parent, width=width, height=height, bg="0x444444", borderwidth=2, **kwargs)

#     def draw_volume_bar(self, volume: VolumeValues):
#         self.delete("all")
#         bar_width = int(self.winfo_width() * (volume.pct / 100))

#         if volume.pct <= VolumeBar.GREEN_RANGE * 100:
#             color = "green"
#         elif volume.pct <= VolumeBar.YELLOW_RANGE * 100:
#             color = "yellow"
#         else:
#             color = "red"

#         self.create_rectangle(0, 0, bar_width, self.winfo_height(), fill=color, outline="")
        
class VolumeBar(ttk.Frame):
    GREEN_RANGE = .5
    YELLOW_RANGE = .8
    
    def __init__(self, parent, width=200, height=20, **kwargs):
        super().__init__(parent, width=width, height=height, borderwidth=2, relief="sunken", **kwargs)
        self.__canvas = Canvas(self, width=width, height=height)
        self.__canvas.pack(fill="both", expand=True)

    def update_volume(self, volume: VolumeValues):
        self.__canvas.delete("all")
        bar_width = int(self.winfo_width() * (volume.pct / 100))

        if volume.pct <= VolumeBar.GREEN_RANGE * 100:
            color = "green"
        elif volume.pct <= VolumeBar.YELLOW_RANGE * 100:
            color = "yellow"
        else:
            color = "red"

        self.__canvas.create_rectangle(0, 0, bar_width, self.winfo_height(), fill=color, outline="")
        


class VolumeDial(TyefiMeter):
    RANGE_LOW = 0.0
    RANGE_MID = 50.0
    RANGE_HIGH = 80.0
    
    def __init__(self, parent: TyefiScene | Widget, scene: TyefiScene=None, meter_params: MeterParams = None,
                low_style=SUCCESS, mid_style=WARNING, high_style=DANGER):
        if scene is None:
            if isinstance(parent, TyefiScene):
                scene = parent
            else:
                raise ValueError("VolumeDial must be initialized with a parent that is either a TyefiScene or a Widget, or with an explicit scene parameter.")

        self.__scene = scene
        self.__low_style = low_style
        self.__mid_style = mid_style
        self.__high_style = high_style

        meter_params = meter_params.clone() if meter_params else MeterParams()
        # if self.min_value is not None and self.max_value is not None:
        #     meter_params.set("arcrange", (self.min_value, self.max_value))
        meter_params.set("bootstyle", DARK)
        meter_params.set("amountused", 0)
        meter_params.set("amounttotal", 100)
        meter_params.set("interactive", True)
        meter_params.set("metersize", 400)
        meter_params.set("meterthickness", 50)
        meter_params.set("padding", 10)
        meter_params.set("textright", "%")
        meter_params.set("subtext", "VOLUME")
        meter_params.set("textfont", ("Helvetica", 64, "bold"))
        meter_params.set("subtextfont", ("Helvetica", 24))
        
        super().__init__(parent, **meter_params.kwargs)
        
    @property
    def ui(self):
        """Get the TyefiUI instance associated with this dial."""
        return self.__scene.ui
        
    def set_mute(self, is_muted: bool):
        """Set the mute state of the dial."""
        if is_muted:
            self.configure(bootstyle="secondary")
            self.configure(subtext="MUTED")
        else:
            self.configure(subtext="VOLUME")
            if self.ui.volume is not None:
                self.update_volume(self.ui.volume)
            else:
                self.__scene.log.error("No volume data available to update dial.")
    
    def update_volume(self, volume: VolumeValues | float | int):
        if isinstance(volume, VolumeValues):
            pct = volume.pct
        elif isinstance(volume, float):
            pct = volume * 100
        elif isinstance(volume, int):
            pct = volume
        else:
            self.__scene.log.error(f"Invalid volume type: {type(volume)}, expected VolumeValues or float.")
            return
        
        self.amountusedvar.set(pct)
        
        if not self.ui.is_muted:
            if pct <= VolumeDial.RANGE_MID:
                self.configure(bootstyle=self.__low_style)
            elif pct <= VolumeDial.RANGE_HIGH:
                self.configure(bootstyle=self.__mid_style)
            else:
                self.configure(bootstyle=self.__high_style)
        


class HomeScene(TyefiScene):
    def __init__(self, ui: TyefiUI, parent_scene: "TyefiSceneContainer"=None, root=None):
        super().__init__("home", ui, parent_scene=parent_scene, root=root, subscribed_events = [TyefiEvents.VOLUME_CHANGED, TyefiEvents.MUTE_CHANGED, TyefiEvents.RESET_PRESSED, TyefiEvents.POWER_PRESSED])
        
        self.__exit_btn = None
        self.__schema_dropdown = None
        self.__module_fields_list = None
        self.__module_params_list = None
        self.__volume_dial = None
        self.__adc0_value = 0.0
        self.__adc1_value = 0.0
        self.__adc2_value = 0.0
        self.__adc0_readback: DspModuleParam = self.dspschema.find_algo("ReadBackADC0").params[0]
        self.__adc1_readback: DspModuleParam = self.dspschema.find_algo("ReadBackADC1").params[0]
        self.__adc2_readback: DspModuleParam = self.dspschema.find_algo("ReadBackADC2").params[0]
        
        self.__adc_dials_timed_action = None

    def create_widgets(self):
        root = self.root
        
        root.grid_rowconfigure(0, weight=100)
        root.grid_rowconfigure(1, weight=1)
        root.grid_columnconfigure(0, weight=1)
        root.grid_columnconfigure(1, weight=1)

        self.__volume_dial = VolumeDial(root, meter_params=MeterParams(
                                            interactive=False,
                                            subtext=self.__get_vol_db
                                        ))
        # self.__volume_dial.pack(pady=10)
        if self.ui.is_muted:
            self.__volume_dial.set_mute(True)
        if self.ui.controls.volume is not None:
            self.__volume_dial.update_volume(self.ui.controls.volume)
        self.__volume_dial.grid(row=0, column=0, pady=0, padx=10)
        
        self.__adc_dials_frame = ttk.Frame(root)
        self.__adc_dials_frame.grid(row=1, column=0, pady=0, padx=0)
        self.__adc_dials_frame.grid_columnconfigure(0, weight=1)
        self.__adc_dials_frame.grid_columnconfigure(1, weight=1)
        self.__adc_dials_frame.grid_columnconfigure(2, weight=1)
        
        self.__low_dial = VolumeDial(self.__adc_dials_frame, scene=self,
                                    low_style=DANGER, mid_style=DANGER, high_style=DANGER,
                                    meter_params=MeterParams(
                                        interactive=False,
                                        arcrange=270,
                                        arcoffset=135,
                                        metersize=120, 
                                        meterthickness=20, 
                                        padding=(20, 0), 
                                        amounttotal=100.0, 
                                        textfont=("Helvetica", 24, "bold"),
                                        subtext="LOW", 
                                        subtextfont=("Helvetica", 12)))
        self.__low_dial.grid(row=0, column=0, pady=0, padx=10)
        
        self.__mid_dial = VolumeDial(self.__adc_dials_frame, scene=self,
                                    low_style=SUCCESS, mid_style=SUCCESS, high_style=SUCCESS,
                                    meter_params=MeterParams(
                                        interactive=False,
                                        arcrange=270,
                                        arcoffset=135,
                                        metersize=120, 
                                        meterthickness=20, 
                                        padding=(20, 0), 
                                        amounttotal=100.0, 
                                        textfont=("Helvetica", 24, "bold"),
                                        subtext="MID", 
                                        subtextfont=("Helvetica", 12)))
        self.__mid_dial.grid(row=0, column=1, pady=0, padx=10)
        
        self.__high_dial = VolumeDial(self.__adc_dials_frame, scene=self,
                                    low_style=PRIMARY, mid_style=PRIMARY, high_style=PRIMARY,
                                    meter_params=MeterParams(
                                        interactive=False,
                                        arcrange=270,
                                        arcoffset=135,
                                        metersize=120, 
                                        meterthickness=20, 
                                        padding=(20, 0), 
                                        amounttotal=100.0, 
                                        textfont=("Helvetica", 24, "bold"),
                                        subtext="HIGH", 
                                        subtextfont=("Helvetica", 12)))
        self.__high_dial.grid(row=0, column=2, pady=0, padx=10)
        
        frame = ttk.Frame(root)
        frame.grid(row=0, column=1, rowspan=2, pady=10, padx=10, sticky="nsew")

        self.__tools_icon = fa("screwdriver-wrench", fill="#f0f0f0", scale_to_height=BUTTON_ICON_SIZE)
        self.__tools_btn = ttk.Button(frame, image=self.__tools_icon, text="TOOLS", compound=ttk.LEFT, bootstyle=INFO, command=lambda: self.ui.show_scene("tools"))
        self.__tools_btn.pack(side=tk.TOP, pady=20, padx=10, fill=tk.X)

        self.__dsp_icon = fa("file-waveform", fill="#f0f0f0", scale_to_height=BUTTON_ICON_SIZE)
        self.__dsp_btn = ttk.Button(frame, image=self.__dsp_icon, text="DSP", compound=ttk.LEFT, bootstyle=INFO, command=lambda: self.ui.show_scene("dsp"))
        self.__dsp_btn.pack(side=tk.TOP, pady=20, padx=10, fill=tk.X)

        self.__settings_icon = fa("gear", fill="#f0f0f0", scale_to_height=BUTTON_ICON_SIZE)
        self.__settings_btn = ttk.Button(frame, image=self.__settings_icon, text="SETTINGS", compound=ttk.LEFT, bootstyle=INFO, command=lambda: self.ui.show_scene("settings"))
        self.__settings_btn.pack(side=tk.TOP, pady=20, padx=10, fill=tk.X)

        self.__logs_icon = fa("book", fill="#f0f0f0", scale_to_height=BUTTON_ICON_SIZE)
        self.__logs_btn = ttk.Button(frame, image=self.__logs_icon, text="LOGS", compound=ttk.LEFT, bootstyle=INFO, command=lambda: self.ui.show_scene("logs"))
        self.__logs_btn.pack(side=tk.TOP, pady=20, padx=10, fill=tk.X)

        self.__exit_icon = fa("right-from-bracket", fill="#f0f0f0", scale_to_height=BUTTON_ICON_SIZE)
        self.__exit_btn = ttk.Button(frame, image=self.__exit_icon, text="EXIT", compound=ttk.LEFT, bootstyle=DANGER, command=self.ui.quit)
        self.__exit_btn.pack(side=tk.TOP, pady=20, padx=10, fill=tk.X)



        # self.__label_volume = ttk.Label(self, text="VOLUME" if self.ui.last_volume is None else f"Volume: {int(self.ui.last_volume.pct)}%", font=("Helvetica", 16))
        # self.__label_volume.pack(pady=10)

        # self.__volume_bar = VolumeBar(self, width=self.ui.screen_width // 2, height=50)
        # self.__volume_bar.pack(pady=10)
        # if self.ui.last_volume is not None:
        #     self.__volume_bar.update_volume(self.ui.last_volume)
            
        
        
        # eq_modules = self.ui.dspschema.search_modules(detailed_name="EQS300Multi")
        
        # self.__schema_dropdown = ttk.Combobox(frame, values=list(map(lambda mod: f"{mod.name}", eq_modules)))
        # self.__schema_dropdown.set("Select Module")
        # self.__schema_dropdown.bind("<<ComboboxSelected>>", self.__on_schema_module_selected)
        # self.__schema_dropdown.pack(side=tk.TOP, padx=10, pady=10)

        # self.__module_fields_list = ttk.Listbox(self, width=self.ui.screen_width // 2)
        # self.__module_fields_list.pack(pady=10)
        # self.__module_fields_scroll = Scrollbar(self.__module_fields_list, orient="vertical")
        # self.__module_fields_scroll.config(command=self.__module_fields_list.yview)
        # self.__module_fields_scroll.pack(side="right", fill="y")

        # self.__module_params_list = ttk.Listbox(self, width=self.ui.screen_width // 2)
        # self.__module_params_list.pack(pady=10)

        # self.__module_params_scroll = Scrollbar(self.__module_params_list, orient="vertical")
        # self.__module_params_scroll.config(command=self.__module_params_list.yview)
        # self.__module_params_scroll.pack(side="right", fill="y")

        # self.button = ttk.Button(self, text="Go to Settings",
        #                          command=lambda: self.controller.show_frame("SettingsPage"))
        # self.button.pack(pady=5)

        # self.quit_button = ttk.Button(self, text="Quit", command=self.quit)
        # self.quit_button.pack(pady=5)
    
    def __get_vol_db(self, value, format_str):
        if format_str is not None:
            return format_str.format(self.ui.controls.volume.db)
        else:
            return f"{self.ui.controls.volume.db:.2f} dB"
    
    def __update_adc_dials(self):
        self.__low_dial.update_volume(self.__adc2_value)
        self.__mid_dial.update_volume(self.__adc1_value)
        self.__high_dial.update_volume(self.__adc0_value)
    
    def __update_adc_values(self):
        self.__adc0_value = self.dsprest.read_param_float(self.__adc0_readback).value
        self.__adc1_value = self.dsprest.read_param_float(self.__adc1_readback).value
        self.__adc2_value = self.dsprest.read_param_float(self.__adc2_readback).value
        # TODO: not sure if the overhead of invoking here is worth the smoother updates 
        # we get from the timed action running in a background thread, need to test and profile this
        self.ui.invoke(self.__update_adc_dials)
        
    def _on_activated(self):
        super()._on_activated()
        if self.__adc_dials_timed_action is None:
            self.__adc_dials_timed_action = TimedAction(self.__update_adc_values, 1.0, 
                                                repeat=TimedAction.REPEAT_FOREVER, run_immediately=True)
        self.ui.add_timed_action(self.__adc_dials_timed_action, run_on_ui_thread=False)
    
    def _on_deactivated(self):
        super()._on_deactivated()
        if self.__adc_dials_timed_action is not None:
            self.ui.remove_timed_action(self.__adc_dials_timed_action)
        
    def __on_schema_module_selected(self, event):
        selected_value = self.__schema_dropdown.get()
        if selected_value:
            schema = self.dspschema
            module = schema.find_module(selected_value)
            
            if module is None:
                self.log.error(f"Module '{selected_value}' not found in schema.")
                return
            
            self.log.info(f"Selected module: {module.cell_name}")
            # Here you can handle the selection, e.g., update the UI or perform an action
            self.__module_params_list.delete(0, self.__module_params_list.size())
            self.__module_fields_list.delete(0, self.__module_fields_list.size())

            i = 1
            
            for param in module.params.values():
                self.__module_params_list.insert(i, f"{param}")
                i += 1
                
            i = 1
            for field in module.fields.values():
                self.__module_fields_list.insert(i, f"{field}")
                i += 1
            
            # module.fields
        else:
            self.log.info("No module selected.")
        
    def handle_event(self, event: TyefiEventArgs) -> bool:
        if event.event_type == TyefiEvents.VOLUME_CHANGED:
            volume = event.volume
            if volume is None:
                self.log.error("No last volume set on parent, cannot update UI.")
                volume: VolumeValues = event.get("volume")
                if volume is None:
                    self.log.error("Volume changed event received with no volume data.")
                    volume = self.ui.dsprest.get_volume(VolumeFormat.ALL)
                    if volume is None:
                        self.log.error("Failed to get current volume after volume changed event.")
                        return False
            # self.__label_volume.config(text=f"Volume: {int(volume.pct)}%")
            # self.__volume_bar.update_volume(volume)
            self.__volume_dial.update_volume(volume)
            return True
        elif event.event_type == TyefiEvents.MUTE_CHANGED:
            mute: bool = event.get_or_fail("is_muted")
            self.__volume_dial.set_mute(mute)
            # self.__label_volume.config(text=f"Volume: MUTED ({int(self.__last_volume.pct)}%)" if mute else f"Volume: {int(self.__last_volume.pct)}%")
            return True
        elif event.event_type == TyefiEvents.RESET_PRESSED:
            is_rebooting = event.get_or_fail("is_rebooting")
            self.ui.toast(
                title="Reset Pressed",
                message="Reset button pressed again, rebooting..." if is_rebooting else f"Reset button pressed, press again within {RESET_DELAY_SEC} seconds to reboot...",
                duration=RESET_DELAY_SEC,
                alert=True,
                bootstyle="warning",
                icon=" ! "
            )
        elif event.event_type == TyefiEvents.POWER_PRESSED:
            is_shutting_down = event.get_or_fail("is_shutting_down")
            self.ui.toast(
                title="Power Pressed",
                message="Power button pressed again, shutting down..." if is_shutting_down else f"Power button pressed, press again within {SHUTDOWN_DELAY_SEC} seconds to shut down...",
                duration=SHUTDOWN_DELAY_SEC,
                alert=True,
                bootstyle="danger",
                icon=" !! "
            )
        else:
            return super().handle_event(event)
        
    