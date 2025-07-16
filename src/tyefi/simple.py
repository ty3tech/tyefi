# from ty3.pi.io import RotaryEncoder, gpio_dispose
from tyefi.__init__ import *
from functools import partial
from math import inf
from time import sleep
from tyefi.__init__ import *
import asyncio as aio
from gpiozero import RotaryEncoder, Button
from tyefi.ui.main import TyefiUI
from tyefi.ui.home import HomeScene
from tyefi.dsp.schema import DspSchema
from tyefi.dsp.dsptoolkit import DspToolkit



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
        self.volume_rot.when_rotated_clockwise = self.__on_volume_decrease
        self.volume_rot.when_rotated_counter_clockwise = self.__on_volume_increase
        self.mute_btn.when_pressed = self.__on_mute_pressed
        
        # self.volume_rot = RotaryEncoder(
        #     self.env.get_int("PIN_VOLUME_A"),
        #     self.env.get_int("PIN_VOLUME_B"),
        #     self.env.get_int("PIN_MUTE_SW"),
        #     # rot_bounce_time=0,
        #     sw_active_state=False,
        #     # sw_bounce_time=.05,
        # )
        
        self.__dsptoolkit = DspToolkit(
            py_bin=TYEFI_PY,
            dsp_toolkit=DSPTOOLKIT,
            env=self.env
        )
        
        self.__ui.set_dsptoolkit(self.__dsptoolkit)
        
        self.volume: VolumeValues = self.get_volume(VolumeFormat.ALL)
        self.is_muted = self.set_mute(False)
        
        # self.volume_rot.sw.pressed.on(self.__on_mute_pressed)
        # self.volume_rot.rotate.on(self.__on_volume_changed)
    
    @property
    def is_running(self) -> bool:
        """Check if the TyefiSimple instance is currently running."""
        return self.__state == TyefiState.RUNNING
        
    def dsptoolkit(self, cmd: str, *args) -> str:
        return self.__dsptoolkit.run(cmd, *args)
    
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
                
    def get_volume(self, format: VolumeFormat = VolumeFormat.ALL, use_cached = False) -> VolumeValues | float | None:
        if use_cached and self.volume is not None:
            return self.volume
        return self.__dsptoolkit.get_volume(format)
    
    def set_volume(self, volume: float, format: VolumeFormat) -> bool:
        result = self.__dsptoolkit.set_volume(volume, format)
        
        if result is not None:
            self.volume = result
            info(f"Volume successfully set to: {self.volume}")
            self.__ui.handle_event(TyefiEvents.VOLUME_CHANGED, self.volume)
            return True
        else:
            error(f"Failed to set volume to {volume} {format}, dsptoolkit returned None")
            return False
    
    def set_mute(self, mute: bool):
        if self.__dsptoolkit.set_mute(mute):
            self.__ui.handle_event(TyefiEvents.MUTE_TOGGLED, mute)
            return mute
        else:
            error(f"Failed to set mute state to {mute}")
            return False
    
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
                
            # TODO: these cause pops and clicks when executed, need to do these on shutdown or something
            # or determine which one is causing the issue
            # self.__timed_actions.append(TimedAction(self.dsptoolkit, 15.0, "store"))
            # self.__timed_actions.append(TimedAction(self.dsptoolkit, 30.0, "save"))
            # self.__timed_actions.append(TimedAction(self.dsptoolkit, 60.0, "store-filters"))
            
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
        

tyefi: TyefiSimple = None

def _run_aio_loop(loop, ui: TyefiUI):
    global tyefi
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
    
    aioloop = asyncio.new_event_loop()
    t = threading.Thread(target=partial(_run_aio_loop, aioloop, ui))
    t.daemon = True  # Optional depending on how you plan to shutdown the app
    t.start()
    
    while ui.dsptoolkit is None:
        info("Waiting for DspToolkit to be set in UI...")
        sleep(0.1)
        
    ui.load_scene(home)
    ui.run()
    
    # if UI ends early, keep the loop running
    while tyefi.is_running:
        try:
            sleep(0.1)
        except KeyboardInterrupt:
            info("KeyboardInterrupt received, exiting...")
            break
    
    info("Main thread exiting, UI and service shutting down...")

if __name__ == "__main__":
    main()
    
    # asyncio.set_event_loop_policy(aiotkinter.TkinterEventLoopPolicy())
    # loop = asyncio.get_event_loop()
    # loop.run_forever()
    # ui = TyefiUI()
    
    # aio.run(main())