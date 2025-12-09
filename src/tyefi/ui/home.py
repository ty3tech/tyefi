from tyefi.ui.__init__ import *
from tyefi.ui.main import *
from tkinter import Canvas
# from tkinter import ttk
import ttkbootstrap as ttk
from ttkbootstrap.toast import ToastNotification
from tyefi.dsp.schema import *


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
        


class VolumeDial(ttk.Meter):
    def __init__(self, parent: TyefiScene, **kwargs):
        super().__init__(parent, metersize=350, meterthickness=30, padding=20, amounttotal=100.0, subtext="VOLUME", textright="%", bootstyle=SUCCESS, **kwargs)
        self.__scene = parent
        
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
            if self.ui.last_volume is not None:
                self.update_volume(self.ui.last_volume)
            else:
                self.log.error("No volume data available to update dial.")
    
    def update_volume(self, volume: VolumeValues):
        self.amountusedvar.set(volume.pct)
        
        if not self.ui.last_muted:
            if volume.pct <= VolumeBar.GREEN_RANGE * 100:
                self.configure(bootstyle="success")
            elif volume.pct <= VolumeBar.YELLOW_RANGE * 100:
                self.configure(bootstyle="warning")
            else:
                self.configure(bootstyle="danger")
        


class HomeScene(TyefiScene):
    def __init__(self, ui: TyefiUI, parent_scene: "TyefiSceneContainer"=None, root=None):
        super().__init__("home", ui, parent_scene=parent_scene, root=root, subscribed_events = [TyefiEvents.VOLUME_CHANGED, TyefiEvents.MUTE_CHANGED, TyefiEvents.RESET_PRESSED, TyefiEvents.POWER_PRESSED])
        
        self.__exit_btn = None
        self.__schema_dropdown = None
        self.__module_fields_list = None
        self.__module_params_list = None
        self.__volume_dial = None

    def create_widgets(self):
        root = self.root
        
        root.grid_rowconfigure(0, weight=1)
        root.grid_columnconfigure(0, weight=1)
        root.grid_columnconfigure(1, weight=1)

        self.__volume_dial = VolumeDial(root)
        # self.__volume_dial.pack(pady=10)
        if self.ui.last_muted:
            self.__volume_dial.set_mute(True)
        if self.ui.last_volume is not None:
            self.__volume_dial.update_volume(self.ui.last_volume)
        self.__volume_dial.grid(row=0, column=0, pady=10, padx=10)
        
        frame = ttk.Frame(root)
        frame.grid(row=0, column=1, pady=10, padx=10, sticky="nsew")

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
            volume = self.ui.last_volume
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
        
    