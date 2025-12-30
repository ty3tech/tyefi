from tyefi.ui.__init__ import *
from tyefi.ui.main import *
from tyefi.ui.widgets import *


class SettingsScene(TyefiScene):
    def __init__(self, ui: "TyefiUI"):
        super().__init__("settings", ui, subscribed_events=[TyefiEvents.SETTINGS_CHANGED, TyefiEvents.SETTINGS_SAVED])
        
        self.__settings: TyefiSettings = ui.settings
        
    @property
    def settings(self) -> TyefiSettings:
        return self.__settings

    def create_widgets(self):
        self.__back_icon = fa("chevron-left", fill="#ffffff", scale_to_height=BUTTON_ICON_SIZE)
        self.__back = ttk.Button(self, image=self.__back_icon, text="BACK", compound=ttk.LEFT, bootstyle="PRIMARY", command=self.nav_back)
        self.__back.grid(row=0, column=0, columnspan=2, sticky=tk.W, padx=10, pady=10)



        #### REMEMBER VOLUME ####
        self.__remember_volume = ttk.Frame(self)
        self.__remember_volume.grid(row=1, column=0, sticky=tk.EW, padx=10, pady=(20, 0))
        self.__remember_volume_check = ttk.Checkbutton(self.__remember_volume, text="Remember Volume on Exit", 
                                            state="selected" if self.__settings.remember_volume else "normal",
                                            bootstyle="square-toggle", command=self.__remember_volume_changed)
        self.__remember_volume_check.pack(side=tk.TOP, anchor=tk.W)

        #### INITIAL VOLUME ####
        self.__initial_volume = ttk.Frame(self)
        self.__initial_volume.grid(row=2, column=0, sticky=tk.EW, padx=10, pady=(20, 0))
        self.__volume_label = ttk.Label(self.__initial_volume, text="Initial Volume")
        self.__volume_label.pack(side=tk.TOP, anchor=tk.W)
        self.__volume_slider = TyefiScale(self.__initial_volume, from_=0.0, to=1.0, orient=LayoutOrientation.HORIZONTAL, 
                                         command=self.__on_volume_changed, state="disabled" if self.settings.remember_volume else "normal")
        self.__volume_slider.set(self.__settings.initial_volume)
        self.__volume_slider.pack(side=tk.TOP, fill=tk.X, padx=10, pady=5)

        #### DSP Profile ####
        self.__dsp_profile = ttk.Frame(self)
        self.__dsp_profile.grid(row=3, column=0, sticky=tk.EW, padx=10, pady=(20, 0))
        self.__dsp_profile_label = ttk.Label(self.__dsp_profile, text="DSP Profile: ")
        self.__dsp_profile_label.pack(anchor=tk.W, padx=10, pady=(20, 0))
        profiles = ["(default)"]
        for pathnode in TYEFI_DSP_PROFILES_DIR.walk(include=".json"):
            profiles.append(pathnode.name)
        profiles.append("<< new profile >>")
        self.__dsp_profile_combobox = ttk.Combobox(self.__dsp_profile, font=('Helvetica', 24), values=profiles, state="readonly")
        self.__dsp_profile_combobox.set(self.__settings.dsp_profile_name)
        self.__dsp_profile_combobox.pack(fill=tk.X, padx=10, pady=5)
        
        #### SHOW EQ RESPONSE ####
        self.__show_eq_response = ttk.Frame(self)
        self.__show_eq_response.grid(row=4, column=0, sticky=tk.EW, padx=10, pady=(20, 0))
        self.__show_eq_response_check = ttk.Checkbutton(self.__show_eq_response, text="Show EQ response", 
                                            state="selected" if self.__settings.show_eq_response else "normal",
                                            bootstyle="square-toggle", command=lambda: self.__update_setting(TyefiSettings.SHOW_EQ_RESPONSE, self.__show_eq_response_check.instate(["selected"])))
        self.__show_eq_response_check.pack(side=tk.TOP, anchor=tk.W)




        #### MAX LOG ENTRIES ####
        self.__max_log_entries = ttk.Frame(self)
        self.__max_log_entries.grid(row=1, column=1, sticky=tk.EW, padx=10, pady=(20, 0))
        self.__max_log_entries_label = ttk.Label(self.__max_log_entries, text="Max Log Entries: ")
        self.__max_log_entries_label.pack(anchor=tk.W, padx=10, pady=(20, 0))
        self.__max_log_entries_spinbox = ttk.Spinbox(self.__max_log_entries, font=('Helvetica', 24), from_=0, to=10000, increment=100, bootstyle="info", width=10)
        self.__max_log_entries_spinbox.set(self.__settings.max_log_entries)
        self.__max_log_entries_spinbox.pack(fill=tk.X, padx=10, pady=5)


        #### DEFAULT SCENE ####
        self.__default_scene = ttk.Frame(self)
        self.__default_scene.grid(row=2, column=1, sticky=tk.EW, padx=10, pady=(20, 0))
        self.__default_scene_label = ttk.Label(self.__default_scene, text="Default Scene: ")
        self.__default_scene_label.pack(anchor=tk.W, padx=10, pady=(20, 0))
        scenes = list(self.ui.scenes.keys())
        self.__default_scene_combobox = ttk.Combobox(self.__default_scene, font=('Helvetica', 24), values=scenes, state="readonly")
        self.__default_scene_combobox.set(self.__settings.default_scene)
        self.__default_scene_combobox.bind("<<ComboboxSelected>>", lambda e: self.__update_setting(TyefiSettings.DEFAULT_SCENE, self.__default_scene_combobox.get()))
        self.__default_scene_combobox.pack(fill=tk.X, padx=10, pady=5)
        
        
        #### COLOR THEME ####
        self.__color_theme = ttk.Frame(self)
        self.__color_theme.grid(row=3, column=1, sticky=tk.EW, padx=10, pady=(20, 0))
        self.__color_theme_label = ttk.Label(self.__color_theme, text="Color Theme: ")
        self.__color_theme_label.pack(anchor=tk.W, padx=10, pady=(20, 0))
        light_themes = ["cosmo", "flatly", "journal", "litera", "lumen", "minty", "morph", "pulse", "sandstone", "united", "yeti"]
        dark_themes = ["cyborg", "darkly", "superhero", "solar"]
        themes = ["LIGHT THEMES"] + light_themes + ["DARK THEMES"] + dark_themes
        themes = self.ui.style.theme_names()
        self.__color_theme_combobox = ttk.Combobox(self.__color_theme, font=('Helvetica', 24), values=themes, state="readonly")
        self.__color_theme_combobox.set(self.__settings.color_theme)
        self.__color_theme_combobox.bind("<<ComboboxSelected>>", lambda e: self.__update_ui_theme())
        self.__color_theme_combobox.pack(fill=tk.X, padx=10, pady=5)

    def __update_setting(self, setting, value):
        self.__settings.set_value(setting, value)

    def __remember_volume_changed(self, *args, **kwargs):
        self.__settings.remember_volume = self.__remember_volume_check.instate(["selected"])
        self.__volume_slider.configure(state="disabled" if self.settings.remember_volume else "normal")
    
    def __update_ui_theme(self):
        theme_name = self.__color_theme_combobox.get()
        if theme_name in ["LIGHT THEMES", "DARK THEMES"]:
            return
        self.ui.load_theme(theme_name)

    def __on_volume_changed(self, value):
        volume = float(value)
        self.__settings.initial_volume = volume