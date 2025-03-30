import subprocess
import sys
import os
from typing import Coroutine

from tyefi.__init__ import *
from tyefi.clients.__init__ import *
import socketio
import eventlet
import asyncio as aio
from aiohttp import web

import time

sio = socketio.AsyncServer(async_mode='aiohttp', cors_allowed_origins=["*"])
app = web.Application()
sio.attach(app)

def safe_await(timeout_sec: float, predicate: Callable):
    start = time.time()
    while not predicate():
        time.sleep(.1)
        if time.time() - start >= timeout_sec:
            error(f"safe_await timed out without success after {timeout_sec} seconds")
            return False
    return True

async def safe_await_async(timeout_sec: float, predicate: Coroutine):
    start = time.time()
    while not await predicate():
        await aio.sleep(.1)
        if time.time() - start >= timeout_sec:
            error(f"safe_await timed out without success after {timeout_sec} seconds")
            return False
    return True
        

class CarplayMessages:
    CONNECTION = 'connection',
    VOL_UP = 'volUp',
    VOL_DOWN = 'volDown',
    VOL_CHANGE = 'volChange',
    MUTE = 'mute',
    PLAY = 'play',
    STOP = 'stop',

class CarplayClient(UIClient):
    def __init__(self, loop: aio.AbstractEventLoop, x11: X11_Manager, host="0.0.0.0", port=6666, timeout=60):
        super().__init__(loop, x11, TyefiClients.CARPLAY, [f"{TYEFI_ROOT.absolute}/bin/run_carplay.sh"])
        self.__host = host
        self.__port = port
        self.__timeout = timeout
        self.__sock_thread: threading.Thread = None
        # self.__sock = sio.AsyncSimpleClient()

        global sio
        global app
        # self.__sock = sio
        self.__server = sio
        self.__app = app
        
        self.__is_connected = False
        # self.__ui_proc: subprocess.Popen = None
        # self.__ui_start_time = None

    @sio.event
    def connect(self, sid, environ):
        info(f"CarplayClient: received connection: sid={sid}, environ={environ}")
        
    @sio.event
    def disconnect(self, sid, environ):
        info(f"CarplayClient: received disconnection: sid={sid}, environ={environ}")

    @sio.on("ping")
    def ping(self, sid, data):
        info(f"CarplayClient: received PING from sid={sid}, sending pong...")
        sio.send("pong", sid)
        
    @sio.on('*')
    def any_event(event, sid, data):
        error(f"CarplayClient: received unknown message: sid={sid}, data={data}")

    @property
    def url(self):
        return f"http://{self.__host}:{self.__port}"
    
    # def start_ui(self):
    #     self.__ui_proc = subprocess.Popen([f"{TYEFI_ROOT.absolute}/bin/run_carplay.sh"])
    #     self.__ui_start_time = time.time()
        
    #     self.__ui_proc.stdout = sys.stdout
    #     self.__ui_proc.stderr = sys.stderr
        
    # def stop_ui(self):
    #     try:
    #         if self.__ui_proc != None:
    #             self.__ui_proc.terminate()
    #             self.__ui_proc.wait(3)
    #             if self.__ui_proc.poll() != None:
    #                 warn("failed to gracefully terminate ui_proc after 3 seconds, sending kill signal")
    #                 self.__ui_proc.kill()
    #                 self.__ui_proc.wait(3)
                    
    #                 if self.__ui_proc.poll() != None:
    #                     raise Exception(f"{self.__class__.__name__} failed to terminate ui process")
    #                 else:
    #                     info("ui process terminated")
                
    #             self.__ui_proc = None
    #     except Exception as ex:
    #         error("failed to terminate ui process", ex)        
    
    def _on_start_ui(self):
        self.__ensure_connected()
        return super()._on_start_ui()
    
    def __run_sock_server(self):
        try:
            info(f"CarplayClient socket server listening on {self.__host}:{self.__port}")
            # web.run_app(self.__app, host=self.__host, port=self.__port)
            # eventlet.wsgi.server(eventlet.listen(('', 6666)), self.__app)
        except Exception as ex:
            error("unhandled exception in CarplayClient.__run_sock_server", ex)
        finally:
            info("CarplayClient socket server thread is exiting")
            self.__sock_thread = None
        # TODO: auto-restart?        
    
    def connect(self):
        try:
            if self.__is_connected:
                error("client is already connected, must disconnect first")
                return False
            
            if self.__sock_thread:
                error("CarplayClient is not running but self.__sock_thread is not null")
                if self.__sock_thread.is_alive():
                    self.__is_connected = True
                    info("CarplayClient sock_thread still alive, setting client to connected state")
                    return True
                else:
                    self.__sock_thread = None
            
            info("CarplayClient: starting socket server thread")                    
            self.__sock_thread = threading.Thread(target=self.__run_sock_server)
            self.__sock_thread.start()
            
            info("CarplayClient socket server thread launched")
            
            # if not self.__sock.connected:
            #     error("failed to connect to carplay socket")
            # else:
            #     self.__is_connected = self.__sock.connected
            #     info("socket client connected")
            #     return self.__is_connected
        except Exception as ex:
            error(f"failed to connect to carplay socket at: {self.url}")

        return False
    
    async def disconnect(self):
        try:
            if not self.__is_connected:
                error("client is not connected, must connect first")
                return False
            
            await self.__server.shutdown()
            # await self.__sock.disconnect()
            
            if not await safe_await_async(3, lambda: self.__sock_thread == None):
                error("CarplayClient sock server did not terminate after 3 seconds")
            
            # if self.__sock.connected:
            #     error("failed to disconnect from carplay socket")
            # else:
            #     self.__is_connected = self.__sock.connected
            #     info("socket client connected")
            #     return self.__is_connected
        except Exception as ex:
            error(f"failed to connect to carplay socket at: {self.url}")

        return False
    
    async def send_cmd(self, cmd, *args):
        try:
            if self.__ensure_connected():
                await self.__server.emit(cmd, args)
                # await self.__sock.call(cmd, args, self.__timeout)
                info(f"socket cmd '{cmd}' sent")
                return True
        except Exception as ex:
            error(f"failed to send cmd '{cmd}' to carplay socket")
        return False

    async def change_volume(self, volume):
        await self.send_cmd(CarplayMessages.VOL_CHANGE, volume)
        
    async def stop(self):
        await self.send_cmd(CarplayMessages.STOP)
        
    async def play(self):
        await self.send_cmd(CarplayMessages.PLAY)
        
    def __ensure_connected(self):
        if not self.__is_connected:
            self.connect()

            if not self.__is_connected:
                error("failed to connect to carplay socket")
                return False
        return True

    async def __ensure_disconnected(self):
        if self.__is_connected:
            await self.disconnect()

            if self.__is_connected:
                error("failed to disconnect from carplay socket")
                return False
        return True
    
    async def _on_dispose_async(self):
        await self.__ensure_disconnected()
        return await super()._on_dispose_async()