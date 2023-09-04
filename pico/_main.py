import json
from micropython import mem_info
from machine import Pin, ADC, UART
from time import sleep
from displays import Display
import _thread
from common.dto import *

last_err = None

led = Pin("LED")
hud = Display()

an_in = ADC(Pin("GP26", Pin.IN))
dig_in = Pin("GP27", Pin.IN)
but1 = Pin("GP22", Pin.IN, Pin.PULL_DOWN)

class Payload(dict):
    next_id: int = 0
    
    def __init__(self, dig, analog):
        super().__init__()
        self["id"] = Payload.next_id
        Payload.next_id += 1
        self["dig"] = dig
        self["analog"] = analog

def serial_comm(a, b):
    try:
        uart = UART(0, tx=Pin("GP0"), rx=Pin("GP1"), baudrate=9600, bits=8, parity=None, stop=1)
        uart.init(timeout=5)
    except Exception as ex:
        print(f"failed to create UART: {ex}")
        return
    
    while True:
        try:
            # led.on()
            
            payload = Payload(dig_in.value(), an_in.read_u16()) 
            # payload = type("", (), {
            #     'bright_digital': photo_dig.value(),
            #     'bright_analog': photo_analog.read_u16(),
            #     })()
            pl_str = json.dumps(payload)
            print(f"sending: {pl_str}")
            
            uart.write(bytes(pl_str + "\n", "utf-8"))
            sleep(.2)
            
            while True:
                # TODO: uart.readline() actually returns bytes, not string, so encoding to bytes and back to string here is a waste
                rec = uart.readline()
                
                if rec is None:
                    break
                
                ack = json.loads(rec)
                # ack = bytes(rec, "utf-8").decode("utf-8").rstrip('\n') if rec else None
                
                if ack is None:
                    print("failed to parse ack to json")
                else:
                    print(f"received ack: {ack['id']}")
                    # if ack is "ack":
                    #     print("ack received")
                    # else:
                    #     print(f"error received: {ack}")
                
        except KeyboardInterrupt:
            break
        except UnicodeError as ex:
            last_err = ex
            print(f"unhandled UnicodeError: {json.dumps(last_err)}") 
            for i in last_err.args:
                print(f"arg{i}: {last_err.args[i]}")
        except any as ex:
            last_err = ex
            print(f"unhandled exception of type: {last_err.__class__.__name__}")    
        finally:
            # led.off()
            sleep(3)
    
_thread.start_new_thread(serial_comm, (0, 0))

dig = 0
analog = 0
last_dig = 0
last_analog = 0
but_press = 0
ANALOG_MAX = 65535

while True:
    hud.clear()
    
    but_press = but1.value()
    
    if but_press:
        payload = MediaAction
        
        dig = dig_in.value()
        analog = an_in.read_u16()
        
        if dig == 1 and last_dig == 0:
            led.on()
        elif dig == 0 and last_dig == 1:
            led.off()
        
        hud.text(f"INPUT", 0, 0)
        hud.text(f"digital: {dig}", 0, 16)
        hud.text(f"analog: {analog}", 0, 24)
        # hud.text(f"mem: {mem_info(True)}", 0, 32)
        if last_err != None:
            hud.text(f"last_err: {last_err}", 0, 32)
            last_err = None
            
        if dig == 1:
            hud.text("SOUND!", 0, 56)
    else:
        hud.text("nada", 40, 28)
        
    hud.render()
    sleep(.01)