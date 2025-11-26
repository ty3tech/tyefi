from tyefi.__init__ import *
from tyefi.ui.levels import LevelsScene
from tyefi.ui.main import TyefiTabScene, TyefiUI
from tyefi.ui.home import HomeScene
from tyefi.ui.channels import ChannelsScene
from tyefi.ui.eq import EqScene
from tyefi.ui.logs import LogsScene
from time import sleep

def main():
    ui = TyefiUI()
    main_scene = TyefiTabScene("main", ui)
    home = HomeScene(ui, root=main_scene.tabs)
    levels = LevelsScene(ui, root=main_scene.tabs)
    channels = ChannelsScene(ui, root=main_scene.tabs)
    eq_speakers12 = EqScene(ui, "spkr1-2 eq", "speaker_eq.speaker12_eq", root=main_scene.tabs)

    logs = LogsScene(ui)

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
