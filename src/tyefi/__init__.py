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
from enum import Enum, Flag, IntFlag, auto
from queue import Queue
import time
import math
import json
import numpy as np


SHUTDOWN_DELAY_SEC = 2
RESET_DELAY_SEC = 2


os.environ.setdefault("TYEFI_ROOT", "/home/tye/src/tyefi")
TYEFI_ROOT = path(os.environ["TYEFI_ROOT"])
if not TYEFI_ROOT.exists:
    warn(f"TYEFI_ROOT {TYEFI_ROOT} does not exist. Using current working directory instead.")
    TYEFI_ROOT = path("/home/tye/src/tyefi")
    
ENV = Envars(f"{TYEFI_ROOT.absolute}/tyefi.env")

DEF_LOG_LEVEL = ENV.get_enum("LOG_LEVEL", LogSeverities, default=LogSeverities.WARN)

DEBUG = ENV.get_str("RUNTIME_MODE") == "DEBUG"
RELEASE = ENV.get_str("RUNTIME_MODE") == "RELEASE"

if not DEBUG and not RELEASE:
    print("WARNING: RUNTIME_MODE environment variable is not set to 'DEBUG' or 'RELEASE'. Defaulting to RELEASE mode.")
    RELEASE = True

TYEFI_VENV = TYEFI_ROOT[".venv"]
TYEFI_PY = TYEFI_VENV["bin/python3"]
DSPTOOLKIT = TYEFI_VENV["bin/dsptoolkit"]
TYEFI_BIN = TYEFI_ROOT["bin"]
TYEFI_DSP_SETTINGS_DIR = TYEFI_BIN["dsp/settings"]
TYEFI_UI_SETTINGS_FILE = TYEFI_BIN["ui_settings.json"]
TYEFI_DSP_SCHEMA_DIR = TYEFI_ROOT["dsp/schema"]
TYEFI_DSP_SCHEMA_FILE = TYEFI_DSP_SCHEMA_DIR["tyefi.xml"]
TYEFI_DSP_PROFILES_DIR = TYEFI_ROOT["dsp/profiles"]
TYEFI_DSP_PROJECT_DIR = TYEFI_ROOT["dsp/projects"]
TYEFI_LOG_FILE = TYEFI_BIN["tyefi.log"]
TYEFI_CACHE_DIR = TYEFI_BIN["cache"]


for dir in [TYEFI_DSP_SCHEMA_DIR, TYEFI_DSP_PROFILES_DIR, TYEFI_DSP_SETTINGS_DIR, TYEFI_CACHE_DIR, TYEFI_CACHE_DIR["eq"]]:
    if not dir.exists:
        dir.mkdir(parents=True, exist_ok=True)

# DSPTOOLKIT = path("/home/tye/src/tyefi/lib/hifiberry-dsp"/home/tye/src/tyefi/.venv/lib/python3.11/site-packages/ttkbootstrap"/bin/dsptoolkit")

# CURRENT_UI_FILE = path(f"{os.environ['HOME']}/.tyefi_ui")

# MAIN_THREAD_ID = threading.main_thread().ident


def safe_while(timeout: float, condition: Callable[[], bool], body: Callable[[], None]=None, on_timeout: Callable[[], None]=None, wait_interval: float=0.1):
    start_time = time.time()
    
    while condition():
        if time.time() - start_time > timeout:
            if on_timeout is not None:
                on_timeout()
            return False

        if body is not None:
            body()
            
        if wait_interval > 0:
            time.sleep(wait_interval)

    return True


#### TAKEN FROM HIFIBERRY-DSP/volume.py ####
def decibel2amplification(db):
    return pow(10, db / 20)

def amplification2decibel(amplification):
    if (amplification > 0):
        return math.log10(amplification) * 20
    else:
        return float('-inf')

def log_coefficients(dbrange):
    if dbrange <= 50:
        a = 0.0031623
        b = 5.757
    elif dbrange <= 60:
        a = 0.001
        b = 6.908
    elif dbrange <= 70:
        a = 0.00031623
        b = 8.059
    elif dbrange <= 80:
        a = 0.0001
        b = 9.210
    elif dbrange <= 90:
        a = 0.000031623
        b = 10.36
    else:
        a = 0.00001
        b = 11.51

    return (a, b)

