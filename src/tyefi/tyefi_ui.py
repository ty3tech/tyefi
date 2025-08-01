from tyefi.__init__ import *
from tyefi.ui.levels import LevelsScene
from tyefi.ui.main import TyefiUI
from tyefi.ui.home import HomeScene
from tyefi.ui.channels import ChannelsScene
from time import sleep

def main():
    ui = TyefiUI()
    home = HomeScene(ui)
    levels = LevelsScene(ui)
    channels = ChannelsScene(ui)

    ui.register_scene(home)
    ui.register_scene(levels)
    ui.register_scene(channels)
    # ui.show_scene("home")
    ui.run()
    
    info("Main thread exiting, UI and service shutting down...")

if __name__ == "__main__":
    main()
