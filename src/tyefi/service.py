from math import nan
import stat
import Xlib.protocol
import Xlib.xobject
from tyefi.__init__ import *

import asyncio as aio
import alsaaudio
from beget.pi.io import IOPin, IOPull, RotaryEncoder, gpio_dispose
import subprocess
import Xlib
from Xlib import X, display
from Xlib.protocol.request import *
from dotenv import Dotenv


from tyefi.audio import ALSA_PCM, ALSA, ALSA_Volcap

UI_MOODE = "moode"
UI_CARPLAY = "carplay"

TYEFI_ROOT = path(os.environ["TYEFI_ROOT"])
CURRENT_UI_FILE = path(f"{os.environ['HOME']}/.tyefi_ui")

def list_cards():
    print("Available sound cards:")
    for i in alsaaudio.card_indexes():
        (name, longname) = alsaaudio.card_name(i)
        print("  %d: %s (%s)" % (i, name, longname))

def list_mixers(kwargs):
    print("Available mixer controls:")
    for m in alsaaudio.mixers(**kwargs):
        print("  '%s'" % m)
        
def list_pcms(kwargs):
    print("Available PCM's:")
    for m in alsaaudio.pcms(**kwargs):
        print("  '%s'" % m)
        

class TyefiUI(Enum):
    MOODE = "moode"
    CARPLAY = "carplay"
    
    @staticmethod
    def is_valid(value):
        if not value:
            return False
        if isinstance(value, TyefiUI):
            return True
        if isinstance(value, str):
            return value in [ui.value for ui in TyefiUI]
        if isinstance(value, int):
            return 0 <= value < len(TyefiUI)
        return False
    
    @staticmethod
    def index_of(value):
        if not TyefiUI.is_valid(value):
            return -1
        return [ui.value for ui in TyefiUI].index(value)
    
    @staticmethod
    def next_ui(value):
        if not TyefiUI.is_valid(value):
            return None
        return TyefiUI((TyefiUI.index_of(value) + 1) % len(TyefiUI))
    
    @staticmethod
    def prev_ui(value):
        if not TyefiUI.is_valid(value):
            return None
        return TyefiUI((TyefiUI.index_of(value) - 1) % len(TyefiUI))
    
    @staticmethod
    def from_index(index):
        if 0 <= index < len(TyefiUI):
            return TyefiUI(index)
        return None
    
    @staticmethod
    def get_ui(value):
        if TyefiUI.is_valid(value):
            if isinstance(value, TyefiUI):
                return value.value
            if isinstance(value, str):
                return value
            if isinstance(value, int):
                # TODO: is this the proper way to get an enum member by index?
                return TyefiUI[value].value
        return None


class TyefiState(Enum):
    INIT = 0
    RUNNING = 1
    PAUSED = 2
    DISPOSING = 3
    DISPOSED = 4
    

class TyefiEnv(Dotenv):
    def __init__(self):
        super().__init__(f"{TYEFI_ROOT.absolute}/.env")
    
    def get_str(self, key: str, default: str = None):
        return self.get(key, default)
    
    def get_int(self, key: str, default: int = -1):
        try:
            return int(self.get(key))
        except Exception:
            return default
    
    def get_bool(self, key: str, default: bool = None):
        try:
            val = self.get(key)
            if val.lower() in ["true", "yes", "on", "1", "y"]:
                return True
            elif val.lower() in ["false", "no", "off", "0", "n"]:
                return False
            else:
                return default
        except Exception:
            return default
        
    def get_float(self, key: str, default: float = nan):
        try:
            return float(self.get(key))
        except Exception:
            return default
        
    def get_file(self, key: str, default: PathType = None):
        try:
            val = self.get(key)
            if val:
                return path(val)
            return path(default)
        except Exception:
            return path(default)


