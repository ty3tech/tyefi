from logging import warning
from tkinter import NONE
import xml
import xml.etree
import xml.etree.ElementTree
from tyefi.__init__ import *



# <Register>
#     <Name>IC 1.SOFT_RESET</Name>
#     <Address>63632</Address>
#     <AddrIncr>0</AddrIncr>
#     <Size>2</Size>
#     <Data>0x00, 0x00, </Data>
# </Register>
class DspReg:
    def __init__(self, name: str, address: int, addr_incr: int, size: int, data: list[int]):
        self.name = name
        self.address = address
        self.addr_incr = addr_incr
        self.size = size
        self.data = data
    
    def __repr__(self):
        return f"DspReg(name={self.name}, address={self.address}, addr_incr={self.addr_incr}, size={self.size}, data={self.data})"
    
    
class DspModuleFieldProp:
    def __init__(self, field: "DspModuleField", prop_name: str, default_value):
        self.__field = field
        self.__prop_name = prop_name
        self.__default_value = default_value
        
    @property
    def field(self):
        return self.__field
    
    @property
    def prop_name(self):
        return self.__prop_name
    
    @property
    def default_value(self):
        return self.__default_value
        
    @property
    def full_name(self):
        return f"{self.__field.field_name}.{self.prop_name}"
    
    def __repr__(self):
        return f"DspModuleFieldProp(field={self.field.field_name}, prop_name={self.prop_name}, default_value={self.default_value})"
    

# <Description>Multi-Channel - Single Precision( 16 ) : Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];</Description>
class DspModuleField:
    def __init__(self, index: int, field_name: str, default_value = NONE):
        self.__index = index
        self.__field_name = field_name
        self.__default_value = default_value
        self.__props: dict[str, DspModuleFieldProp] = {}

    @property
    def field_name(self):
        return self.__field_name
    
    @property
    def default_value(self):
        return self.__default_value
    
    @property
    def index(self):
        return self.__index
    
    @property
    def props(self):
        return self.__props
    
    @property
    def has_props(self):
        return self.prop_count > 0
    
    @property
    def prop_count(self):
        return len(self.__props)
    
    def set_default_value(self, default_value):
        self.__default_value = default_value
    
    def add_prop(self, prop_name: str, default_value):
        if prop_name in self.__props:
            error(f"Prop {prop_name} already exists in field {self.field_name}")
            return
        prop = DspModuleFieldProp(self, prop_name, default_value)
        self.__props[prop_name] = prop

    def __repr__(self):
        return f"DspModuleField(field_name={self.field_name}, default_value={self.default_value}, props={self.props})"
    


# <ModuleParameter>
#     <Name>EQS300MultiS3B2_5</Name>
#     <Type>FixedPoint</Type>
#     <Address>433</Address>
#     <Value>0</Value>
#     <Size>4</Size>
#     <Data>0x00, 0x00, 0x00, 0x00, </Data>
# </ModuleParameter>
class DspModuleParam:
    def __init__(self, name: str, type_: str, address: int, value: float, size: int, data: list[int]):
        self.name = name
        self.type = type_
        self.address = address
        self.value = value
        self.size = size
        self.data = data
        
    def __eq__(self, value):
        if isinstance(value, DspModuleParam):
            return self.name == value.name and self.type == value.type and self.address == value.address \
                and self.value == value.value and self.size == value.size and self.data == value.data
        else:
            return False
    
    def __repr__(self):
        return f"DspModuleParam(name={self.name}, type={self.type}, address={self.address}, value={self.value}, size={self.size}, data={self.data})"
    
