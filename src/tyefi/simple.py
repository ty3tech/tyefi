# from ty3.pi.io import RotaryEncoder, gpio_dispose
import subprocess

import psutil
from tyefi.__init__ import *
from functools import partial
from math import inf
from time import sleep
from tyefi.__init__ import *
from tyefi.ipc import TyefiIpc
import asyncio as aio
from gpiozero import RotaryEncoder, Button
from tyefi.ui.main import TyefiUI
from tyefi.ui.home import HomeScene
from tyefi.dsp.schema import DspSchema
from tyefi.dsp.dsptoolkit import DspToolkit
from tyefi.dsp.dsprest import DspRest, MemoryFormat, WriteResponse



class TyefiSimple:
    def __init__(self, loop: aio.AbstractEventLoop = None, ui: TyefiUI = None):
        self.__client_id = TyefiEventClient.SERVICE
        self.env = Envars(f"{TYEFI_ROOT.absolute}/tyefi.env")
        self.__event_mgr = TyefiEventManager(self.__client_id)
        self.__ipc = TyefiIpc(self.__client_id, event_mgr=self.__event_mgr)
        self.__ui = ui
        self.__state = TyefiState.INIT
        self.__timed_actions: list[TimedAction] = []
        self.volume_rot = RotaryEncoder(
            self.env.get_int("PIN_VOLUME_A"),
            self.env.get_int("PIN_VOLUME_B"),
            bounce_time=0.05,
        )
        self.mute_btn = Button(
            self.env.get_int("PIN_MUTE_SW"),
            bounce_time=0.05,
        )
        self.reset_btn = Button(
            self.env.get_int("PIN_RESET_SW"),
            bounce_time=0.05,
        )
        self.pwr_btn = Button(
            self.env.get_int("PIN_PWR_SW"),
            bounce_time=0.05,
        )
        
        self.__reset_press_timestamp = 0
        self.__power_press_timestamp = 0
        
        self.reset_btn.when_pressed = self.__on_reset_pressed
        self.pwr_btn.when_pressed = self.__on_power_pressed
        
        self.volume_rot.when_rotated_clockwise = self.__on_volume_changed
        self.volume_rot.when_rotated_counter_clockwise = self.__on_volume_changed
        self.mute_btn.when_pressed = self.__on_mute_pressed
        
        self.__dsprest = DspRest()

        self.volume: VolumeValues = VolumeValues.EMPTY
        self.is_muted = False
    
    @property
    def is_running(self) -> bool:
        return self.__state == TyefiState.RUNNING
        
    def __on_mute_pressed(self, **kwargs):
        self.is_muted = self.set_mute(not self.is_muted)
    
    def __on_volume_changed(self, **kwargs):
        new_volume: VolumeValues = self.get_volume(VolumeFormat.ALL)
        if new_volume is None:
            error("Failed to get current volume")
            return
        
        info(f"volume changed from {self.volume} to {new_volume}")
        
        self.volume = new_volume
        self.__ipc.publish(TyefiEventArgs(TyefiEventClient.UI, TyefiEvents.VOLUME_CHANGED, volume=self.volume))
                
    def get_volume(self, format: VolumeFormat = VolumeFormat.ALL, use_cached = False) -> VolumeValues | float | None:
        if use_cached and self.volume is not None:
            return self.volume
        return self.__dsprest.get_volume(return_format=format)
        # return self.__dsptoolkit.get_volume(format)
    
    def set_mute(self, mute: bool):
        response = self.__dsprest.set_mute(mute)
        if response is None:
            error("Failed to set mute state")
            return False
        
        if response.success:
            self.__ipc.publish(TyefiEventArgs(TyefiEventClient.UI, TyefiEvents.MUTE_CHANGED, is_muted=mute))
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
        # self.dsptoolkit("store-filters")
    
    def __on_ipc_message_received(self, message: TyefiEventArgs):
        info(f"received IPC message type: {message.event_type.name}")
        
    def __on_reset_pressed(self, **kwargs):
        now = time.time()
        if self.__reset_press_timestamp > 0 and now - self.__reset_press_timestamp < RESET_DELAY_SEC:
            info("Reset button pressed again within 1 second, performing reboot...")
            self.__ipc.publish(TyefiEventArgs(TyefiEventClient.UI, TyefiEvents.RESET_PRESSED, is_rebooting=True))
            self.save_state()
            psutil.Popen([f"{TYEFI_ROOT.absolute}/bin/reset.sh"])
        else:
            info("Reset button first press...")
            self.__reset_press_timestamp = now
            self.__ipc.publish(TyefiEventArgs(TyefiEventClient.UI, TyefiEvents.RESET_PRESSED, is_rebooting=False))
        
    def __on_power_pressed(self, **kwargs):
        now = time.time()
        if self.__power_press_timestamp > 0 and now - self.__power_press_timestamp < SHUTDOWN_DELAY_SEC:
            info("Power button pressed again within 1 second, performing shutdown...")
            self.__ipc.publish(TyefiEventArgs(TyefiEventClient.UI, TyefiEvents.POWER_PRESSED, is_shutting_down=True))
            self.save_state()
            psutil.Popen([f"{TYEFI_ROOT.absolute}/bin/shutdown.sh"])
        else:
            info("Power button first press...")
            self.__power_press_timestamp = now
            self.__ipc.publish(TyefiEventArgs(TyefiEventClient.UI, TyefiEvents.POWER_PRESSED, is_shutting_down=False))
        
    def __process_events(self):
        event = self.__event_mgr.get_next_event()
        while event is not None:
            try:
                info(f"Handling event: {event}")
                
                if event.event_type == TyefiEvents.PING:
                    pong = TyefiEventArgs(event.source_client, TyefiEvents.PONG, response_id=event.id)
                    info(f"Received PING[{event.id}] event from {event.source_client.name}, sending PONG[{pong.id}] response.")
                    self.__ipc.publish(pong)
                elif event.event_type == TyefiEvents.PONG:
                    info(f"Received PONG[{event.id}] event from {event.source_client.name} for PING[{event.response_id}].")
                elif event.event_type == TyefiEvents.UI_STARTED:
                    info("UI has started and is ready to receive events.")
                elif event.event_type == TyefiEvents.UI_EXIT:
                    info("UI is exiting and will not receive further events.")
                else:
                    error(f"received unknown event type: {event.event_type} from {event.source_client.name}", None)
            except Exception as ex:
                error(f"An error occurred while handling event {event}: {ex}", ex)
            finally:
                event = self.__event_mgr.get_next_event()
    
    def __send_ping(self):
        """Send a ping message to the UI to keep it alive."""
        info("Sending ping to UI...")
        self.__ipc.publish(TyefiEventArgs(TyefiEventClient.UI, TyefiEvents.PING))
    
    def run(self):
        try:
            # if self.__loop is None:
            #     self.__loop = aio.get_running_loop()
                
            # TODO: these cause pops and clicks when executed, need to do these on shutdown or something
            # or determine which one is causing the issue
            # self.__timed_actions.append(TimedAction(self.dsptoolkit, 15.0, "store"))
            # self.__timed_actions.append(TimedAction(self.dsptoolkit, 30.0, "save"))
            # self.__timed_actions.append(TimedAction(self.dsptoolkit, 60.0, "store-filters"))
            
            # psutil.Popen(["bash", f"/home/tye/tyefi.sh"])
            psiter = psutil.process_iter(attrs=["pid", "name", "cmdline"])
            ui_proc = None
            
            for proc in psiter:
                if proc.info["name"] == "tyefi_ui.py" or proc.info["cmdline"] == ["python3", f"{TYEFI_ROOT.absolute}/src/tyefi/ui/main.py"]:
                    info(f"Found existing Tyefi UI process: {proc.info['pid']} {proc.info['name']}")
                    ui_proc = proc
                    break
                
            if ui_proc is None:
                info("No existing Tyefi UI process found, starting a new one...")
                # psutil.Popen(["bash", f"/home/tye/tyefi.sh"])

            self.__ipc.start_publishing()
            self.__ipc.subscribe(TyefiEventClient.UI)
            

            self.__on_volume_changed()
            self.is_muted = self.set_mute(False)
            
            if self.env.get_bool("SEND_PING", default=False):
                self.__timed_actions.append(TimedAction(self.__send_ping, self.env.get_float("SEND_PING_INTERVAL", default=5.0)))

            self.__state = TyefiState.RUNNING
            
            while self.__state.value < TyefiState.STOPPED.value:
                try:
                    if len(self.__timed_actions) > 0:
                        # update all timed actions
                        for action in self.__timed_actions:
                            action.update()
                            if action.is_expired:
                                info(f"Removing expired TimedAction: {action.__name}")
                                self.__timed_actions.remove(action)
                            
                        self.__process_events()
                    sleep(0.01)
                except KeyboardInterrupt:
                    info("Keyboard interrupt received, shutting down TyefiSimple...")
                    break
                except Exception as ex:
                    error(f"An error occurred within TyefiSimple main loop: {ex}", ex)
        except Exception as ex:
            error(f"unhandled error in tyefi.run: {ex}", ex)
        finally:
            info("exiting main loop and shutting down")
            self.__ipc.shutdown()
        