def percent2amplification(percent, dbrange=60):
    if percent <= 0:
        return 0

    (a, b) = log_coefficients(dbrange)
    return a * math.exp(b * float(percent) / 100)

def linear2amplification(value: float, dbrange=60):
    if value <= 0:
        return 0.0
    
    if value >= 1:
        return 1.0

    (a, b) = log_coefficients(dbrange)
    return a * math.exp(b * value)

def amplification2percent(amplification, dbrange=60):
    if amplification <= 0:
        return 0

    if amplification >= 1:
        return 100

    (a, b) = log_coefficients(dbrange)
    return round((math.log(amplification / a) / b) * 100)

def amplification2linear(amplification, dbrange=60):
    if amplification <= 0:
        return 0.0

    if amplification >= 1:
        return 1.0

    (a, b) = log_coefficients(dbrange)
    return math.log(amplification / a) / b
#### TAKEN FROM HIFIBERRY-DSP/volume.py ####



def now():
    return time.time()



class Params:
    INTERNAL_FIELDS = ["_Params__omit_nulls"]
    
    def __init__(self, omit_nulls=True, **kwargs):
        self.__omit_nulls = omit_nulls
        
        if kwargs:
            for key in kwargs:
                if not self.__omit_nulls or kwargs[key] is not None:
                    setattr(self, key, kwargs[key])
    
    @property
    def omit_nulls(self):
        return self.__omit_nulls
    
    @property
    def kwargs(self):
        if self.omit_nulls:
            kwargs = {k: v for k, v in self.__dict__.items() if k not in self.INTERNAL_FIELDS and v is not None}
        else:
            kwargs = {k: v for k, v in self.__dict__.items() if k not in self.INTERNAL_FIELDS}
        return kwargs

    @kwargs.setter
    def kwargs(self, value: dict):
        if value is not None:
            for key in value:
                if not self.__omit_nulls or value[key] is not None:
                    setattr(self, key, value[key])

    def get(self, key, default=None):
        """Get a parameter value by key, with a default fallback."""
        result = None
        if hasattr(self, key):
            result = getattr(self, key)
        if result is None:
            result = default
        return result
    
    def set(self, key, default_value):
        """Ensure a valid value exists for parameter value by key. if the value exists, do nothing. if not, set it to the default fallback."""
        value = self.get(key)
        if value is None:
            if not self.__omit_nulls or default_value is not None:
                setattr(self, key, default_value)
            
    def rem(self, key, match_value = None):
        """remove a parameter by key, if it exists. if match_value is provided, only remove if the value matches."""
        if hasattr(self, key):
            if match_value is None or getattr(self, key) == match_value:
                delattr(self, key)
                return True
        return False
    
    def copy_to(self, target: "Params", override_keys: list[str] = None):
        """Copy all parameters to another Params object, with optional override keys."""
        for key in self.__dict__:
            if override_keys is None or key not in override_keys:
                if not target.omit_nulls or getattr(self, key) is not None:
                    setattr(target, key, getattr(self, key))

    def clone(self, **overrides):
        """Create a copy of this Params object, with optional overrides."""
        params_dict = self.__dict__.copy()
        params_dict.update(overrides)
        return Params(omit_nulls=self.omit_nulls, **params_dict)


class ChecksumPair:
    @staticmethod
    def from_dict(dict):
        if dict is None:
            raise ValueError(f"dictionary for creating ChecksumPair is null.")
        
        if "md5" in dict and "sha1" in dict:
            return ChecksumPair(dict["md5"], dict["sha1"])
        else:
            raise ValueError(f"Invalid dictionary for creating ChecksumPair: {dict}")
    
    def __init__(self, md5: str, sha1: str):
        self.md5 = md5
        self.sha1 = sha1

    @property
    def json(self):
        return self.__dict__
    
    def __eq__(self, other):
        if isinstance(other, ChecksumPair):
            return self.md5 == other.md5 and self.sha1 == other.sha1
        elif isinstance(other, tuple) and len(other) == 2:
            return self.md5 == other[0] or self.sha1 == other[1]
        elif isinstance(other, list) and len(other) == 2:
            return self.md5 == other[0] or self.sha1 == other[1]
        elif isinstance(other, dict) and "md5" in other and "sha1" in other:
            return self.md5 == other["md5"] and self.sha1 == other["sha1"]
        else:
            return False

