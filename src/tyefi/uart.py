import threading
import json
from typing import Any
from typing_extensions import override
import serial
from time import sleep
from common.serial import ISerialClient, PayloadEventArgs, SerialException
from common.dto import Dto
        
class UartClient(ISerialClient):
    def __init__(self):
        self.is_listening = False
        self.__thread = None
        super().__init__()

    @override
    def _connect(self):
        self.serial = serial.Serial("/dev/ttyS0", baudrate=9600, bytesize=8, stopbits=1, timeout=5)
    
    def send(self, dto: Dto) -> int:
        return self.serial.write(dto.serialize())
        
    def start_listening(self, create_thread: bool = False):
        if create_thread:
            if self.__thread != None:
                raise SerialException("async thread already exists")
            
            self.__thread = threading.Thread(target=self.start_listening)
            self.__thread.start()
            return
        
        if self.is_listening:
            raise SerialException("client already listening")
        
        self.is_listening = True    
        
        while self.is_listening:
            try:
                data = self.serial.readline()
                
                if data != None:
                    self._on_received(data)
                else:
                    print("failed to read data")
            except KeyboardInterrupt:
                self.is_listening = False
                break
            except Exception as ex:
                print("unhandled exception")
                print(ex)
            
        if self.__thread != None:
            self.__thread = None
            
    def stop_listening(self):
        self.is_listening = False
        
    def _on_received(self, data: bytes) -> Any:
        payload = json.loads(data)
        print("received: ", payload)
        self.received.invoke(self, PayloadEventArgs(payload))
        return payload
        