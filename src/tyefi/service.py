from math import nan
import stat
import time
import math

from beget.pi.px import PxAnim, PxAnimStep
from six import reraise
from tyefi.__init__ import *

import asyncio as aio
import threading
import alsaaudio
from beget.pi.io import IOPin, IOPull, IOSwitch, RotaryEncoder, IOButton, gpio_dispose
from beget.pi.px import PxStrip, PxColor
from beget.pi.hw import HwInfo
from beget.core.events import Event
from beget.core.types import IDisposable, IAsyncDisposable
from beget.core.config import Envars
from beget.core.log import on_log_write_event
import subprocess
from dotenv import Dotenv
from tyefi.audio import AudioDevice
from tyefi.clients import UIClient
from tyefi.clients.carplay import CarplayClient
from tyefi.clients.camera import CameraClient
from tyefi.ui.__init__ import TyefiUI
from tyefi.ui.main_screen import MainScreen
# import Xlib
# import Xlib.protocol
# import Xlib.xobject
# from Xlib import X, display
# from Xlib.protocol.request import *

from tyefi.audio.alsa import ALSA_PCM, ALSA, ALSA_Volcap
from tyefi.audio.mpd import MPD
from tyefi.audio.hifiberry import HifiberryDsp
from tyefi.clients.moode import MoodeClient
from tyefi.video.ocv import Cv2Camera
from tyefi.video.x11 import X11_Manager
# from tyefi.video.picam import VideoCamera

MAX_COLOR = 254

vol_color_table = [
    PxColor(0, MAX_COLOR, 0),
    PxColor(MAX_COLOR / 4, MAX_COLOR, 0),
    PxColor(MAX_COLOR / 3, MAX_COLOR, 0),
    PxColor(MAX_COLOR / 2, MAX_COLOR, 0),
    PxColor(MAX_COLOR, MAX_COLOR, 0),
    PxColor(MAX_COLOR, MAX_COLOR / 2, 0),
    PxColor(MAX_COLOR, MAX_COLOR / 4, 0),
    PxColor(MAX_COLOR, 0, 0),
]

exp_table = [1.71, 6.38, 19.09, 53.59, 147.41, 402.42, 1095.63, 2979.95, 8102.08]
EXP_LVL = 5


# vol_color_table = [
#     PxColor(0, 168, 0),
#     PxColor(40, 168, 0),
#     PxColor(80, 168, 0),
#     PxColor(120, 168, 0),
#     PxColor(168, 168, 0),
#     PxColor(168, 140, 0),
#     PxColor(168, 115, 0),
#     PxColor(168, 0, 0),
# ]


# TYEFI_ROOT = path(os.environ["TYEFI_ROOT"])
# CURRENT_UI_FILE = path(f"{os.environ['HOME']}/.tyefi_ui")

# MAIN_THREAD_ID = threading.get_ident()

def is_on_main_thread():
    return threading.get_ident() == threading.main_thread().ident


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
        



class TyefiEnv(Envars):
    def __init__(self):
        super().__init__(f"{TYEFI_ROOT.absolute}/.env")
        
        # for key in self:
        #     if not key in os.environ:
        #         verbose(f"adding venv var: {key}={self[key]} to os.environ")
        #         os.environ[key] = self[key]

    # def get_enum(self, key: str, enum_type, default = None):
    #     try:
    #         info(f"looking for .env key: {key}")
    #         enum_name = self.get_str(key)
    #         if enum_name:
    #             info(f"getting value {enum_name} from enum {enum_type}")
    #             attr = enum_type.__getattribute__(enum_type, enum_name)
                
    #             if attr:
    #                 info(f"got enum value {enum_type}.{enum_name}={attr}")
    #                 return attr
    #             else:
    #                 # TODO: look through enum to match on value??
    #                 return default
    #         else:
    #             info(f"env config {key} does not exist")
    #             return default
    #     except Exception as ex:
    #         error(f"error getting enum member {key} from {enum_type}", ex)
    #         return default
        

    # def has_key(self, key: str):
    #     return key in self.keys()
    
    # def get_str(self, key: str, default: str = None):
    #     return self.get(key, default)
    
    # def get_int(self, key: str, default: int = -1):
    #     try:
    #         return int(self.get(key))
    #     except Exception:
    #         return default
    
    # def get_bool(self, key: str, default: bool = None):
    #     try:
    #         val = self.get(key)
    #         if val.lower() in ["true", "yes", "on", "1", "y"]:
    #             return True
    #         elif val.lower() in ["false", "no", "off", "0", "n"]:
    #             return False
    #         else:
    #             return default
    #     except Exception:
    #         return default
        
    # def get_float(self, key: str, default: float = nan):
    #     try:
    #         return float(self.get(key))
    #     except Exception:
    #         return default
        
    # def get_file(self, key: str, default: PathType = None):
    #     try:
    #         val = self.get(key)
    #         if val:
    #             return path(val)
    #         return path(default)
    #     except Exception:
    #         return path(default)