class TyefiEngine:
    instance: "TyefiEngine" = None
    
    def __init__(self):
        if TyefiEngine.instance is not None:
            raise Exception("TyefiEngine is a singleton and cannot be instantiated multiple times.")
        
        TyefiEngine.instance = self
    
    @property
    def frame(self):
        raise NotImplementedError("Subclasses must implement the 'frame' property.")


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
        

class VolumeValue:
    def __init__(self, format: VolumeFormat, value: "float | VolumeValues"):
        # TODO: should this be immutable?
        self.format = format
        self.value = value
        
    def to_pct(self) -> float:
        return self.convert_to(VolumeFormat.PCT)
    
    def to_raw(self) -> float:
        return self.convert_to(VolumeFormat.RAW)
    
    def to_db(self) -> float:
        return self.convert_to(VolumeFormat.DB)
    
    def to_all(self) -> "VolumeValues":
        return self.convert_to(VolumeFormat.ALL)
    
    def convert_to(self, format: VolumeFormat) -> "float | VolumeValues":
        if self.format == format:
            return self.value
        
        if format == VolumeFormat.ALL:
            if self.format == VolumeFormat.PCT:
                return VolumeValues.from_pct(self.value)
            elif self.format == VolumeFormat.RAW:
                return VolumeValues.from_raw(self.value)
            elif self.format == VolumeFormat.DB:
                return VolumeValues.from_db(self.value)
        elif format == VolumeFormat.PCT:
            if self.format == VolumeFormat.ALL:
                return self.value.pct
            elif self.format == VolumeFormat.RAW:
                return amplification2percent(self.value, dbrange=-VolumeValues.DB_MIN)
            elif self.format == VolumeFormat.DB:
                return amplification2percent(decibel2amplification(self.value), dbrange=-VolumeValues.DB_MIN)
        elif format == VolumeFormat.RAW:
            if self.format == VolumeFormat.ALL:
                return self.value.raw
            elif self.format == VolumeFormat.PCT:
                return percent2amplification(self.value, dbrange=-VolumeValues.DB_MIN)
            elif self.format == VolumeFormat.DB:
                return decibel2amplification(self.value)
        elif format == VolumeFormat.DB:
            if self.format == VolumeFormat.ALL:
                return self.value.db
            elif self.format == VolumeFormat.PCT:
                return amplification2decibel(percent2amplification(self.value, dbrange=-VolumeValues.DB_MIN))
            elif self.format == VolumeFormat.RAW:
                return amplification2decibel(self.value)
        else:
            raise ValueError(f"Invalid volume format: {format}")