# <Module>
#     <CellName>SPDIF EQ.Invert_D_2</CellName>
#     <Algorithm>
#         <AlgoName>ALG0</AlgoName>
#         <DetailedName>EQS300Invert2</DetailedName>
#         <Description>Invert( 1 ) : OnOff[ False ];</Description>
#         <ModuleParameter>
#             <Name>EQS300Invert2invert</Name>
#             <Type>FixedPoint</Type>
#             <Address>6721</Address>
#             <Value>0</Value>
#             <Size>4</Size>
#             <Data>0x00, 0x00, 0x00, 0x00, </Data>
#         </ModuleParameter>
#     </Algorithm>
# </Module>
class DspModule:
    def __init__(self, cell_name: str, algo_name: str, detailed_name: str, description: str):
        self.cell_name = cell_name
        self.algo_name = algo_name
        self.detailed_name = detailed_name
        self.description = description
        self.params: dict[str, DspModuleParam] = {}
        self.fields: dict[str, DspModuleField] = {}
        
        # <Description>Multi-Channel - Single Precision( 16 ) : 
        # Frequency`lock[ False ],
        # Gain[ 4 ],
        # Q[ 0.8 ],
        # Boost1`max[ 10 ],
        # Boost1`min[ -10 ],
        # Boost1`res[ 20 ],
        # Boost1[ 2 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 300 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 1 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 0.6 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 80 ],Frequency2[ 1000 ],FilterEnable[ False ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 1 ],BandPassType[ 0 ],Type[ 2 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 4 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 200 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 0.8 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 5000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 0.5 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 15000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 1 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 800 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 1 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 5000 ],Frequency2[ 1000 ],FilterEnable[ False ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 2 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 8000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 1 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 1 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];</Description>
        # etc.
        
        self.ch_count = 1

        cnt_start = self.description.rfind("(", 0)

        if cnt_start > 0:
            # last_paren = self.description.rfind("(", 0, cnt_start)
            self.description = self.description[:cnt_start].strip()
            
            cnt_end = description.find(")", cnt_start)
            cnt_str = description[cnt_start + 1:cnt_end].strip()
            self.ch_count = int(cnt_str)

        fields_start = description.find(":")
        fields_str = description[fields_start + 1:].strip()
        fields = [field.strip() for field in fields_str.split(",")]
        
        for i, field in enumerate(fields):
            if field:
                parts = field.split("[")
                field_name = parts[0].strip()
                default_value = None
                
                if len(parts) > 1:
                    default_value = parts[1].rstrip("];").strip()
                    
                if default_value is not None:
                    try:
                        default_value = float(default_value)
                    except ValueError:
                        # If it cannot be converted to float, keep it as a string
                        try:
                            default_value = int(default_value)
                        except ValueError:
                            try:
                                default_value = bool(default_value)
                            except ValueError:
                                warning(f"Invalid default value '{default_value}' for field '{field_name}' in module {self.cell_name}. Keeping as string.")
                
                dsp_field: DspModuleField = self.fields.get(field_name)
                
                prop_name = None
                if "`" in field_name:
                    field_name, prop_name = field_name.split("`", 1)
                    
                if prop_name is not None:
                    if dsp_field is None:
                        dsp_field = DspModuleField(i, field_name)
                    
                    dsp_field.add_prop(prop_name, default_value)
                else:
                    if dsp_field is None:
                        dsp_field = DspModuleField(i, field_name, default_value)
                    else:
                        dsp_field.set_default_value(default_value)

                if not dsp_field.field_name in self.fields:
                    self.fields[field_name] = dsp_field
            else:
                error(ValueError(f"Invalid field in module description: '{field}' in {self.cell_name}."))

    def add_param(self, param: DspModuleParam):
        if param.name in self.params:
            existing = self.params[param.name]
            
            if existing != param:
                error(ValueError(f"Parameter {param.name} in module {self.cell_name} has different type or address than existing parameter. Existing: {existing}, New: {param}."))
            else:
                warning(f"Parameter {param.name} in module {self.cell_name} already exists with the same type and address. Ignoring new param.")
        else:
            self.params[param.name] = param


