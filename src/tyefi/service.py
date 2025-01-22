from math import nan
import stat
import time

from tyefi.__init__ import *

import asyncio as aio
import alsaaudio
from beget.pi.io import IOPin, IOPull, IOSwitch, RotaryEncoder, IOButton, gpio_dispose
from beget.pi.px import PxStrip, PxColor
from beget.pi.hw import HwInfo
import subprocess
from dotenv import Dotenv

# import Xlib
# import Xlib.protocol
# import Xlib.xobject
# from Xlib import X, display
# from Xlib.protocol.request import *

from tyefi.audio.alsa import ALSA_PCM, ALSA, ALSA_Volcap
from tyefi.audio.mpd import MPD
from tyefi.audio.moode import Moode
from tyefi.video.ocv import VideoCamera
# from tyefi.video.picam import VideoCamera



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
    CAMERA = "camera"
    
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
    def find_ui(value):
        if not value:
            return None
        if isinstance(value, TyefiUI):
            return value
        if isinstance(value, str):
            for ui in TyefiUI:
                if ui.value == value:
                    return ui
        if isinstance(value, int):
            if 0 <= value < len(TyefiUI):
                return TyefiUI[value].value
        return None
    
    @staticmethod
    def get_ui_str(value):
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
    STOPPED = 2
    DISPOSING = 3
    DISPOSED = 4
    

