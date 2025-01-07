from tyefi.__init__ import *
import sqlite3


class Moode:
    def __init__(self):
        self.db = sqlite3.connect('/var/local/www/db/moode-sqlite3.db')
        self.db.row_factory = sqlite3.Row
        self.db.text_factory = str
        self.db_cursor = self.db.cursor()
        
    def update_volume(self, step, absolute):
        self.db_cursor.execute("SELECT value FROM cfg_system WHERE param='volknob' OR param='volume_mpd_max'")
        row = self.db_cursor.fetchone()
        current_vol = int(row['value'])
        row = self.db_cursor.fetchone()
        volume_mpd_max = int(row['value'])

        new_volume = current_vol + step

        if new_volume != absolute:
            error(f"Moode update_volume did not calculate the same volume from db state: moode_volume={new_volume}, tyefi_volume={absolute}")

        if new_volume > volume_mpd_max:
            new_volume = volume_mpd_max
        
        if new_volume > 100:
            new_volume = 100
        elif new_volume < 0:
            new_volume = 0

        self.db_cursor.execute("UPDATE cfg_system SET value='" + str(new_volume) + "' WHERE param='volknob'")
        self.db.commit()