class DspIC:
    def __init__(self, name: str, partnum: str):
        self.name = name
        self.partnum = partnum
        self.__regs: list[DspReg] = []
        self.__modules: dict[str, DspModule] = {}
        
    @property
    def regs(self):
        return self.__regs
    
    @property
    def modules(self):
        return self.__modules
    
    def add_reg(self, reg: DspReg):
        # if reg.name in self.__regs:
        #     error(ValueError(f"Register {reg.name} already exists in IC {self.name}."))
        # else:
        # Register blocks can be duplicated, it is a sequence of registers/values that is run at 
        # startup, so some registers may be repeated like SOFT_RESET, HIBERNATE, START_CORE, etc.
        # therefore we don't track them as a dictionary but a list instead
        self.__regs.append(reg)
        
    def get_reg_seq(self, reg_name):
        # TODO: find all registers with the same name, and create a sequence showing the value
        # change over time
        pass
            
    def add_module(self, module: DspModule):
        if module.cell_name in self.__modules:
            error(ValueError(f"Module {module.cell_name} already exists in IC {self.name}."))
        else:
            self.__modules[module.cell_name] = module       
            
    def __repr__(self):
        return f"DspIC(name={self.name}, regs={self.__regs}, modules={self.__modules})"


class DspSchema:
    @staticmethod
    def parse(schema_file: PathType) -> "DspSchema":
        schema_file = path(schema_file)
        
        if not schema_file.exists:
            raise FileNotFoundError(f"Schema file {schema_file} does not exist.")
        
        tree = xml.etree.ElementTree.parse(schema_file.absolute)
        root = tree.getroot()
        
        if root.tag != "Schematic":
            raise ValueError(f"Invalid schema file: {schema_file}. Expected root tag 'Schematic', found '{root.tag}'.")

        ic = root[0]
        
        if ic.tag != "IC":
            raise ValueError(f"Invalid schema file: {schema_file}. Expected first child tag 'IC', found '{ic.tag}'.")
        
        schema = DspSchema(DspIC(ic.find("Name").text, ic.find("PartNumber").text))
        
        for reg in ic.findall("Register"):
            name = reg.find("Name").text
            address = int(reg.find("Address").text)
            addr_incr = int(reg.find("AddrIncr").text)
            size = int(reg.find("Size").text)
            data = [int(x, 16) for x in reg.find("Data").text.split(",") if x.strip()]
            schema.ic.add_reg(DspReg(name, address, addr_incr, size, data))
            
        for module in ic.findall("Module"):
            cell_name = module.find("CellName").text
            algo_name = module.find("Algorithm/AlgoName").text
            detailed_name = module.find("Algorithm/DetailedName").text
            description = module.find("Algorithm/Description").text
            
            dsp_module = DspModule(cell_name, algo_name, detailed_name, description)
            
            for param in module.findall("Algorithm/ModuleParameter"):
                name = param.find("Name").text
                if name.startswith(detailed_name):
                    name = name[len(detailed_name):].strip()
                if not name:
                    error(ValueError(f"Module parameter name is empty in module {cell_name}."))
                    continue
                param_type = param.find("Type").text
                address = int(param.find("Address").text)
                value = None
                if param.find("Value") is not None:
                    value = float(param.find("Value").text)
                size = int(param.find("Size").text)
                data = [int(x, 16) for x in param.find("Data").text.split(",") if x.strip()]
                
                dsp_module.add_param(DspModuleParam(name, param_type, address, value, size, data))
                
            schema.ic.add_module(dsp_module)

        return schema

    def __init__(self, ic: DspIC):
        self.__ic = ic
        
    def find_module(self, cell_name: str) -> DspModule:
        return self.ic.modules.get(cell_name)
    
    def find_module_param(self, cell_name: str, param_name: str) -> DspModuleParam:
        module = self.find_module(cell_name)
        if module:
            return module.params.get(param_name)
        return None

    def search_modules(self, cell_name: str = None, algo_name: str = None, detailed_name: str = None, description: str = None) -> list[DspModule]:
        results = []
        
        cell_name = cell_name.lower() if cell_name else None
        algo_name = algo_name.lower() if algo_name else None
        detailed_name = detailed_name.lower() if detailed_name else None
        description = description.lower() if description else None

        for module in self.ic.modules.values():
            if cell_name and module.cell_name.lower().find(cell_name) < 0:
                continue
            if algo_name and module.algo_name.lower().find(algo_name) < 0:
                continue
            if detailed_name and module.detailed_name.lower().find(detailed_name) < 0:
                continue
            if description and module.description.lower().find(description) < 0:
                continue
            results.append(module)
        
        return results
    
    @property
    def ic(self):
        return self.__ic


            

