from tyefi.__init__ import *
from tyefi.ui.main import TyefiUI, TyefiScene
from tkinter import *
from tkinter import ttk


class HomeScene(TyefiScene):
    def __init__(self, ui: TyefiUI):
        super().__init__("home", ui)
        self.__subscribed_events = [TyefiEvents.VOLUME_CHANGED, TyefiEvents.MUTE_TOGGLED]
        self.__last_volume = VolumeValues.EMPTY
        
        self.__label_volume = None
    
    @property
    def subscribed_events(self) -> list[TyefiEvents]:
        """Return a list of events this scene is interested in."""
        return self.__subscribed_events

    def create_widgets(self):
        self.__label_title = ttk.Label(self, text="TYEFI HOME", font=("Helvetica", 24))
        self.__label_title.pack(pady=10)

        self.__label_volume = ttk.Label(self, text="VOLUME: 50%")
        self.__label_volume.pack(pady=10)

        # self.button = ttk.Button(self, text="Go to Settings",
        #                          command=lambda: self.controller.show_frame("SettingsPage"))
        # self.button.pack(pady=5)

        # self.quit_button = ttk.Button(self, text="Quit", command=self.quit)
        # self.quit_button.pack(pady=5)
        
    def handle_event(self, event: TyefiEvents, *args, **kwargs) -> bool:
        if event == TyefiEvents.VOLUME_CHANGED:
            volume: VolumeValues = args[0] if args else VolumeValues.EMPTY
            self.__last_volume = volume
            self.__label_volume.config(text=f"Volume: {int(volume.pct)}%")
            return True
        elif event == TyefiEvents.MUTE_TOGGLED:
            mute: bool = args[0] if args else False
            self.__label_volume.config(text="Volume: Muted" if mute else "Volume: Unmuted")
            return True
        else:
            return super().handle_event(event, *args, **kwargs)