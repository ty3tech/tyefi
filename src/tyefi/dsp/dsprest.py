import json
from tyefi.__init__ import *
from tyefi.dsp.schema import DspFilterChannel, DspSchema
from .biquad import *
from .filters import *
import requests as req



VOLUME_STEPS_PATH = TYEFI_ROOT["dsp/volume_steps.txt"]

def data_int(self, data):
    val = 0
    for octet in p:
        val *= 256
        val += octet

    return val

def decimal_val(p):
    '''
    converts an 32bit fixed point value used in SigmaDSP 
    processors to a float value
    '''
    if isinstance(p, bytearray):
        p = data_int(p)
        
    f = float(p) / pow(2, 24)

    if f >= 128:
        f = -256 + f
    return f


class MemoryFormat(Enum):
    HEX = "hex"
    INT = "int"
    FLOAT = "float"


class HttpMethod(Enum):
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    DELETE = "DELETE"

class ResponseFormat(Enum):
    JSON = "json"
    TEXT = "text"
    XML = "xml"

class WriteResponse:
    def __init__(self, response: dict):
        self.address = response.get("address")
        self.values = response.get("values")
        self.status = response.get("status")
        self.success = self.status == "success" if self.status else False
        self.error = response.get("error", None)

    def __repr__(self):
        return f"WriteMemoryResponse(address={self.address}, values={self.values}, status='{self.status}')"


# class DspRestFilter


