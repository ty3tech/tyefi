from logging import warning
from tkinter import NONE
import xml
import xml.etree
import xml.etree.ElementTree
from tyefi.__init__ import *
from ty3.linq import *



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
        existing = self.__props.get(prop_name)
        
        if existing is not None:
            error(f"Prop {prop_name} already exists in field {self.field_name}")
            return
        prop = DspModuleFieldProp(self, prop_name, default_value)
        self.__props[prop_name] = prop
        setattr(self, prop_name, default_value)

    def __repr__(self):
        return f"DspModuleField(field_name={self.field_name}, default_value={self.default_value}, props={self.props})"
    


class DspParamType(Enum):
    FIXED_POINT = "FixedPoint"
    HEX_ARRAY = "HexArray"


# <ModuleParameter>
#     <Name>EQS300MultiS3B2_5</Name>
#     <Type>FixedPoint</Type>
#     <Address>433</Address>
#     <Value>0</Value>
#     <Size>4</Size>
#     <Data>0x00, 0x00, 0x00, 0x00, </Data>
# </ModuleParameter>
class DspModuleParam:
    def __init__(self, parent: "DspModuleChannel", name: str, type_: str, address: int, value: float, size: int, data: list[int], fields: dict[str, DspModuleField] = None):
        self.__parent = parent
        self.name = name
        self.type = type_
        self.address = address
        self.value = value
        self.size = size
        self.data = data
        self.fields: dict[str, DspModuleField] = fields if fields is not None else {}
    
    @property
    def parent(self):
        return self.__parent
    
    def apply_fields(self, fields: dict[str, DspModuleField]):
        # TODO what else to do here?
        self.fields = fields
        for key in fields:
            setattr(self, key, fields[key])
        
    def __eq__(self, value):
        if isinstance(value, DspModuleParam):
            return self.name == value.name and self.type == value.type and self.address == value.address \
                and self.value == value.value and self.size == value.size and self.data == value.data
        else:
            return False
    
    def __repr__(self):
        return f"DspModuleParam(name={self.name}, type={self.type}, address={self.address}, value={self.value}, size={self.size}, data={self.data})"


