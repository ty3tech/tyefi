# from ty3.pi.io import RotaryEncoder, gpio_dispose
from tyefi.__init__ import *
from functools import partial
from math import inf
from time import sleep
from ty3.env import Envars
from ty3.proc import run_proc, run_proc_async
from ty3.time import TimedAction
from ty3.linq import *
from tyefi.__init__ import *
import asyncio as aio
from gpiozero import RotaryEncoder, Button
from tyefi.ui.main import TyefiUI
from tyefi.ui.home import HomeScene



class TyefiSimple:
    def __init__(self, loop: aio.AbstractEventLoop = None, ui: TyefiUI = None):
        self.env = Envars(f"{TYEFI_ROOT.absolute}/tyefi.env")
        self.__loop = loop if loop is not None else aio.get_event_loop()
        self.__ui = ui
        self.__state = TyefiState.INIT
        self.__task_queue = aio.Queue()
        self.__timed_actions = []
        self.volume_rot = RotaryEncoder(
            self.env.get_int("PIN_VOLUME_A"),
            self.env.get_int("PIN_VOLUME_B"),
            bounce_time=0.05,
        )
        self.mute_btn = Button(
            self.env.get_int("PIN_MUTE_SW"),
            bounce_time=0.05,
        )
        
        # self.volume_rot.when_rotated = self.__on_volume_changed
        self.volume_rot.when_rotated_clockwise = self.__on_volume_increase
        self.volume_rot.when_rotated_counter_clockwise = self.__on_volume_decrease
        self.mute_btn.when_pressed = self.__on_mute_pressed
        
        # self.volume_rot = RotaryEncoder(
        #     self.env.get_int("PIN_VOLUME_A"),
        #     self.env.get_int("PIN_VOLUME_B"),
        #     self.env.get_int("PIN_MUTE_SW"),
        #     # rot_bounce_time=0,
        #     sw_active_state=False,
        #     # sw_bounce_time=.05,
        # )
        
        self.volume: VolumeValues = self.get_volume(VolumeFormat.ALL)
        self.is_muted = self.set_mute(False)
        
        # self.volume_rot.sw.pressed.on(self.__on_mute_pressed)
        # self.volume_rot.rotate.on(self.__on_volume_changed)
        
    def dsptoolkit(self, cmd: str, *args) -> str:
        proc = run_proc([TYEFI_PY.absolute, DSPTOOLKIT.absolute, cmd, *args], env=self.env)
        if proc is None or proc.stdout is None:
            return None
        else:
            return proc.stdout.replace("\n", "")
    
    def __on_mute_pressed(self, **kwargs):
        self.is_muted = self.set_mute(not self.is_muted)
    
    def __on_volume_increase(self, **kwargs):
        self.volume: VolumeValues = self.get_volume(VolumeFormat.ALL)
        if self.volume is None:
            error("Failed to get current volume, cannot increase")
            return
        self.volume.incr()
        self.set_volume(self.volume.pct, VolumeFormat.PCT)
        
    def __on_volume_decrease(self, **kwargs):
        self.volume: VolumeValues = self.get_volume(VolumeFormat.ALL)
        if self.volume is None:
            error("Failed to get current volume, cannot decrease")
            return
        self.volume.decr()
        self.set_volume(self.volume.pct, VolumeFormat.PCT)

    def __on_volume_changed(self, **kwargs):
        self.volume: VolumeValues = self.get_volume(VolumeFormat.ALL)
        if self.volume_rot.dir > 0:
            self.volume.incr()
        elif self.volume_rot.dir < 0:
            self.volume.decr()
        else:
            error("Volume rotation direction is zero, this should not happen")
            return

        self.set_volume(self.volume.pct, VolumeFormat.PCT)
                
    def get_volume(self, format: VolumeFormat = VolumeFormat.ALL) -> VolumeValues | float | None:
        try:
            result = self.dsptoolkit("get-volume")
            if result is None or not isinstance(result, str):
                raise ValueError("dsptoolkit get-volume returned None or invalid type")
            elif result == "Profile doesn't support volume control":
                raise ValueError("Profile doesn't support volume control")
            
            # format: raw    / pct / db
            # Volume: 0.0398 / 53% / -28db
            tokens = result.strip().replace("Volume: ", "").split(" / ")
            if len(tokens) < 3:
                error("unexpected output from dsptoolkit get-volume")
                return None
            
            # raw volume
            raw = float(tokens[0])
            # percentage
            pct = float(tokens[1].replace("%", ""))
            # db
            db = float(tokens[2].replace("db", ""))
            
            if db == float("inf") or db == -float("inf"):
                db = -120.0  # clamp to -120db if infinite
            
            values = VolumeValues(raw, pct, db)
            # log(f"Volume values: {values}")
            
            if format == VolumeFormat.RAW:
                return raw
            elif format == VolumeFormat.PCT:
                return pct
            elif format == VolumeFormat.DB:
                return db
            elif format == VolumeFormat.ALL:
                return values
            else:
                error(f"invalid volume format: {format}")
                return 0
        except Exception as ex:
            error("failed to get volume", ex)
            return None
    
    def set_volume(self, volume: float, format: VolumeFormat) -> bool:
        info(f"set_volume called with volume={volume}, format={format}")
        if format == VolumeFormat.RAW:
            info(self.dsptoolkit("set-volume", str(volume)))
        elif format == VolumeFormat.PCT:
            info(self.dsptoolkit("set-volume", f"{volume}%"))
        elif format == VolumeFormat.DB:
            info(self.dsptoolkit("set-volume", "--", f"{volume}db"))
            
        self.__ui.handle_event(TyefiEvents.VOLUME_CHANGED, self.get_volume(VolumeFormat.ALL))
    
    def set_mute(self, mute: bool):
        if mute:
            self.dsptoolkit("mute")
        else:
            self.dsptoolkit("unmute")
            
        self.__ui.handle_event(TyefiEvents.MUTE_TOGGLED, mute)
        
        return mute
    
    def save_state(self):
        """Save the current state of the Tyefi system."""
        info("Saving Tyefi state...")
        #TODO: keep a flag to indicate if the state has changed so we don't save unnecessarily
        self.dsptoolkit("save")
        self.dsptoolkit("store")
        self.dsptoolkit("store-filters")
    
    def run(self):
        try:
            if self.__loop is None:
                self.__loop = aio.get_running_loop()
                
            self.__timed_actions.append(TimedAction(self.dsptoolkit, 15.0, "store"))
            self.__timed_actions.append(TimedAction(self.dsptoolkit, 30.0, "save"))
            self.__timed_actions.append(TimedAction(self.dsptoolkit, 60.0, "store-filters"))
            
            self.__state = TyefiState.RUNNING
            
            if self.volume is not None:
                self.__ui.handle_event(TyefiEvents.VOLUME_CHANGED, self.volume)
      
            while self.__state.value < TyefiState.STOPPED.value:
                foreach(self.__timed_actions, lambda action: action.update())
                sleep(0.01)
                # try:
                #     await aio.sleep(0.05)
                # except aio.CancelledError or aio.exceptions.CancelledError:
                #     break
        except Exception as ex:
            error("unhandled error in tyefi.run", ex)
        finally:
            info("exiting main loop and shutting down")
        
        

