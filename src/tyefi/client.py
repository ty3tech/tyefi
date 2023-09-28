from os import getcwd
from threading import Thread
import json
from time import sleep
from typing import Any, Callable, Iterable, Mapping
from gpiozero import Button, RotaryEncoder
import oap.Api_pb2 as oap_api
from oap.Client import Client, ClientEventHandler
from beget.core.events import EventArgs
from subprocess import call
from tyefi.common.serial import PayloadEventArgs
from tyefi.hub_host import HubHost
from tyefi.common.dto import *
from beget.core.logging import ILogWriter, ConsoleLogWriter, LogSeverities

# GPIO CONNECTIONS:
# 2,3: i2c oled display
# 23: mute button
# 24,25: volume rotary
# 6: temp sensor
# 16: fan pwn control


# oap_api.KeyEvent.KEY_TYPE_UP
# oap_api.KeyEvent.KEY_TYPE_DOWN
# oap_api.KeyEvent.KEY_TYPE_LEFT
# oap_api.KeyEvent.KEY_TYPE_RIGHT
# oap_api.KeyEvent.KEY_TYPE_SCROLL_LEFT
# oap_api.KeyEvent.KEY_TYPE_SCROLL_RIGHT
# oap_api.KeyEvent.KEY_TYPE_ENTER
# oap_api.KeyEvent.KEY_TYPE_BACK
# oap_api.KeyEvent.KEY_TYPE_HOME
# oap_api.KeyEvent.KEY_TYPE_ANSWER_CALL
# oap_api.KeyEvent.KEY_TYPE_PHONE_MENU
# oap_api.KeyEvent.KEY_TYPE_HANGUP_CALL
# oap_api.KeyEvent.KEY_TYPE_PLAY
# oap_api.KeyEvent.KEY_TYPE_TOGGLE_PLAY
# oap_api.KeyEvent.KEY_TYPE_PAUSE
# oap_api.KeyEvent.KEY_TYPE_STOP
# oap_api.KeyEvent.KEY_TYPE_PREVIOUS_TRACK
# oap_api.KeyEvent.KEY_TYPE_NEXT_TRACK
# oap_api.KeyEvent.KEY_TYPE_MEDIA_MENU
# oap_api.KeyEvent.KEY_TYPE_NAVIGATION_MENU
# oap_api.KeyEvent.KEY_TYPE_VOICE_COMMAND
# oap_api.KeyEvent.KEY_TYPE_MODE
# oap_api.KeyEvent.KEY_TYPE_TOGGLE_NIGHT_MODE
# oap_api.KeyEvent.KEY_TYPE_TOGGLE_TOPBAR
# oap_api.KeyEvent.KEY_TYPE_TOGGLE_MUTE
# oap_api.KeyEvent.KEY_TYPE_VOLUME_UP
# oap_api.KeyEvent.KEY_TYPE_VOLUME_DOWN
# oap_api.KeyEvent.KEY_TYPE_BRIGHTNESS_UP
# oap_api.KeyEvent.KEY_TYPE_BRIGHTNESS_DOWN
# oap_api.KeyEvent.KEY_TYPE_BRING_TO_FRONT

class ThreadInterruptError(Exception):
    pass        

class InterruptableThread(Thread):
    def __init__(self, target:Callable[(...), object]=None, name:str=None, args:Iterable[Any]=(), 
                 kwargs:Mapping[str,Any]=None, daemon:bool=None):
        super().__init__(target=target, name=name, args=args, kwargs=kwargs, daemon=daemon)
        
    def interrupt(self):
        raise ThreadInterruptError()


