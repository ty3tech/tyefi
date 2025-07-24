from tyefi.__init__ import *
from tyefi.ui.main import TyefiUI, TyefiScene
from tkinter import *
from tkinter import ttk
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

class HomeScene(TyefiScene):
    def __init__(self, ui: TyefiUI):
        super().__init__("home", ui)
        self.__subscribed_events = [TyefiEvents.VOLUME_CHANGED, TyefiEvents.MUTE_CHANGED]
        self.__last_volume = VolumeValues.EMPTY
        
        self.__label_title = None
        self.__exit_btn = None
        self.__label_volume = None
        self.__schema_dropdown = None
        self.__module_fields_list = None
        self.__module_fields_scroll = None
        self.__module_params_list = None
        self.__module_params_scroll = None

    @property
    def subscribed_events(self) -> list[TyefiEvents]:
        """Return a list of events this scene is interested in."""
        return self.__subscribed_events

    def create_widgets(self):
        schema = self.dsptoolkit.get_dsp_schema()
        eq_modules = schema.search_modules(detailed_name="EQS300Multi")
        
        frame = ttk.Frame(self)
        frame.pack(pady=10, padx=10)

        self.__label_title = ttk.Label(frame, text="TYEFI HOME", font=("Helvetica", 24))
        self.__label_title.pack(pady=10)
        
        self.__exit_btn = ttk.Button(frame, text="Exit", command=self.ui.quit)
        self.__exit_btn.pack(pady=10, padx=10)

        self.__label_volume = ttk.Label(self, text="VOLUME: 50%")
        self.__label_volume.pack(pady=10)

        self.__schema_dropdown = ttk.Combobox(self, values=list(map(lambda mod: f"{mod.cell_name}", eq_modules)))
        # self.__schema_dropdown = ttk.Combobox(self, values=list(schema.ic.modules.keys()))
        self.__schema_dropdown.set("Select Module")
        self.__schema_dropdown.bind("<<ComboboxSelected>>", self.__on_schema_module_selected)
        self.__schema_dropdown.pack(pady=10)

        self.__module_fields_list = Listbox(self, width=self.ui.screen_width // 2)
        # self.__module_fields_list.pack(side="left", fill="y")
        self.__module_fields_list.pack(pady=10)
        # self.__module_fields_scroll = Scrollbar(self.__module_fields_list, orient="vertical")
        # self.__module_fields_scroll.config(command=self.__module_fields_list.yview)
        # self.__module_fields_scroll.pack(side="right", fill="y")

        self.__module_params_list = Listbox(self, width=self.ui.screen_width // 2)
        # self.__module_params_list.pack(side="right", fill="y")
        self.__module_params_list.pack(pady=10)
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
            schema = self.dsptoolkit.get_dsp_schema()
            module = schema.find_module(selected_value)
            
            if module is None:
                error(f"Module '{selected_value}' not found in schema.")
                return
            
            info(f"Selected module: {module.cell_name}")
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
            info("No module selected.")
        
    def handle_event(self, event: TyefiEventArgs) -> bool:
        if event.event_id == TyefiEvents.VOLUME_CHANGED:
            volume: VolumeValues = event.get("volume")
            if volume is None:
                error("Volume changed event received with no volume data.")
                return False
            self.__last_volume = volume
            self.__label_volume.config(text=f"Volume: {int(volume.pct)}%")
            return True
        elif event.event_id == TyefiEvents.MUTE_CHANGED:
            mute: bool = event.get("is_muted", False)
            self.__label_volume.config(text=f"Volume: MUTED ({int(self.__last_volume.pct)}%)" if mute else f"Volume: {int(self.__last_volume.pct)}%")
            return True
        else:
            return super().handle_event(event)
        
    