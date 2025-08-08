from tyefi.__init__ import *
from tyefi.ui.__init__ import *
from tyefi.ui.mixer import *
from tyefi.ui.main import *
from tkinter import Canvas
import ttkbootstrap as ttk
from tyefi.dsp.schema import *


# <Module>
#     <CellName>speaker_channel.speaker4_channel</CellName>
#     <Algorithm>
#         <AlgoName>ALG0</AlgoName>
#         <DetailedName>monomuxSigma300ns1</DetailedName>
#         <Description>Mono( 4 ) : OnOff[ False ];OnOff[ False ];OnOff[ False ];OnOff[ True ];</Description>
#         <ModuleParameter>
#             <Name>monomuxSigma300ns1index</Name>
#             <Type>FixedPoint</Type>
#             <Address>6851</Address>
#             <Value>3</Value>
#             <Size>4</Size>
#             <Data>0x00, 0x00, 0x00, 0x03, </Data>
#         </ModuleParameter>
#     </Algorithm>
# </Module>


class ChannelsScene(TyefiScene):
    def __init__(self, root: TyefiUI, *args, **kwargs):
        super().__init__("channels", root, subscribed_events = [TyefiEvents.VOLUME_CHANGED, TyefiEvents.MUTE_CHANGED], *args, **kwargs)
        
        self.__mixer: Mixer = None
        
    def create_widgets(self):
        self.__mixer = Mixer(self)
        
        options=[("Left", 0), ("Right", 1), ("Mid", 2), ("Side", 3)]
        
        added = self.__mixer.create_channel("SPEAKER 1", MixerControlParams(name="SPEAKER 1", ctrl_type=MixerControlType.OPTIONS, dsp_param=DspParamRef("speaker_channel.speaker1_channel", "index"), param_type=MixerParamType.CHANNEL, options=options))
        added = self.__mixer.create_channel("SPEAKER 2", MixerControlParams(name="SPEAKER 2", ctrl_type=MixerControlType.OPTIONS, dsp_param=DspParamRef("speaker_channel.speaker2_channel", "index"), param_type=MixerParamType.CHANNEL, options=options))
        added = self.__mixer.create_channel("SPEAKER 3", MixerControlParams(name="SPEAKER 3", ctrl_type=MixerControlType.OPTIONS, dsp_param=DspParamRef("speaker_channel.speaker3_channel", "index"), param_type=MixerParamType.CHANNEL, options=options))
        added = self.__mixer.create_channel("SPEAKER 4", MixerControlParams(name="SPEAKER 4", ctrl_type=MixerControlType.OPTIONS, dsp_param=DspParamRef("speaker_channel.speaker4_channel", "index"), param_type=MixerParamType.CHANNEL, options=options))
        added = self.__mixer.create_channel("SUB", MixerControlParams(name="SUB", ctrl_type=MixerControlType.OPTIONS, dsp_param=DspParamRef("spdif_channel.spdif1_channel", "index"), param_type=MixerParamType.CHANNEL, options=options))
        added = self.__mixer.create_channel("MIDS", MixerControlParams(name="MIDS", ctrl_type=MixerControlType.OPTIONS, dsp_param=DspParamRef("spdif_channel.spdif2_channel", "index"), param_type=MixerParamType.CHANNEL, options=options))
        
        self.log.info(f"Successfully added channel selectors to the mixer.")
