import json
from tyefi.__init__ import *
from .profile import DspProfile
from tyefi.dsp.schema import DspFilterChannel, DspModuleParam, DspSchema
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


class DspApiStatus(Enum):
    SUCCESS = "success"
    ERROR = "error"
    UNKNOWN = "unknown"
    TRANSACTION_ENQUEUED = "transaction_enqueued"
    TRANSACTION_ABANDONED = "transaction_abandoned"
    TRANSACTION_FAILED = "transaction_failed"
    TRANSACTION_COMMITTED = "transaction_committed"
    
    @property
    def is_success(self) -> bool:
        return self == DspApiStatus.SUCCESS or self == DspApiStatus.TRANSACTION_ENQUEUED or self == DspApiStatus.TRANSACTION_COMMITTED
    
    @property
    def is_error(self) -> bool:
        return self == DspApiStatus.ERROR or self == DspApiStatus.TRANSACTION_FAILED


class DspApiResponseHandler(Protocol):
    def __call__(self, response: dict | str) -> Optional[object]: ...
    
class DspApiMultiResponseHandler(DspApiResponseHandler):
    def __init__(self, handlers: DspApiResponseHandler | list[DspApiResponseHandler]):
        if isinstance(handlers, list):
            self.__handlers = handlers
        else:
            self.__handlers = [handlers]
            
    def __call__(self, response: dict | str) -> Optional[object]:
        result = response
        for handler in self.__handlers:
            result = handler(result)
        return result


class DspApiRequest:
    def __init__(self, method: HttpMethod, endpoint: str, path_args: list[str] = None, 
                query_args: list[(str, str)] = None, data = None, response_value_handler: DspApiResponseHandler = None):
        self.method = method
        self.endpoint = endpoint
        self.path_args = path_args
        self.query_args = query_args
        self.data = data
        self.response_value_handler = response_value_handler


class WriteResponse:
    def __init__(self, response: dict):
        self.address = response.get("address")
        self.values = response.get("values")
        self.status = response.get("status")
        self.success = self.status == "success" if self.status else False
        self.error = response.get("error", None)

    def __repr__(self):
        return f"WriteMemoryResponse(address={self.address}, values={self.values}, status='{self.status}')"


class FilterBypassStatus:
    def __init__(self, filter_key: str, offset: int, bypassed: bool):
        self.filter_key = filter_key
        self.offset = offset
        self.bypassed = bypassed


class FilterBypassResponse:
    # Example Response (Single Filter):
    # {
    #     "checksum": "8B924F2C2210B903CB4226C12C56EE44",
    #     "address": "eq1_band1",
    #     "offset": 0,
    #     "bank_mode": false,
    #     "bypassed": false
    # }
    
    # Example Response (Filter Bank):
    # {
    #     "checksum": "8B924F2C2210B903CB4226C12C56EE44",
    #     "address": "eq1_band1",
    #     "bank_mode": true,
    #     "total_filters": 5,
    #     "filters": [
    #         {
    #         "offset": 0,
    #         "bypassed": false,
    #         "filter_key": "eq1_band1_0"
    #         },
    #         {
    #         "offset": 1,
    #         "bypassed": true,
    #         "filter_key": "eq1_band1_1"
    #         }
    #     ]
    # }
    def __init__(self, response: dict):
        self.filters: list[FilterBypassStatus] = []
        
        self.checksum = response.get("checksum")
        self.address = response.get("address")
        try:
            # see if we can parse the address to an int, it can also be a metadata key
            self.address = int(self.address, 0)
        except:
            pass
        self.bank_mode = bool(response.get("bank_mode", False))
        
        if self.bank_mode:
            self.total_filters = response.get("total_filters", 0)
            for f in response.get("filters", []):
                self.filters.append(FilterBypassStatus(f.get("filter_key"), f.get("offset"), bool(f.get("bypassed", False))))
        else:
            self.total_filters = 1
            self.filters.append(FilterBypassStatus(self.address, int(response.get("offset", 0)), bool(response.get("bypassed", False))))


