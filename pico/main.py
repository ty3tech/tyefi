from machine import Pin, ADC, UART, SPI
from time import sleep, ticks_ms, ticks_diff
from displays import Display
from hub_client import HubClient
from controls import Control, Button
import sys

print("Native byteorder: ", sys.byteorder)

last_err = None

led = Pin("LED")
hud = Display()
hub = None
joy = SPI(0, 100000)
cs = Pin("GP17", mode=Pin.OUT, value=1)
cs.high()

try:
    print("setting up HubClient")
    hub = HubClient()
    print("setting up joystick1")
    joy.init(firstbit=SPI.MSB, sck=Pin("GP18"), mosi=Pin("GP16"), miso=Pin("GP19"))
except Exception as ex:
    print(ex)


print("setting up controls")
but1 = Button("GP22")
all_controls: list[Control] = [but1]

last_frame = ticks_ms()
cur_frame = last_frame
elapsed = 0
total_elapsed = 0
has_res = False
res: bytearray = bytearray(3)
# cmd = bytearray([int("00000110", 2), 0, 0])
last_val = 0
chan = 0

while True:
    # update loop
    cur_frame = ticks_ms()
    elapsed = ticks_diff(last_frame, cur_frame)
    total_elapsed += elapsed
    last_frame = cur_frame
    
    hud.clear()
    
    for control in all_controls:
        control.update(elapsed)
        
    # if but1.is_down:
    if True:
        try:
            #int("00000110 00000000 00000000")
            ch = 0
            if 7 <= ch <= 0:
                raise Exception('MCP3208 channel must be 0-7: ' + str(ch))

            cmd = 128  # 1000 0000
            cmd += 64  # 1100 0000
            cmd += ((ch & 0x07) << 3)
            cs.value(0)
            # print(f"sending: {bin(cmd)} {bin(0x0)} {bin(0x0)}")
            joy.write_readinto(bytes([cmd, 0x0, 0x0]), res)
            
            # print("received:")
            # for b in res:
            #     print(bin(b))
            # print("little:")
            # for b in res:
            #     print(bin(int.from_bytes(b.to_bytes(1, "big"), "little")))
            # print("big:")
            # for b in res:
            #     print(bin(int.from_bytes(b.to_bytes(1, "little"), "big")))

            # get the 12b out of the return
            val = (res[0] & 0x01) << 11  # only B11 is here
            # print(f"val1: {bin(val)}")
            val |= res[1] << 3           # B10:B3
            # print(f"val2: {bin(val)}")
            val |= res[2] >> 5           # MSB has B2:B0 ... need to move down to LSB
            # print(f"val3: {bin(val)}")
            last_val = (val & 0x0FFF)  # ensure we are only sending 12b
            # print(f"last_val: {bin(last_val)}")

            has_res = True
            # cmd = 192 + ((chan & 0x07) << 3)
            # b = cmd.to_bytes(4, "big")
            # print(b)
            # joy.write_readinto(cmd.to_bytes(3, "big"), res)
            # print(joy.read(1, int("00000110", 2)))
            # sleep(.001)
            # print(joy.read(1, 0))
            # sleep(.001)
            # print(joy.read(1, 0))
            # res = joy.read(1, int("00000110", 2)) + joy.read(1, 0) + joy.read(1, 0)
            cs.value(1)
            # last_val = int.from_bytes(bytes([res[1] ^ int("11110000", 2), res[2]]), 'big')
            # v = int(res[1:], 2)
            print(last_val)
            hud.text(f"{last_val}", 0, 0)
        finally:
            cs.value(1)
    if has_res:
        hud.text(f"{last_val}", 0, 0)
    else:
        if but1.is_down:
            hud.text("BUTTON!", 0, 0)
        else:
            hud.text("nada", 0, 0)
    
    hud.render()
    
    # if but1.is_held:
    #     hud.text("BUT1!", 0, 0)
    # else:
    #     hud.text("nada", 0, 0)
    # render loop
    
    sleep(.01)
    
        