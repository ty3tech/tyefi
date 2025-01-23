from tyefi.__init__ import *
from tyefi.audio.mpd import MPD
import sqlite3


class Moode:
    def __init__(self, mpd: MPD=None):
        self.db = sqlite3.connect('/var/local/www/db/moode-sqlite3.db')
        self.db.row_factory = sqlite3.Row
        self.db.text_factory = str
        self.db_cursor = self.db.cursor()
        self.__mpd = mpd
        
        if self.__mpd:
            self.volume_step = self.__mpd.volume_step
        else:
            self.volume_step = 2
        # "SELECT value FROM cfg_system WHERE param IN ('volknob','volmute','amixname','mpdmixer','cardnum','volume_mpd_max')"
        self.__update_cache()
    
    def __update_cache(self):
        self.__is_muted = self.get_mute(cached=False)
        self.__volume = self.get_volume(cached=False)
        
    @property
    def volume(self):
        return self.get_volume()
    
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
    
    @property
    def is_muted(self):
        return self.get_mute()
    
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
