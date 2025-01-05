from tyefi.__init__ import *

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


class ALSA_Volcap(Enum):
    VOLUME = "Volume"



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
        

class ALSA_Card:
    def __init__(self, index, name, mixers):
        self.__index = index
        self.__name = name
        self.__mixers = list(map(lambda m: ALSA_Mixer(self, m), mixers))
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

    def dispose(self):
        for pcm in self.pcms:
            pcm.close()
    
    def __str__(self):
        return f"{self.__index}: {self.__name}, mixers={self.__mixers}"



class ALSA_Mixer:
    VOLCAP_VOLUME = "Volume"
    
    def __init__(self, card: "ALSA_Card", name: str):
        self.__name = name
        self.__card = card
        self.__mixer = None
        self.__volcaps = None
        self.__swcaps = None
        self.__is_open = False
    
    @property
    def name(self):
        return self.__name
    
    def open(self):
        if self.__mixer != None:
            error(f"Mixer {self.__name} is already open")
            return False
        
        try:
            self.__mixer = alsaaudio.Mixer(self.__name)
            self.__volcaps = self.__mixer.volumecap()
            self.__swcaps = self.__mixer.switchcap()
            
            log(f"mixer {self.__name} has caps {self.__volcaps} and {self.__swcaps}")
            
            self.__is_open = True
            
            return True
        except Exception as e:
            error(f"Failed to open mixer {self.__name}: {e}")
            self.__is_open = False
            return False
    
    def set_volume(self, volume):
        if self.has_volcap(ALSA_Volcap.VOLUME):
            self.__mixer.setvolume(volume)
        else:
            error(f"Mixer {self.__name} does not have volume control")
        
    def has_volcap(self, volcap: ALSA_Volcap):
        self.__ensure_open()
        return volcap.value in self.__volcaps
        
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
                        self.__device = value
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
        
        return f"{self.__name}: state={state}, playback={self.__supports_playback}, capture={self.__supports_capture}, card={self.__card}"
        

class ALSA:
    def __init__(self):
        __cards_indices = alsaaudio.card_indexes()
        __card_names = alsaaudio.cards()
        self.cards: list[ALSA_Card] = []
        for i in __cards_indices:
            self.cards.append(ALSA_Card(i, __card_names[i], alsaaudio.mixers(cardindex=i)))
        
        __playback_pcms = alsaaudio.pcms(pcmtype=PCM_TYPE.PLAYBACK.value)
        __capture_pcms = alsaaudio.pcms(pcmtype=PCM_TYPE.CAPTURE.value)
        
        self.pcms = dict()
        
        for desc in __playback_pcms:
            pcm = ALSA_PCM(desc)
            pcm.parse_desc(desc, self, PCM_TYPE.PLAYBACK)
            self.pcms[pcm.name] = pcm
        
        for desc in __capture_pcms:
            name = ALSA_PCM.parse_name(desc)
                
            if name in self.pcms:
                pcm = self.pcms[name]
            else:
                pcm = ALSA_PCM(desc)
                self.pcms[pcm.name] = pcm
        
            pcm.parse_desc(desc, self, PCM_TYPE.CAPTURE)
        
        for name in self.pcms:
            print(self.pcms[name])
        
        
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
    
    def dispose(self):
        for card in self.cards:
            card.dispose()
            