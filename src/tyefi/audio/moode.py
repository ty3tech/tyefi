from tyefi.__init__ import *
from tyefi.clients.__init__ import *
from tyefi.audio.mpd import MPD
from beget.core.types import IDisposable
import sqlite3
import requests as req
import subprocess


class MoodeClient(UI_Client):
    def __init__(self, x11: X11_Manager, mpd: MPD=None):
        super().__init__(x11, TyefiUI.MOODE, [TYEFI_ROOT["bin/run_moode.sh"].absolute])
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
            self.volume_step = 2
        # "SELECT value FROM cfg_system WHERE param IN ('volknob','volmute','amixname','mpdmixer','cardnum','volume_mpd_max')"
        self.__update_cache()
    
    @property
    def volume(self):
        return self.get_volume()
        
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
        info("toggleing playback")
        if await self.__mpd.is_playing():
            self.stop()
        else:
            self.play()
    
    def get_volume(self, cached=False):
        if not cached:
            self.db_cursor.execute("SELECT value FROM cfg_system WHERE param='volknob'")
            row = self.db_cursor.fetchone()
            self.__volume = int(row['value'])
        return self.__volume
        
    def update_volume(self, step):
        self.db_cursor.execute("SELECT value FROM cfg_system WHERE param='volknob' OR param='volume_mpd_max'")
        row = self.db_cursor.fetchone()
        current_vol = int(row['value'])
        row = self.db_cursor.fetchone()
        volume_mpd_max = int(row['value'])

        new_volume = current_vol + step

        # if new_volume != absolute:
        #     error(f"Moode update_volume did not calculate the same volume from db state: moode_volume={new_volume}, tyefi_volume={absolute}")

        if new_volume > volume_mpd_max:
            new_volume = volume_mpd_max
        
        if new_volume > 100:
            new_volume = 100
        elif new_volume < 0:
            new_volume = 0

        self.db_cursor.execute("UPDATE cfg_system SET value='" + str(new_volume) + "' WHERE param='volknob'")
        self.db.commit()
        
        self.__volume = new_volume
        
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
        