class DspApiTransaction:
    # TODO: implement transaction rollback on failure/partial failure, 
    # and also implement better handling of the transaction state and results, 
    # including the ability to indicate partial success/failure of individual commands within the transaction, etc.
    def __init__(self, dsp_rest: "DspRest", mute_during: bool = True, unmute_after: bool = None, commands: list[DspApiRequest] = None):
        self.dsp_rest = dsp_rest
        self.mute_during = mute_during
        self.unmute_after = unmute_after if unmute_after is not None else mute_during
        self.commands: list[DspApiRequest] = commands if commands is not None else []
        self.error: str | Exception | list[str | Exception] = None
        self.__results: list[DspApiResult] = []
        self.__is_committing = False
        self.__is_committed = False
        self.__is_abandoned = False
        self.__is_failed = False

    @property
    def is_committing(self) -> bool:
        return self.__is_committing
    
    @property
    def is_committed(self) -> bool:
        return self.__is_committed
    
    @property
    def is_abandoned(self) -> bool:
        return self.__is_abandoned
    
    @property
    def is_failed(self) -> bool:
        return self.__is_failed
    
    @property
    def is_active(self) -> bool:
        return not self.__is_committed and not self.__is_abandoned and not self.__is_failed
    
    def __add_error(self, error: str | Exception):
        if self.error is None:
            self.error = error
        elif isinstance(self.error, list):
            self.error.append(error)
        else:
            self.error = [self.error, error]
    
    def add(self, method: HttpMethod, endpoint: str, path_args: list[str] = None, query_args: list[(str, str)] = None,
            data = None, response_value_handler: DspApiResponseHandler = None):
        return self.add_request(DspApiRequest(method, endpoint, path_args, query_args, data, response_value_handler))

    def add_request(self, request: DspApiRequest):
        self.commands.append(request)
        return DspApiResult.from_transaction_add(self, len(self.commands)-1)
    
    def commit(self) -> bool:
        if self.__is_committed:
            error("Transaction has already been committed.")
            return False
        if self.__is_abandoned:
            error("Transaction has been abandoned and cannot be committed.")
            return False
        
        self.__is_committing = True
        was_muted = False
        
        try:
            if self.mute_during:
                result = self.dsp_rest.get_mute()
                if result is None or result.is_error:
                    error("Failed to get current mute state of DSP at the beginning of transaction.")
                    return False
                else:
                    was_muted = result.value
                if not was_muted:
                    if not self.dsp_rest.set_mute(True):
                        error("Failed to mute DSP at the beginning of transaction.")
                        return False
            
            i = 0
            for cmd in self.commands:
                try:
                    result = self.dsp_rest.run(cmd.method, cmd.endpoint, cmd.path_args, cmd.query_args, cmd.data)

                    if result is None:
                        self.__add_error(f"No response from DSP REST API for command {cmd.method} {cmd.endpoint}")
                    else:
                        self.__results.append(result)
                        
                    # elif result.is_error:
                    #     cmd_error = result.error if result.error else f"Unknown error in command {cmd.method} {cmd.endpoint}"
                    #     error(f"Error in command {cmd.method} {cmd.endpoint}: {cmd_error}")
                    #     self.__add_error(cmd_error)
                    # if cmd.response_value_handler is not None:
                    #     try:
                    #         cmd_value = cmd.response_value_handler(result)
                    #     except Exception as ex:
                    #         self.__add_error(ex)
                    #         error(f"Error in response_value_handler for command {cmd.method} {cmd.endpoint}: {ex}")
                    #         cmd_value = None
                    #         cmd_error = ex                
                except Exception as ex:
                    self.__add_error(ex)
                    error(f"Exception during execution of command {cmd.method} {cmd.endpoint}: {ex}")
                
                # self.__results.append(DspApiResult.from_json_response(result, value=cmd_value, error=cmd_error, transaction=self, transaction_index=i))
                i += 1
            
            if not was_muted and self.unmute_after:
                try:
                    if not self.dsp_rest.set_mute(False):
                        self.__add_error("Failed to unmute DSP at the end of transaction.")
                except Exception as ex:
                    self.__add_error(ex)
                    error(f"Exception while unmuting DSP at the end of transaction: {ex}")
                    # Don't fail the entire transaction if unmute fails, but log the error
            
            self.__is_committed = True
            self.__is_committing = False
                
            return True
        except Exception as ex:
            error(f"Exception during transaction commit: {ex}")
            self.__is_failed = True
            self.__add_error(ex)
        finally:
            if self.unmute_after and not was_muted:
                try:
                    if not self.dsp_rest.set_mute(False):
                        error("Failed to unmute DSP at the end of transaction.")
                        return False
                except Exception as ex:
                    self.__add_error(ex)
                    error(f"Exception while unmuting DSP at the end of transaction: {ex}")
                    # Don't fail the entire transaction if unmute fails, but log the error
                
            self.__is_committing = False
        
        return False
    
    def abandon(self) -> bool:
        if not self.is_committing and not self.__is_committed and not self.__is_abandoned:
            self.__is_abandoned = True
            return True
        return False
    
    def fail(self, error: str | Exception = None) -> bool:
        if self.is_committing and not self.__is_committed and not self.__is_abandoned and not self.__is_failed:
            self.__is_failed = True
            self.__add_error(error)
            return True
        return False


