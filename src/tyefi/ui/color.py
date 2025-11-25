from tyefi.ui.__init__ import *
import random as rand


class Color:
    def __init__(self, 
                 name: str = None,
                 hex: str = None,
                 rgb24: int = None,
                 rgba32: int = None,
                 rgbaf: tuple[float, float, float, float] = None,
                 rgbai: tuple[int, int, int, int] = None,
                 rgbf: tuple[float, float, float] = None,
                 rgbi: tuple[int, int, int] = None):
        self.name = name
        self.r = 0.0
        self.g = 0.0
        self.b = 0.0
        self.a = 1.0
        
        if name is not None:
            # TODO: look up color by name
            pass
        if rgbaf is not None:
            self.r, self.g, self.b, self.a = rgbaf
        elif rgbai is not None:
            self.r, self.g, self.b, self.a = [x / 255.0 for x in rgbai]
        elif rgbf is not None:
            self.r, self.g, self.b = rgbf
        elif rgbi is not None:
            self.r, self.g, self.b = [x / 255.0 for x in rgbi]
        elif hex is not None:
            if hex.startswith("#"):
                hex = hex[1:]
            if len(hex) == 3:
                self.r = int(hex[0:1], 16) / 15.0
            if len(hex) == 6:
                self.r = int(hex[0:2], 16) / 255.0
                self.g = int(hex[2:4], 16) / 255.0
                self.b = int(hex[4:6], 16) / 255.0
            elif len(hex) == 8:
                self.r = int(hex[0:2], 16) / 255.0
                self.g = int(hex[2:4], 16) / 255.0
                self.b = int(hex[4:6], 16) / 255.0
                self.a = int(hex[6:8], 16) / 255.0
        elif rgb24 is not None:
            self.r = ((rgb24 >> 16) & 0xFF) / 255.0
            self.g = ((rgb24 >> 8) & 0xFF) / 255.0
            self.b = (rgb24 & 0xFF) / 255.0
        elif rgba32 is not None:
            self.r = ((rgba32 >> 24) & 0xFF) / 255.0
            self.g = ((rgba32 >> 16) & 0xFF) / 255.0
            self.b = ((rgba32 >> 8) & 0xFF) / 255.0
            self.a = (rgba32 & 0xFF) / 255.0
    
    def to_rgba_hex(self) -> str:
        """Convert the color to a hex string."""
        r = int(self.r * 255)
        g = int(self.g * 255)
        b = int(self.b * 255)
        a = int(self.a * 255)
        return f"#{r:02x}{g:02x}{b:02x}{a:02x}"
    
    def to_rgb_hex(self) -> str:
        """Convert the color to a hex string."""
        r = int(self.r * 255)
        g = int(self.g * 255)
        b = int(self.b * 255)
        return f"#{r:02x}{g:02x}{b:02x}"
    
    def to_rgb24(self) -> int:
        """Convert the color to a 24-bit RGB integer."""
        r = int(self.r * 255)
        g = int(self.g * 255)
        b = int(self.b * 255)
        return (r << 16) | (g << 8) | b
    
    def to_rgba32(self) -> int:
        """Convert the color to a 32-bit RGBA integer."""
        r = int(self.r * 255)
        g = int(self.g * 255)
        b = int(self.b * 255)
        a = int(self.a * 255)
        return (r << 24) | (g << 16) | (b << 8) | a
    
    def to_rgbaf(self) -> tuple:
        """Return the color as a tuple of floats (r, g, b, a)."""
        return (self.r, self.g, self.b, self.a)
    
    def to_rgbai(self) -> tuple:
        """Return the color as a tuple of integers (r, g, b, a)."""
        return (int(self.r * 255), int(self.g * 255), int(self.b * 255), int(self.a * 255))
    
    def to_rgbf(self) -> tuple:
        """Return the color as a tuple of floats (r, g, b)."""
        return (self.r, self.g, self.b)
    
    def to_rgbi(self) -> tuple:
        """Return the color as a tuple of integers (r, g, b)."""
        return (int(self.r * 255), int(self.g * 255), int(self.b * 255))
    
    def __eq__(self, other):
        if not isinstance(other, Color):
            return False
        return (self.r == other.r and self.g == other.g and
                self.b == other.b and self.a == other.a)
    
    def __hash__(self):
        return hash((self.r, self.g, self.b, self.a))

    def __str__(self):
        return f"Color(name={self.name}, r={self.r:.2f}, g={self.g:.2f}, b={self.b:.2f}, a={self.a:.2f})"

    def __repr__(self):
        return f"Color(name={self.name}, r={self.r:.2f}, g={self.g:.2f}, b={self.b:.2f}, a={self.a:.2f})"
    
    def __format__(self, format_spec):
        return f"Color(name={self.name}, r={self.r:.2f}, g={self.g:.2f}, b={self.b:.2f}, a={self.a:.2f})"


def color_rand(a: int | float = 1.0) -> Color:
    """Generate a random color."""
    r, g, b = (b / 255.0 for b in rand.randbytes(3))
    if isinstance(a, int):
        a = a / 255.0
    elif isinstance(a, float):
        a = max(0.0, min(1.0, a))
    else:
        raise TypeError("Alpha value must be an int or float.")
    if a < 0.0 or a > 1.0:
        raise ValueError("Alpha value must be between 0.0 and 1.0.")
    
    return Color(rgbaf=(r, g, b, a))
