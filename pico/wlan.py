from machine import Pin, I2C
from time import sleep
import network, socket, _thread

pin = Pin("LED", Pin.OUT)

ssid = "tyephone11"
pwd = "suckadick"

wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(ssid, pwd)

attempts = 0

while attempts < 10:
    if wlan.status() < 0 or wlan.status() >= 3:
        break
    attempts += 1
    print(f"attepting to connect to wlan {ssid}")
    sleep(1)
    
if wlan.status() != 3:
    raise RuntimeError(f"Failed to cononect to wlan {ssid}")

print(f"Connected to wlan {ssid}")
status = wlan.ifconfig()
print(f"IP address: {status[0]}")
print(f"Subnet Mask: {status[1]}")
print(f"Default Gateway: {status[2]}")
print(f"DNS Server: {status[3]}")

def start_server():
    s = socket.socket()
    s.bind("127.0.0.1:80")
    s.listen()
    print("listening on port 80")
    (conn, addr) = s.accept()
    print(f"received connection from {addr}")
    