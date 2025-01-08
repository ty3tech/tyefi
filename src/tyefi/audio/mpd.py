from tyefi.__init__ import *
from mpd.asyncio import MPDClient, MPDClientBase, mpd_command_provider
import json



class MPD:
    def __init__(self, port=6600, address="localhost", cache_status=False, cache_stats=False):
        self.__client = MPDClient()
        self.__port = port
        self.__address = address
        self.volume_step = 2
        self.__status = None
        self.__stats = None
        self.__cache_status = cache_status
        self.__cache_stats = cache_stats
        self.__unmute_volume = -1
        self.__is_muted = False

    @property
    def is_connected(self):
        return self.__client.connected
    
    async def get_volume(self):
        status = self.__status if self.__cache_status and self.__status else await self.get_status()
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
        
    async def disconnect(self):
        try:
            if self.__client.connected:
                await self.__client.disconnect()
                log("Disconnected from MPD")
                return True
        except Exception as ex:
            error("failed to disconnect MPD client")
        return False
    
    async def get_status(self) -> dict:
        result = await self.__cmd(self.__client.status)
        if result:
            self.__status = result
        return self.__status
    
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
    
    async def dispose(self):
        if self.__client.connected:
            if not await self.disconnect():
                error("failed to disconnect MPD client")
        