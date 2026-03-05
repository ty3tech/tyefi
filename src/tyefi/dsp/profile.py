from tyefi.dsp.__init__ import *
from tyefi.dsp.schema import *
import json


class DspProfile:
    def __init__(self, schemas: DspSchemas, checksum: ChecksumPair, event_mgr: TyefiEventManager, 
                auto_save: TyefiSetting, name: str=None, description: str=None, file_path: PathType=None, 
                log: LogWriter = None, log_level=DEF_LOG_LEVEL, auto_migrate=True):
        self.__schemas = schemas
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
                # TODO: attempt to merge the existing profile into the new schema
                # keep any params that exist in the new schema and discard any params that don't exist in the new schema
                if auto_migrate:
                    self.migrate_to_schema(schemas, checksum, remove_missing_params=True)
                else:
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
    def checksum(self) -> ChecksumPair:
        return self.__checksum
    
    @property
    def params(self) -> dict[str, float]:
        return self.__params
    
    @property
    def file_path(self) -> PathNode | None:
        return self.__file_path
    
    @property
    def schemas(self) -> DspSchemas:
        return self.__schemas
    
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
    
    def migrate_to_schema(self, new_schemas: DspSchemas, new_checksum: str, new_file_path: PathType=None, remove_missing_params=True):
        for key in list(self.__params.keys()):
            node = new_schemas.orig.find_node(key)
            # TODO: type check the node? might need to track node type on the way in,
            # right now we only have params and filter channels, so we can just
            # check if the param is a dictionary (filter channel) or not (param), 
            # but if we add more node types in the future this might get more complicated
            if node is None:
                if remove_missing_params:
                    del self.__params[key]
                    self.log.warn(f"DspProfile: migrate_to_schema: Removing param {key} from profile because it does not exist in the new schema.")
                else:
                    self.log.error(f"DspProfile: migrate_to_schema: Param {key} does not exist in the new schema, but remove_missing_params is False so keeping it in the profile. This may cause issues when applying the profile to the DSP.")
            else:
                if isinstance(node, DspFilterChannel):
                    if not isinstance(self.__params[key], dict):
                        if remove_missing_params:
                            self.log.warn(f"DspProfile: migrate_to_schema: Removing param {key} from profile because it is a filter channel in the new schema, but the value in the profile is not a dictionary. This may cause issues when applying the profile to the DSP.")
                            del self.__params[key]
                        else:
                            self.log.error(f"DspProfile: migrate_to_schema: Param {key} is a filter channel in the new schema, but the value in the profile is not a dictionary. This may cause issues when applying the profile to the DSP.")
                    else:
                        self.log.info(f"DspProfile: migrate_to_schema: Keeping param {key} in profile because it exists in the new schema.")
                elif isinstance(node, DspModuleParam):
                    if isinstance(self.__params[key], dict):
                        if remove_missing_params:
                            self.log.warn(f"DspProfile: migrate_to_schema: Removing param {key} from profile because it is a module param in the new schema, but the value in the profile is a dictionary. This may cause issues when applying the profile to the DSP.")
                            del self.__params[key]
                        else:
                            self.log.error(f"DspProfile: migrate_to_schema: Param {key} is a module param in the new schema, but the value in the profile is a dictionary. This may cause issues when applying the profile to the DSP.")
                    else:
                        self.log.info(f"DspProfile: migrate_to_schema: Keeping param {key} in profile because it exists in the new schema.")
        
        self.__schemas = new_schemas
        self.__checksum = new_checksum
        self.save_to_file(new_file_path)
    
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
            self.__checksum = ChecksumPair.from_dict(data.get("checksum", None))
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
            "checksum": self.checksum.json,
            "params": self.params
        }
        
        file_path.write_text(json.dumps(data, indent=4))
        
        self.__file_path = file_path
        
        if self.__events is not None:
            self.__events.handle_event(TyefiEventArgs(TyefiEventClient.UI, TyefiEvents.DSP_PROFILE_SAVED, sender=self, profile_path=self.__file_path))
    
    def set_param(self, key: str | DspModuleParam | DspParamRef, value: float | int | bool | str | list | dict = None) -> bool:
        # TODO: if the param value is the same as the original schema value, remove the
        # param from the profile instead of updating it?
        dsp_param = None
        if isinstance(key, DspModuleParam):
            dsp_param = key
            key = dsp_param.full_name
            if value is None:
                value = dsp_param.value
        elif isinstance(key, DspParamRef):
            dsp_param = self.schemas.live.find_module_param(key.module_name, key.param_name)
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
            
        if self.schemas.is_modified(key):
            self.__params[key] = value
            
            self.__is_modified = True
            self.__last_modified = now()
            
            if self.__events is not None:
                self.__events.handle_event(TyefiEventArgs(TyefiEventClient.UI, TyefiEvents.DSP_PARAM_CHANGED, sender=self, key=key, old_value=old_value, new_value=value))
        else:
            if key in self.__params:
                del self.__params[key]
                
                self.__is_modified = True
                self.__last_modified = now()
                
                if self.__events is not None:
                    self.__events.handle_event(TyefiEventArgs(TyefiEventClient.UI, TyefiEvents.DSP_PARAM_CHANGED, sender=self, key=key, old_value=old_value, new_value=value))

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
    