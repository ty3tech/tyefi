from tyefi.ui.__init__ import *
from tyefi.ui.mixer import *
from tyefi.ui.main import *
from tyefi.dsp.schema import *


class FxScene(TyefiScene):
    def __init__(self, ui: TyefiUI, parent_scene: "TyefiSceneContainer"=None, root=None, *args, **kwargs):
        super().__init__("fx", ui, parent_scene=parent_scene, root=root, subscribed_events = [TyefiEvents.VOLUME_CHANGED, TyefiEvents.MUTE_CHANGED], *args, **kwargs)

        self.__mixer: Mixer = None
        
    def create_widgets(self):
        self.__mixer = Mixer(self)
        
        superbass = self.dspschema.find_module("SuperBass")
        
        padx = 40
        

        # self.__mixer.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        self.__mixer.refresh()
        
        # added = self.__mixer.add_bands(level_params, BandType.VOLUME)
        
        self.log.info("Successfully added volume channels to the equalizer.")