class TyefiEventHandler(ClientEventHandler):
    def __init__(self, client):
        self._id: int = 0
        self._notification_channel_id = 0
        self.client = client
        self._duck: bool = False
        self._timer = None

    def on_hello_response(self, client, message) -> None:
        print(
            "received hello response, result: {}, oap version: {}.{}, api version: {}.{}"
            .format(message.result, message.oap_version.major,
                    message.oap_version.minor, message.api_version.major,
                    message.api_version.minor))

        register_audio_focus_receiver_request = oap_api.RegisterAudioFocusReceiverRequest()
        register_audio_focus_receiver_request.name = "Audio"
        register_audio_focus_receiver_request.category = oap_api.RegisterAudioFocusReceiverRequest.AUDIO_STREAM_CATEGORY_ENTERTAINMENT
        client.send(oap_api.MESSAGE_REGISTER_AUDIO_FOCUS_RECEIVER_REQUEST, 0,
                    register_audio_focus_receiver_request.SerializeToString())
        
        register_notification_channel_request = oap_api.RegisterNotificationChannelRequest()
        register_notification_channel_request.name = "Notifications"
        register_notification_channel_request.description = "Notification channel from API example"
        client.send(oap_api.MESSAGE_REGISTER_NOTIFICATION_CHANNEL_REQUEST, 0,
                    register_notification_channel_request.SerializeToString())
        
    def on_register_audio_focus_receiver_response(self, client, message) -> None:
        print("register audio focus receiver response, result: {}, id: {}".
              format(message.result, message.id))
        self._id = message.id

    def on_audio_focus_change_response(self, client, message) -> None:
        print("audio focus change response, result: {}, id: {}".format(
            message.result, message.id))
        
    def on_register_notification_channel_response(self, client, message):
        print("register notification channel response, result: {}, icon id: {}".format(message.result, message.id))
        self._notification_channel_id = message.id

        if message.result == oap_api.RegisterNotificationChannelResponse.REGISTER_NOTIFICATION_CHANNEL_RESULT_OK:
            print("notification channel successfully registered")
            
    def show_notification(self, title:str, description:str, *, single_line:str = None, icon_file_path:str = "/home/pi/src/begotten/tyefi/assets/notification_icon.svg", sound_wav_path:str = None):
        show_notification = oap_api.ShowNotification()
        show_notification.channel_id = self._notification_channel_id
        show_notification.title = title
        show_notification.description = description
        show_notification.single_line = single_line if single_line else description

        if icon_file_path is not None:
            # with open("assets/notification_icon.svg", 'rb') as icon_file:
            with open(icon_file_path, 'rb') as icon_file:
                show_notification.icon = icon_file.read()

        if sound_wav_path is not None:
            # with open("assets/notification_sound.wav", 'rb') as sound_file:
            with open(sound_wav_path, 'rb') as sound_file:
                show_notification.sound_pcm = sound_file.read()

        self.client.send(oap_api.MESSAGE_SHOW_NOTIFICATION, 0,
                    show_notification.SerializeToString())

    def toggle_duck(self, client) -> None:
        self._duck = not self._duck

        audio_focus_change_request = oap_api.AudioFocusChangeRequest()
        audio_focus_change_request.id = self._id

        if self._duck:
            audio_focus_change_request.type = oap_api.AudioFocusChangeRequest.AUDIO_FOCUS_TYPE_DUCK
        else:
            audio_focus_change_request.type = oap_api.AudioFocusChangeRequest.AUDIO_FOCUS_TYPE_RELEASE

        client.send(oap_api.MESSAGE_AUDIO_FOCUS_CHANGE_REQUEST, 0,
                    audio_focus_change_request.SerializeToString())
        
    def send_input_key(self, input_key) -> None:
        key_event = oap_api.KeyEvent()
        key_event.key_type = input_key

        key_event.event_type = oap_api.KeyEvent.EVENT_TYPE_PRESS
        self.client.send(oap_api.MESSAGE_KEY_EVENT, 0,
                    key_event.SerializeToString())

        key_event.event_type = oap_api.KeyEvent.EVENT_TYPE_RELEASE
        self.client.send(oap_api.MESSAGE_KEY_EVENT, 0,
                    key_event.SerializeToString())

    def get_audio_focus_receiver_id(self):
        return self._id
    
    def get_notification_channel_id(self):
        return self._notification_channel_id

    def get_timer(self):
        return self._timer


