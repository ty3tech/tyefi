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
from queue import Queue
from time import monotonic
import math


TYEFI_ROOT = path(os.environ["TYEFI_ROOT"])
TYEFI_VENV = TYEFI_ROOT[".venv"]
TYEFI_PY = TYEFI_VENV["bin/python3"]
DSPTOOLKIT = TYEFI_VENV["bin/dsptoolkit"]
TYEFI_DSP_SCHEMA_FILE = TYEFI_ROOT["dsp/projects/output/tyefi.xml"]
# DSPTOOLKIT = path("/home/tye/src/tyefi/lib/hifiberry-dsp/bin/dsptoolkit")

CURRENT_UI_FILE = path(f"{os.environ['HOME']}/.tyefi_ui")

# MAIN_THREAD_ID = threading.main_thread().ident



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

def amplification2percent(amplification, dbrange=60):

    if amplification <= 0:
        return 0

    if amplification >= 1:
        return 100

    (a, b) = log_coefficients(dbrange)
    return round((math.log(amplification / a) / b) * 100)
#### TAKEN FROM HIFIBERRY-DSP/volume.py ####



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

VolumeValues.EMPTY = VolumeValues(0.0, 0.0, VolumeValues.DB_MIN)


class TyefiState(Enum):
    INIT = 0
    RUNNING = 1
    PAUSED = 2
    STOPPED = 2
    DISPOSING = 3
    DISPOSED = 4


class TyefiEvents(Enum):
    VOLUME_CHANGED = "volume_changed"
    MUTE_CHANGED = "mute_toggled"
    DSP_CONFIGURED = "dsp_configured"
    DSP_ERROR = "dsp_error"
    UI_STARTED = "ui_started"
    UI_STOPPED = "ui_stopped"
    UI_ERROR = "ui_error"
    UI_SCENE_CHANGED = "ui_scene_changed"
    

class TyefiEventClient(Enum):
    SERVICE = 0,
    UI = 1,
    CONTROLLER = 2,

    
class TyefiEventArgs(EventArgs):
    def __init__(self, source: TyefiEventClient, target: TyefiEventClient, event_id: TyefiEvents, **kwargs):
        super().__init__(**kwargs)
        self.source = source
        self.target = target
        self.event_id = event_id
        self.timestamp = monotonic()
        
    def __str__(self):
        return f"TyefiEventArgs(event_id={self.event_id}, timestamp={self.timestamp}, kwargs={self.items()})"

    
class TyefiEventManager:
    @classmethod
    @property
    def instance(cls) -> "TyefiEventManager":
        """Get the singleton instance of TyefiEventManager."""
        if not hasattr(TyefiEventManager, "_instance"):
            TyefiEventManager._instance = TyefiEventManager()
        return TyefiEventManager._instance
    
    def __init__(self):
        if hasattr(TyefiEventManager, "_instance"):
            raise Exception("TyefiEventManager is a singleton and cannot be instantiated multiple times.")
        
        self.__event_queues = dict[TyefiEventClient, Queue]()
        self.__queue_sizes = dict[TyefiEventClient, int]()
        
        self.__event_queues[TyefiEventClient.SERVICE] = Queue()
        self.__queue_sizes[TyefiEventClient.SERVICE] = 0
        self.__event_queues[TyefiEventClient.UI] = Queue()
        self.__queue_sizes[TyefiEventClient.UI] = 0
        self.__event_queues[TyefiEventClient.CONTROLLER] = Queue()
        self.__queue_sizes[TyefiEventClient.CONTROLLER] = 0
        
    def handle_event(self, source: TyefiEventClient, target: TyefiEventClient | list[TyefiEventClient], event_id: TyefiEvents, **kwargs):
        """Handle an event by emitting it to the event manager."""
        if source in self.__event_queues:
            if isinstance(target, list):
                for t in target:
                    if t in self.__event_queues:
                        # Emit to each target in the list
                        self.__event_queues[t].put(TyefiEventArgs(source, t, event_id, **kwargs))
                        self.__queue_sizes[t] += 1
                    else:
                        error(f"Invalid target for event: {t}")
                        return
            else:
                if target in self.__event_queues:
                    self.__event_queues[target].put(TyefiEventArgs(source, target, event_id, **kwargs))
                    self.__queue_sizes[target] += 1
                else:
                    error(f"Invalid target for event: {target}")
                    return
        else:
            error(f"Invalid source for event: {source}")
            return

    
    def get_next_event(self, client: TyefiEventClient) -> TyefiEventArgs | None:
        """Get the next event for the specified client, or None if no events are available."""
        if client in self.__event_queues:
            try:
                if self.__queue_sizes[client] > 0:
                    event = self.__event_queues[client].get_nowait()
                    
                    if event is not None:
                        self.__queue_sizes[client] -= 1
                        return event
            except Exception as ex:
                error(f"No events available for client: {client}", ex)
        else:
            error(f"No event queue found for client: {client}")
        
        return None