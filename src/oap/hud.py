import threading
from beget.pi.displays import DisplayConfig, Display
import psutil
import subprocess as sp

def get_temp():
    temp = sp.getoutput("vcgencmd measure_temp")
    return "CPU Temp:%s" % temp

def get_cpu_percent():
    cpu_percent = psutil.cpu_percent(interval=2)
    return "CPU Percent: %.1f" % (cpu_percent)

def get_cpu_count():
    cpu_count = psutil.cpu_count()
    return "CPU Count: %s" % (cpu_count)

def get_ip():
    ip = sp.getoutput("hostname -I")
    return "IP: %s" % ip

class TyefiHud(Display):
    def __init__(self):
        self.timer = None
        self.display: Display = Display.create()
        print(self.display.print_settings())
        
    def start_autoupdate(self, interval = .25):
        self.timer = threading.Timer(interval, self.refresh)
        self.timer.start()
        
    def stop_autorefresh(self):
        if self.timer:
            self.timer.cancel()
            self.timer = None
        
    def refresh(self):
        self.display.clear()
        self.display.text("tyefi", 0, 0)
        self.display.text(get_cpu_percent(), 0, 16)
        self.display.text(get_temp(), 0, 32)
        self.display.text(get_ip(), 0, 48)
        self.display.render()
        
display: TyefiHud = Display.create(TyefiHud)
display.start_autoupdate()
