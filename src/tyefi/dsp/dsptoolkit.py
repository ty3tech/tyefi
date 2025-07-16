from tyefi.__init__ import *
from tyefi.dsp.schema import DspSchema



class DspToolkit:
    DB_MIN = -60.0
    DB_MAX = 0.0
    PCT_MIN = 0.0
    PCT_MAX = 100.0
    RAW_MIN = 0.0
    RAW_MAX = 1.0
    
    def __init__(self, py_bin: PathType = TYEFI_PY, dsp_toolkit: PathType = DSPTOOLKIT, env: Envars = None):
        self.__py_bin = path(py_bin)
        self.__dsp_toolkit_bin = path(dsp_toolkit)
        self.__env = env
        self.__on_cmd_finished = Event("on_cmd_finished")
        self.__dsp_schema: DspSchema | None = None
        
        if not self.__py_bin.exists:
            raise FileNotFoundError(f"Python binary {self.__py_bin} does not exist.")
        if not self.__dsp_toolkit_bin.exists:
            raise FileNotFoundError(f"DSP Toolkit {self.__dsp_toolkit_bin} does not exist.")
        
    @property
    def on_cmd_finished(self) -> Event:
        """Event that is triggered when a command finishes."""
        return self.__on_cmd_finished
    
    def get_dsp_schema(self, schema_file: PathType = None, use_cached = True) -> DspSchema:
        """Parse a DSP schema file and return a DspSchema object."""
        if self.__dsp_schema is not None and use_cached:
            return self.__dsp_schema
        elif schema_file is not None:
            schema_file = path(schema_file)
            if not schema_file.exists:
                raise FileNotFoundError(f"DSP schema file {schema_file} does not exist.")
            
            self.__dsp_schema = DspSchema.parse(schema_file)
            return self.__dsp_schema
        else:
            # Use the default schema file
            if not TYEFI_DSP_SCHEMA_FILE.exists:
                raise FileNotFoundError(f"Default DSP schema file {TYEFI_DSP_SCHEMA_FILE} does not exist.")
            
            self.__dsp_schema = DspSchema.parse(TYEFI_DSP_SCHEMA_FILE)
            return self.__dsp_schema
    
    def run(self, cmd: str, *args) -> str:
        proc = run_proc([self.__py_bin.absolute, self.__dsp_toolkit_bin.absolute, cmd, *args], env=self.__env)
        if proc is None or proc.stdout is None:
            return None
        else:
            result = proc.stdout.replace("\n", "")
            self.__on_cmd_finished.emit(cmd=cmd, args=args, output=result)
            return result
        
    def get_volume(self, format: VolumeFormat = VolumeFormat.ALL) -> VolumeValues | float | None:
        try:
            result = self.run("get-volume")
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
                db = VolumeValues.DB_MIN  # clamp to -120db if infinite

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
    
    def set_volume(self, volume: float, format: VolumeFormat) -> VolumeValues | None:
        info(f"set_volume called with volume={volume}, format={format}")
        result: str = None
        if format == VolumeFormat.RAW:
            result = self.run("set-volume", str(volume))
        elif format == VolumeFormat.PCT:
            result = self.run("set-volume", f"{volume}%")
        elif format == VolumeFormat.DB:
            result = self.run("set-volume", "--", f"{volume}db")
        else:
            error(f"Invalid volume format: {format}")
            return False
        
        if result is None:
            error("Failed to set volume, dsptoolkit returned None")
            return False
        
        if not result.startswith("Volume set to"):
            error(f"Unexpected response from dsptoolkit: {result}")
            return False

        result = result.replace("Volume set to ", "").strip()
        result = float(result.rstrip("dB"))
        
        info(f"Volume successfully set to: {result} db")
        
        return VolumeValues.from_db(result)
        

    def set_mute(self, mute: bool):
        result = self.run("mute" if mute else "unmute")
        if result is None:
            error("Failed to set mute state")
            return False
        
        if mute:
            return result == "Muted"
        else:
            return result == "Unmuted"