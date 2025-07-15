# import threading
# import os

# from beget.core.fs import *
# from beget.core.log import *
# from tyefi.utils.linq import *
from ty3.fs import *
from ty3.log import *


TYEFI_ROOT = path(os.environ["TYEFI_ROOT"])
TYEFI_VENV = TYEFI_ROOT[".venv"]
TYEFI_PY = TYEFI_VENV["bin/python3"]
DSPTOOLKIT = TYEFI_VENV["bin/dsptoolkit"]
# DSPTOOLKIT = path("/home/tye/src/tyefi/lib/hifiberry-dsp/bin/dsptoolkit")

CURRENT_UI_FILE = path(f"{os.environ['HOME']}/.tyefi_ui")

# MAIN_THREAD_ID = threading.main_thread().ident



class VolumeFormat(Enum):
    RAW = "raw"
    PCT = "pct"
    DB = "db"
    ALL = "all"

    @staticmethod
    def from_str(value: str):
        if value.lower() == "raw":
            return VolumeFormat.RAW
        elif value.lower() == "pct":
            return VolumeFormat.PCT
        elif value.lower() == "db":
            return VolumeFormat.DB
        else:
            raise ValueError(f"Invalid volume format: {value}")

class VolumeValues:
    STEP_SIZE_RAW = 0.05
    STEP_SIZE_PCT = 5.0
    STEP_SIZE_DB = 1.0
    
    EMPTY: "VolumeValues" = None
    
    def __init__(self, raw: float, pct: float, db: float):
        self.raw = raw
        self.pct = pct
        self.db = db
        
    def clamp(self):
        self.raw = max(0.0, min(self.raw, 1.0))
        self.pct = max(0.0, min(self.pct, 100.0))
        self.db = max(-120.0, min(self.db, 0.0))
        
    def incr(self):
        info(f"volume_incr before: {self}")
        self.raw = min(self.raw + VolumeValues.STEP_SIZE_RAW, 1.0)
        self.pct = min(self.pct + VolumeValues.STEP_SIZE_PCT, 100.0)
        self.db = min(self.db + VolumeValues.STEP_SIZE_DB, 0.0)
        self.clamp()
        info(f"volume_incr after: {self}")

    def decr(self):
        info(f"volume_decr before: {self}")
        self.raw = max(self.raw - VolumeValues.STEP_SIZE_RAW, 0.0)
        self.pct = max(self.pct - VolumeValues.STEP_SIZE_PCT, 0.0)
        self.db = max(self.db - VolumeValues.STEP_SIZE_DB, -120.0)
        self.clamp()
        info(f"volume_decr after: {self}")

    def __str__(self):
        return f"VolumeValues(raw={self.raw}, pct={self.pct}, db={self.db})"
    
    def to_dict(self):
        return {
            "raw": self.raw,
            "pct": self.pct,
            "db": self.db
        }

VolumeValues.EMPTY = VolumeValues(0.0, 0.0, -120.0)


# class TyefiUI(Enum):
#     TYEFI = "tyefi"
#     MOODE = "moode"
#     CARPLAY = "carplay"
#     CAMERA = "camera"
    
#     def to_win_name(self):
#         if self == TyefiUI.TYEFI:
#             return "Tyefi"
#         elif self == TyefiUI.CARPLAY:
#             return "react-carplay"
#         elif self == TyefiUI.MOODE:
#             return "chromium-browser"
#         elif self == TyefiUI.CAMERA:
#             # TODO: proc name?
#             return "camera"
#         else:
#             error(f"invalid or unimplemented TyefiUI: {self}")
#             return None
    
#     @staticmethod
#     def is_valid(value):
#         if not value:
#             return False
#         if isinstance(value, TyefiUI):
#             return True
#         if isinstance(value, str):
#             return value in [ui.value for ui in TyefiUI]
#         if isinstance(value, int):
#             return 0 <= value < len(TyefiUI)
#         return False
    
#     @staticmethod
#     def index_of(value):
#         if not TyefiUI.is_valid(value):
#             return -1
#         return [ui.value for ui in TyefiUI].index(value)
    
#     @staticmethod
#     def next_ui(value):
#         if not TyefiUI.is_valid(value):
#             return None
#         return TyefiUI((TyefiUI.index_of(value) + 1) % len(TyefiUI))
    
#     @staticmethod
#     def prev_ui(value):
#         if not TyefiUI.is_valid(value):
#             return None
#         return TyefiUI((TyefiUI.index_of(value) - 1) % len(TyefiUI))
    
#     @staticmethod
#     def from_index(index):
#         if 0 <= index < len(TyefiUI):
#             return TyefiUI(index)
#         return None
    
#     @staticmethod
#     def find_ui(value):
#         if not value:
#             return None
#         if isinstance(value, TyefiUI):
#             return value
#         if isinstance(value, str):
#             for ui in TyefiUI:
#                 if ui.value == value:
#                     return ui
#         if isinstance(value, int):
#             if 0 <= value < len(TyefiUI):
#                 return TyefiUI[value].value
#         return None
    
#     @staticmethod-034
#     def get_ui_str(value):
#         if TyefiUI.is_valid(value):
#             if isinstance(value, TyefiUI):
#                 return value.value
#             if isinstance(value, str):
#                 return value
#             if isinstance(value, int):
#                 # TODO: is this the proper way to get an enum member by index?
#                 return TyefiUI[value].value
#         return None
    


class TyefiState(Enum):
    INIT = 0
    RUNNING = 1
    PAUSED = 2
    STOPPED = 2
    DISPOSING = 3
    DISPOSED = 4

class TyefiEvents(Enum):
    VOLUME_CHANGED = "volume_changed"
    MUTE_TOGGLED = "mute_toggled"
    DSP_CONFIGURED = "dsp_configured"
    DSP_ERROR = "dsp_error"
    UI_STARTED = "ui_started"
    UI_STOPPED = "ui_stopped"
    UI_ERROR = "ui_error"
    UI_SCENE_CHANGED = "ui_scene_changed"