# import threading
# import os

# from beget.core.fs import *
# from beget.core.log import *
# from tyefi.utils.linq import *
from ty3.core.fs import *


TYEFI_ROOT = path(os.environ["TYEFI_ROOT"])
TYEFI_VENV = TYEFI_ROOT[".venv"]
TYEFI_PY = TYEFI_VENV["bin/python3"]
DSPTOOLKIT = TYEFI_VENV["bin/dsptoolkit"]
# DSPTOOLKIT = path("/home/tye/src/tyefi/lib/hifiberry-dsp/bin/dsptoolkit")

CURRENT_UI_FILE = path(f"{os.environ['HOME']}/.tyefi_ui")

# MAIN_THREAD_ID = threading.main_thread().ident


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
