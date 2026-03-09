from tyefi.ui.__init__ import *
from tyefi.ui.main import *
from tyefi.ui.widgets import *


class SettingsScene(TyefiScene):
    def __init__(self, ui: "TyefiUI"):
        super().__init__("settings", ui, subscribed_events=[TyefiEvents.SETTINGS_CHANGED, TyefiEvents.SETTINGS_SAVED])
        
        self.__settings: TyefiUISettings = ui.settings
        
    @property
    def settings(self) -> TyefiUISettings:
        return self.__settings

    def create_widgets(self):
        
        self.__back_icon = fa("chevron-left", fill="#ffffff", scale_to_height=BUTTON_ICON_SIZE)
        self.__back = ttk.Button(self, image=self.__back_icon, text="BACK", compound=ttk.LEFT, bootstyle="PRIMARY", command=self.nav_back)
        self.__back.grid(row=0, column=0, columnspan=2, sticky=tk.W, padx=10, pady=10)
        # self.__back.pack(side=ttk.TOP, anchor=tk.NW, padx=0, pady=0)

        # pw = self.ui.root.winfo_width()
        # ph = self.ui.root.winfo_height()

        # self.__scroll_frame = ScrollFrame(self, scroll_dir=ScrollDir.BOTH, show_scrollbar=True, width=pw, height=ph-30)
        # # self.__scroll_frame.grid(row=1, column=0, columnspan=2, sticky=tk.NSEW, padx=0, pady=0)
        # # self.__scroll_frame.grid_rowconfigure(0, weight=1)
        # self.__scroll_frame.pack(side=ttk.TOP, anchor=tk.NW, padx=0, pady=0)
        # self.__scroll = self.__scroll_frame.viewport

        self.__scroll = self

        padx = 10
        pady = 10

        row = 1
        col = 0
        self.__left = ttk.Frame(self.__scroll)
        self.__left.grid(row=row, column=col, sticky=tk.NSEW, padx=10, pady=10)

        #### REMEMBER VOLUME ####
        self.__remember_volume = ttk.Frame(self.__left)
        self.__remember_volume.pack(side=tk.TOP, anchor=tk.W, padx=padx, pady=pady)
        self.__remember_volume_check = ttk.Checkbutton(self.__remember_volume, text="Remember Volume on Exit",  bootstyle="info-round-toggle",
                                            variable=self.__settings.get_bool_var(TyefiUISettings.REMEMBER_VOLUME),
                                            command=self.__remember_volume_changed)
        self.__remember_volume_check.pack(side=tk.TOP, anchor=tk.W)

        #### INITIAL VOLUME ####
        self.__initial_volume = ttk.Frame(self.__left)
        self.__initial_volume.pack(side=tk.TOP, anchor=tk.W, padx=padx, pady=pady)
        self.__volume_label = ttk.Label(self.__initial_volume, text="Initial Volume")
        self.__volume_label.pack(side=tk.TOP, anchor=tk.W)
        self.__volume_slider = TyefiScale(self.__initial_volume, from_=0.0, to=1.0, orient=LayoutOrientation.HORIZONTAL, 
                                        command=self.__on_volume_changed, state="disabled" if self.settings.remember_volume else "normal")
        self.__volume_slider.set(self.__settings.initial_volume)
        self.__volume_slider.pack(side=tk.TOP, fill=tk.X, padx=10, pady=5)
        self.__update_volume_text()
        
        #### SHOW EQ RESPONSE ####
        self.__show_eq_response = ttk.Frame(self.__left)
        self.__show_eq_response.pack(side=tk.TOP, anchor=tk.W, padx=padx, pady=pady)
        self.__show_eq_response_check = ttk.Checkbutton(self.__show_eq_response, text="Show EQ response", bootstyle="info-round-toggle",
                                            variable=self.__settings.get_bool_var(TyefiUISettings.SHOW_EQ_RESPONSE))
        self.__show_eq_response_check.pack(side=tk.TOP, anchor=tk.W)
        
        #### AUTO-SAVE DSP PROFILES ####
        self.__auto_save_profiles = ttk.Frame(self.__left)
        self.__auto_save_profiles.pack(side=tk.TOP, anchor=tk.W, padx=padx, pady=pady)
        self.__auto_save_profiles_check = ttk.Checkbutton(self.__auto_save_profiles, text="Auto-Save DSP Profiles",  bootstyle="info-round-toggle",
                                            variable=self.__settings.get_bool_var(TyefiUISettings.AUTO_SAVE_PROFILES))
        self.__auto_save_profiles_check.pack(side=tk.TOP, anchor=tk.W)
        
        #### HIDE DISABLED EQ ####
        self.__hide_disabled_eq = ttk.Frame(self.__left)
        self.__hide_disabled_eq.pack(side=tk.TOP, anchor=tk.W, padx=padx, pady=pady)
        self.__hide_disabled_eq_check = ttk.Checkbutton(self.__hide_disabled_eq, text="Hide Disabled EQ",  bootstyle="info-round-toggle",
                                            variable=self.__settings.get_bool_var(TyefiUISettings.HIDE_DISABLED_EQ))
        self.__hide_disabled_eq_check.pack(side=tk.TOP, anchor=tk.W)

        #### UPDATE ON RELEASE ####
        self.__update_on_release = ttk.Frame(self.__left)
        self.__update_on_release.pack(side=tk.TOP, anchor=tk.W, padx=padx, pady=pady)
        self.__update_on_release_check = ttk.Checkbutton(self.__update_on_release, text="Update on Release",  bootstyle="info-round-toggle",
                                            variable=self.__settings.get_bool_var(TyefiUISettings.UPDATE_ON_RELEASE))
        self.__update_on_release_check.pack(side=tk.TOP, anchor=tk.W)



        row = 1
        col = 1

        self.__right = ttk.Frame(self.__scroll)
        self.__right.grid(row=row, column=col, sticky=tk.NSEW, padx=10, pady=10)

        #### DSP Profile ####
        self.__dsp_profile = ttk.Frame(self.__right)
        self.__dsp_profile.pack(side=tk.TOP, anchor=tk.W, padx=padx, pady=pady)
        self.__dsp_profile_label = ttk.Label(self.__dsp_profile, text="DSP Profile: ")
        self.__dsp_profile_label.pack(anchor=tk.W, padx=10, pady=(0, 0))
        profiles = []
        for pathnode in TYEFI_DSP_SETTINGS_DIR.walk(include=".json"):
            profiles.append(pathnode.path.name_without_ext)
        if len(profiles) < 1:
            profiles = ["(default)"]
        profiles.append("<< new profile >>")
        self.__dsp_profile_combobox = ttk.Combobox(self.__dsp_profile, font=('Helvetica', 24), values=profiles, state="readonly")
        self.__dsp_profile_combobox.set(self.__settings.dsp_profile_name)
        self.__dsp_profile_combobox.bind("<<ComboboxSelected>>", self.__dsp_profile_changed)
        self.__dsp_profile_combobox.pack(fill=tk.X, padx=10, pady=0)

        #### MAX LOG ENTRIES ####
        self.__max_log_entries = ttk.Frame(self.__right)
        self.__max_log_entries.pack(side=tk.TOP, anchor=tk.W, padx=padx, pady=pady)
        self.__max_log_entries_label = ttk.Label(self.__max_log_entries, text="Max Log Entries: ")
        self.__max_log_entries_label.pack(anchor=tk.W, padx=10, pady=(20, 0))
        self.__max_log_entries_spinbox = ttk.Spinbox(self.__max_log_entries, font=('Helvetica', 24), from_=0, to=10000, increment=100, bootstyle="info", width=10)
        self.__max_log_entries_spinbox.set(self.__settings.max_log_entries)
        self.__max_log_entries_spinbox.pack(fill=tk.X, padx=10, pady=5)

        #### DEFAULT SCENE ####
        self.__default_scene = ttk.Frame(self.__right)
        self.__default_scene.pack(side=tk.TOP, anchor=tk.W, padx=padx, pady=pady)
        self.__default_scene_label = ttk.Label(self.__default_scene, text="Default Scene: ")
        self.__default_scene_label.pack(anchor=tk.W, padx=10, pady=(20, 0))
        scenes = list(self.ui.scenes.keys())
        self.__default_scene_combobox = ttk.Combobox(self.__default_scene, font=('Helvetica', 24), values=scenes, state="readonly")
        self.__default_scene_combobox.set(self.__settings.default_scene)
        self.__default_scene_combobox.bind("<<ComboboxSelected>>", lambda e: self.__update_setting(TyefiUISettings.DEFAULT_SCENE, self.__default_scene_combobox.get()))
        self.__default_scene_combobox.pack(fill=tk.X, padx=10, pady=5)
        
        #### COLOR THEME ####
        self.__color_theme = ttk.Frame(self.__right)
        self.__color_theme.pack(side=tk.TOP, anchor=tk.W, padx=padx, pady=pady)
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

    def __update_volume_text(self):
        self.__volume_label.config(text=f"Initial Volume ({int(self.__settings.initial_volume)}%)")

    def __update_setting(self, setting, value):
        self.__settings.set_value(setting, value)

    def __remember_volume_changed(self, *args, **kwargs):
        self.__volume_slider.configure(state="disabled" if self.settings.remember_volume else "normal")
    
    def __update_ui_theme(self):
        theme_name = self.__color_theme_combobox.get()
        if theme_name in ["LIGHT THEMES", "DARK THEMES"]:
            return
        self.ui.load_theme(theme_name)

    def __on_volume_changed(self, value):
        volume = float(value) * 100.0
        self.__settings.initial_volume = volume
        self.__update_volume_text()

    def __dsp_profile_changed(self, e):
        self.log.info(f"DSP profile changed to: {self.__dsp_profile_combobox.get()}")