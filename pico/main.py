from machine import Pin, ADC, UART
from time import sleep, ticks_ms, ticks_diff
from displays import Display
from hub_client import HubClient
from controls import Control, Button

last_err = None

led = Pin("LED")
hud = Display()

try:
    print("setting up HubClient")
    hub = HubClient()
except Exception as ex:
    print(ex)


print("setting up controls")
but1 = Button("GP22")
all_controls: list[Control] = [but1]

last_frame = ticks_ms()
cur_frame = last_frame
elapsed = 0
total_elapsed = 0

while True:
    # update loop
    cur_frame = ticks_ms()
    elapsed = ticks_diff(last_frame, cur_frame)
    total_elapsed += elapsed
    last_frame = cur_frame
    
    hud.clear()
    
    for control in all_controls:
        control.update(elapsed)
        
    if but1.is_held:
        hud.text("BUT1!", 0, 0)
    else:
        hud.text("nada", 0, 0)
    # render loop
    hud.render()
    
    sleep(.05)
    
        