from tyefi.__init__ import *
from beget.core.types import IDisposable



class AudioDevice(IDisposable):
    def __init__(self, audio_mode: TyefiAudioModes):
        super().__init__()
        self.__mode = audio_mode
        self.__is_active = False
    
    @property
    def audio_mode(self) -> TyefiAudioModes:
        return self.__mode
    
    @property
    def min_volume(self) -> float:
        return 0.0
    
    @property
    def max_volume(self) -> float:
        return 100
    
    @property
    def volume_step(self) -> int:
        return 2
    
    def get_volume(self) -> int | float:
        return self._get_volume()
    
    def _get_volume(self) -> int | float:
        raise NotImplementedError()
    
    def set_volume(self, value: int | float):
        if value > self.max_volume:
            value = self.max_volume
        elif value < self.min_volume:
            value = self.min_volume
        updated_volume = self._set_volume(value)
        if updated_volume == None or updated_volume < 0:
            warn(f"{self.__class__.__name__}._set_volume did not return updated volume")
            updated_volume = self.get_volume()
        return updated_volume        
    
    def adjust_volume(self, adjust_amt: int | float):
        return self.set_volume(self.get_volume() + adjust_amt)
    
    def increase_volume(self):
        return self.set_volume(self.get_volume() + self.volume_step)
        
    def decrease_volume(self):
        return self.set_volume(self.get_volume() - self.volume_step)
        
    def _set_volume(self, value: int | float) -> int:
        raise NotImplementedError()
    
    def get_is_muted(self) -> bool:
        return self._get_is_muted()
    
    def _get_is_muted(self) -> bool:
        raise NotImplementedError()
    
    def set_is_muted(self, value: bool):
        self._set_is_muted(value)
        
    def _set_is_muted(self, value: bool):
        raise NotImplementedError()
    
    