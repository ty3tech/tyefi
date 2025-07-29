from tyefi.__init__ import *
from tyefi.ui.main import TyefiUI
from tyefi.ui.home import HomeScene
from time import sleep

def main():
    ui = TyefiUI()
    home = HomeScene(ui)
   
    ui.load_scene(home)
    ui.run()
    
    info("Main thread exiting, UI and service shutting down...")

if __name__ == "__main__":
    main()