class TyefiClient:
    def __init__(self):
        self.log: ILogWriter = ConsoleLogWriter(TyefiClient.__name__, LogSeverities.DEBUG)
        self.active: bool = True
        self.client = Client("tyefi")
        self.event_handler = TyefiEventHandler(self.client)
        self.msg_thread: InterruptableThread = InterruptableThread(target=self.message_loop) 
        self.mute_btn = Button(16, hold_repeat=False)
        self.back_btn = Button(27)
        self.power_btn = Button(22, hold_time=1, hold_repeat=False)
        print(f"CWD: {getcwd()}")
    
    def message_loop(self):
        self.log.info("Starting API message loop")
        
        while self.active:
            try:
                self.active = self.client.wait_for_message()
                sleep(.05)
            except ThreadInterruptError:
                self.log.notify("Message loop was aborted")
                break
            except KeyboardInterrupt:
                self.log.warn("Keyboard interrupt detected")
                break
            
    def hub_message_received(self, e: PayloadEventArgs):
        type = e.payload["dto_type"]
        
        if type == DtoTypes.media_action:
            dto = MediaAction(**e.payload)
            if dto.action == MediaActions.NextTrack:
                self.event_handler.send_input_key(oap_api.KeyEvent.KEY_TYPE_NEXT_TRACK)
    
    def __connect_api_client(self):
        self.log.info("Connecting client to OAP API...")
        self.client.set_event_handler(self.event_handler)
        
        while self.active and not self.client._connected:
            try:
                self.client.connect('127.0.0.1', 44405)
                if self.client._connected:
                    self.log.info("Successfully connected to API client")
                    self.msg_thread.start()
                    break
            except Exception as ex:
                self.log.info("Failed to connect API client, retrying in 3 seconds...", ex)
            
            sleep(3)
                
    def shutdown(self):
        self.log.notice("Performing system shutdown")
        self.active = False
        call("sudo shutdown -h now", shell=True)
        
    def navigate_back(self):
        self.event_handler.send_input_key(oap_api.KeyEvent.KEY_TYPE_BACK)
        
    def toggleMute(self):
        self.log.info("Mute toggled")
        self.event_handler.send_input_key(oap_api.KeyEvent.KEY_TYPE_TOGGLE_MUTE)
        # self.mute_btn.when_held = self.toggleMute
        # self.event_handler.show_notification("Mute", "Mute has been toggled")
        
    def run(self):
        try: 
            self.__connect_api_client()

            # hub.received.subscribe(hub, hub_message_received)
            # hub.start_listening(True)
            
            self.back_btn.when_activated = self.navigate_back
            self.mute_btn.when_activated = self.toggleMute
            self.power_btn.when_held = self.shutdown
            
            while self.active:
                try:
                    sleep(.01)
                except KeyboardInterrupt:
                    break

            if self.event_handler.get_timer() is not None:
                self.event_handler.get_timer().cancel()

            if self.event_handler.get_audio_focus_receiver_id() is not None:
                unregister_audio_focus_receiver = oap_api.UnregisterAudioFocusReceiver()
                unregister_audio_focus_receiver.id = self.event_handler.get_audio_focus_receiver_id()
                self.client.send(oap_api.MESSAGE_UNREGISTER_AUDIO_FOCUS_RECEIVER, 0,
                            unregister_audio_focus_receiver.SerializeToString())
        except Exception as ex:
            self.log.error("Unhandled exception in TyefiClient.run", ex)
        finally:
            self.active = False
            self.msg_thread.interrupt()
            self.client.disconnect()


def main():
    client = TyefiClient()
    client.run()

if __name__ == "__main__":
    main()