def _run_aio_loop(loop, ui: TyefiUI):
    asyncio.set_event_loop(loop)
    tyefi = TyefiSimple(loop, ui)
    tyefi.run()



        
# async def __main():
#     try:
#         asyncio.set_event_loop_policy(aiotkinter.TkinterEventLoopPolicy())
#         loop = asyncio.get_event_loop()
#         ui = TyefiUI()
#         # loop.run_forever()
#         tyefi = TyefiSimple()
#         await tyefi.run()
#     except aio.CancelledError or aio.exceptions.CancelledError:
#         log("tyefi cancelled")
#     except Exception as ex:
#         error("unhandled exception in main", ex)
    # finally:
    #     try:
    #         gpio_dispose()
    #     except Exception as ex:
    #         error("failed to dispose GPIO", ex)

# def main():
#     try:
#         tyefi = Tyefi()
#         aio.run(tyefi.run())
#     except aio.CancelledError or aio.exceptions.CancelledError:
#         log("tyefi cancelled")
#     except Exception as ex:
#         error("unhandled exception in main", ex)




def main():
    ui = TyefiUI()
    home = HomeScene(ui)
    ui.load_scene(home)
    
    aioloop = asyncio.new_event_loop()
    t = threading.Thread(target=partial(_run_aio_loop, aioloop, ui))
    t.daemon = True  # Optional depending on how you plan to shutdown the app
    t.start()
    ui.run()


if __name__ == "__main__":
    main()
    
    # asyncio.set_event_loop_policy(aiotkinter.TkinterEventLoopPolicy())
    # loop = asyncio.get_event_loop()
    # loop.run_forever()
    # ui = TyefiUI()
    
    # aio.run(main())