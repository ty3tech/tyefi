from tyefi.__init__ import *
from tyefi.ui.levels import LevelsScene
from tyefi.ui.main import TyefiTabScene, TyefiUI
from tyefi.ui.home import HomeScene
from tyefi.ui.channels import ChannelsScene
from tyefi.ui.eq import EqScene
from tyefi.ui.logs import LogsScene
from tyefi.ui.settings import SettingsScene
from time import sleep

def main():
    ui = TyefiUI()
    main_scene = TyefiTabScene("main", ui)
    home = HomeScene(ui, parent_scene=main_scene)
    levels = LevelsScene(ui, parent_scene=main_scene)
    channels = ChannelsScene(ui, parent_scene=main_scene)
    eq_speakers12 = EqScene(ui, "spkr1-2 eq", "speaker_eq.speaker12_eq", parent_scene=main_scene)

    logs = LogsScene(ui)
    settings = SettingsScene(ui)

    main_scene.add_tab(home)
    main_scene.add_tab(levels)
    main_scene.add_tab(channels)
    main_scene.add_tab(eq_speakers12)

    # ui.register_scene(home)
    # ui.register_scene(levels)
    # ui.register_scene(channels)
    # ui.register_scene(eq_speakers12)
    # ui.register_scene(logs)
    ui.run()
    
    info("Main thread exiting, UI and service shutting down...")
    
    exit(0)

if __name__ == "__main__":
    main()
