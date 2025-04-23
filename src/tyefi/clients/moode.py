from tyefi.__init__ import *
from tyefi.clients.__init__ import *
from tyefi.audio.mpd import MPD
from beget.core.types import IDisposable
import sqlite3
import requests as req
import subprocess


class MoodeClient(UIClient):
    def __init__(self, x11: X11_Manager, volume_step: int=2, mpd: MPD=None):
        super().__init__(x11, TyefiClients.MOODE, [TYEFI_ROOT["bin/run_moode.sh"].absolute])
        self.db = sqlite3.connect('/var/local/www/db/moode-sqlite3.db')
        self.db.row_factory = sqlite3.Row
        self.db.text_factory = str
        self.db_cursor = self.db.cursor()
        self.__mpd = mpd
        self.__uri = "http://0.0.0.0"
        self.__cmd_post = req.Request("POST", self.__uri + "/command")
        self.__cmd_get = req.Request("GET", self.__uri + "/command")
        self.__session = req.Session()
        # self.__ui_proc: subprocess.Popen = None
        
        if self.__mpd:
            self.volume_step = self.__mpd.volume_step
        else:
            self.volume_step = volume_step
        # "SELECT value FROM cfg_system WHERE param IN ('volknob','volmute','amixname','mpdmixer','cardnum','volume_mpd_max')"
        self.__update_cache()
    
    @property
    def volume(self):
        return self.get_volume()
    
    @volume.setter
    def volume(self, value):
        self.set_volume(value)
        
    @property
    def is_muted(self):
        return self.get_mute()
    
    # def run(self):
    #     if self.__ui_proc and self.__ui_proc.poll() is not None:
    #         error("Moode UI process is already running.")
    #         return
        
    #     self.__ui_proc = subprocess.Popen([TYEFI_ROOT["bin/run_moode.sh"].absolute])
    
    # def stop(self):
    #     if self.__ui_proc:
    #         try:
    #             self.__ui_proc.terminate()
    #             self.__ui_proc.wait(3)
    #             self.__ui_proc = None
    #         except Exception as ex:
    #             error("failed to gracefully terminate Moode UI process", ex)
    
    def __update_cache(self):
        self.__is_muted = self.get_mute(cached=False)
        self.__volume = self.get_volume(cached=False)

    def play(self):
        self.__get_cmd("play")
    
    def stop(self):
        self.__get_cmd("stop")
        
    async def toggle_playback(self):
        info("toggling playback")
        if self.__mpd:
            if await self.__mpd.is_playing():
                self.stop()
            else:
                self.play()
        else:
            # TODO: implement MoodeClient toggle_playback without relying on MPD
            error("MOODE: unable to determine current playback state")
    
    def get_volume(self, cached=False):
        if not cached:
            self.db_cursor.execute("SELECT value FROM cfg_system WHERE param='volknob'")
            row = self.db_cursor.fetchone()
            self.__volume = int(row['value'])
        return self.__volume
    
    def set_volume(self, value: int):
        return self.update_volume(new_volume=value)
    
    def update_volume(self, new_volume: float=None, step: float=None, is_muted: bool=None):
        self.db_cursor.execute("SELECT value FROM cfg_system WHERE param='volknob' OR param='volume_mpd_max'")
        row = self.db_cursor.fetchone()
        current_vol = int(row['value'])
        row = self.db_cursor.fetchone()
        volume_mpd_max = int(row['value'])
        
        if is_muted != None:
            if is_muted != self.get_mute():
                self.set_mute(is_muted)

        updated_volume = None
        if new_volume != None:
            updated_volume = new_volume
        elif step != None:
            updated_volume = current_vol + step
        else:
            verbose("MOODE: no volume update value provided")

        # if new_volume != absolute:
        #     error(f"Moode update_volume did not calculate the same volume from db state: moode_volume={new_volume}, tyefi_volume={absolute}")

        if updated_volume != None:
            if updated_volume > volume_mpd_max:
                updated_volume = volume_mpd_max
            
            if updated_volume > 100:
                updated_volume = 100
            elif updated_volume < 0:
                updated_volume = 0

            self.db_cursor.execute("UPDATE cfg_system SET value='" + str(updated_volume) + "' WHERE param='volknob'")
            self.db.commit()
            
            self.__volume = updated_volume
            
            if self.__mpd != None:
                self.__mpd.set_volume(updated_volume)
            
        return self.__volume
    
    def get_mute(self, cached=False):
        if not cached:
            self.db_cursor.execute("SELECT value FROM cfg_system WHERE param='volmute'")
            row = self.db_cursor.fetchone()
            value = row['value']
            self.__is_muted = value == '1'
        return self.__is_muted
    
    def set_mute(self, mute: bool):
        value = '1' if mute else '0'
        info(f"moode {'muted' if mute else 'unmuted'}")
        self.db_cursor.execute(f"UPDATE cfg_system SET value='{value}' WHERE param='volmute'")
        self.db.commit()
        self.__is_muted = mute
        return mute
    
    def toggle_mute(self):
        return self.set_mute(not self.is_muted)
    
    def __handle_cmd_response(self, rsp: req.Response, cmd: str, **kwargs):
        if rsp.ok:
            content = str(rsp.content, "utf-8")
            info(f"Moode command '{cmd}' success: {content}")
        else:
            try:
                rsp.raise_for_status()
                error(f"Moode command '{cmd}' failed with code: {rsp.status_code}")
            except req.exceptions.RequestException as ex:
                error(f"Moode command '{cmd}' failed with code: {rsp.status_code}. EXCEPTION: {ex}", ex)
        
        if cmd == "track_info":
            # TODO: parse out data responses, for example:
            track_info = rsp.json()
            return track_info
        
        return None
            
    def __post_cmd(self, cmd: str, **kwargs):
        data = ",".join(map(lambda x: f'{x[0]}={x[1]}', kwargs.items()))
        data = "," + data if not is_null_or_empty(data) else data
        self.__cmd_get.url = f"{self.__uri}/command?cmd={cmd}{data}"
        self.__cmd_post.data = f'cmd={cmd},{data}'.encode()
        return self.__handle_cmd_response(self.__session.send(self.__cmd_post.prepare()), cmd, **kwargs)
        
    def __get_cmd(self, cmd: str, **kwargs):
        data = ",".join(map(lambda x: f'{x[0]}={x[1]}', kwargs.items()))
        data = "," + data if not is_null_or_empty(data) else data
        self.__cmd_get.url = f"{self.__uri}/command?cmd={cmd}{data}"
        return self.__handle_cmd_response(self.__session.send(self.__cmd_get.prepare()), cmd, **kwargs)
    
    def _on_dispose(self):
        if self.db_cursor:
            self.db_cursor.close()
        if self.db:
            self.db.close()
        
        self.db_cursor = None
        self.db = None
    
    def _on_dispose_async(self):
        self._on_dispose()
        return super()._on_dispose_async()
        