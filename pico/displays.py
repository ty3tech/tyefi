from machine import Pin, I2C
from ssd1306 import SSD1306_I2C
from time import sleep
import framebuf

pin = Pin("LED", Pin.OUT)

class Display:
    def __init__(self):
        self.width = 128
        self.height = 64
        self.i2c = I2C(1, scl=Pin("GP3"), sda=Pin("GP2"), freq=200000)
        self.oled = SSD1306_I2C(self.width, self.height, self.i2c)
        # self.buf = bytearray(self.width * self.height)
        # self.draw = framebuf.FrameBuffer(self.buf, self.width, self.height, framebuf.MONO_HLSB)
        self.default_color: int = 1
        self.oled.poweroff()
        self.oled.poweron()
        self.oled.fill(0)
        
    def print_settings(self):
        print(f"I2C address: {hex(self.i2c.scan()[0])}")
        print(f"I2C config: {str(self.i2c)}")
        
    def clear(self):
        self.oled.fill(0)
        
    def text(self, text:str, x: int, y: int, font = None, fill_color: int = 1) -> None:
        self.oled.text(text, x, y, fill_color if fill_color else self.default_color)
        
    def render(self):
        self.oled.show()



