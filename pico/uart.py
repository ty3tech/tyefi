from machine import Pin, UART
import _thread
import json
from common.serial import ISerialClient, PayloadEventArgs, SerialException
from common.dto import Dto

class UartClient(ISerialClient):
    def __init__(self):
        self.is_listening = False
        self.__thread_id = None
        super().__init__()

    def _connect(self):
        self.serial = UART(0, tx=Pin("GP0"), rx=Pin("GP1"), baudrate=9600, bits=8, parity=None, stop=1)
    
    def send(self, dto: Dto) -> int:
        result = self.serial.write(dto.serialize())
        return result if result else -1
        
    def start_listening(self, create_thread: bool = False):
        if create_thread:
            if self.__thread_id != None:
                raise SerialException("async thread already exists")
            
            self.__thread_id = _thread.start_new_thread(self.start_listening, (0,False))
            return
        
        if self.is_listening:
            raise SerialException("client already listening")
        
        self.is_listening = True    
        
        while self.is_listening:
            try:
                data = self.serial.readline()
                
                if data != None:
                    self._on_received(bytes(data, "utf-8"))
                else:
                    print("failed to read data")
            except KeyboardInterrupt:
                self.is_listening = False
                break
            except Exception as ex:
                print("unhandled exception")
                print(ex)
            
        if self.__thread_id != None:
            self.__thread_id = None
            
    def stop_listening(self):
        self.is_listening = False
        
    def _on_received(self, data: bytes):
        payload = json.loads(data.decode("utf-8"))
        print("received: ", payload)
        self.received.invoke(self, PayloadEventArgs(payload))
        return payload