from tyefi.__init__ import *
from tyefi.audio.__init__ import *
from beget.core.types import IDisposable
import alsaaudio

class PCM_TYPE(Enum):
    PLAYBACK = 0
    CAPTURE = 1

class PCM_MODE(Enum):
    NORMAL = 0
    NONBLOCK = 1
    ASYNC = 2

PCM_DEVICE_NONE = -1

PCM_ATTR_CARD = "CARD"
PCM_ATTR_DEV = "DEV"

ALSA_CARD_STATE_CLOSED = 0
ALSA_CARD_STATE_OPEN_PLAYBACK = 1
ALSA_CARD_STATE_OPEN_CAPTURE = 2
ALSA_CARD_STATE_UNKNOWN = 3

class ALSA_MixerUnit(Enum):
    RAW = alsaaudio.VOLUME_UNITS_RAW
    PERCENTAGE = alsaaudio.VOLUME_UNITS_PERCENTAGE
    DB = alsaaudio.VOLUME_UNITS_DB


class ALSA_Volcap(Enum):
    VOLUME = "Volume"
    JOINED_VOLUME = "Joined Volume"
    PLAYBACK_VOLUME = "Playback Volume"
    CAPTURE_VOLUME = "Capture Volume"
    JOINED_CAPTURE_VOLUME = "Joined Capture Volume"
    

def list_cards():
    print("Available sound cards:")
    for i in alsaaudio.card_indexes():
        (name, longname) = alsaaudio.card_name(i)
        print("  %d: %s (%s)" % (i, name, longname))

def list_mixers(kwargs):
    print("Available mixer controls:")
    for m in alsaaudio.mixers(**kwargs):
        print("  '%s'" % m)
        
def list_pcms(kwargs):
    print("Available PCM's:")
    for m in alsaaudio.pcms(**kwargs):
        print("  '%s'" % m)
        

class ALSA_Card(IDisposable):
    def __init__(self, index, name, mixers):
        super().__init__()
        self.__index = index
        self.__name = name
        self.__mixers = list(map(lambda m: ALSA_Mixer(self, m), mixers))
        self.__selected_mixer: ALSA_Mixer | None = None
        self.__pcms: list[ALSA_PCM] = []
        self.__state = ALSA_CARD_STATE_CLOSED
        self.__active_pcm = None
        
    @property
    def index(self):
        return self.__index
    
    @property
    def name(self):
        return self.__name
    
    @property
    def mixers(self):
        return self.__mixers
            
    def add_pcm(self, pcm):
        self.__pcms.append(pcm)
        
    @property
    def pcms(self):
        return self.__pcms
    
    @property
    def selected_mixer(self):
        return self.__selected_mixer
    
    def open_pcm(self, pcm, pcm_type: PCM_TYPE, mode: PCM_MODE=PCM_MODE.NORMAL):
        if self.__state != ALSA_CARD_STATE_CLOSED:
            if self.__active_pcm == None:
                error(f"Card {self.__name} is already open but no active PCM")
            else:
                error(f"Card {self.__name} is already open by PCM {self.__active_pcm}")
            return None
        
        result = alsaaudio.PCM(type=pcm_type.value, mode=mode.value, card=self.__name, cardindex=self.__index)
        
        if result == None:
            error(f"Failed to open PCM type {pcm_type} on card {self.__name}")
            return None

        if pcm_type == PCM_TYPE.PLAYBACK:
            self.__state = ALSA_CARD_STATE_OPEN_PLAYBACK
        elif pcm_type == PCM_TYPE.CAPTURE:
            self.__state = ALSA_CARD_STATE_OPEN_CAPTURE
        else:
            error(f"Invalid PCM type {pcm_type}")
            self.__state = ALSA_CARD_STATE_UNKNOWN
            
        self.__active_pcm = pcm
        
        return result
    
    def get_mixer(self, name=None, volcap:ALSA_Volcap=None):
        if name:
            for mixer in self.__mixers:
                if mixer.name == name:
                    return mixer
        if volcap:
            for mixer in self.__mixers:
                if mixer.has_volcap(volcap):
                    return mixer
        return None
    
    def select_mixer(self, name=None, volcap:ALSA_Volcap=None):
        mixer = self.get_mixer(name, volcap)
        if mixer:
            self.__selected_mixer = mixer
            return mixer
        else:
            error(f"Failed to select mixer {name}({volcap})")
            return None

    def _on_dispose(self):
        for pcm in self.pcms:
            pcm.close()
    
    def __str__(self):
        return f"{self.__index}: {self.__name}, mixers={self.__mixers}"