class TyefiTask:
    def __init__(self, name, task, is_async, priority=0, *args, **kwlist):
        self.name = name
        self.task = task
        self.priority = priority
        self.is_async = is_async
        self.args = args
        self.kwlist = kwlist
        self.timestamp = time.time()
        self.run_time: int = None

    def invoke(self):
        if self.is_async:
            error(f"TyefiTask[{self.name}]: task is async, use invoke_async()")
            return
        elif self.task == None:
            error(f"TyefiTask[{self.name}]: task is NULL")
            return
        elif self.run_time != None:
            error(f"TyefiTask[{self.name}]: task already run")
            return
        
        self.run_time = time.time()
        
        if self.args != None and self.kwlist != None:
            return self.task(*self.args, **self.kwlist)
        elif self.args != None:
            return self.task(*self.args)
        elif self.kwlist != None:
            return self.task(**self.kwlist)
        else:
            return self.task()
        
    async def invoke_async(self):
        if not self.is_async:
            error(f"TyefiTask[{self.name}]: task is not async, use invoke")
            return
        elif self.task == None:
            error(f"TyefiTask[{self.name}]: task is NULL")
            return
        elif self.run_time != None:
            error(f"TyefiTask[{self.name}]: task already run")
            return
        
        self.run_time = time.time()
        
        if self.args != None and self.kwlist != None:
            return await self.task(*self.args, **self.kwlist)
        elif self.args != None:
            return await self.task(*self.args)
        elif self.kwlist != None:
            return await self.task(**self.kwlist)
        else:
            return await self.task()

    def __gt__(self, other):
        return self.priority > other.priority

    def __lt__(self, other):
        return self.priority < other.priority
    
    def __str__(self):
        return f"{self.name}[{self.priority}]"


