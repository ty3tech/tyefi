import threading
import os
import time

from beget.core.events import Event
from beget.core.fs import *
from beget.core.log import *
from tyefi.utils.linq import *




TYEFI_ROOT = path(os.environ["TYEFI_ROOT"])
CURRENT_UI_FILE = path(f"{os.environ['HOME']}/.tyefi_ui")

MAIN_THREAD_ID = threading.main_thread().ident




class TyefiAudioModes(Enum):
    ALSA = "alsa"
    MPD = "mpd"


class TyefiClients(Enum):
    TYEFI = "tyefi"
    MOODE = "moode"
    CARPLAY = "carplay"
    CAMERA = "camera"
    
    def to_win_name(self):
        if self == TyefiClients.TYEFI:
            return "Tyefi"
        elif self == TyefiClients.CARPLAY:
            return "react-carplay"
        elif self == TyefiClients.MOODE:
            return "chromium-browser"
        elif self == TyefiClients.CAMERA:
            # TODO: proc name?
            return "camera"
        else:
            error(f"invalid or unimplemented TyefiClient: {self}")
            return None
    
    @staticmethod
    def is_valid(value):
        if not value:
            return False
        if isinstance(value, TyefiClients):
            return True
        if isinstance(value, str):
            return value in [ui.value for ui in TyefiClients]
        if isinstance(value, int):
            return 0 <= value < len(TyefiClients)
        return False
    
    @staticmethod
    def index_of(value):
        if not TyefiClients.is_valid(value):
            return -1
        return [ui.value for ui in TyefiClients].index(value)
    
    @staticmethod
    def next_ui(value):
        if not TyefiClients.is_valid(value):
            return None
        return TyefiClients((TyefiClients.index_of(value) + 1) % len(TyefiClients))
    
    @staticmethod
    def prev_ui(value):
        if not TyefiClients.is_valid(value):
            return None
        return TyefiClients((TyefiClients.index_of(value) - 1) % len(TyefiClients))
    
    @staticmethod
    def from_index(index):
        if 0 <= index < len(TyefiClients):
            return TyefiClients(index)
        return None
    
    @staticmethod
    def find_ui(value):
        if not value:
            return None
        if isinstance(value, TyefiClients):
            return value
        if isinstance(value, str):
            for ui in TyefiClients:
                if ui.value == value:
                    return ui
        if isinstance(value, int):
            if 0 <= value < len(TyefiClients):
                return TyefiClients[value].value
        return None
    
    @staticmethod
    def get_ui_str(value):
        if TyefiClients.is_valid(value):
            if isinstance(value, TyefiClients):
                return value.value
            if isinstance(value, str):
                return value
            if isinstance(value, int):
                # TODO: is this the proper way to get an enum member by index?
                return TyefiClients[value].value
        return None
    
    def __str__(self):
        return f"{self.name}[{self.value}]"


class TyefiState(Enum):
    INIT = 0
    RUNNING = 1
    PAUSED = 2
    STOPPED = 2
    DISPOSING = 3
    DISPOSED = 4


main_msg_changed = Event("main_msg_changed")
__default_main_msg = "tyefi is running"
__last_main_msg_update = time.time()
__main_msg_thread: threading.Thread = None

def main_msg(msg, severity=LogSeverities.NONE):
    global __last_main_msg_update, __main_msg_thread, main_msg_changed
    __last_main_msg_update = time.time()
    main_msg_changed.emit(msg=msg, severity=severity)
    
    def __monitor_main_msg():
        global __last_main_msg_update, __main_msg_thread, main_msg_changed
        now = time.time()
        while now - __last_main_msg_update < 2:
            time.sleep(.1)
            now = time.time()
        info("reverting main_msg")
        main_msg_changed.emit(msg=__default_main_msg, severity=severity)
        __main_msg_thread = None
    
    if not __main_msg_thread or not __main_msg_thread.is_alive():
        __main_msg_thread = threading.Thread(target=__monitor_main_msg)
        __main_msg_thread.start()
    