class ALSA_MixerControl:
    def __init__(self, mixer: "ALSA_Mixer", volcap: ALSA_Volcap, step=2):
        self.__mixer = mixer
        self.__volcap = volcap
        self.step = step
        self.units = ALSA_MixerUnit.AUTO

    @property
    def name(self):
        return self.__volcap.value
    
    def increase(self):
        pass
        
    def decrease(self):
        pass

class ALSA_Mixer:
    VOLCAP_VOLUME = "Volume"
    
    def __init__(self, card: "ALSA_Card", name: str):
        self.__name = name
        self.__card = card
        self.__mixer = None
        self.__volcaps = None
        self.__swcaps = None
        self.__is_open = False
        self.__is_muted = False
        self.__revert_volume = -1
        self.units = ALSA_MixerUnit.PERCENTAGE
        self.step = 2
    
    @property
    def name(self):
        return self.__name
    
    def open(self):
        if self.__mixer != None:
            error(f"Mixer {self.__name} is already open")
            return False
        
        try:
            self.__mixer = alsaaudio.Mixer(control=self.__name, cardindex=self.__card.index, device='default')
            self.__volcaps = self.__mixer.volumecap()
            self.__swcaps = self.__mixer.switchcap()
            
            log(f"mixer {self.__name} has caps {self.__volcaps} and {self.__swcaps}")
            
            for voltype in [ALSA_MixerUnit.PERCENTAGE, ALSA_MixerUnit.DB, ALSA_MixerUnit.RAW]:
                range = self.__mixer.getrange(pcmtype=alsaaudio.PCM_PLAYBACK, units=voltype.value)
                log(f"range for {voltype.name}({voltype.value}) units: {range}")
            
            self.__is_open = True
            
            return True
        except Exception as e:
            error(f"Failed to open mixer {self.__name}: {e}")
            self.__is_open = False
            return False
        
    @property
    def volume(self) -> int:
        if self.has_any_volcap(ALSA_Volcap.VOLUME, ALSA_Volcap.PLAYBACK_VOLUME, ALSA_Volcap.JOINED_VOLUME):
            value = self.__mixer.getvolume(pcmtype=alsaaudio.PCM_PLAYBACK, units=self.units.value)
            if isinstance(value, list) or isinstance(value, tuple):
                if len(value) > 1:
                    if value[0] != value[1]:
                        warn(f"Volume values are not equal: {value}, returning first value")
                return value[0]
            else:
                return value
                
        else:
            error(f"Mixer {self.__name} does not have volume control")
            return -1
    
    @volume.setter
    def volume(self, value: int | float):
        self.__set_volume(value)
    
    @property
    def is_muted(self):
        return self.__is_muted
    
    @is_muted.setter
    def is_muted(self, value: bool):
        if self.has_any_volcap(ALSA_Volcap.VOLUME, ALSA_Volcap.PLAYBACK_VOLUME, ALSA_Volcap.JOINED_VOLUME):
            if value:
                if not self.__is_muted:
                    self.__revert_volume = self.volume
                    self.volume = 0
                    self.__is_muted = True
                else:
                    warn(f"Mixer {self.__name} is already muted")
            else:
                if self.__is_muted:
                    if self.__revert_volume >= 0:
                        self.volume = self.__revert_volume
                    self.__is_muted = False
                    self.__revert_volume = -1
                else:
                    warn(f"Mixer {self.__name} is already unmuted")
        else:
            error(f"Mixer {self.__name} does not have volume control")
    
    def increase(self):
        self.volume = self.volume + self.step
        
    def decrease(self):
        self.volume = self.volume - self.step
        
    def __set_volume(self, value: int | float):
        if self.has_any_volcap(ALSA_Volcap.VOLUME, ALSA_Volcap.PLAYBACK_VOLUME, ALSA_Volcap.JOINED_VOLUME):
            units = self.units
            if isinstance(value, float):
                if value < 0 or value > 1.0:
                    error(f"Volume value out of range for float: {value} should be between 0.0 and 1.0")
                    return
            
            # if isinstance(value, int):
            #     if value < 0:
            #         units = ALSA_MixerUnit.DB
            #     else:
            #         units = ALSA_MixerUnit.RAW
            # elif isinstance(value, float):
            #     units = ALSA_MixerUnit.PERCENTAGE
            # else:
            #     error(f"Invalid volume value type for ALSA_MixerUnit.AUTO {type(value)}")
            #     return

            
            # if units == ALSA_MixerUnit.DB:
            #     if not isinstance(value, int):
            #         error(f"Volume value must be a int for db units")
            #         return
            #     if value < -100 or value > 0:
            #         error(f"Volume value out of range for DB units: {value} should be between -100 and 0")
            #         return
            # elif units == ALSA_MixerUnit.PERCENTAGE:
            #     if not isinstance(value, float):
            #         error(f"Volume value must be a float for percentage units")
            #         return
            #     if value < 0 or value > 1.0:
            #         error(f"Volume value out of range for percentage units: {value} should be between 0.0 and 1.0")
            #         return
            # elif units == ALSA_MixerUnit.RAW:
            #     if not isinstance(value, int):
            #         error(f"Volume value must be a int for raw units")
            #         return
                
            range = self.__mixer.getrange(pcmtype=alsaaudio.PCM_PLAYBACK, units=self.units.value)
            
            if isinstance(value, float):
                value = int(range[0] + ((range[1] - range[0]) * value))
            
            if value < range[0] or value > range[1]:
                error(f"Volume value out of range for {self.units.name} units: {value} should be between {range[0]} and {range[1]}")
                return
                        
            self.__mixer.setvolume(volume=value, pcmtype=alsaaudio.PCM_PLAYBACK, units=self.units.value)
        else:
            error(f"Mixer {self.__name} does not have volume control")
            
    def has_volcap(self, volcap: ALSA_Volcap):
        if self.__ensure_open():
            return volcap.value in self.__volcaps
        else:
            return False
    
    def has_any_volcap(self, *volcaps: list[ALSA_Volcap]):
        if self.__ensure_open():
            for volcap in volcaps:
                if volcap.value in self.__volcaps:
                    return True
        return False
    
    def has_all_volcap(self, *volcaps: list[ALSA_Volcap]):
        if self.__ensure_open():
            for volcap in volcaps:
                if not volcap.value in self.__volcaps:
                    return False
            return True
        else:
            return False
        
    def close(self):
        if self.__mixer == None:
            error(f"Mixer {self.__name} is already closed")
            return False
        self.__mixer.close()
        self.__mixer = None
        return True
    
    def __ensure_open(self):
        if not self.__is_open:
            self.open()
        return self.__is_open
    
    def __str__(self):
        return f"ALSA_Mixer<{self.name}> volcaps={self.__volcaps}"
        
        
