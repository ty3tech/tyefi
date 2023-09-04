import threading
import json
from gpiozero import Button, RotaryEncoder
import oap.Api_pb2 as oap_api
from oap.Client import Client, ClientEventHandler
from beget.core.events import EventArgs
from common.serial import PayloadEventArgs
from hub_host import HubHost
from common.dto import *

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


class TyefiEventHandler(ClientEventHandler):
    def __init__(self):
        self._id: int = 0
        self._duck: bool = False
        self._timer = None

    def on_hello_response(self, client, message) -> None:
        print(
            "received hello response, result: {}, oap version: {}.{}, api version: {}.{}"
            .format(message.result, message.oap_version.major,
                    message.oap_version.minor, message.api_version.major,
                    message.api_version.minor))

        register_audio_focus_receiver_request = oap_api.RegisterAudioFocusReceiverRequest()
        register_audio_focus_receiver_request.name = "audio focus example"
        register_audio_focus_receiver_request.category = oap_api.RegisterAudioFocusReceiverRequest.AUDIO_STREAM_CATEGORY_ENTERTAINMENT
        client.send(oap_api.MESSAGE_REGISTER_AUDIO_FOCUS_RECEIVER_REQUEST, 0,
                    register_audio_focus_receiver_request.SerializeToString())

    def on_register_audio_focus_receiver_response(self, client, message) -> None:
        print("register audio focus receiver response, result: {}, id: {}".
              format(message.result, message.id))
        self._id = message.id

    def on_audio_focus_change_response(self, client, message) -> None:
        print("audio focus change response, result: {}, id: {}".format(
            message.result, message.id))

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
        client.send(oap_api.MESSAGE_KEY_EVENT, 0,
                    key_event.SerializeToString())

        key_event.event_type = oap_api.KeyEvent.EVENT_TYPE_RELEASE
        client.send(oap_api.MESSAGE_KEY_EVENT, 0,
                    key_event.SerializeToString())

    def get_audio_focus_receiver_id(self):
        return self._id

    def get_timer(self):
        return self._timer

client = Client("tyefi")
event_handler = TyefiEventHandler()
hub = HubHost()

def toggle_mute():
    print("mute pressed")
    event_handler.toggle_duck(client)
    
def change_volume(values, a, b):
    print("rotary changed")
    print(json.dump(values))
    
def hub_message_received(e: PayloadEventArgs):
    type = e.payload["dto_type"]
    
    if type == DtoTypes.media_action:
        dto = MediaAction(**e.payload)
        if dto.action == MediaActions.NextTrack:
            event_handler.send_input_key(oap_api.KeyEvent.KEY_TYPE_NEXT_TRACK)

def main():
    client.set_event_handler(event_handler)
    client.connect('127.0.0.1', 44405)
    
    hub.received.subscribe(hub, hub_message_received)
    hub.start_listening(True)

    # mute_btn = Button(23)
    # mute_btn.when_pressed = toggle_mute
    
    # rotor = RotaryEncoder(24, 25, .1)
    # rotor.when_rotated = change_volume

    active: bool = True
    
    while active:
        try:
            active = client.wait_for_message()
        except KeyboardInterrupt:
            break

    if event_handler.get_timer() is not None:
        event_handler.get_timer().cancel()

    if event_handler.get_audio_focus_receiver_id() is not None:
        unregister_audio_focus_receiver = oap_api.UnregisterAudioFocusReceiver()
        unregister_audio_focus_receiver.id = event_handler.get_audio_focus_receiver_id()
        client.send(oap_api.MESSAGE_UNREGISTER_AUDIO_FOCUS_RECEIVER, 0,
                    unregister_audio_focus_receiver.SerializeToString())

    client.disconnect()


if __name__ == "__main__":
    main()
