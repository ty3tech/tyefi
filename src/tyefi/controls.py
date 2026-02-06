import psutil
from gpiozero import RotaryEncoder, Button
from tyefi.__init__ import *
from tyefi.dsp.dsprest import *


class TyefiControls:
    def __init__(self, event_mgr: TyefiEventManager, dsp_rest: DspRest):
        self.__event_mgr = event_mgr
        self.__dsprest = dsp_rest
        
        self.__volume = self.__get_volume(VolumeFormat.ALL)
        self.__is_muted = self.__dsprest.get_mute()
        
        self.__volume_rot = RotaryEncoder(
            ENV.get_int("PIN_VOLUME_A"),
            ENV.get_int("PIN_VOLUME_B"),
            bounce_time=0.05,
        )
        # self.__volume_rot.a.pin.pull = "floating"
        # self.__volume_rot.b.pin.pull = "floating"
        self.__mute_btn = Button(
            ENV.get_int("PIN_MUTE_SW"),
            bounce_time=0.05,
        )
        self.__reset_btn = Button(
            ENV.get_int("PIN_RESET_SW"),
            bounce_time=0.05,
        )
        self.__pwr_btn = Button(
            ENV.get_int("PIN_PWR_SW"),
            bounce_time=0.05,
        )
        
        self.__reset_press_timestamp = 0
        self.__power_press_timestamp = 0
        
        self.__reset_btn.when_pressed = self.__on_reset_pressed
        self.__pwr_btn.when_pressed = self.__on_power_pressed
        
        self.__volume_rot.when_rotated_clockwise = self.__on_volume_changed
        self.__volume_rot.when_rotated_counter_clockwise = self.__on_volume_changed
        self.__mute_btn.when_pressed = self.__on_mute_pressed
    
    @property
    def volume(self) -> VolumeValues:
        return self.__volume
    
    @property
    def is_muted(self) -> bool:
        return self.__is_muted
    
    def __on_mute_pressed(self, **kwargs):
        self.__is_muted = self.__set_mute(not self.is_muted)
    
    def __on_volume_changed(self, **kwargs):
        new_volume: VolumeValues = self.__get_volume(VolumeFormat.ALL)
        if new_volume is None:
            error("Failed to get current volume")
            return
        
        info(f"volume changed from {self.volume} to {new_volume}")
        
        self.__volume = new_volume
        self.__event_mgr.handle_event(TyefiEventArgs(TyefiEventClient.UI, TyefiEvents.VOLUME_CHANGED, sender=self, volume=new_volume))
    
    def __get_volume(self, format: VolumeFormat = VolumeFormat.ALL, use_cached = False) -> VolumeValues | float | None:
        try:
            if use_cached and self.volume is not None:
                return self.volume
            volume = self.__dsprest.get_volume(return_format=format)
            if volume is None or volume.pct < 0.0 or volume.pct > 100.0:
                raise Exception("Invalid volume received from DSP")
            # return self.__dsptoolkit.get_volume(format)
            return volume
        except Exception as ex:
            error(f"Failed to get volume: {ex}")
            # self.__dsprest.set_volume(VolumeValue(VolumeFormat.PCT, 0.0))
            return None
    
    def __set_mute(self, mute: bool):
        response = self.__dsprest.set_mute(mute)
        if response is None:
            error("Failed to set mute state")
            return False
        
        if response.success:
            self.__event_mgr.handle_event(TyefiEventArgs(TyefiEventClient.UI, TyefiEvents.MUTE_CHANGED, sender=self, is_muted=mute))
            return mute
        else:
            error(f"Failed to set mute state to {mute}")
            return False
    
    def __on_reset_pressed(self, **kwargs):
        now = time.time()
        if self.__reset_press_timestamp > 0 and now - self.__reset_press_timestamp < RESET_DELAY_SEC:
            info("Reset button pressed again within 1 second, performing reboot...")
            self.__event_mgr.handle_event(TyefiEventArgs(TyefiEventClient.UI, TyefiEvents.RESET_PRESSED, sender=self, is_rebooting=True))
            # self.__ipc.publish(TyefiEventArgs(TyefiEventClient.UI, TyefiEvents.RESET_PRESSED, is_rebooting=True))
            # self.save_state()
            psutil.Popen([f"{TYEFI_ROOT.absolute}/bin/reset.sh"])
        else:
            info("Reset button first press...")
            self.__reset_press_timestamp = now
            self.__event_mgr.handle_event(TyefiEventArgs(TyefiEventClient.UI, TyefiEvents.RESET_PRESSED, sender=self, is_rebooting=False))
            # self.__ipc.publish(TyefiEventArgs(TyefiEventClient.UI, TyefiEvents.RESET_PRESSED, is_rebooting=False))
        
    def __on_power_pressed(self, **kwargs):
        now = time.time()
        if self.__power_press_timestamp > 0 and now - self.__power_press_timestamp < SHUTDOWN_DELAY_SEC:
            info("Power button pressed again within 1 second, performing shutdown...")
            self.__event_mgr.handle_event(TyefiEventArgs(TyefiEventClient.UI, TyefiEvents.POWER_PRESSED, sender=self, is_shutting_down=True))
            # self.__ipc.publish(TyefiEventArgs(TyefiEventClient.UI, TyefiEvents.POWER_PRESSED, is_shutting_down=True))
            psutil.Popen([f"{TYEFI_ROOT.absolute}/bin/shutdown.sh"])
        else:
            info("Power button first press...")
            self.__power_press_timestamp = now
            self.__event_mgr.handle_event(TyefiEventArgs(TyefiEventClient.UI, TyefiEvents.POWER_PRESSED, sender=self, is_shutting_down=False))
            
            # self.__ipc.publish(TyefiEventArgs(TyefiEventClient.UI, TyefiEvents.POWER_PRESSED, is_shutting_down=False))
        