tyefi: TyefiSimple = None

# def _run_aio_loop(loop, ui: TyefiUI):
def _run_aio_loop(loop):
    global tyefi
    asyncio.set_event_loop(loop)
    tyefi = TyefiSimple(loop, None)
    tyefi.run()




def main():
    global tyefi
    tyefi = TyefiSimple(None, None)
    tyefi.run()
    
    # ui = None
    # ui = TyefiUI()
    # home = HomeScene(ui)
    
    # aioloop = asyncio.new_event_loop()
    # t = threading.Thread(target=partial(_run_aio_loop, aioloop))
    # # t = threading.Thread(target=partial(_run_aio_loop, aioloop, ui))
    # t.daemon = True  # Optional depending on how you plan to shutdown the app
    # t.start()
    
    # while tyefi is None:
    #     # info("Waiting for TyefiSimple instance to be initialized...")
    #     sleep(0.2)
    
    # while ui.dsptoolkit is None:
    #     # info("Waiting for DspToolkit to be set in UI...")
    #     sleep(0.2)
        
    # ui.load_scene(home)
    # ui.run()
    
    # if UI ends early, keep the loop running
    # while tyefi.is_running:
    #     try:
    #         sleep(0.1)
    #     except KeyboardInterrupt:
    #         info("KeyboardInterrupt received, exiting...")
    #         break
    
    info("Main thread exiting, UI and service shutting down...")

if __name__ == "__main__":
    main()
    
    # asyncio.set_event_loop_policy(aiotkinter.TkinterEventLoopPolicy())
    # loop = asyncio.get_event_loop()
    # loop.run_forever()
    # ui = TyefiUI()
    
    # aio.run(main())