from tyefi.ui.__init__ import *



class LogScreen(UIScreen):
    def __init__(self, main: TyefiUI):
        super().__init__(main)
    
    @property
    def name(self):
        return "logs"
        
    def _on_init_ui(self):
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(0, weight=1)
       
        