class TyefiEnv(Dotenv):
    def __init__(self):
        super().__init__(f"{TYEFI_ROOT.absolute}/.env")
        
        for key in self:
            if not key in os.environ:
                verbose("adding venv var: {key}={self[key]} to os.environ")
                os.environ[key] = self[key]

    def has_key(self, key: str):
        return key in self.keys()
    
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
        try:
            self.__hw = HwInfo()
            self.__moode: Moode = None
            self.__loop = aio.get_event_loop()
            self.__task_queue = aio.Queue()
            self.__state = TyefiState.INIT
            self.__ui_proc = None
            self.__backup_cam: VideoCamera = None
            self.env = TyefiEnv()
            self.__alsa: ALSA = None
            self.__mpd: MPD = None
            if self.env.get_bool("VOLUME_ROT_ENABLED"):
                self.volume_rot = RotaryEncoder(
                    self.env.get_int("GPIO_VOLUME_A"),
                    self.env.get_int("GPIO_VOLUME_B"),
                    self.env.get_int("GPIO_MUTE_SW"),
                    rot_bounce_time=0,
                    sw_active_state=False,
                    sw_bounce_time=.05
                )
                self.volume_rot.sw.pressed.on(self.__on_mute_pressed)
                self.volume_rot.rotate.on(self.__on_volume_changed)
                try:
                    self.__px_strip = PxStrip(piolib_gpio=self.env.get_int("GPIO_VOLUME_LIGHTS"), 
                                              led_count=self.env.get_int("PX_LED_COUNT"), auto_update=False)
                    # self.__px_strip.set_all(PxColor(200, 0, 0))
                    self.__px_strip.clear()
                except Exception as ex:
                    error(f"failed to initialize pixel strip: {ex}", ex)
            else:
                self.volume_rot = None
            
            self.__cam_btn = IOButton(self.env.get_int("GPIO_CAM_BTN"))
            self.__cam_btn.pressed.on(self.__toggle_camera)
            
            self.__cam_sw = IOSwitch(self.env.get_int("GPIO_CAM_SW"))
            self.__cam_sw.activated.on(self.__show_camera)
            self.__cam_sw.deactivated.on(self.__hide_camera)
            
            self.__ui_btn = IOButton(self.env.get_int("GPIO_UI_BTN"))
            self.__ui_btn.pressed.on(self.__on_ui_btn_pressed)
            
            self.__pwr_btn = IOButton(self.env.get_int("GPIO_PWR_BTN"))
            self.__pwr_btn.pressed.on(self.__on_pwr_btn_pressed)
            
            self.__alsa_card = None
            self.__volume_mixer = None
            self.__vol_task = None
            self.__camera_task = None
        except Exception as ex:
            error("failed to initialize tyefi", ex)
        
    
    async def __startup(self):
        print("tyefi: starting up")
        self.__hw.update_all()
        await self.__init_mpd()
        self.__moode = Moode(self.__mpd)
        if self.__moode.is_muted:
            self.__mpd.set_mute(True)
        self.__update_volume_lights()
        await self.__init_video()
        
    async def __init_mpd(self):
        self.__mpd = MPD()
        if not await self.__mpd.connect():
            error("failed to connect to MPD")
        log(f"MPD volume: {await self.__mpd.get_volume()}")
        await self.__mpd.get_stats()
        
    async def __init_video(self):
        self.__backup_cam = VideoCamera(name="backup_cam")
        # if not self.__backup_cam.open():
        #     error("failed to open backup camera")
        # else:
        #     log("backup camera opened")
            
    def __init_alsa(self):
        self.__alsa = ALSA()
        
        self.__alsa_card = self.__alsa.get_card(name=self.env.get_str("ALSA_CARD_NAME"), index=self.env.get_int("ALSA_CARD_INDEX", -1))
        if self.__alsa_card:
            log(f"opened sound card {self.__alsa_card.name}")
            self.__volume_mixer = self.__alsa_card.get_mixer(name=self.env.get_str("ALSA_VOLUME_MIXER_NAME"), volcap=ALSA_Volcap.VOLUME)
            if self.__volume_mixer:
                log(f"opened volume mixer {self.__volume_mixer.name}. current volume: {self.__volume_mixer.volume}")
            else:
                error(f"failed to open volume mixer {self.env.get_str('ALSA_VOLUME_MIXER_NAME')}")
        else:
            error(f"failed to open sound card {self.env.get_str('ALSA_CARD_NAME')}")
    
    async def run(self):
        await self.__startup()
        
        self.__state = TyefiState.RUNNING
        print("running")

        if self.env.has_key("AUTOSTART"):
            if TyefiUI.is_valid(self.env.get_str("AUTOSTART")):
                ui = TyefiUI.get_ui_str(self.env.get_str("AUTOSTART"))
                log(f"autostarting {ui}")
                self.switch_ui(ui)
            else:
                log(f"autostart loading last ui: {self.current_ui}")
                self.switch_ui(self.current_ui)
        else:
            log(f"autostart disabled, not loading any ui")
            
        while self.__state.value < TyefiState.STOPPED.value:
            try:
                if not self.__task_queue.empty():
                    task = await self.__task_queue.get_nowait()
                    log(f"executing async task {task}")
                    try:
                        await task()
                    except Exception as ex:
                        error(f"error executing task: {task}", ex)
                    finally:
                        self.__task_queue.task_done()
                        
                self.__hw.update()
                
                if self.__hw.temp.value > 70:
                    error(f"temperature is {self.__hw.temp.value}")
                elif self.__hw.temp.value > 60:
                    warn(f"temperature is {self.__hw.temp.value}")
                elif time.time() - self.__hw.last_update >= 5:
                    verbose(self.__hw.print_critical())

                self.__px_strip.update()

                await aio.sleep(.01)
            except aio.CancelledError or aio.exceptions.CancelledError:
                break
            except Exception as ex:
                error(f"failure in main loop: {ex}", ex)
                
        log("exiting main loop and shutting down")

        await self.__dispose()
        
    def stop(self):
        self.__state = TyefiState.STOPPED
        
    def __show_camera(self):
        if self.__camera_task != None or self.__backup_cam.is_streaming:
            error("camera task is already running")
            return False
        # self.__backup_cam.begin_stream()
        self.__camera_task = aio.ensure_future(self.__backup_cam.begin_stream(), loop=self.__loop)
        return True
    
    def __hide_camera(self):
        if self.__camera_task != None or self.__backup_cam.is_streaming:
            self.__backup_cam.end_stream()
            self.__camera_task = None
            return True
        return False
        
    def __toggle_camera(self):
        if self.__backup_cam.is_streaming:
            return self.__hide_camera()
        else:
            return self.__show_camera()

    async def __toggle_mute(self):
        if self.__moode:
            is_muted = self.__moode.toggle_mute()
        if self.__mpd:
            await self.__mpd.set_mute(is_muted)
        self.__mute_task = None

    def __on_mute_pressed(self):
        self.__mute_task = aio.ensure_future(self.__toggle_mute(), loop=self.__loop)
            
    def __on_pwr_btn_pressed(self):
        log("power button pressed, beginning shutdown process...")
        subprocess.Popen([f"{TYEFI_ROOT.absolute}/bin/shutdown.sh"])
        self.stop()
    
    def __on_ui_btn_pressed(self):
        # self.__toggle_camera()
        self.switch_ui()
        
    def __on_volume_changed(self, **kwargs):
        try:
            if self.__vol_task != None and not self.__vol_task.done():
                warn("voltask is still running, ignoring volume_changed")
                return
            else:
                # self.__loop.call_soon_threadsafe(aio.create_task, )
                # self.__task_queue.put_nowait(aio.ensure_future(self.__change_volume(kwargs.get("dir")), loop=self.__loop))
                self.__vol_task = aio.ensure_future(self.__change_volume(kwargs.get("dir")), loop=self.__loop)
                # self.__vol_task = asyncio.create_task(self.__change_volume(kwargs.get("dir")))
        except Exception as ex:
            error(f"failed to set volume: {ex}", ex)
            self.__vol_task = None
    
    async def __change_volume(self, dir):
        try:
            if self.current_ui == TyefiUI.MOODE:
                if dir > 0:
                    step = self.__moode.volume_step
                elif dir < 0:
                    step = -self.__moode.volume_step
                else:
                    warn("volume change direction is zero")
                    step = 0
                    
                if self.__moode.is_muted:
                    self.__moode.set_muted(False)
                if self.__mpd.is_muted:
                    await self.__mpd.set_mute(False)
                    
                current_volume = self.__moode.update_volume(step)
                await self.__mpd.set_volume(current_volume)
                log(f"volume changed by: {step} to {current_volume}")
            elif self.current_ui == TyefiUI.CARPLAY:
                # TODO: 
                pass 
            elif self.current_ui == TyefiUI.CAMERA:
                # TODO: 
                pass 
            
            self.__update_volume_lights()
        except Exception as ex:
            error(f"failed to set volume: {ex}", ex)
        finally:
            self.__vol_task = None
    
    def __update_volume_lights(self):
        # if self.current_ui == TyefiUI.MOODE:
        current_volume = self.__moode.get_volume()
        pct = current_volume / 100.0
        lvl = int(200.0 * pct)
        
        # self.__px_strip.set_all(PxColor(lvl, lvl, lvl, lvl))
        
        npx = int(self.__px_strip.led_count * pct) + 1
        
        for i in range(0, self.__px_strip.led_count):
            if i > npx:
                self.__px_strip.set_pixel(i, PxColor(0, 0, 0))
            elif i < 4:
            # elif i < (self.__px_strip.led_count / 2):
                self.__px_strip.set_pixel(i, PxColor(0, lvl, 0))
            elif i < 6:
            # elif i < ((self.__px_strip.led_count / 2) + (self.__px_strip.led_count / 4)):
                self.__px_strip.set_pixel(i, PxColor(lvl, lvl, 0))
            else:
                self.__px_strip.set_pixel(i, PxColor(lvl, 0, 0))
        
        # self.__px_strip.update()
        # self.__px_strip.set_range(0, npx, (PxColor(0, 200, 0), PxColor(200, 0, 0)))
    
    @property
    def current_ui(self):
        if CURRENT_UI_FILE.exists:
            return TyefiUI.find_ui(CURRENT_UI_FILE.read_all().strip('\n'))
        else:
            return None

    def switch_ui(self, ui: TyefiUI | str | None=None):
        try:
            ui = TyefiUI.find_ui(ui)
            
            if self.__ui_proc:
                log("terminating current ui switch process")
                self.__ui_proc.terminate()
                self.__ui_proc = None
            
            if TyefiUI.is_valid(ui):
                log(f"switching ui from {self.current_ui} to {ui}")
                self.__ui_proc = subprocess.Popen([f"{TYEFI_ROOT.absolute}/bin/switch_ui.sh", ui.value])
            else:
                ui = TyefiUI.MOODE if self.current_ui == TyefiUI.CARPLAY else TyefiUI.CARPLAY
                log(f"switching ui from {self.current_ui} to {TyefiUI.CARPLAY if self.current_ui == TyefiUI.MOODE else TyefiUI.MOODE}")
                self.__ui_proc = subprocess.Popen([f"{TYEFI_ROOT.absolute}/bin/switch_ui.sh", ui.value])
        except Exception as ex:
            error(f"failed to switch ui: {ex}", ex)
    
    async def __dispose(self):
        self.__state = TyefiState.DISPOSING
        print("tyefi is disposing resources and exiting")
        if self.__loop:
            self.__loop.stop()
        gpio_dispose()
        if self.__alsa:
            self.__alsa.dispose()
        if self.__mpd:
            self.__mpd.dispose()
        if self.__backup_cam:
            self.__backup_cam.dispose()
            
        await aio.sleep(.2)
        
        tasks = aio.all_tasks(self.__loop)
        for task in tasks:
            task.cancel()
  
        self.__state = TyefiState.DISPOSED



async def main():
    try:
        tyefi = Tyefi()
        await tyefi.run()
    except aio.CancelledError or aio.exceptions.CancelledError:
        log("tyefi cancelled")
    except Exception as ex:
        error("unhandled exception in main", ex)

# def main():
#     try:
#         tyefi = Tyefi()
#         aio.run(tyefi.run())
#     except aio.CancelledError or aio.exceptions.CancelledError:
#         log("tyefi cancelled")
#     except Exception as ex:
#         error("unhandled exception in main", ex)

if __name__ == "__main__":
    aio.run(main())