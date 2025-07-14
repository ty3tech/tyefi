# from ty3.pi.io import RotaryEncoder, gpio_dispose
from math import inf
from ty3.core.env import Envars
from ty3.core.proc import run_proc, run_proc_async
from tyefi.__init__ import *
import asyncio as aio
from gpiozero import RotaryEncoder, Button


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

class VolumeValues:
    STEP_SIZE_RAW = 0.05
    STEP_SIZE_PCT = 5.0
    STEP_SIZE_DB = 1.0
    
    def __init__(self, raw: float, pct: float, db: float):
        self.raw = raw
        self.pct = pct
        self.db = db
        
    def clamp(self):
        self.raw = max(0.0, min(self.raw, 1.0))
        self.pct = max(0.0, min(self.pct, 100.0))
        self.db = max(-120.0, min(self.db, 0.0))
        
    def incr(self):
        info(f"volume_incr before: {self}")
        self.raw = min(self.raw + VolumeValues.STEP_SIZE_RAW, 1.0)
        self.pct = min(self.pct + VolumeValues.STEP_SIZE_PCT, 100.0)
        self.db = min(self.db + VolumeValues.STEP_SIZE_DB, 0.0)
        self.clamp()
        info(f"volume_incr after: {self}")

    def decr(self):
        info(f"volume_decr before: {self}")
        self.raw = max(self.raw - VolumeValues.STEP_SIZE_RAW, 0.0)
        self.pct = max(self.pct - VolumeValues.STEP_SIZE_PCT, 0.0)
        self.db = max(self.db - VolumeValues.STEP_SIZE_DB, -120.0)
        self.clamp()
        info(f"volume_decr after: {self}")

    def __str__(self):
        return f"VolumeValues(raw={self.raw}, pct={self.pct}, db={self.db})"
    
    def to_dict(self):
        return {
            "raw": self.raw,
            "pct": self.pct,
            "db": self.db
        }

class TyefiSimple:
    def __init__(self):
        self.env = Envars(f"{TYEFI_ROOT.absolute}/tyefi.env")
        self.__state = TyefiState.INIT
        self.__task_queue = aio.Queue()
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
        self.volume.incr()
        self.set_volume(self.volume.pct, VolumeFormat.PCT)
        
    def __on_volume_decrease(self, **kwargs):
        self.volume: VolumeValues = self.get_volume(VolumeFormat.ALL)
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
    
    def set_mute(self, mute: bool):
        if mute:
            self.dsptoolkit("mute")
        else:
            self.dsptoolkit("unmute")
        return mute
    
    async def run(self):
        try:
            self.__loop = aio.get_running_loop()
            self.__state = TyefiState.RUNNING
      
            while self.__state.value < TyefiState.STOPPED.value:
                try:
                    await aio.sleep(0.05)
                except aio.CancelledError or aio.exceptions.CancelledError:
                    break
        except Exception as ex:
            error("unhandled error in tyefi.run", ex)
        finally:
            info("exiting main loop and shutting down")
        
        
        
async def main():
    try:
        tyefi = TyefiSimple()
        await tyefi.run()
    except aio.CancelledError or aio.exceptions.CancelledError:
        log("tyefi cancelled")
    except Exception as ex:
        error("unhandled exception in main", ex)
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

if __name__ == "__main__":
    aio.run(main())