class ALSA_PCM:
    @staticmethod
    def parse_name(desc):
        if not desc:
            return None
        if ":" in desc:
            return desc.split(":")[0]
        else:
            return desc
    
    def __init__(self, desc = None):
        self.__name = ALSA_PCM.parse_name(desc)
        self.__playback: alsaaudio.PCM | None = None
        self.__capture: alsaaudio.PCM | None = None
        self.__card: ALSA_Card | None = None
        self.__device = PCM_DEVICE_NONE
        self.__supports_playback = False
        self.__supports_capture = False
        self.attrs = dict()
        
    def parse_desc(self, desc:str, alsa: "ALSA", pcm_type: PCM_TYPE):
        if pcm_type == PCM_TYPE.PLAYBACK:
            self.__supports_playback = True
        elif pcm_type == PCM_TYPE.CAPTURE:
            self.__supports_capture = True
            
        if ":" in desc:
            tokens = desc.split(":")
            name = tokens[0]
            attrs = tokens[1].split(",")

            if self.__name == None:
                self.__name = name
            elif self.__name != name:
                error(f"Name mismatch in PCM description {desc}: {self.__name} != {name}")
                return
            
            for attr in attrs:
                kvp = attr.split("=")
                key = kvp[0]
                value = kvp[1]
                
                if key in self.attrs:
                    if self.attrs[key] != value:
                        error(f"Value mismatch in PCM description {desc}: {key}={self.attrs[key]} != {value}")
                    else:
                        log(f"key {key} already exists in PCM {self.__name}")
                else:
                    self.attrs[key] = value
                
                if key == PCM_ATTR_CARD:
                    card = alsa.get_card(name=value)
                    
                    if card:
                        if self.card:
                            if self.card != card:
                                error(f"Card mismatch in PCM description {desc}: {self.card.name} != {card.name}")
                            else:
                                log(f"PCM {self.__name} already has card {self.card.name}")
                        else:
                            self.__card = card
                            self.card.add_pcm(self)
                elif key == PCM_ATTR_DEV:
                    if self.device != PCM_DEVICE_NONE and self.device != value:
                        error(f"Device mismatch in PCM description {desc}: {self.device} != {value}")
                    else:
                        self.__device = int(value)
        else:
            self.__name = desc
    
    @property
    def name(self):
        return self.__name
    
    @property
    def playback(self):
        return self.__playback
    
    @property
    def capture(self):
        return self.__capture
    
    @capture.setter
    def capture(self, pcm):
        self.__capture = pcm
        
    @property
    def card(self):
        return self.__card
    
    @property
    def has_card(self):
        return self.card != None
    
    @property
    def device(self):
        return self.__device
    
    @property
    def has_device(self):
        return self.__device != PCM_DEVICE_NONE
    
    @property
    def supports_playback(self):
        return self.__supports_playback
    
    @property
    def supports_capture(self):
        return self.__supports_capture
        
    def open_playback(self, **kwargs):
        if not self.supports_playback:
            error(f"PCM {self.__name} does not support playback")
            return False
        
        if self.card == None:
            error(f"PCM {self.__name} has no card")
            return False
        
        if self.__playback != None:
            error(f"PCM {self.__name} is already open for playback")
            return False
        
        self.__playback = self.card.open_pcm(self, PCM_TYPE.PLAYBACK)
        
        if self.__playback == None:
            error(f"Failed to open playback PCM {self.__name}")
            return False
        
        return True
    
    def close(self):
        closed = False
        if self.__playback != None:
            self.__playback.close()
            self.__playback = None
            closed = True
        if self.__capture != None:
            self.__capture.close()
            self.__capture = None
            closed = True
        return closed
    
    def __str__(self):
        state = "closed"
        if self.__playback != None:
            state = "open_playback"
        elif self.__capture != None:
            state = "open_capture"
        
        return f"PCM<{self.__name}>: state={state}, playback={self.__supports_playback}, capture={self.__supports_capture}, card={self.__card}"
        

