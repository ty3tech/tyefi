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
    def __init__(self, ui: TyefiUI, parent_scene: "TyefiSceneContainer"=None, root=None, *args, **kwargs):
        super().__init__("channels", ui, parent_scene=parent_scene, root=root, subscribed_events = [TyefiEvents.VOLUME_CHANGED, TyefiEvents.MUTE_CHANGED], *args, **kwargs)

        self.__mixer: Mixer = None
        
    def create_widgets(self):
        self.__mixer = Mixer(self)
        
        options=[("Left", 0), ("Right", 1), ("Mid", 2), ("Side", 3)]
        
        self.__mixer.create_channel(MixerChannelParams("SPEAKER 1"), 
                                        MixerOptionsParams(options=options, base_params=
                                            MixerControlParams(name="SPEAKER 1", dsp_param=DspParamRef("speaker_channel.speaker1_channel", "index"), curve=MixerCurve.INT, param_type=MixerParamType.CHANNEL)),
                                        suppress_refresh=True)
                                                
        self.__mixer.create_channel(MixerChannelParams("SPEAKER 2"), 
                                        MixerOptionsParams(options=options, base_params=
                                            MixerControlParams(name="SPEAKER 2", dsp_param=DspParamRef("speaker_channel.speaker2_channel", "index"), curve=MixerCurve.INT, param_type=MixerParamType.CHANNEL)),
                                        suppress_refresh=True)
        
        self.__mixer.create_channel(MixerChannelParams("SPEAKER 3"), 
                                        MixerOptionsParams(options=options, base_params=
                                            MixerControlParams(name="SPEAKER 3", dsp_param=DspParamRef("speaker_channel.speaker3_channel", "index"), curve=MixerCurve.INT, param_type=MixerParamType.CHANNEL)),
                                        suppress_refresh=True)

        self.__mixer.create_channel(MixerChannelParams("SPEAKER 4"), 
                                        MixerOptionsParams(options=options, base_params=
                                            MixerControlParams(name="SPEAKER 4", dsp_param=DspParamRef("speaker_channel.speaker4_channel", "index"), curve=MixerCurve.INT, param_type=MixerParamType.CHANNEL)),
                                        suppress_refresh=True)

        self.__mixer.create_channel(MixerChannelParams("SUB"), 
                                        MixerOptionsParams(options=options, base_params=
                                            MixerControlParams(name="SUB", dsp_param=DspParamRef("spdif_channel.spdif1_channel", "index"), curve=MixerCurve.INT, param_type=MixerParamType.CHANNEL)),
                                        suppress_refresh=True)

        self.__mixer.create_channel(MixerChannelParams("MIDS"), 
                                        MixerOptionsParams(options=options, base_params=
                                            MixerControlParams(name="MIDS", dsp_param=DspParamRef("spdif_channel.spdif2_channel", "index"), curve=MixerCurve.INT, param_type=MixerParamType.CHANNEL)),
                                        suppress_refresh=True)

        self.__mixer.refresh()
        
        self.log.info(f"Successfully added channel selectors to the mixer.")
