from tyefi.dsp.__init__ import *
from tyefi.dsp.schema import *
# from tyefi.dsp.dsprest import *
import json


class DspProfile:
    def __init__(self, schema: DspSchema, checksum: str, event_mgr: TyefiEventManager, 
                auto_save: TyefiSetting, name: str=None, description: str=None, file_path: PathType=None, 
                log: LogWriter = None, log_level=DEF_LOG_LEVEL):
        self.__schema = schema
        self.__name = name
        self.__auto_save = auto_save
        self.__log = log if log is not None else LogWriter("DspProfile", log_level)
        self.__description = description
        self.__params: dict[str, float | int | bool | str | list | dict] = {}
        self.__file_path = path(file_path) if file_path is not None else None
        self.__events = event_mgr
        self.__is_modified = False
        self.__last_modified = now()
        self.__checksum = checksum
        
        if self.__file_path is not None and self.__file_path.exists:
            self.load_from_file(self.__file_path)
            
            if self.checksum != checksum:
                self.__checksum = checksum
                self.__params = {}
                raise ValueError(f"DspProfile: Checksum mismatch when loading profile from {self.__file_path}. DSP checksum: {checksum}, Profile checksum: {self.checksum}. refusing to apply profile as it may have unexpected consequences.")
        elif self.__file_path is not None:
            self.__checksum = checksum
            self.save_to_file(self.__file_path)
    
    @property
    def name(self) -> str:
        return self.__name
    
    @property
    def description(self) -> str:
        return self.__description
    
    @property
    def checksum(self) -> str:
        return self.__checksum
    
    @property
    def params(self) -> dict[str, float]:
        return self.__params
    
    @property
    def file_path(self) -> PathNode | None:
        return self.__file_path
    
    @property
    def schema(self) -> DspSchema:
        return self.__schema
    
    @property
    def auto_save(self):
        return self.__auto_save
    
    @property
    def is_modified(self) -> bool:
        return self.__is_modified
    
    @property
    def last_modified(self) -> float:
        return self.__last_modified
    
    @property
    def log(self):
        return self.__log
    
    def load_from_file(self, file_path: PathType=None):
        if file_path is None:
            file_path = self.__file_path
        
        if file_path is None:
            self.log.error("DspProfile: file_path must be provided to load profile.")
        
        file_path = path(file_path)
        
        if not file_path.exists:
            self.save_to_file(file_path)
        else:
            try:
                data = json.loads(file_path.read_all())
            except Exception as ex:
                raise ValueError(f"DspProfile: Failed to load profile from {file_path}: {str(ex)}") from ex
            
            self.__name = data.get("name", self.__name)
            self.__description = data.get("description", self.__description)
            self.__checksum = data.get("checksum", None)
            self.__params = data.get("params", {})
            
            self.__file_path = file_path
    
    def save_to_file(self, file_path: PathType=None):
        if file_path is None:
            file_path = self.__file_path
        
        if file_path is None:
            raise ValueError("DspProfile: file_path must be provided to save profile.")
        
        file_path = path(file_path)
        
        data = {
            "name": self.name,
            "description": self.description,
            "checksum": self.checksum,
            "params": self.params
        }
        
        file_path.write_text(json.dumps(data, indent=4))
        
        self.__file_path = file_path
        
        if self.__events is not None:
            self.__events.handle_event(TyefiEventArgs(TyefiEventClient.UI, TyefiEvents.DSP_PROFILE_SAVED, sender=self, profile_path=path))
    
    def set_param(self, key: str | DspModuleParam | DspParamRef, value: float | int | bool | str | list | dict = None) -> bool:
        dsp_param = None
        if isinstance(key, DspModuleParam):
            dsp_param = key
            key = dsp_param.full_name
            if value is None:
                value = dsp_param.value
        elif isinstance(key, DspParamRef):
            dsp_param = self.schema.find_module_param(key.module_name, key.param_name)
            if dsp_param is None:
                self.log.warn(f"DspProfile: set_param: DSP param not found for key: {key}")
                return False
            key = dsp_param.full_name
            if value is None:
                value = dsp_param.value
            
        if self.has_param(key):
            old_value = self.get_param(key)
        else:
            old_value = None
        
        self.__params[key] = value
        
        self.__is_modified = True
        self.__last_modified = now()
        
        if self.__events is not None:
            self.__events.handle_event(TyefiEventArgs(TyefiEventClient.UI, TyefiEvents.DSP_PARAM_CHANGED, sender=self, key=key, old_value=old_value, new_value=value))
        
        # if self.__auto_save.value and self.file_path is not None:
        #     self.save_to_file(self.file_path)
            
        # if apply_to_dsp:
        #     if dsp_param is None:
        #         dsp_param = self.schema.find_node(key)
        #         if dsp_param is None:
        #             self.log.warn(f"DspProfile: set_param: DSP node not found for key: {key}")
        #             return False
        #     return self.update_dsp_param(dsp_param)

        return True
    
    def set_filter(self, filter_ch: DspFilterChannel) -> bool:
        if filter_ch is None:
            return False
        
        key = filter_ch.full_name
        value = filter_ch.filter.to_dict(copy_biquad=True)
        
        return self.set_param(key, value)
    
    def has_param(self, key: str) -> bool:
        return key in self.__params
    
    def get_param(self, key: str, default=None):
        return self.__params.get(key, default)
    
    # def apply_to_dsp(self) -> bool:
    #     success = True
    #     self.dsp_rest.begin_transaction(mute_during=True, unmute_after=True)
        
    #     for key, value in self.__params.items():
    #         try:
    #             dsp_node = self.schema.find_node(key)
    #             if dsp_node is None:
    #                 self.log.warn(f"DspProfile: apply_profile_to_dsp: DSP node not found for key: {key}")
    #                 continue
    #             if isinstance(dsp_node, DspModuleParam) or isinstance(dsp_node, DspFilterChannel):
    #                 # TODO: success here can change from True to False if any update fails/succeeds, so it may not be
    #                 # accurate as a result of the total operation... need to improve this logic or return a type that
    #                 # can indicate partial success. there are other places in the codebase like this as well.
    #                 success = self.update_dsp_param(dsp_node)
    #                 if not success:
    #                     self.log.warn(f"DspProfile: apply_profile_to_dsp: Failed to update DSP param for key: {key}")
    #             else:
    #                 self.log.warn(f"DspProfile: apply_profile_to_dsp: Unsupported DSP node type for key: {key}")
    #         except Exception as ex:
    #             self.log.error(f"DspProfile: apply_profile_to_dsp: Exception while updating DSP param for key: {key}: {str(ex)}")
    #             success = False
        
    #     self.dsp_rest.commit_transaction()
        
    #     return success
    

    # def update_dsp_param(self, dsp_param: DspModuleParam | DspParamRef | DspFilterChannel) -> DspApiResult:
    #     if dsp_param is None:
    #         return DspApiResult.from_error("DSP param is None")
        
    #     if isinstance(dsp_param, DspParamRef):
    #         dsp_param = self.schema.find_module_param(dsp_param.module_name, dsp_param.param_name)
        
    #     if dsp_param is None:
    #         return DspApiResult.from_error("DSP param not found")
        
    #     if not self.has_param(dsp_param.full_name):
    #         return DspApiResult.from_error("DSP param not in profile")
        
    #     value = self.get_param(dsp_param.full_name)
        
    #     if value is None:
    #         return DspApiResult.from_error("DSP param value is None")

    #     dsp_param.set_value(value)
        
    #     if isinstance(dsp_param, DspFilterChannel):
    #         return self.dsp_rest.set_biquad(dsp_param)
    #     elif isinstance(dsp_param, DspModuleParam):
    #         return self.dsp_rest.write_memory(dsp_param.address, value)