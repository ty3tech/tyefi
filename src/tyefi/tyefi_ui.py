from tyefi.__init__ import *
from tyefi.ui.levels import LevelsScene
from tyefi.ui.main import TyefiUI
from tyefi.ui.home import HomeScene
from tyefi.ui.channels import ChannelsScene
from tyefi.ui.eq import EqScene
from tyefi.ui.logs import LogsScene
from time import sleep

def main():
    ui = TyefiUI()
    home = HomeScene(ui)
    levels = LevelsScene(ui)
    channels = ChannelsScene(ui)
    eq_speakers12 = EqScene(ui, "spkr1-2 eq", "speaker_eq.speaker12_eq")

    logs = LogsScene(ui)

    ui.register_scene(home)
    ui.register_scene(levels)
    ui.register_scene(channels)
    ui.register_scene(eq_speakers12)
    ui.register_scene(logs)
    ui.run()
    
    info("Main thread exiting, UI and service shutting down...")
    
    exit(0)

if __name__ == "__main__":
    main()
