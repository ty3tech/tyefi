# import threading
# import os

# from beget.core.fs import *
# from beget.core.log import *
# from tyefi.utils.linq import *
from ty3.fs import *
from ty3.log import *
from ty3.env import Envars
from ty3.proc import run_proc, run_proc_async
from ty3.time import TimedAction
from ty3.linq import *
from ty3.events import *


TYEFI_ROOT = path(os.environ["TYEFI_ROOT"])
TYEFI_VENV = TYEFI_ROOT[".venv"]
TYEFI_PY = TYEFI_VENV["bin/python3"]
DSPTOOLKIT = TYEFI_VENV["bin/dsptoolkit"]
TYEFI_DSP_SCHEMA_FILE = TYEFI_ROOT["dsp/projects/output/tyefi.xml"]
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


class VolumeSteps:
    STEP_SIZE_RAW_DEFAULT = 0.05
    STEP_SIZE_PCT_DEFAULT = 5.0
    STEP_SIZE_DB_DEFAULT = 1.0
    
    @staticmethod
    def default():
        return VolumeSteps(
            raw=VolumeSteps.STEP_SIZE_RAW_DEFAULT,
            pct=VolumeSteps.STEP_SIZE_PCT_DEFAULT,
            db=VolumeSteps.STEP_SIZE_DB_DEFAULT
        )

    def __init__(self, raw: float = None, pct: float = None, db: float = None):
        self.raw = raw if raw is not None else VolumeSteps.STEP_SIZE_RAW_DEFAULT
        self.pct = pct if pct is not None else VolumeSteps.STEP_SIZE_PCT_DEFAULT
        self.db = db if db is not None else VolumeSteps.STEP_SIZE_DB_DEFAULT


class VolumeValues:
    DB_MIN = -60.0
    DB_MAX = 0.0
    PCT_MIN = 0.0
    PCT_MAX = 100.0
    RAW_MIN = 0.0
    RAW_MAX = 1.0
    
    EMPTY: "VolumeValues" = None
    
    @staticmethod
    def from_db(db: float):
        result = VolumeValues()
        result.set_db(db)
        return result
    
    @staticmethod
    def from_pct(pct: float):
        result = VolumeValues()
        result.set_pct(pct)
        return result
    
    @staticmethod
    def from_raw(raw: float):
        result = VolumeValues()
        result.set_raw(raw)
        return result

    def __init__(self, raw: float = None, pct: float = None, db: float = None, steps: VolumeSteps = None):
        self.raw = raw
        self.pct = pct
        self.db = db
        self.steps = steps if steps is not None else VolumeSteps.default()
        
        if self.raw is None:
            self.__calc_raw()
        if self.pct is None:
            self.__calc_pct()
        if self.db is None:
            self.__calc_db()

    def __clamp(self):
        self.raw = max(VolumeValues.RAW_MIN, min(self.raw, VolumeValues.RAW_MAX))
        self.pct = max(VolumeValues.PCT_MIN, min(self.pct, VolumeValues.PCT_MAX))
        self.db = max(VolumeValues.DB_MIN, min(self.db, VolumeValues.DB_MAX))
        return self
    
    def __calc_raw(self):
        if self.pct is not None:
            self.raw = VolumeValues.RAW_MIN + (VolumeValues.RAW_MAX * (self.pct / 100.0))
        elif self.db is not None:
            self.raw = VolumeValues.RAW_MIN + (VolumeValues.RAW_MAX * ((self.db - VolumeValues.DB_MIN) / (VolumeValues.DB_MAX - VolumeValues.DB_MIN)))
        else:
            self.raw = VolumeValues.RAW_MIN
            
    def __calc_pct(self):
        if self.raw is not None:
            self.pct = VolumeValues.PCT_MIN + (VolumeValues.PCT_MAX * self.raw)
        elif self.db is not None:
            self.pct = VolumeValues.PCT_MIN + (VolumeValues.PCT_MAX * ((self.db - VolumeValues.DB_MIN) / (VolumeValues.DB_MAX - VolumeValues.DB_MIN)))
        else:
            self.pct = VolumeValues.PCT_MIN
            
    def __calc_db(self):
        if self.raw is not None:
            self.db = VolumeValues.DB_MIN + (VolumeValues.DB_MAX * self.raw)
        elif self.pct is not None:
            self.db = VolumeValues.DB_MIN + (VolumeValues.DB_MAX * ((self.pct - VolumeValues.PCT_MIN) / (VolumeValues.PCT_MAX - VolumeValues.PCT_MIN)))
        else:
            self.db = VolumeValues.DB_MIN

    def set_raw(self, value: float):
        self.raw = value
        self.pct = VolumeValues.PCT_MIN + (VolumeValues.PCT_MAX * self.raw)
        self.db = VolumeValues.DB_MAX + (VolumeValues.DB_MIN * self.raw)
        self.__clamp()
        return self
    
    def set_pct(self, value: float):
        self.pct = value
        self.raw = VolumeValues.RAW_MIN + (VolumeValues.RAW_MAX * (self.pct / 100.0))
        self.db = VolumeValues.DB_MAX + (VolumeValues.DB_MIN * (self.pct / 100.0))
        self.__clamp()
        return self
        
    def set_db(self, value: float):
        self.db = value
        self.raw = VolumeValues.RAW_MIN + (VolumeValues.RAW_MAX * ((self.db - VolumeValues.DB_MIN) / (VolumeValues.DB_MAX - VolumeValues.DB_MIN)))
        self.pct = VolumeValues.PCT_MIN + (VolumeValues.PCT_MAX * ((self.db - VolumeValues.DB_MIN) / (VolumeValues.DB_MAX - VolumeValues.DB_MIN)))
        self.__clamp()
        return self
        
    def set(self, format: VolumeFormat, value: float):
        if format == VolumeFormat.RAW:
            self.set_raw(value)
        elif format == VolumeFormat.PCT:
            self.set_pct(value)
        elif format == VolumeFormat.DB:
            self.set_db(value)
        else:
            raise ValueError(f"Invalid volume format: {format}")
        return self
        
    def incr(self):
        self.raw = min(self.raw + self.steps.raw, VolumeValues.RAW_MAX)
        self.pct = min(self.pct + self.steps.pct, VolumeValues.PCT_MAX)
        self.db = min(self.db + self.steps.db, VolumeValues.DB_MAX)
        self.__clamp()
        return self

    def decr(self):
        self.raw = max(self.raw - self.steps.raw, VolumeValues.RAW_MIN)
        self.pct = max(self.pct - self.steps.pct, VolumeValues.PCT_MIN)
        self.db = max(self.db - self.steps.db, VolumeValues.DB_MIN)
        self.__clamp()
        return self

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