class Tyefi(IAsyncDisposable):
    def __init__(self):
        # self.display = display.Display(":0")
        # win = Xlib.protocol.request.CreateWindow(self.display.display)
        try:
            self.env = TyefiEnv()
            self.__state = TyefiState.INIT
            self.__hw = HwInfo()
            self.__audio_mode = self.env.get_enum("AUDIO_MODE", TyefiAudioModes, TyefiAudioModes.ALSA)
            self.__active_audio: AudioDevice = None
            self.__hifiberry = HifiberryDsp()
            self.__last_hw_warn = time.time()
            self.__x11: X11_Manager = None
            self.__ui: TyefiUI = None
            self.__moode: MoodeClient = None
            self.__carplay: CarplayClient = None
            self.__camera: CameraClient = None
            self.__active_ui: UIClient = None
            self.__clients: dict[TyefiClients, UIClient] = None
            self.__loop: aio.AbstractEventLoop = None
            self.__task_queue = aio.PriorityQueue(maxsize=32)
            self.__ui_proc = None
            self.__backup_cam: Cv2Camera = None
            self.__alsa: ALSA = None
            self.__mpd: MPD = None
            self.__vol_changes = aio.Queue(maxsize=8)
            if self.env.get_bool("VOLUME_ROT_ENABLED"):
                self.volume_rot = RotaryEncoder(
                    self.env.get_int("PIN_VOLUME_A"),
                    self.env.get_int("PIN_VOLUME_B"),
                    self.env.get_int("PIN_MUTE_SW"),
                    rot_bounce_time=0,
                    sw_active_state=False,
                    sw_bounce_time=.05
                )
                self.volume_rot.sw.pressed.on(self.__on_mute_pressed)
                self.volume_rot.rotate.on(self.__on_volume_changed)
                try:
                    self.__px_strip = PxStrip(piolib_gpio=self.env.get_int("GPIO_VOLUME_LIGHTS"), 
                                              led_count=self.env.get_int("PX_LED_COUNT"), 
                                              auto_update=False)
                    self.__px_strip.clear()
                except Exception as ex:
                    error(f"failed to initialize pixel strip: {ex}", ex)
                    self.__px_strip = None
            else:
                self.volume_rot = None
                
            self.__aux_sw = IOButton(self.env.get_int("PIN_AUX_SW"), active_state=False, pull=IOPull.HIGH)
            self.__aux_sw.pressed.on(self.__on_aux_sw_pressed)
            self.__aux_sw.released.on(self.__on_aux_sw_released)
            self.__aux_sw.on_hold(2, self.__on_aux_sw_held)
            
            self.__cam_trig = IOSwitch(self.env.get_int("PIN_CAM_TRIG"), active_state=True)
            self.__cam_trig.activated.on(self.__show_camera)
            self.__cam_trig.deactivated.on(self.__hide_camera)
            
            self.__cam_sw = IOSwitch(self.env.get_int("PIN_CAM_SW"), active_state=True, pull=IOPull.LOW)
            self.__cam_sw.activated.on(self.__show_camera)
            self.__cam_sw.deactivated.on(self.__hide_camera)
            
            self.__ui_btn = IOButton(self.env.get_int("PIN_UI_BTN"))
            self.__ui_btn.pressed.on(self.__on_ui_btn_pressed)
            
            self.__pwr_btn = IOButton(self.env.get_int("PIN_PWR_BTN"))
            self.__pwr_btn.on_hold(2, self.__on_pwr_btn_pressed)
            
            self.__alsa_card = None
            self.__volume_mixer = None
            self.__camera_task = None

            self.__mute_task = None
            self.mute_anim = PxAnim(self.__px_strip, 
                                    PxAnimStep(.25, [PxColor(0, 0, int(MAX_COLOR / 2))]),
                                    PxAnimStep(.25, [PxColor.EMPTY]))
        except Exception as ex:
            error("failed to initialize tyefi", ex)
            raise
    
    @property
    def is_muted(self):
        if self.__moode:
            # if is_on_main_thread():
            return self.__moode.get_mute(cached=True)
            # else:
            #     return self.__moode.is_muted
        elif self.__mpd:
            return self.__mpd.is_muted
        else:
            error("unable to determine audio source of truth for is_muted")
            return False
        
    # @property
    # def volume(self):
    #     if self.__moode:
    #         if is_on_main_thread():
    #             return self.__moode.get_volume(cached=True)
    #         else:
    #             return self.__moode.volume
    #     elif self.__mpd:
    #         try:
    #             self.__enqueue_async_task("mpd_get_volume", )
    #             f = asyncio.run_coroutine_threadsafe(self.__mpd.get_volume(), self.__loop)
    #             return f.result(.1)
    #         except TimeoutError as tex:
    #             error(f"timeout getting mpd volume: {tex}")
    #         except Exception as ex:
    #             error(f"failed to get mpd volume: {ex}", ex)
    #     else:
    #         error("unable to determine audio source of truth for volume")
    #     return 0

    @property
    def camera_override(self):
        return self.__cam_sw.is_active
    
    @property
    def camera_active(self):
        return self.__cam_trig.is_active or self.camera_override
    
    def __init_ui(self):
        info("starting x11 ui")
        try:
            self.__x11 = X11_Manager(self.env.get_str("X11_DISPLAY", None))
            info("X11 manager initialized")
        except Exception as ex:
            error("failed to initialize X11_Manager", ex)
            self.__x11 = None
            
        # self.start_ui()
        info("x11 started, creating TyefiUI")
        
        self.__ui = TyefiUI(self.__x11, auto_restart_on_error=False)
        
        # self.__ui.start_ui()
        on_log_write_event.subscribe(self, main_msg)
        
        main_screen = MainScreen(self.__ui, self.__hw, self.__aux_sw, self.__cam_trig, self.__cam_sw)
        main_screen.ui_selected.on(self.__on_ui_selected)
        main_screen.ui_cmd.on(self.__on_ui_cmd)
        
        self.__ui.default_screen = main_screen
        # self.__ui.change_screen(main_screen)
    
    async def __init_mpd(self):
        self.__mpd = MPD()
        if not await self.__mpd.connect():
            error("failed to connect to MPD")
        log(f"MPD volume: {await self.__mpd.get_volume()}")
        await self.__mpd.get_stats()
    
    async def __init_moode(self):
        self.__moode = MoodeClient(self.__x11, self.__mpd)
        # self.__moode.start_ui()
        if self.__active_audio:
            self.__moode.set_mute(self.__active_audio.get_is_muted())
            self.__moode.set_volume(self.__active_audio.get_volume())
        self.__update_volume_lights()
        
    async def __init_camera(self):
        self.__backup_cam = Cv2Camera(name="backup_cam")
        self.__camera = CameraClient(self.__x11, self.__backup_cam)
        
    async def __init_carplay(self):
        self.__carplay = CarplayClient(self.__x11)
        # self.__carplay.start_ui()
        # if not await self.__carplay.connect():
        #     error("failed to connect to carplay client!")
            
    def __init_alsa(self):
        self.__alsa = ALSA()
        
        # self.__alsa_card = self.__alsa.select_card(name=self.env.get_str("ALSA_CARD_NAME"), index=self.env.get_int("ALSA_CARD_INDEX", -1))
        self.__alsa.configure(card_name=self.env.get_str("ALSA_CARD_NAME"),
                                card_index=self.env.get_int("ALSA_CARD_INDEX", -1),
                                vol_mixer=self.env.get_str("ALSA_VOLUME_MIXER_NAME"))
        # if self.__alsa_card:
        #     log(f"opened sound card {self.__alsa_card.name}")
        #     self.__volume_mixer = self.__alsa_card.get_mixer(name=self.env.get_str("ALSA_VOLUME_MIXER_NAME"), volcap=ALSA_Volcap.VOLUME)
        #     if self.__volume_mixer:
        #         log(f"opened volume mixer {self.__volume_mixer.name}. current volume: {self.__volume_mixer.volume}")
        #     else:
        #         error(f"failed to open volume mixer {self.env.get_str('ALSA_VOLUME_MIXER_NAME')}")
        # else:
        #     error(f"failed to open sound card {self.env.get_str('ALSA_CARD_NAME')}")
        info("ALSA initialized")
    
    async def __startup(self):
        print("tyefi: starting up")
        self.__hw.update_all()
        
        self.__init_ui()
        
        audio_mode = self.env.get_enum("AUDIO_MODE", TyefiAudioModes, TyefiAudioModes.ALSA)
        if audio_mode == TyefiAudioModes.ALSA:
            self.__init_alsa()
            self.__active_audio = self.__alsa
        elif audio_mode == TyefiAudioModes.MPD:
            await self.__init_mpd()
            self.__active_audio = self.__mpd
        else:
            error(f"invalid audio mode: {audio_mode}")
            self.__active_audio = None
        
        # await self.__init_mpd()
        await self.__init_moode()
        await self.__init_carplay()
        await self.__init_camera()
        
        self.__clients = {
            TyefiClients.TYEFI: self.__ui,
            TyefiClients.MOODE: self.__moode,
            TyefiClients.CARPLAY: self.__carplay,
            TyefiClients.CAMERA: self.__camera,
        }
        
        self.__change_ui(TyefiClients.TYEFI)
        
    def __enqueue_task(self, name, task, *args, priority=0, **kwlist):
        info(f"enqueueing TyefiTask: {name}")
        self.__task_queue.put_nowait(TyefiTask(name, task, False, priority=priority, *args, **kwlist))
        
    def __enqueue_async_task(self, name, task, *args, priority=0, **kwlist):
        info(f"enqueueing async TyefiTask: {name}")
        self.__task_queue.put_nowait(TyefiTask(name, task, True, priority=priority, *args, **kwlist))
        
    async def run(self):
        try:
            self.__loop = aio.get_running_loop()
            await self.__startup()
            
            self.__state = TyefiState.RUNNING
        
            # if self.env.has_key("AUTOSTART"):
            #     info("starting UI...")
            #     self.start_ui()
                
            #     # if TyefiClient.is_valid(self.env.get_str("AUTOSTART")):
            #     #     ui = TyefiClient.get_ui_str(self.env.get_str("AUTOSTART"))
            #     #     log(f"autostarting {ui}")
            #     #     self.switch_ui(ui)
            #     # else:
            #     #     log(f"autostart loading last ui: {self.current_ui}")
            #     #     self.switch_ui(self.current_ui)
            # else:
            #     log(f"autostart disabled, not loading any ui")
            
            main_msg("select an option below")
        
            while self.__state.value < TyefiState.STOPPED.value:
                try:
                    while not self.__task_queue.empty():
                        try:
                            ttask: TyefiTask = self.__task_queue.get_nowait()
                            if ttask == None:
                                error("enqueued task is NULL")
                                continue
                                
                            log(f"executing TyefiTask task: {ttask}")
                            if ttask.is_async:
                                result = await ttask.invoke_async()
                            else:
                                result = ttask.invoke()
                            
                            if result != None:
                                if isinstance(result, bool):
                                    if result:
                                        info(f"task {ttask.name} completed successfully")
                                    else:
                                        error(f"task {ttask.name} failed")
                                else:
                                    info(f"task {ttask.name} returned: {result}")
                            else:
                                info(f"task {ttask.name} completed")
                        except aio.QueueEmpty as ex:
                            warn("task queue is empty but still inside processing loop")
                            break
                        except Exception as ex:
                            error(f"error executing task: {ttask}", ex)
                        finally:
                            self.__task_queue.task_done()
                            
                    if self.__x11 != None:
                        self.__x11.update()
                    
                    for client in self.__clients.values():
                        client.update()
                    
                    self.__pwr_btn.update()
                    self.__hw.update()
                    
                    now = time.time()
                    if now - self.__last_hw_warn >= 1:
                        if self.__hw.temp.value > 70:
                            error(f"temperature is {self.__hw.temp.value}")
                            self.__last_hw_warn = now
                        elif self.__hw.temp.value > 60:
                            warn(f"temperature is {self.__hw.temp.value}")
                            self.__last_hw_warn = now
                        if self.__hw.v_psu.value < 5.0:
                            error(f"psu voltage is dangerously low: {self.__hw.v_psu.value}")
                        elif self.__hw.v_psu.value < 5.05:
                            warn(f"psu voltage is low: {self.__hw.v_psu.value}")
                        
                        # if self.__x11:
                        #     info("X11 WINDOW TREE:")
                        #     self.__x11.print_win_tree()
                        # else:
                        #     error("x11 manager is not initialized!")

                    # if not self.__px_strip.is_valid:
                    self.__px_strip.update()

                    await aio.sleep(.05)
                except aio.CancelledError or aio.exceptions.CancelledError:
                    break
        except Exception as ex:
            error("unhandled error in tyefi.run", ex)
        finally:
            info("exiting main loop and shutting down")
            # await self.dispose_async()
        
    def stop(self):
        self.__state = TyefiState.STOPPED
    
    def __show_camera(self):
        if self.__camera_task != None or self.__backup_cam.is_streaming:
            error("camera task is already running")
            return False
        info("showing camera")
        # self.__backup_cam.begin_stream()
        # self.__camera_task = aio.ensure_future(self.__backup_cam.begin_stream(), loop=self.__loop)
        self.__enqueue_task("show_camera", self.__backup_cam.begin_stream)
        return True
    
    def __hide_camera(self):
        if self.camera_override:
            warn("camera_sw is overriding hide_camera command")
            return
        
        if self.__camera_task != None or self.__backup_cam.is_streaming:
            info("hiding camera")
            self.__backup_cam.end_stream()
            self.__camera_task = None
            return True
        return False
        
    def __toggle_camera(self):
        if self.__backup_cam.is_streaming:
            return self.__hide_camera()
        else:
            return self.__show_camera()

    def __toggle_mute(self, is_muted=None):
        try:
            if is_muted == None:
                if self.__active_audio:
                    is_muted = self.__active_audio.get_is_muted()
                elif self.__moode:
                    is_muted = self.__moode.get_mute(cached=True)
            
            if is_muted != None:
                if self.__active_audio:
                    self.__active_audio.set_is_muted(is_muted)
                if self.__active_ui:
                    self.__active_ui.update_volume(is_muted=is_muted)
            
            # if self.__moode:
            #     self.__moode.set_mute(is_muted)

            # if self.__mpd:
            #     if is_muted != None and is_muted == self.__mpd.is_muted:
            #         error(f"muted state of moode and mpd do not match, moode_muted={is_muted}, mpd_muted={self.__mpd.is_muted}")
                
            #     await self.__mpd.set_mute(is_muted)

                self.__update_volume_lights()
        except Exception as ex:
            error("exception in __toggle_mute", ex)
        finally:
            self.__mute_task = None

    def __on_mute_pressed(self):
        if self.__mute_task is not None:
            error("__mute_task already running, wait for it to finish")
        else:
            info("__on_mute_pressed")
            self.__enqueue_task("mute", self.__toggle_mute)
            # self.__mute_task = aio.ensure_future(self.__toggle_mute(), loop=self.__loop)
    
    def __on_aux_sw_held(self):
        warn("AUX SWITCH HELD, SHUTTING DOWN...")
        # subprocess.Popen([f"{TYEFI_ROOT.absolute}/bin/shutdown.sh"])

    def __on_aux_sw_pressed(self):
        warn("aux switch pressed, system will shutdown in 2 seconds...")
        
    def __on_aux_sw_released(self):
        warn("aux switch released, system shutdown canceled")
            
    def __on_pwr_btn_pressed(self):
        log("power button pressed, beginning shutdown process...")
        subprocess.Popen([f"{TYEFI_ROOT.absolute}/bin/shutdown.sh"])
        self.stop()
        
    def __close_all_windows(self):
        info("closing all open windows")
        
        if self.__active_ui.client_name.value == TyefiClients.TYEFI.value:
            info("tyefi is active, not closing all windows")
        else:
            proc = subprocess.Popen([TYEFI_ROOT["bin/kill_ui.sh"].absolute, 
                            TyefiClients.MOODE.value,
                            TyefiClients.CARPLAY.value,
                            TyefiClients.CAMERA.value])
            result = proc.wait(5)
            
            if result != 0:
                error(f"kill_ui.sh failed with exit code: {result}")
            
            if self.__active_ui:
                info(f"stopping active_ui: {self.__active_ui.client_name}")
                try:
                    self.__active_ui.stop_ui()
                    self.__active_ui = None
                except Exception as ex:
                    error(f"error stopping active_ui: {self.__active_ui.client_name}", ex)
            
            # for client in self.__clients.values():
            #     if client != self.__ui:
            #         try:
            #             client.stop_ui()
            #         except Exception as ex:
            #             error(f"error while stopping ui {client.client_name}", ex)
                        
            # if self.__moode:
            #     await self.__moode.dispose_async()
            #     self.__moode = None
            # if self.__carplay:
            #     await self.__carplay.dispose_async()
            #     self.__carplay = None
        
    def __on_ui_cmd(self, cmd):
        if cmd == TyefiUI.CLOSE_ALL_CMD:
            self.__enqueue_task("close_all_windows", self.__close_all_windows)
            # aio.ensure_future(self.__close_all_windows(), loop=self.__loop)
        elif cmd == TyefiUI.SHUTDOWN_CMD:
            info("calling shutdown.sh...")
            subprocess.Popen([f"{TYEFI_ROOT.absolute}/bin/shutdown.sh"])
        
    def __change_ui(self, next_ui: TyefiClients):
        try:
            if self.__active_ui is not None and self.__active_ui.client_name == next_ui:
                warn(f"Tyefi.__change_ui: {next_ui} is already active")
                return
            
            info(f"changing ui from {self.__active_ui} to {next_ui}")
            if self.__active_ui:
                info(f"stopping active_ui: {self.__active_ui.client_name}")
                self.__active_ui.stop_ui()
            
            self.__active_ui = self.__clients[next_ui]
            if self.__active_ui:
                info(f"showing new active_ui: {self.__active_ui.client_name}")
                self.__active_ui.show_ui()
            else:
                error(f"unable to locate ui: {next_ui}")
        except Exception as ex:
            error(f"failed to change ui from {self.__active_ui} to {next_ui}", ex)

    def __on_ui_selected(self, ui: TyefiClients):
        # self.__x11.print_win_tree()
        
        # TODO: can we call this here or do we need to enqueue the task?
        self.__change_ui(ui)
        
        # if self.__active_ui:
        #     self.__active_ui.hide_ui()
            
        # if ui == TyefiClient.MOODE:
        #     self.__moode.show_ui()
        # elif ui == TyefiClient.CARPLAY:
        #     self.__carplay.show_ui()
        # elif ui == TyefiClient.TYEFI:
        #     self.__ui.show_ui()
        # # elif ui == TyefiClient.CAMERA:
        # #     self.__camera
        # else:
        #     error(f"invalid or unimplemented ui: {ui}")
        
    def __on_ui_btn_pressed(self):
        if self.camera_override:
            warn("camera_sw is overriding ui_switch command")
            return
        
        # self.__toggle_camera()
        info("ui button pressed")
        # if self.__moode:
        #     aio.ensure_future(self.__moode.toggle_playback(), loop=self.__loop)
        # self.switch_ui()
        
        self.__close_all_windows()

        # if self.__active_ui != None and self.__active_ui != self.__ui:
        #     self.__active_ui.stop_ui()
        #     self.__active_ui = None
        
        # if self.__active_ui == None:
        #     self.__change_ui(TyefiClient.TYEFI)
        # elif self.__active_ui.client_name == TyefiClient.TYEFI:
        #     self.__change_ui(TyefiClient.MOODE)
        # elif self.__active_ui.client_name == TyefiClient.MOODE:
        #     self.__change_ui(TyefiClient.CARPLAY)
        # elif self.__active_ui.client_name == TyefiClient.CARPLAY:
        #     self.__change_ui(TyefiClient.TYEFI)
        # else:
        #     warn(f"invalid active_ui: {self.__active_ui}")
        #     self.__change_ui(TyefiClient.TYEFI)
        
    def __on_volume_changed(self, **kwargs):
        try:
            if self.camera_active:
                warn("camera_active is overriding volume_changed")
                return 
            
            self.__vol_changes.put_nowait(kwargs.get("dir"))
            # if self.__vol_task == None or self.__vol_task.done():
                # self.__vol_task = aio.ensure_future(self.__change_volume(), loop=self.__loop)
            self.__enqueue_async_task("change_volume", self.__change_volume)
        except Exception as ex:
            error(f"failed to set volume: {ex}", ex)
            self.__vol_task = None
    
    async def __change_volume(self):
        try:
            vol_changed = False
            updated_volume = None
            
            # if self.current_ui == TyefiClient.MOODE:
            while not self.__vol_changes.empty():
                dir = await self.__vol_changes.get()
                # if dir > 0:
                #     step = self.__moode.volume_step
                # elif dir < 0:
                #     step = -self.__moode.volume_step
                # else:
                #     warn("volume change direction is zero")
                #     continue
                    
                if self.__active_audio:
                    step = self.__active_audio.volume_step
                    
                    if self.__active_audio.get_is_muted():
                        self.__active_audio.set_is_muted(False)
                        vol_changed = True
                    prev_volume = self.__active_audio.get_volume()
                    updated_volume = self.__active_audio.adjust_volume(step * dir)
                    
                    if updated_volume != prev_volume:
                        vol_changed = True
                else:
                    error("no active_audio device, volume changes may not function properly")
                    step = 1
                    
                if self.__active_ui:
                    self.__active_ui.update_volume(updated_volume, step * dir, False)
                    
                if self.__mpd:
                    await self.__mpd.set_volume(updated_volume)
                    
                if self.__alsa:
                    self.__alsa.set_volume(updated_volume)
                    
                # if self.__moode.is_muted:
                #     self.__moode.set_mute(False)
                # if self.__mpd.is_muted:
                #     await self.__mpd.set_mute(False)
                
                # current_volume = self.__moode.get_volume()
                
                # if (current_volume < 100 and dir > 0) or (current_volume > 0 and dir < 0):
                #     updated_volume = self.__moode.update_volume(step)
                #     if updated_volume == current_volume:
                #         warn(f"volume didn't change from: {current_volume} in dir: {dir}")
                #     else:
                #         vol_changed = True
                #         # verbose(f"volume changed by: {step} to {current_volume}")
                #         await self.__mpd.set_volume(current_volume)
            # elif self.current_ui == TyefiClient.CARPLAY:
            #     # TODO: 
            #     while not self.__vol_changes.empty():
            #         dir = await self.__vol_changes.get()
            # elif self.current_ui == TyefiClient.CAMERA:
            #     # TODO: 
            #     while not self.__vol_changes.empty():
            #         dir = await self.__vol_changes.get()
            
            if vol_changed and updated_volume:
                main_msg(f"volume changed by: {step} to {updated_volume}")
                self.__update_volume_lights(updated_vol=updated_volume)
                self.__hifiberry.save_store()
            else:
                warn(f"not updating volume lights, vol_changed={vol_changed}, updated_volume={updated_volume}")
        except Exception as ex:
            error(f"failed to set volume: {ex}", ex)
        finally:
            if self.__vol_changes.empty():
                self.__vol_task = None
            else:
                verbose("restarting __change_volume task")
                self.__enqueue_async_task("change_volume", self.__change_volume)
                
    def __update_volume_lights1(self, current_volume):
        pct = current_volume / 100.0

        # lvl_pct = math.expm1(11.09 * pct) / 0xffff
        
        lvl_pct = max(math.expm1(EXP_LVL * pct) / exp_table[EXP_LVL], .1)
        # lvl = int(255.0 * lvl_pct)
        
        # info(f"lvl_pct={lvl_pct}")
        
        # self.__px_strip.set_all(PxColor(lvl, lvl, lvl, lvl))
        npx = self.__px_strip.led_count * pct
        if npx % 1 > .5:
            npx += .5
        npx = int(npx)
        
        for i in range(0, self.__px_strip.led_count):
            if i > npx:
                self.__px_strip.set_px(i, PxColor.EMPTY)
            else:
                self.__px_strip.set_px(i, vol_color_table[i] * lvl_pct)
                
            # elif i < 4:
            # # elif i < (self.__px_strip.led_count / 2):
            #     self.__px_strip.set_px(i, PxColor(0, lvl, 0))
            # elif i < 6:
            # # elif i < ((self.__px_strip.led_count / 2) + (self.__px_strip.led_count / 4)):
            #     self.__px_strip.set_px(i, PxColor(lvl, lvl, 0))
            # else:
            #     self.__px_strip.set_px(i, PxColor(lvl, 0, 0))
        
        # self.__px_strip.update()
        # self.__px_strip.set_range(0, npx, (PxColor(0, 200, 0), PxColor(200, 0, 0)))
    
    def __update_volume_lights2(self, current_volume):
        pct = current_volume / 100.0

        lvl_pct = max(math.expm1(EXP_LVL * pct) / exp_table[EXP_LVL], .1)
        ptr_pct = lvl_pct + ((1.0 - lvl_pct) * .1)

        npx = self.__px_strip.led_count * pct
        if npx % 1 > .5:
            npx += .5
        npx = int(npx)
        if npx >= len(vol_color_table):
            npx = len(vol_color_table) - 1
        
        color = vol_color_table[npx] * lvl_pct
        
        for i in range(0, self.__px_strip.led_count):
            if i > npx:
                self.__px_strip.set_px(i, PxColor.EMPTY)
            elif i == npx:
                # full brightness for current position
                self.__px_strip.set_px(i, vol_color_table[npx] * ptr_pct)
            else:
                self.__px_strip.set_px(i, color)
                
    def __update_volume_lights3(self, current_volume):
        pct = current_volume / 100.0

        lvl_pct = max(math.expm1(EXP_LVL * pct) / exp_table[EXP_LVL], .1)
        ptr_pct = lvl_pct + ((1.0 - lvl_pct) * .1)

        ptr_pct = self.__px_strip.led_count * pct
        npx = int(ptr_pct)
        ptr_pct = ptr_pct % 1

        if current_volume == 100 or npx >= (len(vol_color_table) - 1):
            color = vol_color_table[-1]
        else:
            prev_color = vol_color_table[npx]
            next_color = vol_color_table[npx + 1]
            color = prev_color.interpolate(next_color, ptr_pct)
        
        for i in range(0, self.__px_strip.led_count):
            if i > npx:
                self.__px_strip.set_px(i, PxColor.EMPTY)
            elif i == npx:
                # full brightness for current position
                self.__px_strip.set_px(i, color * ptr_pct)
            else:
                self.__px_strip.set_px(i, color * lvl_pct)
        
    
    def __update_volume_lights(self, updated_vol=None):
        if not self.__px_strip:
            return
        
        if self.is_muted:
            if not self.mute_anim.is_running:
                # info("starting mute_anim")
                self.mute_anim.start(reset=True)
            return
        elif self.mute_anim.is_running:
            # info("stopping mute_anim")
            self.mute_anim.stop()
            
        # if self.current_ui == TyefiClient.MOODE:
        current_volume = updated_vol if updated_vol is not None else self.__moode.get_volume()
            
        if current_volume == 0:
            self.__px_strip.clear()
        else:
            self.__update_volume_lights3(current_volume)
            
    @property
    def current_ui(self):
        if CURRENT_UI_FILE.exists:
            return TyefiClients.find_ui(CURRENT_UI_FILE.read_all().strip('\n'))
        else:
            return None

    def start_ui(self):
        kill_proc = subprocess.Popen([f"{TYEFI_ROOT.absolute}/bin/kill_ui.sh", "carplay", "chromium-browser"])
        result = kill_proc.wait(30)
        
        verbose(f"kill_ui finished with exit code: {result}")
        
        self.__ui_proc = subprocess.Popen([f"{TYEFI_ROOT.absolute}/bin/start_ui.sh"])
        
    
    def switch_ui(self, ui: TyefiClients | str | None=None):
        try:
            ui = TyefiClients.find_ui(ui)
            
            if self.__ui_proc:
                log("terminating current ui switch process")
                self.__ui_proc.terminate()
                self.__ui_proc = None
            
            if TyefiClients.is_valid(ui):
                log(f"switching ui from {self.current_ui} to {ui}")
                self.__ui_proc = subprocess.Popen([f"{TYEFI_ROOT.absolute}/bin/switch_ui.sh", ui.value])
            else:
                ui = TyefiClients.MOODE if self.current_ui == TyefiClients.CARPLAY else TyefiClients.CARPLAY
                log(f"switching ui from {self.current_ui} to {TyefiClients.CARPLAY if self.current_ui == TyefiClients.MOODE else TyefiClients.MOODE}")
                self.__ui_proc = subprocess.Popen([f"{TYEFI_ROOT.absolute}/bin/switch_ui.sh", ui.value])
        except Exception as ex:
            error(f"failed to switch ui: {ex}", ex)
    
    async def _on_dispose_async(self):
        self.__state = TyefiState.DISPOSING

        try:
            await super()._on_dispose_async()
            print("tyefi is disposing resources and exiting")
            if self.__loop:
                if self.__loop.is_running():
                    self.__loop.stop()
                self.__loop = None
            gpio_dispose()
                    
            if self.__alsa:
                self.__alsa.dispose()
            if self.__moode:
                self.__moode.dispose()
            if self.__mpd:
                self.__mpd.dispose()
            if self.__backup_cam:
                self.__backup_cam.dispose()
            if self.__carplay:
                self.__carplay.dispose()
            if self.__ui:
                self.__ui.dispose()
                
            await aio.sleep(.2)
            
            tasks = aio.all_tasks(self.__loop)
            for task in tasks:
                task.cancel()
        except Exception as ex:
            error("unhandled exception in Tyefi._on_dispose_async", ex)
  
        self.__state = TyefiState.DISPOSED
    


async def main():
    try:
        with Tyefi() as tyefi:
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