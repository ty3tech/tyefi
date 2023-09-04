from machine import Pin

class Control:
    next_id = 0
    
    def __init__(self):
        self.id = Control.next_id
        Control.next_id += 1

    def update(self, elapsed):
        pass
    
class Button(Control):
    def __init__(self, pin):
        super().__init__()
        self.pin = Pin(pin, Pin.IN, Pin.PULL_DOWN)
        self.is_down: bool = self.pin.value() == 1
        self.was_pressed: bool = False
        self.was_released: bool = False
        self.is_held: bool = self.is_down
        self.press_elapsed = 0
        
    def update(self, elapsed):
        self.is_down = self.pin.value() == 1
        self.is_held = self.was_pressed == False and self.is_down == True
        self.was_released = self.is_down == False and (self.was_pressed or self.is_held)
        self.was_pressed = self.is_down == True and (self.was_pressed == False and self.is_held == False)
        
        if self.was_pressed:
            self.press_elapsed = 0
        
        if self.is_held:
            self.press_elapsed += elapsed