class DspModuleChannel:
    def __init__(self, parent: "DspModule", name: str, detailed_name: str, description: str):
        self.__parent = parent
        self.name = name
        self.detailed_name = detailed_name
        self.description = description
        self.params: dict[str, DspModuleParam] = {}
        self.__param_fields: list[dict[str, DspModuleField]] = []
        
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
            
            cnt_end = description.find(")", cnt_start)
            cnt_str = description[cnt_start + 1:cnt_end].strip()
            self.ch_count = int(cnt_str)
            self.description = self.description[:cnt_end + 1].strip()

        fields_start = description.find(":")
        fields_str = description[fields_start + 1:].strip()
        fields = [field.strip() for field in fields_str.split(",")]
        prev_field_name = None
        prev_ch = None
        ifield = 0
        ch_fields: dict[str, DspModuleField] = {}
        
        for i, field in enumerate(fields):
            ich = i // self.ch_count
                        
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
                                warning(f"Invalid default value '{default_value}' for field '{field_name}' in module {self.parent.name}. Keeping as string.")
                
                prop_name = None
                if "`" in field_name:
                    field_name, prop_name = field_name.split("`", 1)
                    
                if ich >= len(self.__param_fields):
                    # New channel, reset the field index
                    ifield = 0
                    prev_ch = ich
                    self.__param_fields.append(ch_fields)
                    ch_fields = {}
                    
                # if field_name != prev_field_name:
                #     # Check if the field already exists in the current channel's param fields
                #     if len(self.__param_fields) <= ich:
                #         self.__param_fields.append({})
                    
                dsp_field = ch_fields.get(field_name, None)
                
                if dsp_field is None:
                    # info(f"{self.parent.name}: processing channel {ich} in module {self.__parent.name}.")
                    dsp_field = DspModuleField(ifield, field_name)
                    ch_fields[field_name] = dsp_field
                    ifield += 1
                #     info(f"{self.parent.name}: created new field '{field_name}[{ifield}]' for prop '{prop_name}' on channel {ich} in module {self.__parent.name}.")
                # else:
                #     info(f"{self.parent.name}: using existing field '{field_name}[{ifield}]' for prop '{prop_name}' on channel {ich} in module {self.__parent.name}.")
                    
                # if len(self.__param_fields) <= ich:
                #     info(f"    {self.parent.name}: creating new field '{field_name}[{ifield}]' for prop '{prop_name}' on channel {ich} in module {self.__parent.name}.")
                #     dsp_field = DspModuleField(len(self.__param_fields), field_name)
                #     self.__param_fields.append(dsp_field)
                # else:
                #     info(f"    {self.parent.name}: using existing field '{field_name}[{ifield}]' for prop '{prop_name}' on channel {ich} in module {self.__parent.name}.")
                #     dsp_field: DspModuleField = self.__param_fields[ich]
                    
                if dsp_field is not None:
                    if prop_name is not None:
                        dsp_field.add_prop(prop_name, default_value)
                    else:
                        dsp_field.set_default_value(default_value)
                else:
                    raise ValueError(f"Invalid field in Algorithm description: '{field}' in {self.__parent.name}.")
                
                prev_field_name = field_name
            else:
                error(ValueError(f"Invalid field in Algorithm description: '{field}' in {self.__parent.name}."))

    @property
    def parent(self):
        return self.__parent

    def add_param(self, param: DspModuleParam):
        if param is None:
            error(ValueError(f"Cannot add None parameter to module {self.__parent.name}."))
            return
        
        iparam = len(self.params)
        
        if param.name in self.params:
            existing = self.params[param.name]
            
            if existing != param:
                error(ValueError(f"Parameter {param.name} in module {self.__parent.name} has different type or address than existing parameter. Existing: {existing}, New: {param}."))
            else:
                warning(f"Parameter {param.name} in module {self.__parent.name} already exists with the same type and address. Ignoring new param.")
        else:
            self.params[param.name] = param
            
        if iparam < len(self.__param_fields):
            param.apply_fields(self.__param_fields[iparam])
            
        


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
    def __init__(self, parent: "DspIC", cell_name: str):
        self.__parent = parent
        self.__name = cell_name
        self.__channels: dict[str, DspModuleChannel] = {}
        
    @property
    def parent(self):
        return self.__parent
    
    @property
    def name(self):
        return self.__name
    
    @property
    def channels(self):
        return self.__channels
    
    @property
    def ch_count(self):
        return len(self.__channels)

    def add_channel(self, ch: DspModuleChannel):
        if ch.name in self.__channels:
            existing = self.__channels[ch.name]
            
            if existing != ch:
                error(ValueError(f"Channel {ch.name} in module {self.name} has different type or address than existing channel. Existing: {existing}, New: {ch}."))
            else:
                warning(f"Channel {ch.name} in module {self.name} already exists with the same type and address. Ignoring new channel.")
        else:
            self.__channels[ch.name] = ch