class VolumeSteps:
    STEP_SIZE_RAW_DEFAULT = 0.05
    STEP_SIZE_PCT_DEFAULT = 5.0
    STEP_SIZE_DB_DEFAULT = 1.0
    
    DEFAULT_STEPS: list[int] = None
    
    @staticmethod
    def default():
        return VolumeSteps(steps=VolumeSteps.DEFAULT_STEPS, fixed=VolumeValue(VolumeFormat.PCT, VolumeSteps.STEP_SIZE_PCT_DEFAULT))

    @staticmethod
    def set_default_steps(steps: list[int]):
        VolumeSteps.DEFAULT_STEPS = steps

    def __init__(self, steps: list[float] = None, fixed: VolumeValue = None):
        self.__steps = steps
        self.__fixed = fixed
        
    @property
    def count(self) -> int:
        if self.__steps is not None:
            return len(self.__steps)
        elif self.__fixed is not None:
            return int(100.0 // self.__fixed.to_pct()) + 1
        else:
            return int(100.0 // VolumeSteps.STEP_SIZE_PCT_DEFAULT) + 1

    def get_index_at(self, value: "VolumeValue | VolumeValues") -> float:
        if isinstance(value, VolumeValues):
            value = VolumeValue(VolumeFormat.PCT, value.pct)
        elif not isinstance(value, VolumeValue):
            raise ValueError(f"Invalid value argument type: {type(value)}({value}). Expected VolumeValue or VolumeValues.")
        
        if self.__steps is not None and len(self.__steps) > 0:
            pct = value.to_pct()
            index = min(int(pct // (100 / len(self.__steps))), len(self.__steps) - 1)
            return index
        elif self.__fixed is not None:
            pct = value.to_pct()
            return int(pct // self.__fixed.to_pct())
        else:
            pct = value.to_pct()
            return self.get_index_at_pct(pct)
    
    def get_index_at_pct(self, pct: float) -> int:
        value = VolumeValue(VolumeFormat.PCT, pct)
        return get_index_at(value)

    def get_index_at_db(self, db: float) -> int:
        value = VolumeValue(VolumeFormat.DB, db)
        return get_index_at(value)

    def get_index_at_raw(self, raw: float) -> int:
        value = VolumeValue(VolumeFormat.RAW, raw)
        return get_index_at(value)

    def get_pct_at_index(self, index: int) -> float:
        if self.__steps is not None and len(self.__steps) > 0:
            if index < 0 or index >= len(self.__steps):
                error(f"Volume step index {index} is out of bounds (0-{len(self.__steps) - 1}).")
                return 0.0
            return self.__steps[index] * 100.0
        elif self.__fixed is not None:
            return min(index * self.__fixed.to_pct(), 100.0)
        else:
            return min(index * VolumeSteps.STEP_SIZE_PCT_DEFAULT, 100.0)
        
    def get_raw_at_index(self, index: int) -> float:
        pct = self.get_pct_at_index(index)
        return percent2amplification(pct, dbrange=-VolumeValues.DB_MIN)
    
    def get_db_at_index(self, index: int) -> float:
        raw = self.get_raw_at_index(index)
        return amplification2decibel(raw)
    
    def get_all_at_index(self, index: int) -> "VolumeValues":
        raw = self.get_raw_at_index(index)
        pct = self.get_pct_at_index(index)
        db = self.get_db_at_index(index)
        return VolumeValues(raw, pct, db)
    
    def get_pct_at(self, value: "VolumeValue | VolumeValues") -> float:
        index = self.get_index_at(value)
        return self.get_pct_at_index(index)
    
    def get_raw_at(self, value: "VolumeValue | VolumeValues") -> float:
        index = self.get_index_at(value)
        return self.get_raw_at_index(index)
    
    def get_db_at(self, value: "VolumeValue | VolumeValues") -> float:
        index = self.get_index_at(value)
        return self.get_db_at_index(index)
    
    def get_all_at(self, value: "VolumeValue | VolumeValues") -> "VolumeValues":
        index = self.get_index_at(value)
        raw = self.get_raw_at_index(index)
        pct = self.get_pct_at_index(index)
        db = self.get_db_at_index(index)
        return VolumeValues(raw, pct, db)
            

class VolumeValues:
    DB_RANGE = 60.0
    DB_MIN = -DB_RANGE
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
    
    @staticmethod
    def from_index(index: int, steps: VolumeSteps = None):
        if steps is None:
            steps = VolumeSteps.default()
        return steps.get_all_at_index(index)

    def __init__(self, raw: float = None, pct: float = None, db: float = None, steps: VolumeSteps = None, index: int = None):
        self.raw = raw
        self.pct = pct
        self.db = db
        self.steps = steps if steps is not None else VolumeSteps.default()
        self.__index = index
        
        if self.raw is None:
            self.__calc_raw()
        if self.pct is None:
            self.__calc_pct()
        if self.db is None:
            self.__calc_db()
            
    @property
    def index(self):
        if self.__index is None:
            self.__index = self.steps.get_index_at(self)
        return self.__index

    def __clamp(self):
        self.raw = max(VolumeValues.RAW_MIN, min(self.raw, VolumeValues.RAW_MAX))
        self.pct = max(VolumeValues.PCT_MIN, min(self.pct, VolumeValues.PCT_MAX))
        self.db = max(VolumeValues.DB_MIN, min(self.db, VolumeValues.DB_MAX))
        return self
    
    def __calc_raw(self):
        if self.pct is not None:
            self.raw = percent2amplification(self.pct, dbrange=-VolumeValues.DB_MIN)
            # self.raw = VolumeValues.RAW_MIN + (VolumeValues.RAW_MAX * (self.pct / 100.0))
        elif self.db is not None:
            elf.raw = decibel2amplification(self.db)
            # self.raw = VolumeValues.RAW_MIN + (VolumeValues.RAW_MAX * ((self.db - VolumeValues.DB_MIN) / (VolumeValues.DB_MAX - VolumeValues.DB_MIN)))
        else:
            self.raw = VolumeValues.RAW_MIN
            
    def __calc_pct(self):
        if self.raw is not None:
            # self.pct = amplification2percent(self.raw, dbrange=-VolumeValues.DB_MIN)
            self.pct = VolumeValues.PCT_MIN + (VolumeValues.PCT_MAX * self.raw)
        elif self.db is not None:
            # self.pct = amplification2percent(decibel2amplification(self.db), dbrange=-VolumeValues.DB_MIN)
            self.pct = VolumeValues.PCT_MIN + (VolumeValues.PCT_MAX * ((self.db - VolumeValues.DB_MIN) / (VolumeValues.DB_MAX - VolumeValues.DB_MIN)))
        else:
            self.pct = VolumeValues.PCT_MIN
            
    def __calc_db(self):
        if self.raw is not None:
            self.db = amplification2decibel(self.raw)
            # self.db = VolumeValues.DB_MIN + (VolumeValues.DB_MAX * self.raw)
        elif self.pct is not None:
            self.db = amplification2decibel(percent2amplification(self.pct, dbrange=-VolumeValues.DB_MIN))
            # self.db = VolumeValues.DB_MIN + (VolumeValues.DB_MAX * ((self.pct - VolumeValues.PCT_MIN) / (VolumeValues.PCT_MAX - VolumeValues.PCT_MIN)))
        else:
            self.db = VolumeValues.DB_MIN

    def set_raw(self, value: float):
        self.raw = value
        self.__calc_pct()
        self.__calc_db()
        # self.pct = VolumeValues.PCT_MIN + (VolumeValues.PCT_MAX * self.raw)
        # self.db = VolumeValues.DB_MAX + (VolumeValues.DB_MIN * self.raw)
        self.__clamp()
        return self
    
    def set_pct(self, value: float):
        self.pct = value
        self.__calc_raw()
        self.__calc_db()
        # self.raw = VolumeValues.RAW_MIN + (VolumeValues.RAW_MAX * (self.pct / 100.0))
        # self.db = VolumeValues.DB_MAX + (VolumeValues.DB_MIN * (self.pct / 100.0))
        self.__clamp()
        return self
        
    def set_db(self, value: float):
        self.db = value
        self.__calc_raw()
        self.__calc_pct()
        # self.raw = VolumeValues.RAW_MIN + (VolumeValues.RAW_MAX * ((self.db - VolumeValues.DB_MIN) / (VolumeValues.DB_MAX - VolumeValues.DB_MIN)))
        # self.pct = VolumeValues.PCT_MIN + (VolumeValues.PCT_MAX * ((self.db - VolumeValues.DB_MIN) / (VolumeValues.DB_MAX - VolumeValues.DB_MIN)))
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
    
    def __eq__(self, other):
        if isinstance(other, VolumeValues):
            eq_cnt = 0
            if self.raw == other.raw:
                eq_cnt += 1
            if self.pct == other.pct:
                eq_cnt += 1
            if self.db == other.db:
                eq_cnt += 1

            if eq_cnt == 0:
                return False
            elif eq_cnt == 3:
                return True
            else:
                error(f"VolumeValues comparison ambiguous: {self} vs {other}, only {eq_cnt} of 3 values match and all should match or none.")
            # TODO: what to return in ambiguous situation?
            return True
        elif isinstance(other, float):
            # TODO: is this wise?
            return self.raw == other or self.pct == other or self.db == other
        else:
            error(f"Invalid comparison type for VolumeValues: {type(other)}")
        return False

    def __str__(self):
        return f"VolumeValues(raw={self.raw}, pct={self.pct}, db={self.db})"
    
    def to_dict(self):
        return {
            "raw": self.raw,
            "pct": self.pct,
            "db": self.db
        }

VolumeValues.EMPTY = VolumeValues(0.0, 0.0, VolumeValues.DB_MIN)


class TyefiState(Enum):
    INIT = 0
    RUNNING = 1
    PAUSED = 2
    STOPPED = 2
    DISPOSING = 3
    DISPOSED = 4


class TyefiEvents(Enum):
    ACK = "ack"
    PING = "ping"
    PONG = "pong"
    SETTINGS_CHANGED = "settings_changed"
    SETTINGS_SAVED = "settings_saved"
    VOLUME_CHANGED = "volume_changed"
    MUTE_CHANGED = "mute_toggled"
    DSP_CONFIGURED = "dsp_configured"
    DSP_ERROR = "dsp_error"
    DSP_PARAM_CHANGED = "dsp_param_changed"
    DSP_PROFILE_SAVED = "dsp_profile_saved"
    UI_STARTED = "ui_started"
    UI_STOPPED = "ui_stopped"
    UI_ERROR = "ui_error"
    UI_EXIT = "ui_exit"
    UI_SCENE_CHANGED = "ui_scene_changed"
    UI_INVOKE = "ui_invoke"
    RESET_PRESSED = "reset_pressed"
    POWER_PRESSED = "power_pressed"
    LOG_WRITTEN = "log_written"
    

class TyefiEventClient(Enum):
    SERVICE = "service"
    UI = "ui"
    CONTROLLER = "controller"
    

class TyefiEventSubscription:
    def __init__(self, event: IEvent, event_type: TyefiEvents, target_client: TyefiEventClient):
        self.event = event
        self.event_type = event_type
        self.target_client = target_client


class TyefiEventManager:
    __NEXT_EVENT_ID = 0

    @staticmethod
    def get_next_event_id() -> int:
        """Get the next event ID."""
        next_id = TyefiEventManager.__NEXT_EVENT_ID
        TyefiEventManager.__NEXT_EVENT_ID += 1
        return next_id

    @staticmethod
    def instance() -> "TyefiEventManager":
        """Get the singleton instance of TyefiEventManager."""
        if not hasattr(TyefiEventManager, "_instance"):
            ex = RuntimeError("TyefiEventManager has not been initialized. Call TyefiEventManager.init() first.")
            error(ex)
            raise ex
        return TyefiEventManager._instance
    
    def __init__(self, source_client: TyefiEventClient, log_level: LogSeverities = DEF_LOG_LEVEL):
        if hasattr(TyefiEventManager, "_instance"):
            raise Exception("TyefiEventManager is a singleton and cannot be instantiated multiple times.")

        TyefiEventManager._instance = self
        self.__log = LogWriter(self, "TyefiEventManager", min_sev=log_level)
        self.__source_client = source_client
        self.__event_queue = Queue()
        self.__queue_size = 0
        self.__subscriptions: dict[Any, TyefiEventSubscription] = {}
    
    @property
    def log(self):
        return self.__log
    
    @property
    def queue_size(self) -> int:
        return self.__queue_size

    @property
    def source_client(self) -> TyefiEventClient:
        """Get the source client of the event manager."""
        return self.__source_client

    def handle_event(self, message: "TyefiEventArgs"):
        """Handle an incoming IPC message."""
        if message.event_type == TyefiEvents.ACK:
            self.__log.info(f"Received ACK for message: {message.id}")
        else:
            if message.source_client == TyefiEventClient.SERVICE:
                self.__log.info(f"Received IPC message: {message.event_type.name}")
                
            self.__event_queue.put(message)
            self.__queue_size += 1

    def get_next_event(self) -> "TyefiEventArgs | None":
        if self.__queue_size > 0:
            event = self.__event_queue.get_nowait()

            if event is not None:
                self.__queue_size -= 1
                
                if not isinstance(event, TyefiEventArgs):
                    self.__log.warn(f"Invalid event type: {type(event)}")
                
                return event
        return None
    
    def __handle_subscription_event(self, eargs: EventArgs):
        sub = self.__subscriptions.get(eargs.event_id, None)
        if sub is not None:
            try:
                tyefi_event = TyefiEventArgs(
                    sub.target_client,
                    sub.event_type,
                    *eargs.args,
                    sender=eargs.source,
                    **eargs.kwargs
                )
                self.handle_event(tyefi_event)
            except Exception as ex:
                self.__log.error(f"Error handling subscribed event: {ex}")

    def subscribe(self, event: IEvent, event_type: TyefiEvents, target_client: TyefiEventClient):
        """Subscribe to IPC events for a specific target client and event types."""
        self.__subscriptions[event.event_id] = TyefiEventSubscription(event, event_type, target_client)
        event.subscribe(self, self.__handle_subscription_event)
    
    
class TyefiEventArgs(EventArgs):
    @staticmethod
    def ack(message: "TyefiEventArgs"):
        return TyefiEventArgs(message.source_client, TyefiEvents.ACK, response_id=message.id)

    def __init__(self, target: TyefiEventClient, event_type: TyefiEvents, *args, sender: Any=None, response_id: int=None, **kwargs):
        if TyefiEventManager.instance() is None:
            ex = RuntimeError("TyefiEventManager has not been initialized. Call TyefiEventManager.init() first.")
            error(ex)
            raise ex
        
        super().__init__(event_type, *args, source=sender, **kwargs)
        
        self.id = TyefiEventManager.get_next_event_id()
        self.source_client = TyefiEventManager.instance().source_client
        self.target_client = target
        self.event_type = event_type
        self.sender = sender
        self.response_id = response_id
        
    @property
    def is_ipc_event(self):
        return self.source_client != self.target_client
    
    @property
    def is_local_event(self):
        return self.source_client == self.target_client
        
    def __str__(self):
        return f"TyefiEventArgs(source={self.source_client.name}, target={self.target_client.name}, event_type={self.event_type}, timestamp={self.timestamp}, sender={self.sender}, args={self.args}, kwargs={self.kwargs})"


class TyefiSetting:
    def __init__(self, settings: "TyefiSettings", name, getter, setter, readonly=None):
        self.__settings = settings
        self.__name = name
        self.__getter = getter
        self.__setter = setter
        self.__readonly = readonly if readonly is not None else setter is None

    @property
    def name(self):
        return self.__name

    @property
    def value(self):
        return self.__getter()

    @value.setter
    def value(self, val):
        if self.__readonly:
            raise Exception(f"TyefiSetting: setting '{self.__name}' is read-only")
        self.__setter(val)

    @property
    def settings(self):
        return self.__settings


# TODO: if we're not going to bring back the tyefi service, let's get rid of these old settings
class TyefiSettings:
    @staticmethod
    def load(cls, auto_save=False, event_mgr: TyefiEventManager = None) -> "TyefiSettings":
        file_path = path(file_path)

        if file_path.exists:
            with open(file_path.absolute, "r") as f:
                data = json.load(f)
                settings = cls(file_path, data=data, auto_save=auto_save, event_mgr=event_mgr)
                return settings
        else:
            return cls(auto_save=auto_save, event_mgr=event_mgr)

    def __init__(self, file_path: PathNode, client: TyefiEventClient, data=None, auto_save=False, event_mgr: TyefiEventManager = None):
        self.__file_path = file_path
        self.__client = client
        self.__settings: dict[str, Any] = {}
        self.__auto_save = auto_save
        self.__events = event_mgr
        self.__on_setting_changed: Event = Event("on_setting_changed")

        self.__settings = self._init_settings()

        if data:
            self.__settings.update(data)

    @property
    def on_setting_changed(self) -> Event:
        return self.__on_setting_changed

    def _init_settings(self) -> dict:
        raise NotImplementedError("TyefiSettings subclasses must implement _init_settings")

    def has_setting(self, key: str) -> bool:
        return key in self.__settings

    def get_setting(self, key: str, readonly=False) -> TyefiSetting | None:
        if self.has_setting(key):
            getter = lambda: self.__settings[key]
            setter = lambda val: self.set_value(key, val)
            return TyefiSetting(self, key, getter, setter, readonly=readonly)
        return None

    def get_value(self, key: str) -> Any:
        if self.has_setting(key):
            return self.__settings[key]
        return None

    def set_value(self, key: str, value: Any):
        if not self.has_setting(key):
            error(f"TyefiSettings: attempted to set unknown setting '{key}'")
            return

        old_value = self.get_value(key)

        if old_value == value:
            return

        self.__settings[key] = value

        if self.__events is not None:
            self.__events.handle_event(
                TyefiEventArgs(self.__client, TyefiEvents.SETTINGS_CHANGED, sender=self, setting=key,
                                old_value=old_value, new_value=value))

        self.on_setting_changed.emit(source=self, setting=key, old_value=old_value, new_value=value)

        if self.__auto_save:
            self.save()

    def save(self):
        self.__file_path.write_text(json.dumps(self.__settings, indent=4))

        if self.__events is not None:
            self.__events.handle_event(TyefiEventArgs(self.__client, TyefiEvents.SETTINGS_SAVED, sender=self))



