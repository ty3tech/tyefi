from tyefi.__init__ import *
from tyefi.ui.levels import LevelsScene
from tyefi.ui.main import TyefiTabScene, TyefiUI
from tyefi.ui.home import HomeScene
from tyefi.ui.channels import ChannelsScene
from tyefi.ui.eq import EqScene
from tyefi.ui.delay import DelayScene
from tyefi.ui.fx import FxScene
from tyefi.ui.logs import LogsScene
from tyefi.ui.settings import SettingsScene
from tyefi.ui.dsp import DspScene
from tyefi.ui.tools import ToolsScene
from time import sleep

def main():
    ui = TyefiUI()
    main_scene = TyefiTabScene("main", ui)
    home = HomeScene(ui, parent_scene=main_scene)
    levels = LevelsScene(ui, parent_scene=main_scene)
    channels = ChannelsScene(ui, parent_scene=main_scene)
    eq_master = EqScene(ui, "EQ", "master_eq.master_eq", parent_scene=main_scene)
    eq_speakers12 = EqScene(ui, "sp12", "speaker_eq.speaker12_eq", parent_scene=main_scene)
    eq_speakers34 = EqScene(ui, "sp34", "speaker_eq.speaker34_eq", parent_scene=main_scene)
    eq_spdif1 = EqScene(ui, "mid", "spdif_eq.spdif1_eq", parent_scene=main_scene)
    eq_spdif2 = EqScene(ui, "low", "spdif_eq.spdif2_eq", parent_scene=main_scene)
    delay = DelayScene(ui, parent_scene=main_scene)
    fx = FxScene(ui, parent_scene=main_scene)
    
    
    # EQ_TARGET_MASTER = "master_eq.master_eq"
    # EQ_TARGET_ROOM_COMP = "room_compensation.room_comp"
    # EQ_TARGET_SPEAKER12_EQ = "speaker_eq.speaker12_eq"
    # EQ_TARGET_SPEAKER34_EQ = "speaker_eq.speaker34_eq"
    # EQ_TARGET_SPDIF1_EQ = "spdif_eq.spdif1_eq"
    # EQ_TARGET_SPDIF2_EQ = "spdif_eq.spdif2_eq"

    logs = LogsScene(ui)
    settings = SettingsScene(ui)
    dsp = DspScene(ui)
    tools = ToolsScene(ui)

    main_scene.add_tab(home)
    main_scene.add_tab(levels)
    main_scene.add_tab(channels)
    main_scene.add_tab(eq_master)
    main_scene.add_tab(eq_speakers12)
    main_scene.add_tab(eq_speakers34)
    main_scene.add_tab(eq_spdif1)
    main_scene.add_tab(eq_spdif2)
    main_scene.add_tab(delay)
    main_scene.add_tab(fx)
    ui.run()
    
    info("Main thread exiting, UI and service shutting down...")
    
    exit(0)

if __name__ == "__main__":
    main()