class DspApiResult:
    def __init__(self, status: DspApiStatus, rest_response: dict | str = None, response_format: ResponseFormat = None, 
                value: any = None, error: str | Exception | list[str | Exception] = None, response_value_handler: DspApiResponseHandler = None,
                transaction: "DspApiTransaction" = None, transaction_index: int = None):
        self.status = status
        self.rest_response = rest_response
        self.response_format = response_format
        # value can be used to store the parsed result of the REST API response, i.e. scalar values, etc.
        self._value = value
        self.error: str | Exception | list[str | Exception] | None = error
        self.transaction: DspApiTransaction | None = transaction
        self.transaction_index = transaction_index
        self.response_value_handler = response_value_handler
    
    @property
    def is_success(self) -> bool:
        return self.status.is_success
    
    @property
    def is_error(self) -> bool:
        return self.status.is_error
    
    @property
    def value(self):
        if self._value is None and self.response_value_handler is not None and self.rest_response is not None:
            try:
                self._value = self.response_value_handler(self.rest_response)
            except Exception as ex:
                error(f"Error in response_value_handler for transaction {self.transaction}, command index {self.transaction_index}: {ex}")
                self._value = None
                if self.error is None:
                    self.error = ex
                else:
                    self.error = [self.error, ex] if not isinstance(self.error, list) else self.error + [ex]

        return self._value
    
    @staticmethod
    def from_error(error: str | Exception):
        return DspApiResult(DspApiStatus.ERROR, error = error)
    
    @staticmethod
    def from_json_response(response: dict, response_value_handler: DspApiResponseHandler = None):
        if response is None:
            return DspApiResult(DspApiStatus.ERROR, response_format=ResponseFormat.JSON, error="No response from DSP REST API")
        
        status_str = None
        
        if "status" in response:
            status_str = response.get("status", "unknown").lower()
            
        if status_str is not None:     
            # if we have a status field, we can determine success/failure from it   
            if status_str == "success":
                return DspApiResult(DspApiStatus.SUCCESS, response, response_format=ResponseFormat.JSON, response_value_handler=response_value_handler)
            elif status_str == "error":
                error_msg = response.get("error", "Unknown error")
                return DspApiResult(DspApiStatus.ERROR, response, response_format=ResponseFormat.JSON, error=error_msg, response_value_handler=response_value_handler)
            else:
                return DspApiResult(DspApiStatus.UNKNOWN, response, response_format=ResponseFormat.JSON, error=f"Unknown status '{status_str}' in DSP REST API response", response_value_handler=response_value_handler)
        elif "error" in response:
            # if we have an error field but no status, we can assume it's an error response
            return DspApiResult(DspApiStatus.ERROR, response, response_format=ResponseFormat.JSON, error=response.get("error", "Unknown error"), response_value_handler=response_value_handler)
        else:
            # if we have neither status nor error fields, we have to assume it's a success response with the data in the response body
            return DspApiResult(DspApiStatus.SUCCESS, response, response_format=ResponseFormat.JSON, response_value_handler=response_value_handler)
    
    @staticmethod
    def from_text_response(text: str, response_value_handler: DspApiResponseHandler = None):
        if text is None:
            return DspApiResult(DspApiStatus.ERROR, None, response_format=ResponseFormat.TEXT, error="No response from DSP REST API")
        
        # This is a very basic implementation and should be expanded based on the expected text responses from the DSP REST API
        if text.startswith("Volume set to"):
            return DspApiResult(DspApiStatus.SUCCESS, text, response_format=ResponseFormat.TEXT, response_value_handler=response_value_handler)
        else:
            return DspApiResult(DspApiStatus.ERROR, text, response_format=ResponseFormat.TEXT, error=f"Unexpected text response from DSP REST API: {text}", response_value_handler=response_value_handler)
    
    @staticmethod
    def from_xml_response(xml: str, response_value_handler: DspApiResponseHandler = None):
        # XML parsing can be implemented as needed based on the expected XML responses from the DSP REST API
        return DspApiResult(DspApiStatus.SUCCESS,  xml, response_format=ResponseFormat.XML, response_value_handler=response_value_handler)
    
    @staticmethod
    def from_transaction_add(transaction: DspApiTransaction, index: int):
        return DspApiResult(DspApiStatus.TRANSACTION_ENQUEUED, transaction=transaction, transaction_index=index)
    
    @staticmethod
    def from_transaction_commit(transaction: DspApiTransaction):
        return DspApiResult(DspApiStatus.TRANSACTION_COMMITTED, transaction=transaction)
    
    @staticmethod
    def from_transaction_abandon(transaction: DspApiTransaction):
        return DspApiResult(DspApiStatus.TRANSACTION_ABANDONED, transaction=transaction)
    
    @staticmethod
    def from_transaction_fail(transaction: DspApiTransaction, error: str | Exception = None):
        return DspApiResult(DspApiStatus.TRANSACTION_FAILED, transaction=transaction, error=str(error) if error else None)
        
    def __repr__(self):
        return f"DspApiResult(status={self.status}, rest_response={self.rest_response}, value={self.value}, error={self.error})"