class ALSA(AudioDevice):
    def __init__(self):
        super().__init__(TyefiAudioModes.ALSA)
        
        __cards_indices = alsaaudio.card_indexes()
        __card_names = alsaaudio.cards()
        self.cards: list[ALSA_Card] = []
        for i in range(len(__cards_indices)):
            self.cards.append(ALSA_Card(__cards_indices[i], __card_names[i], alsaaudio.mixers(cardindex=__cards_indices[i])))
        
        __playback_pcms = alsaaudio.pcms(pcmtype=PCM_TYPE.PLAYBACK.value)
        __capture_pcms = alsaaudio.pcms(pcmtype=PCM_TYPE.CAPTURE.value)
        
        self.__selected_card: ALSA_Card = None
        self.pcms: list[ALSA_PCM] = []
        
        for desc in __playback_pcms:
            pcm = ALSA_PCM(desc)
            pcm.parse_desc(desc, self, PCM_TYPE.PLAYBACK)
            self.pcms.append(pcm)
        
        for desc in __capture_pcms:
            pcm = ALSA_PCM(desc)
            pcm.parse_desc(desc, self, PCM_TYPE.CAPTURE)
            self.pcms.append(pcm)
            
            # name = ALSA_PCM.parse_name(desc)
                
            # if name in self.pcms:
            #     pcm = self.pcms[name]
            # else:
            #     pcm = ALSA_PCM(desc)
            #     self.pcms[pcm.name] = pcm
        
            # pcm.parse_desc(desc, self, PCM_TYPE.CAPTURE)
        
        # for pcm in self.pcms:
        #     info(f"ALSA PCM loaded: {pcm}")
        #     if pcm.card:
        #         for mixer in pcm.card.mixers:
        #             info(f"    {mixer}")
        
    @property
    def selected_card(self):
        return self.__selected_card
        
    def get_card(self, index: int = -1, name: str = None):
        if index >= 0:
            for card in self.cards:
                if card.index == index:
                    return card
        if name:
            for card in self.cards:
                if card.name == name:
                    return card
        return None
    
    def select_card(self, index: int = -1, name: str = None):
        card = self.get_card(index, name)
        if card:
            self.__selected_card = card
            info(f"ALSA: selected card: {card}")
            return card
        else:
            error(f"Failed to select card {name}({index})")
            return None
        
    def configure(self, card_name: str = None, card_index: int = -1, vol_mixer: str = None):
        if card_name or card_index >= 0:
            self.select_card(card_index, card_name)
        if vol_mixer:
            if self.__ensure_selected():
                self.__selected_card.select_mixer(vol_mixer)
            else:
                error("Failed to select a card to configure the mixer for")
    
    def _get_volume(self):
        if self.__ensure_selected():
            return self.__selected_card.selected_mixer.volume
        else:
            return None
        
    def _set_volume(self, value):
        if self.__ensure_selected():
            self.__selected_card.selected_mixer.volume = value
            return self.__selected_card.selected_mixer.volume 
        else:
            return None
    
    def _get_is_muted(self):
        if self.__ensure_selected():
            return self.__selected_card.selected_mixer.is_muted
        
    def _set_is_muted(self, value):
        if self.__ensure_selected():
            self.__selected_card.selected_mixer.is_muted = value
            return self.__selected_card.selected_mixer.is_muted
        else:
            return None
        
    def __ensure_selected(self):
        if not self.__selected_card:
            self.select_card(0)
            if not self.__selected_card:
                return False
        return True
    
    def dispose(self):
        for card in self.cards:
            card.dispose()
            