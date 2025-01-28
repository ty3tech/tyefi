from tyefi.__init__ import *
from mpd.asyncio import MPDClient, MPDClientBase, mpd_command_provider
import json


class MPD_STATE(Enum):
    STOP = "stop"
    PLAY = "play"
    PAUSE = "pause"
    IDLE = "idle"


class MPD:
    def __init__(self, port=6600, address="localhost"):
        self.__client = MPDClient()
        self.__port = port
        self.__address = address
        self.volume_step = 2
        self.__status = None
        self.__stats = None
        self.__unmute_volume = -1
        self.__is_muted = False

    @property
    def is_connected(self):
        return self.__client.connected
    
    async def is_playing(self, update_value: bool=None):
        if update_value != None:
            if update_value == True:
                await self.play()
            else:
                await self.stop()
        return await self.__is_in_state(MPD_STATE.PLAY)
    
    async def is_paused(self, update_value: bool=None):
        if update_value != None:
            if update_value == True:
                if not self.__is_in_state(MPD_STATE.PAUSE):
                    await self.toggle_pause()
            else:
                if self.__is_in_state(MPD_STATE.PAUSE):
                    await self.toggle_pause()
        status = await self.get_status(cached=False)
        return status["state"] == MPD_STATE.PAUSE
    
    async def get_volume(self, cached=True):
        status = await self.get_status(cached)
        if status is None:
            error("failed to get MPD status")
            return -1
        if "volume" in status:
            return int(status["volume"])
        return -1
    
    async def set_volume(self, value: int):
        if value < 0 or value > 100:
            error("Volume out of range, should be between 0 and 100")
            return False
        try:
            await self.__cmd(self.__client.setvol, value)
            await self.get_status()
            return True
        except Exception as ex:
            error(f"failed to set volume to {value}", ex)
            return False
        
    async def stop(self):
        return await self.__cmd(self.__client.stop)
    
    async def play(self):
        return await self.__cmd(self.__client.play)
    
    async def toggle_playback(self):
        if await self.is_playing():
            await self.stop()
        else:
            await self.play()            
    
    async def toggle_pause(self):
        return await self.__cmd(self.__client.pause)
    
    async def increase_volume(self):
        current = await self.get_volume()
        return await self.set_volume(current + self.volume_step)
    
    async def decrease_volume(self):
        current = await self.get_volume()
        return await self.set_volume(current - self.volume_step)
    
    async def set_mute(self, is_muted):
        if is_muted and not self.__is_muted:
            self.__unmute_volume = await self.get_volume()
            self.__is_muted = True
            await self.set_volume(0)
            info("MPD muted")
        elif self.__is_muted and not is_muted:
            if self.__unmute_volume > 0:
                await self.set_volume(self.__unmute_volume)
            else:
                warn(f"MPD unmute but __unmute_volume={self.__unmute_volume}")
                await self.set_volume(self.volume_step)
            self.__is_muted = False
            self.__unmute_volume = -1
            info("MPD unmuted")
        else:
            warn("MPD set_mute: no change")
    
    @property
    def is_muted(self):
        return self.__is_muted
    
    async def set_mute(self, is_muted):
        if is_muted and not self.__is_muted:
            self.__unmute_volume = await self.get_volume()
            self.__is_muted = True
            await self.set_volume(0)
            info("MPD muted")
        elif self.__is_muted and not is_muted:
            if self.__unmute_volume > 0:
                await self.set_volume(self.__unmute_volume)
            else:
                warn(f"MPD unmute but __unmute_volume={self.__unmute_volume}")
                await self.set_volume(self.volume_step)
            self.__is_muted = False
            self.__unmute_volume = -1
            info("MPD unmuted")
        else:
            warn("MPD set_mute: no change")
    
    @property
    def is_muted(self):
        return self.__is_muted
    
    async def connect(self):
        try:
            if self.__client.connected:
                error("MPD client already connected")
                return False
            
            await self.__client.connect(self.__address, self.__port)
            log(f"Connected to MPD version: {self.__client.mpd_version}")
            
            return True
        except Exception as e:
            print("Connection failed:", e)
            return False
        
    def disconnect(self):
    def disconnect(self):
        try:
            if self.__client.connected:
                self.__client.disconnect()
                self.__client.disconnect()
                log("Disconnected from MPD")
                return True
        except Exception as ex:
            error("failed to disconnect MPD client", ex)
            error("failed to disconnect MPD client", ex)
        return False
    
    async def get_status(self, cached: bool=True) -> dict:
        if self.__status != None and cached:
            return self.__status
        
        result = await self.__cmd(self.__client.status)
        if result:
            self.__status = result
            info(f"MPD STATUS:\n{self.__status}")
        return self.__status
    
    async def __get_state(self):
        status = await self.get_status(cached=False)
        return status["state"]
    
    async def __is_in_state(self, state):
        return await self.__get_state() == state
    
    
    # status schema:
    # {'volume': '54', 'repeat': '0', 'random': '0', 'single': '0', 'consume': '0', 'partition': 'default', 
    # 'playlist': '12', 'playlistlength': '27', 'mixrampdb': '0', 'state': 'stop', 'song': '1', 
    # 'songid': '2', 'nextsong': '2', 'nextsongid': '3'}
    async def get_stats(self) -> dict:
        result = await self.__cmd(self.__client.stats)
        if result:
            self.__stats = result
        return self.__stats
        
    async def __cmd(self, cmd, *args, **kwargs):
        if await self.__ensure_connected():
            try:
                return await cmd(*args, **kwargs)
            except Exception as ex:
                error(f"Command error: {cmd}", ex)
        return None
    
    async def __ensure_connected(self):
        if not self.__client.connected:
            return await self.connect()
        return True
    
    def dispose(self):
    def dispose(self):
        if self.__client.connected:
            self.disconnect()
            self.disconnect()
        