# https://github.com/hifiberry/hifiberry-dsp/blob/master/doc/restapi.md
class DspRest:
    def __init__(self, base_url: str = "http://localhost:13141", dsp_schema_file: PathType = None, timeout = None, dsp_profile: DspProfile = None):
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout if timeout is not None else ENV.get_float("TYEFI_DSP_REST_TIMEOUT", 30.0)
        self.__dsp_schema: DspSchema | None = None
        self.__transaction: DspApiTransaction | None = None
        self.__dsp_profile: DspProfile | None = dsp_profile
        self.__log = LogWriter(self, "DspRest")
        self.__applying_profile = False
        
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
    
    @property
    def profile(self) -> DspProfile:
        return self.__dsp_profile
    
    @property
    def log(self):
        return self.__log
    
    @property
    def transaction(self) -> DspApiTransaction | None:
        """Get the current transaction, or None if no transaction is in progress."""
        return self.__transaction
    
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
    
    def run(self, method: HttpMethod, endpoint: str, path_args: list[str] = None, query_args: list[(str, str)] = None, 
            data = None, response_format: ResponseFormat=None, response_value_handler: DspApiResponseHandler = None) -> DspApiResult:
        if self.transaction is not None and self.transaction.is_active and not self.transaction.is_committing:
            return self.transaction.add(method, endpoint, path_args, query_args, data, response_value_handler)
        else:
            try:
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
                    return DspApiResult.from_error(f"Invalid response from DSP REST API for endpoint {endpoint}")
                else:
                    if not response.ok:
                        raise ValueError(f"HTTP request failed for {endpoint}: {response.status_code} {response.reason}")
                    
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
                            return DspApiResult.from_json_response(json.loads(response.content) if response.content else {}, response_value_handler=response_value_handler)
                        elif response_format == ResponseFormat.TEXT:
                            return DspApiResult.from_text_response(response.text, response_value_handler=response_value_handler)
                        elif response_format == ResponseFormat.XML:
                            return DspApiResult.from_xml_response(response.text, response_value_handler=response_value_handler)  # XML parsing can be added as needed
                        else:
                            raise ValueError(f"Unsupported response format: {response_format}")
                    except Exception as ex:
                        error(f"Failed to parse response for {endpoint}: {ex}")
                        return DspApiResult(DspApiStatus.ERROR, response.text, f"Failed to parse response: {ex}", response_value_handler=response_value_handler)
            except Exception as ex:
                error(f"Exception during HTTP request for {endpoint}: {ex}")
                return DspApiResult.from_error(f"Exception during HTTP request: {ex}")
            
    def get(self, endpoint: str, path_args: list[str] = None, query_args: list[(str, str)] = None, response_value_handler: DspApiResponseHandler = None) -> DspApiResult | None:
        """Perform a GET request to the DSP REST API."""
        return self.run(HttpMethod.GET, endpoint, path_args, query_args, response_value_handler=response_value_handler)

    def delete(self, endpoint: str, path_args: list[str] = None, query_args: list[(str, str)] = None, response_value_handler: DspApiResponseHandler = None) -> DspApiResult | None:
        """Perform a DELETE request to the DSP REST API."""
        return self.run(HttpMethod.DELETE, endpoint, path_args, query_args, response_value_handler=response_value_handler)
    
    def post(self, endpoint: str, path_args: list[str] = None, query_args: list[(str, str)] = None, data = None, response_value_handler: DspApiResponseHandler = None) -> DspApiResult | None:
        """Perform a POST request to the DSP REST API."""
        return self.run(HttpMethod.POST, endpoint, path_args, query_args, data=data, response_value_handler=response_value_handler)

    def put(self, endpoint: str, path_args: list[str] = None, query_args: list[(str, str)] = None, data = None, response_value_handler: DspApiResponseHandler = None) -> DspApiResult | None:
        """Perform a PUT request to the DSP REST API."""
        return self.run(HttpMethod.PUT, endpoint, path_args, query_args, data=data, response_value_handler=response_value_handler)
    
    def begin_transaction(self, mute_during: bool = True, unmute_after: bool = None, commands: list[DspApiRequest] = None):
        if self.transaction is not None:
            if not self.transaction.is_active:
                error("A transaction is set on this DspRest instance but it is not active. Resetting transaction state.")
                self.__transaction = None
            else:
                error("A transaction is already in progress. Please commit or abandon the current transaction before starting a new one.")
                return None
            
        self.__transaction = DspApiTransaction(self, mute_during, unmute_after, commands)
        return self.transaction
    
    def commit_transaction(self) -> DspApiResult | None:
        if self.transaction is None:
            error("No transaction in progress to commit.")
            return None
        elif self.transaction.is_failed:
            error("Transaction has failed and cannot be committed.")
            return None
        elif not self.transaction.is_active:
            error("Transaction is not active and cannot be committed.")
            return None
        elif self.transaction.dsp_rest != self:
            error("Transaction does not belong to this DspRest instance.")
            return None
        elif len(self.transaction.commands) == 0:
            error("Transaction has no commands to execute.")
            self.__transaction = None
            return None
        
        try:
            if self.transaction.commit():
                result = DspApiResult.from_transaction_commit(self.transaction)
                self.__transaction = None
                return result
            else:
                error("Failed to commit transaction for unknown reasons.")
                result = DspApiResult.from_transaction_fail(self.transaction)
                self.__transaction = None
                return result
        except Exception as ex:
            error(f"Failed to commit transaction: {ex}")
            self.transaction.fail(ex)
            result = DspApiResult.from_transaction_fail(self.transaction, error=ex)
            self.__transaction = None
            return result
    
    def abandon_transaction(self) -> DspApiResult | None:
        if self.transaction is None:
            error("No transaction in progress to abandon.")
            return None
        elif not self.transaction.is_active:
            error("Transaction is not active and cannot be abandoned.")
            return None
        
        self.transaction.abandon()
        result = DspApiResult.from_transaction_abandon(self.transaction)
        self.__transaction = None
        return result

    def read_memory(self, addr: int, len = 1, format = MemoryFormat.HEX, response_value_handler: DspApiResponseHandler = None) -> DspApiResult:
        def __parse_value(result):
            if result is None:
                raise ValueError("No response from DSP REST API for read_memory")
            elif not isinstance(result, dict):
                raise ValueError(f"Unexpected response format for read_memory: {result}")
            if len == 1:
                return result.get("values", [0])[0] if "values" in result else None
            else:
                return result.get("values", []) if "values" in result else None
        
        if len < 1:
            return DspApiResult.from_error("Length must be at least 1")
        
        return self.get("memory", path_args=[hex(addr), str(len)], query_args=[("format", format.value)], 
                        response_value_handler=__parse_value if response_value_handler is None else DspApiMultiResponseHandler([__parse_value, response_value_handler]))

    def read_memory_float(self, addr: int, len = 1):
        return self.read_memory(addr, len, MemoryFormat.FLOAT)

    def read_memory_int(self, addr: int, len = 1):
        return self.read_memory(addr, len, MemoryFormat.INT)

    def write_memory(self, address: int, data: list[int | float | str] | int | float | str) -> DspApiResult:
        if data is None:
            error("Data must not be empty")
            return DspApiResult.from_error("Data must not be empty")
        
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
                return DspApiResult.from_error(f"Invalid string for hex conversion: {data}")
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
                        return DspApiResult.from_error(f"Invalid string in list for hex conversion: {data}")
                else:
                    return DspApiResult.from_error(f"Unsupported data type in list: {type(data[0])}")
            else:                
                return DspApiResult.from_error("Data list must not be empty")
        else:            
            return DspApiResult.from_error(f"Unsupported data type: {type(data)}")
        

        return self.post("memory", data={"address": hex(address), "value": data})
            
        # {
        #     "address": "0x100",
        #     "values": ["0x12345678", 1.23, -0.45],
        #     "status": "success"
        # }
        
        # if result is None:
        #     error(f"Failed to write memory at address {address}, result is None")
        #     return False
        
        # if not isinstance(result, dict):
        #     error(f"Unexpected result type for write_memory: {type(result)}")
        #     return False
        
        # response = WriteResponse(result)
        
        # if not response.success:
        #     error(f"Failed to write memory at address {address}, status: {response.status}")
        #     return False
        
        # return response
        
    def write_param(self, param: DspModuleParam, value = None) -> DspApiResult:
        if value is None:
            value = param.value
        
        result = self.write_memory(param.address, value)
        
        if self.profile is not None and not result.is_error and not self.__applying_profile:
            self.profile.set_param(param, value)
            
        return result
        
    def read_register(self, address: int = 1):
        """Read one or more 16-bit values from the DSP register at the given address."""
        def __parse_value(result):
            if "value" in result:
                return int(result["value"], 16)
            else:
                error(f"Unexpected response format for read_register: {result}")
                return None
        
        return self.get("register", path_args=[hex(address)], response_value_handler=__parse_value)
        
        # if result is None or not isinstance(result, dict):
        #     error(f"Failed to read register at address {address}, result: {result}")
        #     return None
        
        # if "value" in result:
        #     return int(result["value"], 16)
        
    def write_register(self, address: int, value: int | str) -> DspApiResult:
        """Write a 16-bit value to the DSP register at the given address."""
        def __parse_value(result):
            if result is None or not isinstance(result, dict):
                error(f"Failed to write register at address {address}, result: {result}")
                return None
            
            return WriteResponse(result)
        
        return self.put("register", data={"address": hex(address), "value": hex(value)})
        
        # if result is None or not isinstance(result, dict):
        #     error(f"Failed to write register at address {address}, result: {result}")
        #     return False
        
        # response = WriteResponse(result)
        
        # if not response.success:
        #     error(f"Failed to write register at address {address}, status: {response.status}")
        #     return False
        
        # return response

    def get_volume(self, return_format: VolumeFormat = VolumeFormat.ALL) -> DspApiResult:
        def __parse_value(value: str):
            if value is None:
                return DspApiResult.from_error(f"Failed to get volume, 'value' not found in response: {result}")
            
            index = int(value, 16)

            if index is None or index < 0:
                raise ValueError("Failed to read volume from DSP memory.")
            
            if self.__volume_steps is None or len(self.__volume_steps) == 0:
                raise ValueError("Volume steps are not loaded or empty.")
            
            if index < 0 or index >= len(self.__volume_steps):
                raise ValueError(f"Volume index {index} is out of bounds (0-{len(self.__volume_steps) - 1}).")
            
            volume = VolumeValues.from_index(index)
            
            if return_format == VolumeFormat.RAW:
                return volume.raw
            elif return_format == VolumeFormat.PCT:
                return volume.pct
            elif return_format == VolumeFormat.DB:
                return volume.db
            elif return_format == VolumeFormat.ALL:
                return volume
            else:
                raise ValueError(f"invalid volume format: {return_format}")
            
        try:
            vol_param = self.schema.find_module_param("master_level", "target")
            if vol_param is None:
                error("Volume parameter not found in DSP schema.")
                return None

            # TODO: need to figure out how to dynamically determine the address, 0x008D is hardcoded for now
            # because you can see it in sigma studio
            vol_addr = ENV.get_int("VOLUME_REG_ADDR")
            return self.read_memory(vol_addr, 1, MemoryFormat.HEX, response_value_handler=__parse_value)
            # index = int(value, 16)

            # if index is None or index < 0:
            #     error("Failed to read volume from DSP memory.")
            #     return None
            
            # if self.__volume_steps is None or len(self.__volume_steps) == 0:
            #     error("Volume steps are not loaded or empty.")
            #     return None
            
            # if index < 0 or index >= len(self.__volume_steps):
            #     error(f"Volume index {index} is out of bounds (0-{len(self.__volume_steps) - 1}).")
            #     return None
            
            # raw = self.__volume_steps[index]
            # if return_format == VolumeFormat.RAW:
            #     return raw
            
            # volume = VolumeValues.from_raw(raw)
            
            # if return_format == VolumeFormat.PCT:
            #     return volume.pct
            # elif return_format == VolumeFormat.DB:
            #     return volume.db
            # elif return_format == VolumeFormat.ALL:
            #     return volume
            # else:
            #     error(f"invalid volume format: {return_format}")
            #     return 0
        except Exception as ex:
            error(f"Failed to get volume", ex)
            return DspApiResult.from_error(ex)
    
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
        
        return self.read_memory(mute_param.address, 1, MemoryFormat.INT, response_value_handler=lambda r: bool(r) if r is not None else None)
        
        # if result is None:
        #     error("Failed to read mute state from DSP memory.")
        #     return False
        
        # return bool(result) 

    def set_mute(self, mute: bool):
        mute_param = self.schema.find_module_param("hardware_mute.Mute", "ison")

        if mute_param is None:
            error("Mute parameter not found in DSP schema.")
            return False
        
        # TODO: should we save this to the profile?
        return self.write_param(mute_param, 1 if mute else 0)
    
    def get_profile(self):
        response = self.get("dspprofile")
        return response
    
    def set_profile(self, profile_file: PathType):
        profile_file = path(profile_file)
        if not profile_file.exists:
            error(f"DSP profile file {profile_file} does not exist.")
            return None
        
        return self.post("dspprofile", data={"file": profile_file.absolute})

    def get_checksum(self):
        # success response format:
        # {'format': 'checksums', 'checksum': '8258D92D6C08784C024C86A86850B5CF', 'signature': {'md5': '8258D92D6C08784C024C86A86850B5CF', 'sha1': '34CB0E4B3A68D148A82FC57A56C0D40B588ABDD1'}, 'length': {'md5': '05418725D60A4F33B358F7EB89AB5690', 'sha1': '78AA5D88CA39C19CAB35C7410B2E198F518BB6D9'}}
        return self.get("checksum", response_value_handler=lambda r: r.get("checksum", None) if isinstance(r, dict) else None)
    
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
        
        result = self.post("biquad", data=payload)
        
        if self.profile is not None and not result.is_error and not self.__applying_profile:
            self.profile.set_filter(filter_ch)
        
        return result
    
    def get_filter_enabled(self, filter_ch: DspFilterChannel, entire_bank = False):
        def __parse_value(response):
            if response is None:
                return None
            elif not isinstance(response, dict):
                error(f"Unexpected response format for get_filter_enabled: {response}")
                return None
            else:
                return FilterBypassResponse(response)
        
        if entire_bank:
            # make sure to start at the first channel if we're fetching bank mode
            filter_ch = filter_ch.parent.channels[0]
        
        return self.get("filters/bypass", query_args=[
                ("address", hex(filter_ch.biquad_start_addr)),
                ("offset", 0),
                ("bank", "true" if entire_bank else "false")
            ], response_value_handler=__parse_value)
    
    def set_filter_enabled(self, filter_ch: DspFilterChannel, enabled: bool = None, entire_bank = False):
        def __parse_value(response):
            if response is None:
                return None
            elif not isinstance(response, dict):
                error(f"Unexpected response format for get_filter_enabled: {response}")
                return None
            else:
                return FilterBypassResponse(response)
        
        if enabled is None:
            if entire_bank:
                warn(f"Enabled state is not specified for set_filter_enabled with entire_bank=True, assuming desired enable state is based on the provided filter: is_enabled={filter_ch.is_enabled}.")
            enabled = filter_ch.is_enabled
            
        if entire_bank:
            # make sure to start at the first channel if we're setting bank mode
            filter_ch = filter_ch.parent.channels[0]
        
        payload = {
            "address": hex(filter_ch.biquad_start_addr),
            "offset": 0,
            "bank": entire_bank,
            "bypassed": not enabled,
        }
        
        result = self.post("filters/bypass", data=payload, response_value_handler=__parse_value)
        
        if result is not None and not result.is_error and entire_bank:
            for ch in filter_ch.parent.channels:
                ch.is_enabled = enabled
        
        if self.profile is not None and not result.is_error and not self.__applying_profile:
            if entire_bank:
                for ch in filter_ch.parent.channels:
                    self.profile.set_filter(filter_ch)
            else:
                self.profile.set_filter(filter_ch)

        return result

    def sync_filters(self, filters: list[Filter], use_current_profile=True):
        # TODO: need to manually inform the REST API of what filters we are using so we can enable/disable them as needed.
        # simply calling the biquad api with an empty filter doesn't seem to disable the filter, it just doesn't update it. 
        # so we need to keep track of what filters are in use and disable them when they are no longer in use.
        # this should basically be a sync of the filters in the profile schema? including disabled ones?
        # should run at app startup? when profile is updated? when filters are updated?
        # also need to determine how to handle filters that are not biquads, i.e. FIR filters, etc. do those have separate endpoints? or do we just use the biquad endpoint and include the filter type in the payload?
        pass

    def set_filter(self, addr: int, filter: Filter):
        # TODO: differentiate this endpoint (and other filter endpoints) from biquad
        # and determine if they are useful or we should just use biquad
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
    
    def apply_dsp_profile(self, dsp_profile: DspProfile = None) -> bool:
        if dsp_profile is None:
            dsp_profile = self.profile
        elif dsp_profile != self.profile:
            info("DspRest updating internal profile reference to provided dsp_profile")
            self.__dsp_profile = dsp_profile
            
        self.__applying_profile = True
        results = []
        
        try:
            self.begin_transaction(mute_during=True, unmute_after=True)
            
            for key, value in dsp_profile.params.items():
                try:
                    result = None
                    
                    dsp_node = self.schema.find_node(key)
                    if dsp_node is None:
                        self.log.warn(f"DspProfile: apply_profile_to_dsp: DSP node not found for key: {key}")
                        continue
                    if isinstance(dsp_node, DspModuleParam):
                        # TODO: success here can change from True to False if any update fails/succeeds, so it may not be
                        # accurate as a result of the total operation... need to improve this logic or return a type that
                        # can indicate partial success. there are other places in the codebase like this as well.
                        result = self.write_memory(dsp_node.address, value)

                        if result is not None:
                            results.append(result)
                            if result.is_error:
                                self.log.error(f"DspProfile: apply_profile_to_dsp: Failed to update DspModuleParam for key: {key}: {result.error}")
                        else:
                            self.log.error(f"DspProfile: apply_profile_to_dsp: Failed to update DspModuleParam for key: {key}, result is None")
                    elif isinstance(dsp_node, DspFilterChannel):
                        result = self.set_biquad(dsp_node)
                        
                        if result is not None:
                            results.append(result)
                            if result.is_error:
                                self.log.error(f"DspProfile: apply_profile_to_dsp: Failed to update DspFilterChannel for key: {key}: {result.error}")
                        else:
                            self.log.error(f"DspProfile: apply_profile_to_dsp: Failed to update DspFilterChannel for key: {key}, result is None")
                        results.append(result)
                    else:
                        self.log.warn(f"DspProfile: apply_profile_to_dsp: Unsupported DSP node type for key: {key}")
                except Exception as ex:
                    self.log.error(f"DspProfile: apply_profile_to_dsp: Exception while updating DSP param for key: {key}: {str(ex)}")
                    results.append(DspApiResult.from_error(ex))
            
            result = self.commit_transaction()
            
            if result is None:
                self.log.error("DspProfile: apply_profile_to_dsp: Failed to commit transaction, result is None")
            else:
                results.append(result)
                if result.is_error:
                    self.log.error(f"DspProfile: apply_profile_to_dsp: Failed to commit transaction, error: {result.error}")
        except Exception as ex:
            results.append(DspApiResult.from_error(ex))
            self.log.error(f"DspProfile: apply_profile_to_dsp: Exception during transaction: {str(ex)}")

            if self.transaction is not None:
                self.transaction.fail(ex)
                result = DspApiResult.from_transaction_fail(self.transaction, error=ex)
                results.append(result)
            else:
                self.log.error("DspProfile: apply_profile_to_dsp: No active transaction to abandon after exception")
        finally:
            self.__applying_profile = False
        
        return results