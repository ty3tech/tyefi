import RPi.GPIO as gpio


SELFBOOT_PIN = 15


def set_selfboot(selfboot_enabled: bool, continuous: bool = False):
    gpio.setmode(gpio.BOARD)
    print(f"gpio_function(SELFBOOT_PIN) = {gpio.gpio_function(SELFBOOT_PIN)}")
    gpio.setup(SELFBOOT_PIN, gpio.OUT)
    print(f"gpio set to output")

    prev = None
    print(f"{'enabling' if selfboot_enabled else 'disabling'} selfboot")
    print(f"setting pin to {'HIGH' if selfboot_enabled else 'LOW'}")

    while continuous:
        gpio.output(SELFBOOT_PIN, gpio.HIGH if selfboot_enabled else gpio.LOW)
        val = gpio.input(15)
        if val:
            print("pin is HIGH!")
        elif prev == None or prev != val:
            print("pin is LOW!")
        
    gpio.cleanup()
    
def enable_selfboot(continuous: bool = False):
    set_selfboot(True, continuous)

def disable_selfboot(continuous: bool = False):
    set_selfboot(False, continuous)
    
