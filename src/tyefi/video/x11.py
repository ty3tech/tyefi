from tyefi.__init__ import *

import Xlib as xlib
import Xlib.protocol as xproto
import Xlib.xobject as xobj
from Xlib import X, display
from Xlib.protocol.request import *


class X11_Manager:
    def __init__(self, display:str=None):
        # if display == None:
        #     display = ":0"
        self.display = xlib.display.Display(display)
        self.__root_win = self.display.screen().root
        tree = self.__root_win.query_tree()
        
        # win = xproto.request.CreateWindow(self.display.display)
        tree2 = xproto.request.QueryTree(self.display, False)
        
        
        