class Tyefi:
    def __init__(self):
        # self.display = display.Display(":0")
        # win = Xlib.protocol.request.CreateWindow(self.display.display)
        self.__state = TyefiState.INIT
        self.__ui_proc = None
        self.env = TyefiEnv()
        self.__alsa = ALSA()
        if self.env.get_bool("VOLUME_ROT_ENABLED"):
            self.volume_rot = RotaryEncoder(
                self.env.get_int("GPIO_VOLUME_A"),
                self.env.get_int("GPIO_VOLUME_B"),
                self.env.get_int("GPIO_VOLUME_SW"),
                rot_bounce_time=0,
                sw_active_state=False,
                sw_bounce_time=.05
            )
            self.volume_rot.sw.pressed.on(self.__on_ui_btn_value_changed)
            self.volume_rot.rotate.on(self.__on_volume_changed)
        else:
            self.volume_rot = None
        
        self.__alsa_card = self.__alsa.get_card(name=self.env.get_str("ALSA_CARD_NAME"), index=self.env.get_int("ALSA_CARD_INDEX", -1))
        if self.__alsa_card:
            log(f"opened sound card {self.__alsa_card.name}")
            self.__volume_mixer = self.__alsa_card.get_mixer(self.env.get_str("ALSA_MIXER_NAME"), ALSA_Volcap.VOLUME)
            if self.__volume_mixer:
                log(f"opened volume mixer {self.__volume_mixer.name}")
            else:
                error(f"failed to open volume mixer {self.env.get_str('ALSA_MIXER_NAME')}")
        else:
            error(f"failed to open sound card {self.env.get_str('ALSA_CARD_NAME')}")
    async def run(self):
        self.__state = TyefiState.RUNNING
        print("running")

        if TyefiUI.is_valid(self.env.get_str("AUTOSTART")):
            ui = TyefiUI.get_ui(self.env.get_str("AUTOSTART"))
            log(f"autostarting {ui}")
            self.switch_ui(ui)
        else:
            log("autostart disabled")

        while self.__state.value < TyefiState.DISPOSING.value:
            try:
                await aio.sleep(1)
            except aio.CancelledError:
                break
            except Exception as ex:
                error(f"failure in main loop: {ex}", ex)
                
        log("exiting main loop and shutting down")
            
        self.__state = TyefiState.DISPOSING
        
        await self.__dispose()
        
    def __on_ui_btn_value_changed(self):
        self.switch_ui()
        
    def __on_volume_changed(self, **kwargs):
        try:
            value = kwargs.get("dir")
            log(f"volume changed by: {value}")
            # self.__volume_mixer.set_volume(value)
        except Exception as ex:
            error(f"failed to set volume: {ex}", ex)
    
    @property
    def current_ui(self):
        return CURRENT_UI_FILE.read_all().strip('\n')

    def switch_ui(self, ui=None):
        try:
            if self.__ui_proc:
                log("terminating current ui switch process")
                self.__ui_proc.terminate()
                
            if TyefiUI.is_valid(ui):
                log(f"switching ui from {self.current_ui} to {ui}")
                self.__ui_proc = subprocess.Popen([f"{TYEFI_ROOT.absolute}/bin/switch_ui.sh", ui])
            else:
                ui = UI_MOODE if self.current_ui == UI_CARPLAY else UI_CARPLAY
                log(f"switching ui from {self.current_ui} to {UI_CARPLAY if self.current_ui == UI_MOODE else UI_MOODE}")
                self.__ui_proc = subprocess.Popen([f"{TYEFI_ROOT.absolute}/bin/switch_ui.sh", ui])
        except Exception as ex:
            error(f"failed to switch ui: {ex}", ex)
    
    async def __dispose(self):
        print("tyefi is disposing resources and exiting")
        gpio_dispose()
        self.__alsa.dispose()
        self.__state = TyefiState.DISPOSED



async def main():
    tyefi = Tyefi()
    await tyefi.run()
    

if __name__ == "__main__":
    aio.run(main())