# https://github.com/hifiberry/hifiberry-dsp/blob/master/doc/restapi.md
class DspRest:
    def __init__(self, base_url: str = "http://localhost:13141", dsp_schema_file: PathType = None, timeout = None):
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout if timeout is not None else ENV.get_float("TYEFI_DSP_REST_TIMEOUT", 30.0)
        self.__dsp_schema: DspSchema | None = None
        
        if dsp_schema_file is not None:
            self.__dsp_schema = DspSchema.parse(dsp_schema_file)
        else:
            self.__dsp_schema = DspSchema.parse(TYEFI_DSP_SCHEMA_FILE)
            
        self.__volume_steps = []
        if VOLUME_STEPS_PATH.exists:
            i = 0
            for line in VOLUME_STEPS_PATH.read_lines():
                level = float(line)
                self.__volume_steps.append(level)
                i += 1
            info(f"Loaded {i} volume steps from {VOLUME_STEPS_PATH}")
            VolumeSteps.set_default_steps(self.__volume_steps)
        else:
            raise FileNotFoundError(f"Volume steps file {VOLUME_STEPS_PATH} does not exist.")
    
    @property
    def schema(self) -> DspSchema:
        """Get the DSP schema."""
        return self.get_dsp_schema(use_cached=True)
    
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
    
    def run(self, method: HttpMethod, endpoint: str, path_args: list[str] = None, query_args: list[(str, str)] = None, data = None, response_format: ResponseFormat=None) -> dict:
        url = f"{self.base_url}/{endpoint}"
        if path_args:
            url += "/" + "/".join(path_args)
        if query_args:
            query_str = "&".join(f"{k}={v}" for k, v in query_args)
            url += "?" + query_str

        if method == HttpMethod.GET:
            response = req.get(url, timeout=self.timeout)
        elif method == HttpMethod.DELETE:
            response = req.delete(url, timeout=self.timeout)
        else:
            if data is not None and not isinstance(data, str):
                data = json.dumps(data)
            if data is None:
                data = ""

            headers = {"Content-Type": "application/json"}

            if method == HttpMethod.POST:
                response = req.post(url, data=data, headers=headers, timeout=self.timeout)
            elif method == HttpMethod.PUT:
                response = req.put(url, data=data, headers=headers, timeout=self.timeout)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")

        if response is None or not isinstance(response, req.Response):
            error(f"dsprest run returned None or invalid type for endpoint {endpoint}")
            return None
        else:
            if not response.ok:
                error(f"HTTP request failed for {endpoint}: {response.status_code} {response.reason}")
            
            try:
                if response_format is None:
                    content_type = response.headers.get("Content-Type", None)
                
                    if content_type is None:
                        response_format = ResponseFormat.TEXT
                    elif "application/json" in content_type:
                        response_format = ResponseFormat.JSON
                    elif "text/plain" in content_type:
                        response_format = ResponseFormat.TEXT
                    elif "application/xml" in content_type or "text/xml" in content_type:
                        response_format = ResponseFormat.XML
                    else:
                        response_format = ResponseFormat.TEXT

                if response_format == ResponseFormat.JSON:
                    return json.loads(response.content) if response.content else {}
                elif response_format == ResponseFormat.TEXT:
                    return response.text
                elif response_format == ResponseFormat.XML:
                    return response.text  # XML parsing can be added as needed
                else:
                    error(f"Unsupported response format: {response_format}")
                    return response.text                
            except Exception as ex:
                error(f"Failed to parse response for {endpoint}: {ex}")
                return response.text

    def get(self, endpoint: str, path_args: list[str] = None, query_args: list[(str, str)] = None) -> dict:
        """Perform a GET request to the DSP REST API."""
        return self.run(HttpMethod.GET, endpoint, path_args, query_args)

    def delete(self, endpoint: str, path_args: list[str] = None, query_args: list[(str, str)] = None) -> dict:
        """Perform a DELETE request to the DSP REST API."""
        return self.run(HttpMethod.DELETE, endpoint, path_args, query_args)
    
    def post(self, endpoint: str, path_args: list[str] = None, query_args: list[(str, str)] = None, data = None) -> dict:
        """Perform a POST request to the DSP REST API."""
        return self.run(HttpMethod.POST, endpoint, path_args, query_args, data=data)

    def put(self, endpoint: str, path_args: list[str] = None, query_args: list[(str, str)] = None, data = None) -> dict:
        """Perform a PUT request to the DSP REST API."""
        return self.run(HttpMethod.PUT, endpoint, path_args, query_args, data=data)

    def read_memory(self, addr: int, len = 1, format = MemoryFormat.HEX):
        if len < 1:
            error("Length must be at least 1")
            return None
        
        result = self.get("memory", path_args=[hex(addr), str(len)], query_args=[("format", format.value)])
        if result is None:
            return None
        if len == 1:
            return result.get("values", [0])[0] if "values" in result else None
        else:
            return result.get("values", []) if "values" in result else None

    def read_memory_float(self, addr: int, len = 1):
        return self.read_memory(addr, len, MemoryFormat.FLOAT)

    def read_memory_int(self, addr: int, len = 1):
        return self.read_memory(addr, len, MemoryFormat.INT)

    def write_memory(self, address: int, data: list[int | float | str] | int | float | str) -> WriteResponse:
        if data is None:
            error("Data must not be empty")
            return False
        
        # endpoint accepts ints as hex string, floats, or a mixture. it also supports single values or lists.
        
        if isinstance(data, int):
            # Convert integer to hex string
            data = hex(data)
        elif isinstance(data, float):
            # no conversion necessary?
            pass
        elif isinstance(data, str):
            # Ensure the string is a valid hex string
            try:
                _ = int(data, 16)
            except ValueError:
                error(f"Invalid string for hex conversion: {data}")
                return False
        elif isinstance(data, list):
            if len(data) > 0:
                if isinstance(data[0], int):
                    data = [hex(d) for d in data]
                if isinstance(data[0], float):
                    # Convert floats to hex strings
                    pass
                elif isinstance(data[0], str):
                    # Ensure all strings are valid hex strings
                    try:
                        data = [d if d.startswith("0x") else hex(int(d, 16)) for d in data]
                    except ValueError:
                        error(f"Invalid string in list for hex conversion: {data}")
                        return False

        result = self.post("memory", data={"address": hex(address), "value": data})
            
        # {
        #     "address": "0x100",
        #     "values": ["0x12345678", 1.23, -0.45],
        #     "status": "success"
        # }
        
        if result is None:
            error(f"Failed to write memory at address {address}, result is None")
            return False
        
        if not isinstance(result, dict):
            error(f"Unexpected result type for write_memory: {type(result)}")
            return False
        
        response = WriteResponse(result)
        
        if not response.success:
            error(f"Failed to write memory at address {address}, status: {response.status}")
            return False
        
        return response
        
    def read_register(self, address: int = 1):
        """Read one or more 16-bit values from the DSP register at the given address."""
        result = self.get("register", path_args=[hex(address)])
        
        if result is None or not isinstance(result, dict):
            error(f"Failed to read register at address {address}, result: {result}")
            return None
        
        if "value" in result:
            return int(result["value"], 16)
        
    def write_register(self, address: int, value: int | str) -> WriteResponse:
        """Write a 16-bit value to the DSP register at the given address."""
        result = self.put("register", data={"address": hex(address), "value": hex(value)})
        
        if result is None or not isinstance(result, dict):
            error(f"Failed to write register at address {address}, result: {result}")
            return False
        
        response = WriteResponse(result)
        
        if not response.success:
            error(f"Failed to write register at address {address}, status: {response.status}")
            return False
        
        return response

    def get_volume(self, return_format: VolumeFormat = VolumeFormat.ALL) -> VolumeValues | float | None:
        try:
            vol_param = self.schema.find_module_param("master_level", "target")
            if vol_param is None:
                error("Volume parameter not found in DSP schema.")
                return None

            # TODO: need to figure out how to dynamically determine the address, 0x008D is hardcoded for now
            # because you can see it in sigma studio
            vol_addr = ENV.get_int("VOLUME_REG_ADDR")
            value = self.read_memory(vol_addr, 1, MemoryFormat.HEX)
            index = int(value, 16)

            if index is None or index < 0:
                error("Failed to read volume from DSP memory.")
                return None
            
            if self.__volume_steps is None or len(self.__volume_steps) == 0:
                error("Volume steps are not loaded or empty.")
                return None
            
            if index < 0 or index >= len(self.__volume_steps):
                error(f"Volume index {index} is out of bounds (0-{len(self.__volume_steps) - 1}).")
                return None
            
            raw = self.__volume_steps[index]
            if return_format == VolumeFormat.RAW:
                return raw
            
            volume = VolumeValues.from_raw(raw)
            
            if return_format == VolumeFormat.PCT:
                return volume.pct
            elif return_format == VolumeFormat.DB:
                return volume.db
            elif return_format == VolumeFormat.ALL:
                return volume
            else:
                error(f"invalid volume format: {return_format}")
                return 0
            
        except Exception as ex:
            error("failed to get volume", ex)
            return None
    
    def set_volume(self, volume: VolumeValue | VolumeValues):
        try:
            return None
        
            vol_param = self.schema.find_module_param("master_level", "target")
            if vol_param is None:
                error("Volume parameter not found in DSP schema.")
                return None
            
            index = VolumeSteps.default().get_index_at(volume)
            vol_addr = ENV.get_int("VOLUME_REG_ADDR")
            response = self.write_memory(vol_addr, index)
            return response
        except Exception as ex:
            error("failed to set volume", ex)
            return None
    
    def __set_volume(self, volume: float, format: VolumeFormat) -> VolumeValues | None:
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
    
    def get_mute(self) -> bool:
        mute_param = self.schema.find_module_param("hardware_mute.Mute", "ison")

        if mute_param is None:
            error("Mute parameter not found in DSP schema.")
            return False
        
        result = self.read_memory(mute_param.address, 1, MemoryFormat.INT)
        
        if result is None:
            error("Failed to read mute state from DSP memory.")
            return False
        
        return bool(result) 

    def set_mute(self, mute: bool):
        mute_param = self.schema.find_module_param("hardware_mute.Mute", "ison")

        if mute_param is None:
            error("Mute parameter not found in DSP schema.")
            return False
        
        return self.write_memory(mute_param.address, data=[1 if mute else 0])
    
    def get_profile(self):
        response = self.get("dspprofile")
        return response
    
    def set_profile(self, profile_file: PathType):
        profile_file = path(profile_file)
        if not profile_file.exists:
            error(f"DSP profile file {profile_file} does not exist.")
            return None
        
        response = self.post("dspprofile", data={"file": profile_file.absolute})
        return response

    def get_checksum(self):
        response = self.get("checksum")
        return response

    def get_filters(self, use_current_profile=True, target_checksum: str=None):
        query_args = [("current", "true" if use_current_profile else "false")]
        if target_checksum is not None:
            query_args.append(("checksum", target_checksum))

        response = self.get("filters", query_args=query_args)
        return response

    def set_biquad(self, filter_ch: DspFilterChannel, updated_filter: Filter=None):
        updated_filter = updated_filter if updated_filter is not None else filter_ch.filter
        
        payload = {
            "address": hex(filter_ch.biquad_start_addr),
            "offset": 0,
            "sampleRate": filter_ch.schema.sample_rate,
            "filter": updated_filter.to_dict(copy_params=False)
        }
        
        return self.post("biquad", data=payload)

    def set_filter(self, addr: int, filter: Filter):
        self.post("biquad", data={
            "address": addr,
            "filter": filter.biquad.coefficients_dict()
        })
        
    def get_cache(self):
        return self.get("cache")
    
    def clear_cache(self):
        return self.post("cache/clear")
    
    def get_frequency_response(self, filter_ch: DspFilterChannel | list[DspFilterChannel], frequencies: list[float] = None, points_per_octave: int = 8):
        payload = {
            "filters": [],
            "frequencies": frequencies,
            "pointsPerOctave": points_per_octave
        }
        if isinstance(filter_ch, DspFilterChannel):
            payload["filters"].append(filter_ch)
        elif isinstance(filter_ch, list):
            payload["filters"].extend(filter_ch)
        else:
            error("Invalid filter_ch parameter, must be DspFilterChannel or list of DspFilterChannel")
            return None

        response = self.post("frequency-response", data=payload)
        return response
        