class DspIC:
    def __init__(self, parent: "DspSchema", name: str, partnum: str):
        self.__parent = parent
        self.name = name
        self.partnum = partnum
        self.__regs: list[DspReg] = []
        self.__modules: dict[str, DspModule] = {}
        
    @property
    def parent(self):
        return self.__parent
        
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
        if module.name in self.__modules:
            error(ValueError(f"Module {module.name} already exists in IC {self.name}."))
        else:
            self.__modules[module.name] = module       
            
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

        schema = DspSchema(schema_file)

        for ic_tag in root.findall("IC"):
            if ic_tag.tag != "IC":
                raise ValueError(f"Invalid schema file: {schema_file}. Expected first child tag 'IC', found '{ic.tag}'.")
            
            ic = DspIC(schema, ic_tag.find("Name").text, ic_tag.find("PartNumber").text)
            
            schema.add_ic(ic)
            
            for reg in ic_tag.findall("Register"):
                name = reg.find("Name").text
                address = int(reg.find("Address").text)
                addr_incr = int(reg.find("AddrIncr").text)
                size = int(reg.find("Size").text)
                data = [int(x, 16) for x in reg.find("Data").text.split(",") if x.strip()]
                ic.add_reg(DspReg(name, address, addr_incr, size, data))
                
            for module in ic_tag.findall("Module"):
                cell_name = module.find("CellName").text
                dsp_module = DspModule(ic, cell_name)
                
                for algo in module.findall("Algorithm"):
                    if algo.tag != "Algorithm":
                        error(ValueError(f"Invalid tag {algo.tag} in module {cell_name}. Expected 'Algorithm'."))
                        continue
                
                    algo_name = algo.find("AlgoName").text
                    detailed_name = algo.find("DetailedName").text
                    description = algo.find("Description").text

                    ch = DspModuleChannel(dsp_module, algo_name, detailed_name, description)
                    dsp_module.add_channel(ch)
                
                    for param in algo.findall("ModuleParameter"):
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
                        
                        ch.add_param(DspModuleParam(ch, name, param_type, address, value, size, data))
                    
                ic.add_module(dsp_module)

        return schema

    def __init__(self, schema_file: PathType=None):
        self.__file_path = schema_file
        self.__ics: dict[str, DspIC] = {}
        
    def add_ic(self, ic: DspIC):
        if ic.name in self.__ics:
            error(ValueError(f"IC {ic.name} already exists in schema."))
            return
        self.__ics[ic.name] = ic
        
    def find_module(self, cell_name: str, ic_name: str = None, ic_num: int = None) -> DspModule:
        i = 0
        for ic in self.__ics.values():
            if ic_name is not None and ic.name != ic_name:
                continue
            if ic_num is None or i == ic_num:
                if cell_name in ic.modules:
                    return ic.modules[cell_name]
            i += 1
        error(ValueError(f"Module {cell_name} not found in schema."))
        return None
    
    def find_module_params(self, mod_name: str, param_name: str, max_results=0) -> list[DspModuleParam]:
        results = []
        
        if max_results is None:
            max_results = 0
        
        module = self.find_module(mod_name)
        if module:
            for ch in module.channels.values():
                param = ch.params.get(param_name)
                if param is not None:
                    results.append(param)                
                    if max_results > 0 and len(results) >= max_results:
                        break
        else:            
            error(ValueError(f"Module {mod_name} not found in schema."))
            
        return results

    def find_module_param(self, mod_name: str, param_name: str) -> DspModuleParam:
        return first(self.find_module_params(mod_name, param_name, max_results=1))

    def search_modules(self, cell_name: str = None, algo_name: str = None, detailed_name: str = None, description: str = None) -> list[DspModule]:
        results = []
        
        cell_name = cell_name.lower() if cell_name else None
        algo_name = algo_name.lower() if algo_name else None
        detailed_name = detailed_name.lower() if detailed_name else None
        description = description.lower() if description else None

        for self.ic in self.__ics.values():
            for module in self.ic.modules.values():
                if cell_name and module.name.lower().find(cell_name) < 0:
                    continue
                if algo_name or detailed_name or description:
                    for ch in module.channels.values():
                        if algo_name and ch.name.lower().find(algo_name) < 0:
                            continue
                        if detailed_name and ch.detailed_name.lower().find(detailed_name) < 0:
                            continue
                        if description and ch.description.lower().find(description) < 0:
                            continue
                results.append(module)
        
        return results
    
    @property
    def ics(self):
        return self.__ics
    
    def __repr__(self):
        if self.__file_path:
            return f"DspSchema(file_path={self.__file_path}, ic={self.ic})"
        else:
            return f"DspSchema(ic={self.ic})"


            
if __name__ == "__main__":
    from pathlib import Path
    tyefi_root = os.environ.get("TYEFI_ROOT", None)

    if tyefi_root is None:
        raise EnvironmentError("TYEFI_ROOT environment variable is not set. Please set it to the root directory of the Tyefi project.")
    
    tyefi_root = path(tyefi_root)["dsp/projects/output/tyefi.xml"]
    if not tyefi_root.exists:
        raise FileNotFoundError(f"Tyefi schema file {tyefi_root} does not exist. Please check the TYEFI_ROOT environment variable.")
    
    schema = DspSchema.parse(tyefi_root)
    print(schema)