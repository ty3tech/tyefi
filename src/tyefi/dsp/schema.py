import xml
import xml.etree
import xml.etree.ElementTree
from typing import Protocol, runtime_checkable

from tyefi.dsp.filters import *
from tyefi.dsp.__init__ import *
from ty3.linq import *
from ty3.events import Event



class SchemaSearchDirection(Enum):
    DOWN = "down"
    UP = "up"
    BOTH = "both"




class DspSchemaNode:
    def __init__(self, parent: "DspSchemaNode", name: str):
        self.__parent = parent
        self.__name = name
        self.__schema = None

    @property
    def parent(self):
        return self.__parent
    
    @property
    def child_nodes(self) -> list["DspSchemaNode"]:
        return []
    
    @property
    def schema(self) -> "DspSchema":
        if self.__schema is None:
            parent = self.parent
            
            while parent is not None:
                if isinstance(parent, DspSchema):
                    self.__schema = parent
                    break
                parent = parent.parent
        return self.__schema
    
    @property
    def is_read_only(self):
        return self.schema.is_read_only if self.schema else False
    
    @property
    def sample_rate(self):
        return self.schema.sample_rate if self.schema else DEFAULT_SAMPLE_RATE
    
    def _verify_writeable(self):
        if self.is_read_only:
            raise ValueError(f"Cannot set value of read-only node: {self.full_name}")

    @property
    def name(self):
        return self.__name

    @property
    def full_name(self):
        return f"{self.parent.full_name}.{self.name}" if self.parent else self.name
    
    def find_node(self, fullname: str, direction: SchemaSearchDirection = SchemaSearchDirection.BOTH) -> "DspSchemaNode":
        # if we're searching both, search up first since there's a higher chance of it being a shorter traversal?
        if direction in (SchemaSearchDirection.BOTH, SchemaSearchDirection.UP):
            parent = self.parent
            
            while parent is not None:
                if parent.full_name == fullname:
                    return parent
                
                for child in parent.child_nodes:
                    if child.full_name == fullname:
                        return child
                
                parent = parent.parent
        
        if direction in (SchemaSearchDirection.BOTH, SchemaSearchDirection.DOWN):
            for child in self.child_nodes:
                if child.full_name == fullname:
                    return child
                
                result = child.find_node(fullname, direction=SchemaSearchDirection.DOWN)
                
                if result is not None:
                    return result

        return None

    def __eq__(self, other):
        if not isinstance(other, DspSchemaNode):
            return False
        
        if self.full_name != other.full_name:
            return False

        if type(self) != type(other):
            return False
        
        return True


# <Register>
#     <Name>IC 1.SOFT_RESET</Name>
#     <Address>63632</Address>
#     <AddrIncr>0</AddrIncr>
#     <Size>2</Size>
#     <Data>0x00, 0x00, </Data>
# </Register>
class DspReg(DspSchemaNode):
    def __init__(self, parent: "DspIC", name: str, address: int, addr_incr: int, size: int, data: list[int]):
        super().__init__(parent, name)
        self.address = address
        self.addr_incr = addr_incr
        self.size = size
        self.data = data
    
    def __repr__(self):
        return f"DspReg(name={self.name}, address={self.address}, addr_incr={self.addr_incr}, size={self.size}, data={self.data})"




class DspParamRef:
    def __init__(self, module_name: str, param_name: str, max_results = None):
        self.module_name = module_name
        self.param_name = param_name
        self.max_results = max_results


DspValue = float | int | bool | str | None


class DspValueNode(DspSchemaNode):
    def __init__(self, parent: DspSchemaNode, name: str, value: DspValue):
        super().__init__(parent, name)
        self.__value = value
        self.__on_value_changed: Event = Event("on_value_changed", source=self)
    
    @property
    def on_value_changed(self) -> Event:
        return self.__on_value_changed

    @property
    def value(self) -> DspValue:
        return self.__value
    @value.setter
    def value(self, new_value: DspValue):
        self._verify_writeable()
        old_value = self.__value
        self.__value = new_value
        self.on_value_changed.emit(node=self, old_value=old_value, new_value=new_value)

    def get_float(self, default_value: float = None):
        try:
            if self.value is None:
                return default_value
            elif isinstance(self.value, float):
                return self.value
            return float(self.value)
        except Exception as ex:
            error(f"{type(self).__name__}[{self.full_name}] value is not convertible to a float: {self.value}", ex)
            return default_value
    
    def get_int(self, default_value: int = None):
        try:
            if self.value is None:
                return default_value
            elif isinstance(self.value, int):
                return self.value
            elif isinstance(self.value, str):
                return int(self.value, 0)
            elif isinstance(self.value, bool):
                return 1 if self.value else 0
            else:
                return int(self.value)
        except Exception as ex:
            error(f"{type(self).__name__}[{self.full_name}] value is not convertible to an int: {self.value}", ex)
            return default_value
    
    def get_bool(self, default_value: bool = None):
        if self.value is not None:
            if self.value is None:
                return default_value
            elif isinstance(self.value, bool):
                return self.value
            elif isinstance(self.value, str):
                if self.value.lower() in ["true", "1", "yes"]:
                    return True
                elif self.value.lower() in ["false", "0", "no"]:
                    return False
                else:
                    error(f"{type(self).__name__}[{self.full_name}] Invalid boolean value '{self.value}' for parameter {self.name}. Expected 'true', 'false', '1', or '0'.", ex)
                    return None
            else:
                return bool(self.value)
        else:
            return default_value
    
    def get_str(self, default_value: str = None):
        try:
            if self.value is None:
                return default_value
            elif isinstance(self.value, str):
                return self.value
            else:
                warn(f"{type(self).__name__}[{self.full_name}] value is not a string, attempting to convert to string: {self.value}")
                return str(self.value)
        except Exception as ex:
            error(f"{type(self).__name__}[{self.full_name}] value is not convertible to a string: {self.value}", ex)
            return default_value

    def __eq__(self, other):
        if not super().__eq__(other):
            return False
        
        if self.value != other.value:
            return False
        
        return True
    
    
# DspModuleFieldProp represents an attribute of a DspModuleField which, but really is treated
# as a separate field. This structure simply helps tie together those attributes with
# the associated field to create a more intuitive interface for accessing those attributes. 
# For example, an EQ filter's "Boost" field may represent the current value of the boost,
# but it also has associated attributes such as "max", "min", and "res" which represent 
# the maximum boost, minimum boost, and boost resolution respectively. This class helps 
# tie those attributes together with the main "Boost" field to make it easier to access and manage those related parameters.
# ==== EXAMPLE SCHEMA ====
# <Description>Multi-Channel - Single Precision( 16 ) : Frequency`lock[ False ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],etc.
class DspModuleFieldProp(DspValueNode):
    def __init__(self, parent: "DspModuleField", prop_name: str, value):
        super().__init__(parent, prop_name, value)

    @property
    def parent(self) -> "DspModuleField":
        return super().parent
        
    def __repr__(self):
        return f"DspModuleFieldProp(full_name={self.full_name}, value={self.value})"
    


# DspModuleField represents a static (precompiled, cannot be changed at runtime) field
# at the Algorithm level. These fields may be a single set of unique fields that apply
# to the entire algo, or a repeating set of fields that apply to each channel. 
# For example, a 3-band EQ may have 3 sets of identical fields (Freq, Gain, Q) that apply to each band, 
# and the field names would be something like "Frequency1", "Frequency2", "Frequency3", etc. The prop_name parameter can be used to link these fields to a shared property that can be edited in the UI, such as "Frequency" for all three frequency fields. This allows the UI to display a single "Frequency" property that applies to all three fields, while still maintaining the individual field values for each channel.
# ==== EXAMPLE SCHEMA ====
# <Description>Multi-Channel - Single Precision( 16 ) : Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];</Description>
class DspModuleField(DspValueNode):
    @staticmethod
    def __parse_field(self, field_str: str) -> tuple[str, str, any]:
        parts = field_str.split("[")
        field_name = parts[0].strip()
        value = None
        
        if len(parts) > 1:
            value = parts[1].rstrip("]").strip()
            
        if value is not None:
            # <Description>RotaryVol( 1 ) : Value[ 20 ],Coefficients[ 0 $ 0.0313 $ 0.0625 $ 0.0938 $ 0.125 $ 0.1563 $ 0.1875 $ 0.2188 $ 0.25 $ 0.2813 $ 0.3125 $ 0.3438 $ 0.375 $ 0.4063 $ 0.4375 $ 0.4688 $ 0.5 $ 0.5313 $ 0.5625 $ 0.5938 $ 0.625 $ 0.6563 $ 0.6875 $ 0.7188 $ 0.75 $ 0.7813 $ 0.8125 $ 0.8438 $ 0.875 $ 0.9063 $ 0.9375 $ 0.9688 $ 1 ];</Description>
            if value.find("$") > 0:
                # If the value contains a dollar sign, it is a list of coefficients, or similar
                value = [float(v) for v in value.split("$") if v.strip()]
            else:
                try:
                    value = float(value)
                except ValueError:
                    # If it cannot be converted to float, keep it as a string
                    try:
                        value = int(value)
                    except ValueError:
                        try:
                            if value.lower() == "true":
                                value = True
                            elif value.lower() == "false":
                                value = False
                            else:
                                value = str(value)
                        except ValueError:
                            warn(f"Invalid default value '{value}' for field '{field_name}' in channel {self.full_name}. Keeping as string.")
        
        prop_name = None
        if "`" in field_name:
            field_name, prop_name = field_name.split("`", 1)

        return (field_name.strip(), prop_name.strip() if prop_name else None, value)
    
    @staticmethod
    def parse_fields(parent: "DspModuleAlgo | DspModuleChannel", fields_str: str) -> "list[DspModuleField]":
        field_values = []
        prop_values = []
        fields: dict[str, DspModuleField] = {}
        field_strs = None
        
        if fields_str.find(";") >= 0:
            warn(f"Field string for channel {parent.full_name} contains semicolons, which may indicate multiple field groups. Only the first group will be parsed. Full string: {fields_str}")
            field_groups = fields_str.split(";", 1)
            field_strs = []
            for field_group in field_groups:
                field_strs.extend(field_group.split(","))
        else:
            field_strs = fields_str.split(",")
            
        for field_str in field_strs:
            field_str = field_str.strip()
            if not field_str:
                continue
            
            try:
                field_values.append(DspModuleField.__parse_field(None, field_str))
            except Exception as ex:
                error(f"Error parsing field string '{field_str}': {ex}")
        
        for field_value in field_values:
            if field_value[1] is not None:
                prop_values.append(field_value)
            else:
                fields[field_value[0]] = DspModuleField(parent, len(fields), field_value[0], field_value[2])
        
        for prop_value in prop_values:
            if not prop_value[0] in fields:
                # info(f"Property '{prop_value[1]}' defined for non-existent field '{prop_value[0]}' in channel {parent.full_name}. Creating new field for it.")
                fields[prop_value[0]] = DspModuleField(parent, len(fields), prop_value[0], prop_value[2])
            fields[prop_value[0]].add_prop(prop_value[1], prop_value[2])
        
        return list(fields.values())
        
    def __init__(self, parent: "DspModuleAlgo | DspModuleChannel", index: int, field_name: str, value = None):
        super().__init__(parent, field_name, value)
        self.__parent = parent
        self.__index = index
        self.__name = field_name
        self.__props: list[DspModuleFieldProp] = []

    @property
    def parent(self) -> "DspModuleChannel":
        return super().parent
    
    @property
    def index(self) -> int:
        return self.__index
    
    @property
    def props(self) -> list[DspModuleFieldProp]:
        return self.__props
    
    @property
    def has_props(self) -> bool:
        return self.props is not None and len(self.props) > 0
    
    def get_prop(self, name: str):
        for prop in self.props:
            if prop.name.casefold() == name.casefold():
                return prop
        return None

    def get_prop_value(self, name: str, default_value = None):
        prop = self.get_prop(name)
        return prop.value if prop is not None else default_value

    def set_value(self, value):
        self.value = value
    
    def add_prop(self, prop_name: str, value):
        prop = DspModuleFieldProp(self, prop_name, value)
        self.props.append(prop)
        setattr(self, prop_name, value)
        return prop

    def __repr__(self):
        return f"DspModuleField(field_name={self.name}, prop={self.prop if self.prop else '(none)'}, value={self.value})"
    
    def __eq__(self, other):
        if not super().__eq__(other):
            return False
        
        if self.index != other.index:
            return False
        
        if len(self.props) != len(other.props):
            return False
        
        for i in range(len(self.props)):
            if self.props[i] != other.props[i]:
                return False
        
        return True




# DspModuleParam represents a runtime-configurable parameter of an algorithm (or module for single algo modules).
# It has a unique memory address, data type, name etc. and affects it's parent module's behavior in some way. 
# For "channel-type" algo's/module's, DspModuleParams may be grouped together and contained within a DspModuleChannel 
# which represents a single channel of the module, and the module may contain multiple channels with identical sets of parameters. 
# For "global-type" algo's/module's, DspModuleParams may be contained directly within the module without channels.
# ==== EXAMPLE SCHEMA ====
# <ModuleParameter>
#     <Name>EQS300MultiS3B2_5</Name>
#     <Type>FixedPoint</Type>
#     <Address>433</Address>
#     <Value>0</Value>
#     <Size>4</Size>
#     <Data>0x00, 0x00, 0x00, 0x00, </Data>
# </ModuleParameter>
class DspModuleParam(DspValueNode):
    def __init__(self, parent: "DspModuleAlgo", name: str, param_type: str, address: int, size: int, data: list[int], value: float | int, addr_incr: int=None):
        super().__init__(parent, name, value)
        self.__param_type = DspParamType(param_type)
        self.__address = address
        self.__size = size
        self.__data = data
    
    @property
    def param_type(self) -> DspParamType:
        return self.__param_type
    
    @property
    def address(self) -> int:
        return self.__address

    @property
    def parent(self) -> "DspModuleAlgo":
        return super().parent

    @property
    def data(self) -> list[int]:
        return self.__data
    
    @property
    def size(self) -> int:
        return self.__size

    def set_value(self, value: float | int | bool):
        self.value = value

    def __eq__(self, value):
        if isinstance(value, DspModuleParam):
            return self.name == value.name and self.param_type == value.param_type and self.address == value.address \
                and self.value == value.value and self.size == value.size and self.data == value.data
        else:
            return False
    
    def __repr__(self):
        return f"DspModuleParam(name={self.name}, field={self.field.name}, param_type={self.param_type}, address={self.address}, value={self.value}, size={self.size}, data={self.data})"

    def __str__(self):
        return self.__repr__()

    def __eq__(self, other):
        if not super().__eq__(other):
            return False
        
        if self.param_type != other.param_type:
            return False
        
        if self.address != other.address:
            return False
        
        if self.value != other.value:
            return False
        
        if self.size != other.size:
            return False
        
        if self.data != other.data:
            return False
        
        return True


# DspModuleChannel represents a single channel of a multi-channel module, which contains
# one or more DspModuleParams per channel. Since module params are a flat list in the schema
# file, this is a helper class to group them together by channel, and to provide a place to apply field values to the channel as a whole, if needed.
# A prime example of this is a multi-band EQ module, where each channel is a band, and the fields apply to the band as a whole, while the params are the individual frequency, gain, Q, etc. for each band.
# ==== EXAMPLE SCHEMA ====
# <CellName>master_eq.master_eq</CellName>
# <Algorithm>
#     <AlgoName>ALG0</AlgoName>
#     <DetailedName>EQS300MultiS7</DetailedName>
#     <Description>Multi-Channel - Single Precision( 16 ) : Frequency`lock[ False ],Gain[ 0 ],Q[ 1 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 7 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 30 ],Frequency2[ 1000 ],FilterEnable[ False ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 1 ],BandPassType[ 0 ],Type[ 2 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 50 ],Frequency2[ 1000 ],FilterEnable[ False ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 80 ],Frequency2[ 1000 ],FilterEnable[ False ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 120 ],Frequency2[ 1000 ],FilterEnable[ False ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 2 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 250 ],Frequency2[ 1000 ],FilterEnable[ False ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 500 ],Frequency2[ 1000 ],FilterEnable[ False ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 800 ],Frequency2[ 1000 ],FilterEnable[ False ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ False ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1500 ],Frequency2[ 1000 ],FilterEnable[ False ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 2000 ],Frequency2[ 1000 ],FilterEnable[ False ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 2500 ],Frequency2[ 1000 ],FilterEnable[ False ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 3000 ],Frequency2[ 1000 ],FilterEnable[ False ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 5000 ],Frequency2[ 1000 ],FilterEnable[ False ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 8000 ],Frequency2[ 1000 ],FilterEnable[ False ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 12000 ],Frequency2[ 1000 ],FilterEnable[ False ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 18000 ],Frequency2[ 1000 ],FilterEnable[ False ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 2 ],ChebyshevType[ 0 ];</Description>
#     <ModuleParameter>
#         <Name>EQS300MultiS7B2_1</Name>
#         <Type>FixedPoint</Type>
#         <Address>209</Address>
#         <Value>0</Value>
#         <Size>4</Size>
#         <Data>0x00, 0x00, 0x00, 0x00, </Data>
#     </ModuleParameter>
#     <ModuleParameter>
#         <Name>EQS300MultiS7B1_1</Name>
#         <Type>FixedPoint</Type>
#         <Address>210</Address>
#         <Value>0</Value>
#         <Size>4</Size>
#         <Data>0x00, 0x00, 0x00, 0x00, </Data>
#     </ModuleParameter>
#     <ModuleParameter>
#         <Name>EQS300MultiS7B0_1</Name>
#         <Type>FixedPoint</Type>
#         <Address>211</Address>
#         <Value>1</Value>
#         <Size>4</Size>
#         <Data>0x01, 0x00, 0x00, 0x00, </Data>
#     </ModuleParameter>
#     <ModuleParameter>
#         <Name>EQS300MultiS7A2_1</Name>
#         <Type>FixedPoint</Type>
#         <Address>212</Address>
#         <Value>0</Value>
#         <Size>4</Size>
#         <Data>0x00, 0x00, 0x00, 0x00, </Data>
#     </ModuleParameter>
#     <ModuleParameter>
#         <Name>EQS300MultiS7A1_1</Name>
#         <Type>FixedPoint</Type>
#         <Address>213</Address>
#         <Value>0</Value>
#         <Size>4</Size>
#         <Data>0x00, 0x00, 0x00, 0x00, </Data>
#     </ModuleParameter>
# </etc.>
class DspModuleChannel(DspSchemaNode):
    def __init__(self, parent: "DspModuleAlgo", index: int, name:str = None, ch_str:str=None):
        super().__init__(parent, name if name else f"Channel{index}")
        self.__index = index
        self.__fields: list[DspModuleField] = []
        self.__params: list[DspModuleParam] = []
        
        if ch_str:
            self.parse_fields(ch_str)
            
    @property
    def parent(self) -> "DspModuleAlgo":
        return super().parent
    
    @property
    def child_nodes(self) -> list[DspModuleField]:
        return self.__fields

    @property
    def schema(self) -> "DspSchema":
        return self.parent.schema

    @property
    def index(self):
        return self.__index

    @property
    def fields(self):
        return self.__fields
    
    @property
    def params(self):
        return self.__params
    
    @property
    def field_count(self):
        return len(self.__fields)
    
    @property
    def algo_type(self):
        return self.parent.algo_type
    
    def _apply_field(self, field: DspModuleField):
        """overridable, use to apply field to the channel. by default, it sets the field value as an attribute of the channel."""
        self._verify_writeable()
        if field.value is not None:    
            setattr(self, field.name, field.value)
        elif hasattr(self, field.name):
            # TODO: or just set it to None?
            delattr(self, field.name)
    
    def set_field(self, field_name: str | DspModuleField, value: float | int | bool):
        self._verify_writeable()
        if isinstance(field_name, DspModuleField):
            field_name = field_name.name
            
        if value is None:
            value = 0
        
        field = self.get_field(field_name)
        
        if field is not None:
            setattr(self, field.name, value)
            field.set_value(value)
            return True
        else:
            error(f"Field '{field_name}' not found in channel '{self.name}'. Cannot set value.")
            return False
    
    def _apply_fields(self):
        pass
    
    def parse_fields(self, ch_str: str):
        fields = DspModuleField.parse_fields(self, ch_str)
        
        if fields is not None:
            for field in fields:
                self.__fields.append(field)
                self._apply_field(field)
        self._apply_fields()

    def get_field(self, field_name: str):
        for field in self.fields:
            if field.name.casefold() == field_name.casefold():
                return field
        return None

    def get_field_float(self, field_name: str, default_value: float = None):
        try:
            field = self.get_field(field_name)
            if field is None:
                error(f"field {field_name} not found in channel {self.full_name}")
                return default_value
            return field.get_float(default_value)
        except Exception as ex:
            error(ex)
            return default_value
    
    def get_field_int(self, field_name: str, default_value: int = None):
        try:
            field = self.get_field(field_name)
            if field is None:
                error(f"Field {field_name} not found in channel {self.full_name}")
                return default_value
            return field.get_int(default_value)
        except Exception as ex:
            error(ex)
            return default_value
    
    def get_field_bool(self, field_name: str, default_value: bool = None):
        try:
            field = self.get_field(field_name)
            if field is None:
                error(f"Field {field_name} not found in channel {self.full_name}")
                return None
            return field.get_bool(default_value)
        except Exception as ex:
            error(ex)
            return default_value
    
    def get_field_str(self, field_name: str, default_value: str = None):
        try:
            field = self.get_field(field_name)
            if field is None:
                error(f"Field {field_name} not found in channel {self.full_name}")
                return None
            return field.get_str(default_value)
        except Exception as ex:
            error(ex)
            return default_value
        
    def _apply_param(self, param: DspModuleParam):
        self._verify_writeable()
        if not isinstance(param, DspModuleParam):
            error(f"channel {self.full_name}._apply_param: expected DspModuleParam, got {type(param)}")
            return
        
    def _apply_params(self):
        pass

    def add_params(self, params: list[DspModuleParam]):
        self._verify_writeable()
        
        for param in params:
            if not isinstance(param, DspModuleParam):
                error(f"channel {self.full_name}.add_params: expected list of DspModuleParam, got {type(param)}")
                continue
            self.__params.append(param)
            self._apply_param(param)

        self._apply_params()
    
    def get_param(self, param_name: str):
        for param in self.params:
            if param.name.casefold() == param_name.casefold():
                return param
        return None
    
    def __repr__(self):
        return f"DspModuleChannel(name={self.name}, index={self.index}, fields={self.fields})"
        
    def __eq__(self, other):
        if not super().__eq__(other):
            return False
        
        if self.index != other.index:
            return False
        
        if len(self.params) != len(other.params):
            return False
        
        for i in range(len(self.params)):
            if self.params[i] != other.params[i]:
                return False
        
        if len(self.fields) != len(other.fields):
            return False
        
        for i in range(len(self.fields)):
            if self.fields[i] != other.fields[i]:
                return False
        
        return True


class DspFilterChannelField(Enum):
    FREQUENCY_LOCK = "Frequency`lock"
    GAIN = "Gain"
    Q = "Q"
    BOOST1 = "Boost1"
    BOOST1_MAX = "Boost1`max"
    BOOST1_MIN = "Boost1`min"
    BOOST1_RES = "Boost1`res"
    BOOST2 = "Boost2"
    BOOST2_MAX = "Boost2`max"
    BOOST2_MIN = "Boost2`min"
    BOOST2_RES = "Boost2`res"
    BOOST3 = "Boost3"
    BOOST3_MAX = "Boost3`max"
    BOOST3_MIN = "Boost3`min"
    BOOST3_RES = "Boost3`res"
    FREQUENCY1 = "Frequency1"
    FREQUENCY2 = "Frequency2"
    FILTER_ENABLE = "FilterEnable"
    PHASE_SHIFTED = "PhaseShifted"
    SLOPE_RES = "Slope`res"
    SLOPE = "Slope"
    RIPPLE = "Ripple"
    ACTIVE1 = "Active1"
    ACTIVE2 = "Active2"
    LOW_PASS1 = "LowPass1"
    LOW_PASS2 = "LowPass2"
    ALL_PASS1 = "AllPass1"
    ALL_PASS2 = "AllPass2"
    CLASSIC_EE_FILTERING = "ClassicEE_Filtering"
    SHELVING_TYPE = "ShelvingType"
    GENERAL_TYPE = "GeneralType"
    BAND_PASS_TYPE = "BandPassType"
    TYPE = "Type"
    CHEBYSHEV_TYPE = "ChebyshevType"
    
    


class DspFilterChannel(DspModuleChannel):
    # <Description>Multi-Channel - Single Precision( 16 ) : 
    # Frequency`lock[ False ],
    # Gain[ 0 ],
    # Q[ 1 ],
    # Boost1`max[ 10 ],
    # Boost1`min[ -10 ],
    # Boost1`res[ 20 ],
    # Boost1[ 7 ],
    # Boost2`max[ 10 ],
    # Boost2`min[ -10 ],
    # Boost2`res[ 20 ],
    # Boost2[ 0 ],
    # Boost3`max[ 10 ],
    # Boost3`min[ -10 ],
    # Boost3`res[ 20 ],
    # Boost3[ 0 ],
    # Frequency1[ 80 ],
    # Frequency2[ 1000 ],
    # FilterEnable[ True ],
    # PhaseShifted[ False ],
    # Slope`res[ 20 ],
    # Slope[ 1 ],
    # Ripple[ 0.1 ],
    # Active1[ True ],
    # Active2[ True ],
    # LowPass1[ True ],
    # LowPass2[ False ],
    # AllPass1[ False ],
    # AllPass2[ False ],
    # ClassicEE_Filtering[ False ],
    # ShelvingType[ 0 ],
    # GeneralType[ 1 ],
    # BandPassType[ 0 ],
    # Type[ 2 ],
    # ChebyshevType[ 0 ];
    # Frequency`lock[ False ],Gain[ 3 ],Q[ 1.43 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 120 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 2 ],Q[ 2 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 4 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 200 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 2 ],Q[ 4.8 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 300 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 2 ],Q[ 0.5 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 2 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 150 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 1 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 2 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 100 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1.41 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 1000 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 0 ],ChebyshevType[ 0 ];Frequency`lock[ False ],Gain[ 0 ],Q[ 1 ],Boost1`max[ 10 ],Boost1`min[ -10 ],Boost1`res[ 20 ],Boost1[ 0 ],Boost2`max[ 10 ],Boost2`min[ -10 ],Boost2`res[ 20 ],Boost2[ 0 ],Boost3`max[ 10 ],Boost3`min[ -10 ],Boost3`res[ 20 ],Boost3[ 0 ],Frequency1[ 500 ],Frequency2[ 1000 ],FilterEnable[ True ],PhaseShifted[ False ],Slope`res[ 20 ],Slope[ 1 ],Ripple[ 0.1 ],Active1[ True ],Active2[ True ],LowPass1[ True ],LowPass2[ False ],AllPass1[ False ],AllPass2[ False ],ClassicEE_Filtering[ False ],ShelvingType[ 0 ],GeneralType[ 0 ],BandPassType[ 0 ],Type[ 2 ],ChebyshevType[ 0 ];</Description>
    def __init__(self, parent: "DspModuleAlgo", index: int, name: str = None, ch_str: str = None):
        super().__init__(parent, index, name, ch_str)
        self.__filter_name: str = None
        self.__filter: Filter = None
        self.__biquad_start_addr: int = None
        self.__fields_map: dict[str, DspModuleField] = None

    @property
    def filter_type(self):
        return DspFilterType(self.get_field_int(DspFilterChannelField.TYPE.value, DspFilterType.UNKNOWN.value))

    @property
    def filter_name(self):
        return self.__filter_name
    
    @property
    def biquad(self):
        return self.filter.biquad if self.filter is not None else None

    @property
    def biquad_start_addr(self):
        return self.__biquad_start_addr

    @property
    def filter(self):
        return self.__filter
    
    @property
    def gen_type(self):
        return DspGeneralFilterType(self.get_field_int(DspFilterChannelField.GENERAL_TYPE.value))

    @property
    def shelf_type(self):
        return DspShelvingFilterType(self.get_field_int(DspFilterChannelField.SHELVING_TYPE.value))
    
    @property
    def chebyshev_type(self):
        return DspChebyshevType(self.get_field_int(DspFilterChannelField.CHEBYSHEV_TYPE.value))
    
    @property
    def frequency1(self):
        return self.get_field_float(DspFilterChannelField.FREQUENCY1.value)

    @property
    def frequency2(self):
        return self.get_field_float(DspFilterChannelField.FREQUENCY2.value)
    
    @property
    def gain(self):
        return self.get_field_float(DspFilterChannelField.GAIN.value)
    
    @property
    def q(self):
        return self.get_field_float(DspFilterChannelField.Q.value)
    
    @property
    def slope(self):
        return self.get_field_float(DspFilterChannelField.SLOPE.value)
    
    @property
    def boost1(self):
        return self.get_field_float(DspFilterChannelField.BOOST1.value)
    
    @property
    def boost2(self):
        return self.get_field_float(DspFilterChannelField.BOOST2.value)
    
    @property
    def boost3(self):
        return self.get_field_float(DspFilterChannelField.BOOST3.value)
    @property
    def is_enabled(self):
        if hasattr(self, DspFilterChannelField.FILTER_ENABLE.value):
            return self.FilterEnable
        else:
            enabled = self.get_field_bool(DspFilterChannelField.FILTER_ENABLE.value)
            if enabled is not None:
                return enabled
            else:
                return not self.biquad.is_empty()

    @property
    def is_bypassed(self):
        if self.filter is not None:
            return self.filter.is_bypassed
        else:
            error(f"Cannot set bypassed state for channel {self.full_name} because filter is not initialized.")
            return self.is_enabled
    @is_bypassed.setter
    def is_bypassed(self, value: bool):
        if self.filter is not None:
            self.filter.is_bypassed = value
        else:
            error(f"Cannot set bypassed state for channel {self.full_name} because filter is not initialized.")

    @property
    def has_subtype(self):
        return self.filter_type in [
            DspFilterType.SHELVING, 
            DspFilterType.GENERAL, 
            DspFilterType.BUTTERWORTH_BESSEL,
            DspFilterType.CHEBYSHEV
        ]
        
    @property
    def subtype(self):
        if self.filter_type == DspFilterType.SHELVING:
            return self.shelf_type
        elif self.filter_type in [DspFilterType.GENERAL, DspFilterType.BUTTERWORTH_BESSEL]:
            return self.gen_type
        elif self.filter_type == DspFilterType.CHEBYSHEV:
            return self.chebyshev_type
        else:
            return None
        
    def set_field(self, field_name: str | DspFilterChannelField | DspModuleField, value: float | int | bool):
        self._verify_writeable()
        if isinstance(field_name, DspModuleField):
            field_name = field_name.name
        elif isinstance(field_name, DspFilterChannelField):
            field_name = field_name.value
            
        return super().set_field(field_name, value)
        
    def get_type_options(self):
        return list(map(lambda t: t.name, DspFilterType.get_valid_options()))
        
    def get_subtype_options(self):
        if self.filter_type == DspFilterType.SHELVING:
            return list([DspShelvingFilterType.HIGH_SHELF.name, DspShelvingFilterType.LOW_SHELF.name])
        elif self.filter_type in [DspFilterType.GENERAL]:
            return list([DspGeneralFilterType.HIGHPASS.name, DspGeneralFilterType.LOWPASS.name, DspGeneralFilterType.BANDPASS.name, DspGeneralFilterType.BANDSTOP.name])
        elif self.filter_type == DspFilterType.BUTTERWORTH_BESSEL:
            return list([DspButterworthBesselType.BESSEL_LOW_PASS.name, DspButterworthBesselType.BESSEL_HIGH_PASS.name, DspButterworthBesselType.BUTTERWORTH_LOW_PASS.name, DspButterworthBesselType.BUTTERWORTH_HIGH_PASS.name])
        else:
            return []
        
    def has_filter_field(self, field: DspFilterChannelField):
        fields = get_fields_for_filter_type(self.filter_type, self.subtype)
        return fields is not None and field in fields
        
    def update_biquad(self):
        self._verify_writeable()
        if self.filter is not None:
            coefs = self.filter.biquadCoefficients(self.schema.sample_rate)
            
    def change_filter_type(self, filter_type: DspFilterType = None, filter_sub_type: DspGeneralFilterType | DspShelvingFilterType | int | None = None, keep_settings=False):
        self._verify_writeable()

        if filter_type is not None:
            self.set_field(DspFilterChannelField.TYPE, filter_type.value)

        if not keep_settings:
            self.set_field(DspFilterChannelField.GAIN, 0.0)
            self.set_field(DspFilterChannelField.Q, 1.41)
            self.set_field(DspFilterChannelField.BOOST1, 0.0)
            self.set_field(DspFilterChannelField.BOOST2, 0.0)
            self.set_field(DspFilterChannelField.BOOST3, 0.0)
            self.set_field(DspFilterChannelField.FREQUENCY1, 1000.0)
            self.set_field(DspFilterChannelField.FREQUENCY2, 1000.0)
            self.set_field(DspFilterChannelField.PHASE_SHIFTED, False)
            self.set_field(DspFilterChannelField.SLOPE, 1.0)
            self.set_field(DspFilterChannelField.RIPPLE, 0.1)
            self.set_field(DspFilterChannelField.ACTIVE1, True)
            self.set_field(DspFilterChannelField.ACTIVE2, True)
            self.set_field(DspFilterChannelField.CLASSIC_EE_FILTERING, False)
            self.set_field(DspFilterChannelField.SHELVING_TYPE, 0)
            self.set_field(DspFilterChannelField.GENERAL_TYPE, 0)
            self.set_field(DspFilterChannelField.BAND_PASS_TYPE, 0)
            self.set_field(DspFilterChannelField.CHEBYSHEV_TYPE, 0)
            
        if filter_type == DspFilterType.GENERAL or filter_type == DspFilterType.BUTTERWORTH_BESSEL:
            if filter_sub_type is not None:
                self.set_field(DspFilterChannelField.GENERAL_TYPE, filter_sub_type.value if isinstance(filter_sub_type, DspGeneralFilterType) else int(filter_sub_type))
        elif filter_type == DspFilterType.SHELVING:
            if filter_sub_type is not None:
                self.set_field(DspFilterChannelField.SHELVING_TYPE, filter_sub_type.value if isinstance(filter_sub_type, DspShelvingFilterType) else int(filter_sub_type))
        
        self.regen_filter()
            
    def regen_filter(self, biquad: Biquad = None):
        self._verify_writeable()

        self.__filter = None
        
        if self.filter_type == DspFilterType.UNKNOWN:
            # TODO: generic biquad?
            raise ValueError(f"Filter type is unknown for channel {self.name}. Cannot apply biquad.")
        elif self.filter_type == DspFilterType.PARAMETRIC:
            self.__filter = ParametricEq(self.frequency1, self.boost1, self.gain, self.q, is_enabled=self.is_enabled, biquad=biquad, **self.__fields_map)
        elif self.filter_type == DspFilterType.SHELVING:
            if self.shelf_type == DspShelvingFilterType.LOW_SHELF:
                self.__filter = LowShelf(self.frequency1, self.boost1, self.gain, self.slope, self.gain, is_enabled=self.is_enabled, biquad=biquad, **self.__fields_map)
            elif self.shelf_type == DspShelvingFilterType.HIGH_SHELF:
                self.__filter = HighShelf(self.frequency1, self.boost1, self.gain, self.slope, self.gain, is_enabled=self.is_enabled, biquad=biquad, **self.__fields_map)
            else:
                raise ValueError(f"Unsupported shelving type {self.shelf_type} for channel {self.name}. Cannot apply biquad.")
        elif self.filter_type == DspFilterType.GENERAL:
            self.__gen_type = DspGeneralFilterType(self.get_field_int(DspFilterChannelField.GENERAL_TYPE.value))
            
            if self.gen_type == DspGeneralFilterType.LOWPASS:
                self.__filter = LowPass(self.frequency1, self.gain, self.q, is_enabled=self.is_enabled, biquad=biquad, **self.__fields_map)
            elif self.gen_type == DspGeneralFilterType.HIGHPASS:
                self.__filter = HighPass(self.frequency1, self.gain, self.q, is_enabled=self.is_enabled, biquad=biquad, **self.__fields_map)
            elif self.gen_type == DspGeneralFilterType.BANDPASS:
                self.__filter = BandPass(self.frequency1, self.frequency2, self.gain, self.q, is_enabled=self.is_enabled, biquad=biquad, **self.__fields_map)
            elif self.gen_type == DspGeneralFilterType.BANDSTOP:
                self.__filter = BandStop(self.frequency1, self.frequency2, self.gain, self.q, is_enabled=self.is_enabled, biquad=biquad, **self.__fields_map)
            else:
                raise ValueError(f"Invalid gen_type {self.gen_type} for general filter in channel {self.name}. Cannot apply biquad.")
        elif self.filter_type == DspFilterType.BUTTERWORTH_BESSEL:
            # ButterworthBessel/General share the same enum values under GENERAL_TYPE (0-4) even though they differ in meaning
            self.__gen_type = DspButterworthBesselType(self.get_field_int(DspFilterChannelField.GENERAL_TYPE.value))

            if self.gen_type == DspButterworthBesselType.BESSEL_LOWPASS or self.gen_type == DspButterworthBesselType.BUTTERWORTH_LOWPASS:
                self.__filter = LowPass(self.frequency1, self.gain, self.q, is_enabled=self.is_enabled, biquad=biquad, **self.__fields_map)
            elif self.gen_type == DspButterworthBesselType.BESSEL_HIGHPASS or self.gen_type == DspButterworthBesselType.BUTTERWORTH_HIGHPASS:
                self.__filter = HighPass(self.frequency1, self.gain, self.q, is_enabled=self.is_enabled, biquad=biquad, **self.__fields_map)
            else:
                raise ValueError(f"Invalid gen_type {self.gen_type} for Butterworth/Bessel filter in channel {self.name}. Cannot apply biquad.")
        elif self.filter_type == DspFilterType.TONE_CONTROL:
            pass
        elif self.filter_type == DspFilterType.IIR_COEFFICIENT:
            pass
        elif self.filter_type == DspFilterType.FIRST_ORDER_FILTERS:
            raise ValueError(f"Unsupported filter type {self.filter_type} for channel {self.name}. Cannot apply biquad.")
        elif self.filter_type == DspFilterType.ALL_PASS:
            self.__filter = AllPass(self.frequency1, self.gain, self.q, is_enabled=self.is_enabled, biquad=biquad, **self.__fields_map)
        elif self.filter_type == DspFilterType.PEAKING:
            self.__filter = PeakingEq(self.frequency1, self.gain, self.q, is_enabled=self.is_enabled, biquad=biquad, **self.__fields_map)
        elif self.filter_type == DspFilterType.NOTCH:
            self.__filter = Notch(self.frequency1, self.gain, self.q, is_enabled=self.is_enabled, biquad=biquad, **self.__fields_map)
        elif self.filter_type == DspFilterType.CHEBYSHEV:
            self.__shelf_type = DspShelvingFilterType(self.fields.get(DspFilterChannelField.CHEBYSHEV_TYPE.value))
        elif self.filter_type == DspFilterType.VOLUME:
            self.__filter = Volume(self.gain, is_enabled=self.is_enabled, biquad=biquad, **self.__fields_map)
        else:
            raise ValueError(f"Unsupported filter type {self.filter_type} for channel {self.name}. Cannot apply biquad.")

        self.__filter_name = DspFilterType.get_name(self.filter_type, self.gen_type, self.shelf_type)
        
        if self.__filter is None:
            self.__filter = GenericBiquad(self.__biquad.a0, self.__biquad.a1, self.__biquad.a2, 
                                        self.__biquad.b0, self.__biquad.b1, self.__biquad.b2, gain_db=self.gain,
                                        fs=self.schema.sample_rate, is_enabled=self.is_enabled, biquad=biquad, **self.__fields_map)

        # if self.__biquad != self.__filter.biquad:
        #     warn(f"Filter biquad coefficients have changed for channel {self.name} after regeneration.")
        #     self.__biquad = self.__filter.biquadCoefficients(self.schema.sample_rate)
        
    def apply_biquad(self, params: list[DspModuleParam]):
        self._verify_writeable()

        if len(params) < 5:
            error(f"Not enough parameters to apply biquad: expected at least 5, got {len(params)}")
        
        self.__biquad_start_addr = None
        biquad_params = {}
        
        for param in params:
            if param.name.upper().startswith("B0"):
                biquad_params["b0"] = param.value
            elif param.name.upper().startswith("B1"):
                biquad_params["b1"] = param.value
            elif param.name.upper().startswith("B2"):
                biquad_params["b2"] = param.value
            elif param.name.upper().startswith("A0"):
                biquad_params["a0"] = param.value
            elif param.name.upper().startswith("A1"):
                biquad_params["a1"] = param.value
            elif param.name.upper().startswith("A2"):
                biquad_params["a2"] = param.value
            else:
                warn(f"Unknown biquad parameter {param.name} for channel {self.name}. Skipping.")

            if self.__biquad_start_addr is None or param.address < self.__biquad_start_addr:
                self.__biquad_start_addr = param.address
                
        biquad = Biquad(
            biquad_params.get("a0", 1.0),
            biquad_params.get("a1", 0.0),
            biquad_params.get("a2", 0.0),
            biquad_params.get("b0", 0.0),
            biquad_params.get("b1", 0.0),
            biquad_params.get("b2", 0.0),
            self.filter_name,
            filtertype=self.filter_type,
            f0=self.frequency1,
            q=self.q,
            gain_db=self.gain)
        
        self.regen_filter(biquad=biquad)

    def _apply_params(self):
        self.apply_biquad(self.params)
    
    def _apply_fields(self):
        self.__fields_map = {field.name: field for field in self.fields}
    
    def set_param(self, key: DspFilterChannelField | str, value, regen_filter=True):
        self._verify_writeable()

        if isinstance(key, DspFilterChannelField):
            key = key.value
        field = self.get_field(key)
        if field is not None:
            field.set_value(value)
            self._apply_field(field)
            if regen_filter:
                self.regen_filter()
            return True
        else:
            warn(f"DspFilterChannel.set_param: Filter field {key} not found in channel {self.name}. Skipping.")
            return False
    
    def set_value(self, value: dict):
        self._verify_writeable()
        
        filter = Filter.fromJSON(value)

        regen_filter = False
        for key in filter.filter_fields:
            if key.value in value:
                mapping = map_filter_field(self, filter, key)
                schema_field = None
                schema_value = None
                
                if mapping is None:
                    continue
                elif isinstance(mapping, DspFilterChannelField):
                    schema_field = mapping.value
                    schema_value = filter.get_field(key)
                elif isinstance(mapping, tuple):
                    schema_field = mapping[0]
                    schema_value = mapping[1]
                else:
                    error(f"Invalid mapping value {mapping} for filter field {key} in channel {self.name}. Skipping.")
                    continue
                
                if schema_field is not None:
                    if self.set_param(schema_field, schema_value, regen_filter=False):
                        regen_filter = True
                else:
                    warn(f"Unknown filter field {key} in value dict for channel {self.name}. Skipping.")

        if regen_filter:
            self.regen_filter()     
            # self.__filter.from_dict(value, invalidate_biquad=FilterFields.BIQUAD.value not in value)
    
    def __repr__(self):
        return f"DspFilterChannel(name={self.name}, filter_type={self.filter_type}, filter_name={self.filter_name}, biquad={self.biquad})"
    
    def __str__(self):
        return self.__repr__()

    def __eq__(self, other):
        if not super().__eq__(other):
            return False

        if not isinstance(other, DspFilterChannel):
            return False
        
        if not self.filter == other.filter:
            return False
        
        return True



def map_filter_field(ch: "DspFilterChannel", filter: Filter, filter_field: FilterFields):
    value = FILTER_FIELD_MAPPING.get(filter_field.value, None)
    if value is not None and isinstance(value, FilterFieldMapper):
        return value(ch, filter)
    else:
        return value
    
def get_fields_for_filter_type(filter_type: DspFilterType, filter_subtype: DspFilterSubType = None) -> list[DspFilterChannelField] | None:
    if filter_type == DspFilterType.PARAMETRIC:
        return [
            DspFilterChannelField.TYPE,
            DspFilterChannelField.FREQUENCY1,
            DspFilterChannelField.GAIN,
            DspFilterChannelField.Q,
            DspFilterChannelField.BOOST1,
            DspFilterChannelField.FREQUENCY_LOCK,
            DspFilterChannelField.FILTER_ENABLE,
        ]
    elif filter_type == DspFilterType.GENERAL:
        return [
            DspFilterChannelField.TYPE,
            DspFilterChannelField.GENERAL_TYPE,
            DspFilterChannelField.FREQUENCY1,
            DspFilterChannelField.GAIN,
            DspFilterChannelField.Q,
            DspFilterChannelField.FILTER_ENABLE,
        ]
    elif filter_type == DspFilterType.SHELVING:
        return [
            DspFilterChannelField.TYPE,
            DspFilterChannelField.SHELVING_TYPE,
            DspFilterChannelField.FREQUENCY1,
            DspFilterChannelField.GAIN,
            DspFilterChannelField.SLOPE,
            DspFilterChannelField.BOOST1,
            DspFilterChannelField.FREQUENCY_LOCK,
            DspFilterChannelField.FILTER_ENABLE,
        ]
    elif filter_type == DspFilterType.BUTTERWORTH_BESSEL:
        return [
            DspFilterChannelField.TYPE,
            DspFilterChannelField.FREQUENCY1,
            DspFilterChannelField.GAIN,
            DspFilterChannelField.FILTER_ENABLE,
        ]
    elif filter_type == DspFilterType.PEAKING or \
            filter_type == DspFilterType.ALL_PASS or \
            filter_type == DspFilterType.NOTCH:
        return [
            DspFilterChannelField.TYPE,
            DspFilterChannelField.FREQUENCY1,
            DspFilterChannelField.GAIN,
            DspFilterChannelField.Q,
            DspFilterChannelField.FILTER_ENABLE,
        ]
    elif filter_type == DspFilterType.TONE_CONTROLS:
        return [
            DspFilterChannelField.TYPE,
            DspFilterChannelField.FREQUENCY1,
            DspFilterChannelField.FREQUENCY2,
            DspFilterChannelField.BOOST1,
            DspFilterChannelField.BOOST2,
            DspFilterChannelField.FILTER_ENABLE,
        ]
    elif filter_type == DspFilterType.FIRST_ORDER_FILTERS:
        return [
            DspFilterChannelField.TYPE,
            DspFilterChannelField.FREQUENCY1,
            DspFilterChannelField.FREQUENCY2,
            DspFilterChannelField.BOOST1,
            DspFilterChannelField.BOOST2,
            DspFilterChannelField.ACTIVE1,
            DspFilterChannelField.ACTIVE2,
            DspFilterChannelField.LOW_PASS1,
            DspFilterChannelField.LOW_PASS2,
            DspFilterChannelField.ALL_PASS1,
            DspFilterChannelField.ALL_PASS2,
            DspFilterChannelField.FILTER_ENABLE,
        ]
    elif filter_type == DspFilterType.CHEBYSHEV:
        return [
            DspFilterChannelField.TYPE,
            DspFilterChannelField.CHEBYSHEV_TYPE,
            DspFilterChannelField.FREQUENCY1,
            DspFilterChannelField.GAIN,
            DspFilterChannelField.RIPPLE,
            DspFilterChannelField.FILTER_ENABLE,
        ] 
    else:
        raise ValueError(f"Unsupported filter type {filter_type} for getting channel fields")

@runtime_checkable
class FilterFieldMapper(Protocol):
    def __call__(self, ch: DspFilterChannel, filter: Filter, field: FilterFields) -> tuple[DspFilterChannelField, int | float | bool | str] | None: ...
    
def map_filter_type(ch: DspFilterChannel, filter: Filter):
    if filter.type == FilterType.PARAMETRIC_EQ.value:
        return (DspFilterChannelField.TYPE, DspFilterType.PARAMETRIC.value)
    elif filter.type == FilterType.HIGH_PASS.value:
        return (DspFilterChannelField.TYPE, DspFilterType.GENERAL.value)
    elif filter.type == FilterType.LOW_PASS.value:
        return (DspFilterChannelField.TYPE, DspFilterType.GENERAL.value)
    elif filter.type == FilterType.BAND_PASS.value:
        return (DspFilterChannelField.TYPE, DspFilterType.GENERAL.value)
    elif filter.type == FilterType.NOTCH.value:
        return (DspFilterChannelField.TYPE, DspFilterType.NOTCH.value)
    elif filter.type == FilterType.ALL_PASS.value:
        return (DspFilterChannelField.TYPE, DspFilterType.ALL_PASS.value)
    elif filter.type == FilterType.PEAKING_EQ:
        return (DspFilterChannelField.TYPE, DspFilterType.PEAKING.value)
    elif filter.type == FilterType.LOW_SHELF.value:
        return (DspFilterChannelField.TYPE, DspFilterType.SHELVING.value)
    elif filter.type == FilterType.HIGH_SHELF.value:
        return (DspFilterChannelField.TYPE, DspFilterType.SHELVING.value)
    elif filter.type == FilterType.VOLUME.value:
        return (DspFilterChannelField.TYPE, DspFilterType.IIR_COEFFICIENT.value)
    elif filter.type == FilterType.GENERIC_BIQUAD.value:
        return (DspFilterChannelField.TYPE, DspFilterType.IIR_COEFFICIENT.value)
    else:
        error(f"Unsupported filter type {filter.type} for mapping to channel field")
        return None
    
def map_filter_subtype(ch: DspFilterChannel, filter: Filter):
    if filter.type == FilterType.HIGH_PASS.value:
        return (DspFilterChannelField.GENERAL_TYPE, DspGeneralFilterType.HIGHPASS.value)
    elif filter.type == FilterType.LOW_PASS.value:
        return (DspFilterChannelField.GENERAL_TYPE, DspGeneralFilterType.LOWPASS.value)
    elif filter.type == FilterType.BAND_PASS.value:
        return (DspFilterChannelField.GENERAL_TYPE, DspGeneralFilterType.BANDPASS.value)
    elif filter.type == FilterType.BAND_STOP.value:
        return (DspFilterChannelField.GENERAL_TYPE, DspGeneralFilterType.BANDSTOP.value)
    elif filter.type == FilterType.HIGH_SHELF.value:
        return (DspFilterChannelField.SHELVING_TYPE, DspShelvingFilterType.HIGH_SHELF.value)
    elif filter.type == FilterType.LOW_SHELF.value:
        return (DspFilterChannelField.SHELVING_TYPE, DspShelvingFilterType.LOW_SHELF.value)
    else:
        error(f"Unsupported filter subtype {filter.type} for mapping to channel field")
        return None
    
    
FILTER_FIELD_MAPPING: dict[str, DspFilterChannelField | FilterFieldMapper] = {
    FilterFields.TYPE.value: map_filter_type,
    FilterFields.SUBTYPE.value: map_filter_subtype,
    FilterFields.FREQ1.value: DspFilterChannelField.FREQUENCY1,
    FilterFields.GAIN_DB.value: DspFilterChannelField.GAIN,
    FilterFields.Q.value: DspFilterChannelField.Q,
    FilterFields.SLOPE.value: DspFilterChannelField.SLOPE,
    FilterFields.BOOST.value: DspFilterChannelField.BOOST1,
    FilterFields.ENABLED.value: DspFilterChannelField.FILTER_ENABLE,
}

class DspGainType(Enum):
    UNKNOWN = "Unknown"
    HARDWARE = "HWGain"
    EXTERNAL = "ExternalGain"


# ==== EXAMPLE SCHEMA ====
# <Algorithm>
#     <AlgoName>ALG0</AlgoName>
#     <DetailedName>HWGainADAU145XAlg8</DetailedName>
#     <Description>Gain (HW slew)( 1 ) : Gain`max[ 0 ],Gain`min[ -80 ],Gain`res[ 40 ],Gain[ -4 ],slewType[ Exponential2 ];</Description>
#     <ModuleParameter>
#         <Name>HWGainADAU145XAlg8target</Name>
#         <Type>FixedPoint</Type>
#         <Address>711</Address>
#         <Value>0.630957365036011</Value>
#         <Size>4</Size>
#         <Data>0x00, 0xA1, 0x86, 0x6C, </Data>
#     </ModuleParameter>
#     <ModuleParameter>
#         <Name>HWGainADAU145XAlg8slew_mode</Name>
#         <Type>FixedPoint</Type>
#         <Address>712</Address>
#         <Value>8330</Value>
#         <Size>4</Size>
#         <Data>0x00, 0x00, 0x20, 0x8A, </Data>
#     </ModuleParameter>
# </Algorithm>
class DspGainChannel(DspModuleChannel):
    def __init__(self, parent: "DspModuleAlgo", index: int, name: str = None, ch_str: str = None):
        super().__init__(parent, index, name, ch_str)
        self.__gain: float = 0.0
        self.__min = 0.0
        self.__max = 1.0
        self.__res = 0
        self.__slew_mode: int = 0
        self.__slew_type = DspSlewType.UNKNOWN
        
        if parent.detailed_name.startswith(DspGainType.HARDWARE.name):
            self.__gain_type = DspGainType.HARDWARE
        elif parent.detailed_name.startswith(DspGainType.EXTERNAL.name):
            self.__gain_type = DspGainType.EXTERNAL
        else:
            self.__gain_type = DspGainType.UNKNOWN
            warn(f"Gain channel {self.full_name} has unknown gain type based on detailed name '{parent.detailed_name}'. Defaulting to UNKNOWN.")

    @property
    def gain(self):
        return self.__gain
    
    @property
    def gain_type(self):
        return self.__gain_type
    
    @property
    def slew_mode(self):
        return self.__slew_mode
    
    @property
    def slew_type(self):
        return self.__slew_type
    
    def _apply_field(self, field: DspModuleField):
        self._verify_writeable()

        if field.name == "slewType":
            self.__slew_type = DspSlewType(field.value)
        else:
            super()._apply_field(field)
    
    def apply_params(self, params: list[DspModuleParam]):
        self._verify_writeable()

        if self.gain_type == DspGainType.HARDWARE:
            if len(params) != 2:
                raise ValueError(f"Gain channel {self.name} expects 2 parameters, got {len(params)}.")

            self.__gain = params[0].get_float()
            # self.__slew_mode = DspSlewMode(params[1].get_int())
            self.__slew_mode = params[1].get_int()
        elif self.gain_type == DspGainType.EXTERNAL:
            if len(params) != 1:
                raise ValueError(f"External gain channel {self.name} expects 1 parameters, got {len(params)}.")

            self.__slew_mode = params[0].get_int()

    def __eq__(self, other):
        if not super().__eq__(other):
            return False

        if not isinstance(other, DspGainChannel):
            return False
        
        if self.gain != other.gain:
            return False
        
        if self.slew_mode != other.slew_mode:
            return False
        
        if self.slew_type != other.slew_type:
            return False
        
        return True
        

# DspModuleAlgo represents the main container of parameters for a module. While DspModule
# may contain multiple algorithms, the vast majority are single algorithm, making the 
# DspModule and DspModuleAlgo nearly interchangeable in practice. The main reason for 
# the separation is to allow for the possibility of multiple algorithms per module 
# in the future, as well as to separate the algo-specific parameters and channels from the more general module-level parameters.
class DspModuleAlgo(DspSchemaNode):
    @staticmethod
    def get_algo_class_from_description(description: str) -> type[DspAlgoType]:
        cnt_start = description.rfind("(", 0)

        if cnt_start > 0:
            cnt_end = description.find(")", cnt_start)
            description = description[:cnt_end + 1].strip()
            try:
                algo_type = DspAlgoType(description[:cnt_start].strip())
            except Exception as ex:
                algo_type = DspAlgoType.UNKNOWN
                # warn(f"Failed to parse algorithm type from description: {description}. Defaulting to UNKNOWN. Exception: {ex}", ex)
        else:
            try:
                algo_type = DspAlgoType(description)
            except ValueError:
                algo_type = DspAlgoType.UNKNOWN
                # warn(f"Failed to parse algorithm type from description: {description}. Defaulting to UNKNOWN.")

        if algo_type == DspAlgoType.REGISTER_WRITE:
            return DspRegisterWriteAlgo
        elif algo_type == DspAlgoType.REGISTER_READ:
            return DspRegisterReadAlgo
        elif algo_type == DspAlgoType.DATA_REGISTER_READBACK:
            return DspReadbackAlgo
        elif algo_type == DspAlgoType.MONO:
            return DspMonoMuxAlgo
        elif algo_type == DspAlgoType.STEREO:
            return DspStereoMuxAlgo
        elif algo_type == DspAlgoType.SIGNAL_MIXER_C:
            return DspSignalMixerAlgo
        elif algo_type == DspAlgoType.ZERO_COMPARE:
            return DspZeroCompareAlgo
        elif algo_type == DspAlgoType.SIN_TONE_INITIAL_PHASE:
            return DspSinePhaseGainAlgo
        elif algo_type == DspAlgoType.SUPER_BASS:
            return DspSuperBassAlgo
        else:
            return DspModuleAlgo
    
    @staticmethod
    def get_algo_class_from_detailed_name(detailed_name: str) -> type[DspAlgoType]:
        try:
            algo_type = DspAlgoName(detailed_name)
        except:
            algo_type = DspAlgoType.UNKNOWN
            # warn(f"Failed to parse algorithm type from detailed name: {detailed_name}. Defaulting to UNKNOWN.")
        
        # TODO: support creation from detailed_name (probably more accurate than description)
        if algo_type == DspAlgoType.SUPER_BASS:
            return DspSuperBassAlgo
        else:
            return DspModuleAlgo
    
    def __init__(self, parent: "DspModule", name: str, detailed_name: str, description: str):
        super().__init__(parent, name)
        self.__algo_type: DspAlgoType = DspAlgoType.UNKNOWN
        self.__detailed_name = detailed_name
        self.__description = description
        self.__params: list[DspModuleParam] = []
        self.__fields: list[DspModuleField] = []
        self.__channels: list[DspModuleChannel] = []
        self.__field_count = 0
        
        cnt_start = self.__description.rfind("(", 0)

        if cnt_start > 0:
            cnt_end = description.find(")", cnt_start)
            self.__description = self.__description[:cnt_end + 1].strip()
            try:
                self.__algo_type = DspAlgoType(self.__description[:cnt_start].strip())
            except Exception as ex:
                self.__algo_type = DspAlgoType.UNKNOWN
                # error(f"Failed to parse algorithm type from description: {self.__description}. Defaulting to UNKNOWN. Exception: {ex}", ex)
        else:
            try:
                self.__algo_type = DspAlgoType(description)
            except ValueError:
                self.__algo_type = DspAlgoType.UNKNOWN
                # error(f"Failed to parse algorithm type from description: {self.__description}. Defaulting to UNKNOWN.")

        channel_strs = []
        fields_start = description.find(":")
        if fields_start > 0:
            fields_str = description[fields_start + 1:].strip()
            for field_str in fields_str.split(";"):
                s = field_str.strip()
                if len(s) > 0:
                    channel_strs.append(s)
        else:
            channel_strs = []
            
        self.__uses_channels = len(channel_strs) > 1
        
        if self.uses_channels:
            ch: DspModuleChannel = None
        
            for ich, ch_str in enumerate(channel_strs):
                if not ch_str:
                    continue
                
                if self.algo_type == DspAlgoType.MULTI_CHANNEL_SINGLE_PRECISION:
                    ch = DspFilterChannel(self, ich)
                elif self.algo_type == DspAlgoType.GAIN_HW_SLEW:
                    ch = DspGainChannel(self, ich)
                else:
                    # For other algo types, we can use the base class
                    ch = DspModuleChannel(self, ich)
                    
                ch.parse_fields(ch_str)
                self.__field_count += len(ch.fields)

                self.__channels.append(ch)
        else:
            if len(channel_strs) > 0:
                fields = DspModuleField.parse_fields(self, channel_strs[0])
                
                for field in fields:
                    self.__fields.append(field)
                    self._apply_field(field)
                self.__field_count = len(self.__fields)
                self._apply_fields()

    @property
    def parent(self) -> "DspModule":
        return super().parent
    
    @property
    def child_nodes(self):
        return self.channels + self.params + self.fields
    
    @property
    def detailed_name(self):
        return self.__detailed_name
    
    @property
    def algo_type(self):
        return self.__algo_type
    
    @property
    def channels(self):
        return self.__channels
    
    @property
    def channel_count(self):
        return len(self.__channels)
    
    @property
    def uses_channels(self):
        return self.__uses_channels
    
    @property
    def channel(self):
        if not self.uses_channels:
            raise ValueError(f"Algorithm {self.name} does not use channels, cannot access single channel.")
        elif len(self.__channels) != 1:
            raise ValueError(f"Algorithm {self.name} has {len(self.__channels)} channels, expected exactly 1.")
        return self.__channels[0]
    
    @property
    def params(self):
        return self.__params
    
    @property
    def param_count(self):
        return len(self.__params)
    
    @property
    def fields(self):
        return self.__fields
    
    @property
    def field_count(self):
        return self.__field_count
    
    @property
    def fields_per_channel(self):
        return self.field_count // self.channel_count
    
    def _apply_param(self, param: DspModuleParam):
        if not hasattr(self, param.name):
            if param.value is None:
                if param.param_type == DspParamType.FIXED_POINT:
                    warn(f"Parameter {param.name} in module {self.parent.name} has no value but is of type FixedPoint. Defaulting to 0.")
                    setattr(self, param.name, 0)
                elif param.param_type == DspParamType.HEX_ARRAY:
                    setattr(self, param.name, param.data)
            else:
                setattr(self, param.name, param.value)
            
    def _apply_params(self):
        pass
    
    def add_param(self, param: DspModuleParam):
        if not isinstance(param, DspModuleParam):
            error(TypeError(f"Expected DspModuleParam, got {type(param)} for parameter {param.name} in module {self.parent.name}."))
            return False
        
        for existing in self.params:
            if existing.name == param.name:
                if existing != param:
                    error(ValueError(f"Parameter {param.name} in module {self.parent.name} has different type or address than existing parameter. Existing: {existing}, New: {param}."))
                else:
                    warn(f"Parameter {param.name} in module {self.parent.name} already exists with equal values. Ignoring new param.")
                return False
        
        self.params.append(param)
        self._apply_param(param)
        
        return True

    def add_params(self, params: list[DspModuleParam]):
        self._verify_writeable()

        if params is None:
            error(ValueError(f"Cannot add None parameters to module {self.parent.name}."))
            return
        
        if self.uses_channels:
            if self.channel_count > 0:
                param_count = len(params)

                if self.channel_count > 1 and self.field_count % self.channel_count > 0:
                    raise ValueError(f"Field count {self.field_count} is not a multiple of channel count {self.channel_count} in module {self.parent.name}.")

                fields_per_channel = self.field_count // self.channel_count
                params_per_channel = param_count // self.channel_count
                
                if self.algo_type != DspAlgoType.MULTI_CHANNEL_SINGLE_PRECISION:
                    if fields_per_channel != params_per_channel:
                        warn(f"Field count {self.field_count} is not a multiple of channel count {self.channel_count} in module {self.parent.name}.")

                for ich, ch in enumerate(self.__channels):
                    if len(ch.fields) != fields_per_channel:
                        raise ValueError(f"Channel {ich} in module {self.parent.name} has {len(ch.fields)} fields, expected {fields_per_channel}.")

                    ch.add_params(params[ich * params_per_channel:(ich + 1) * params_per_channel])

                    # if self.algo_type == DspAlgoType.MULTI_CHANNEL_SINGLE_PRECISION:
                    #     ch.apply_biquad(params[ich * params_per_channel:(ich + 1) * params_per_channel])
                    # else:
                    #     ch.add_params(params[ich * params_per_channel:(ich + 1) * params_per_channel])
            else:
                error(f"Module {self.parent.name} has no channels, cannot apply parameters.")
        else:
            for param in params:
                self.add_param(param)
            self._apply_params()
        
    def get_param(self, name: str, ch_index: int = None) -> DspModuleParam | None:
        if self.uses_channels and ch_index is None:
            raise ValueError(f"Algorithm {self.name} uses channels, cannot get parameter by name without specifying channel index.")
        
        if self.uses_channels and ch_index is not None:
            if ch_index < 0 or ch_index >= self.channel_count:
                raise ValueError(f"Channel index {ch_index} is out of range for algorithm {self.name} with channel count {self.channel_count}.")
            channel = self.channels[ch_index]
            
            if channel is None:
                raise ValueError(f"Channel index {ch_index} is out of range for algorithm {self.name} with channel count {self.channel_count}.")
            
            return channel.get_param(name)
        else:
            for param in self.params:
                if param.name.casefold() == name.casefold():
                    return param
        return None
    
    def get_param_value(self, name: str, ch_index: int = None):
        param = self.get_param(name, ch_index)
        if param is not None:
            return param.value
        else:
            raise ValueError(f"Parameter {name} not found in algorithm {self.name} of module {self.parent.name}.")

    def get_params(self, name: str) -> list[DspModuleParam]:
        params = []
        
        if self.uses_channels:
            for ch in self.channels:
                param = ch.get_param(name)
                if param is not None:
                    params.append(param)
        else:
            param = self.get_param(name)
            if param is not None:
                params.append(param)
        return params

    def _apply_fields(self):
        pass
    
    def _apply_field(self, field: DspModuleField):
        self._verify_writeable()

        if self.uses_channels:
            raise ValueError(f"Algorithm {self.name} uses channels, cannot apply field directly to algo, apply it to the channel instead.")
        
        setattr(self, field.name, field.value)
    
    def get_field(self, name: str, ch_index: int = None) -> DspModuleField | None:
        if self.uses_channels and ch_index is None:
            raise ValueError(f"Algorithm {self.name} uses channels, cannot get field by name without specifying channel index.")
        
        if name.find(".") > 0:
            warn(f"Accessing sub-property of field {name} in algorithm {self.name} of module {self.parent.name} is not supported. Ignoring sub-property and returning the main field.")
            tokens = name.split(".")
            prop_name = tokens[1]
            name = tokens[0]
            
        if self.uses_channels and ch_index is not None:
            if ch_index < 0 or ch_index >= self.channel_count:
                raise ValueError(f"Channel index {ch_index} is out of range for algorithm {self.name} with channel count {self.channel_count}.")
            channel = self.channels[ch_index]
            
            if channel is None:
                raise ValueError(f"Channel index {ch_index} is out of range for algorithm {self.name} with channel count {self.channel_count}.")
            
            return channel.get_field(name)
        else:
            for field in self.fields:
                if field.name.casefold() == name.casefold():
                    return field
        
        return found

    def get_field_value(self, name: str, ch_index: int = None):
        field = self.get_field(name, ch_index)
        
        if field is not None:
            if name.find(".") > 0:
                tokens = name.split(".")
                prop_name = tokens[1]
                name = tokens[0]
            else:
                prop_name = None
                
            if prop_name is not None:
                warn(f"Accessing sub-property {prop_name} of field {name} in algorithm {self.name} of module {self.parent.name} is not intended for get_field_value, use get_prop... methods instead.")
                prop = field.get_prop(prop_name)
                if prop is not None:
                    return prop.value
                else:
                    error(f"Property {prop_name} not found in field {name} of algorithm {self.name} of module {self.parent.name}, returning field value instead.")
            
            return field.value
        else:
            raise ValueError(f"Field {name} not found in algorithm {self.name} of module {self.parent.name}.")

    def get_field_float(self, name: str, ch_index: int = None):
        field = self.get_field(name, ch_index)
        if field is not None:
            return field.get_float()
        else:
            raise ValueError(f"Field {name} not found in algorithm {self.name} of module {self.parent.name}.")

    def get_field_int(self, name: str, ch_index: int = None):
        field = self.get_field(name, ch_index)
        if field is not None:
            return field.get_int()
        else:
            raise ValueError(f"Field {name} not found in algorithm {self.name} of module {self.parent.name}.")

    def get_field_bool(self, name: str, ch_index: int = None):
        field = self.get_field(name, ch_index)
        if field is not None:
            return field.get_bool()
        else:
            raise ValueError(f"Field {name} not found in algorithm {self.name} of module {self.parent.name}.")

    def get_prop(self, field_or_full_name: str, prop_name: str = None):
        if field_or_full_name.find(".") > 0:
            if prop_name is not None:
                warn(f"Both field name and property name specified in {field_or_full_name} for getting property in algorithm {self.name} of module {self.parent.name}. Ignoring provided prop_name argument and using the one from the field_or_full_name.")
            tokens = field_or_full_name.split(".")
            prop_name = tokens[1]
            field_name = tokens[0]
        elif prop_name is None:
            raise ValueError(f"Property name must be specified for getting property {field_or_full_name} in algorithm {self.name} of module {self.parent.name}.")
        else:
            field_name = field_or_full_name
        
        field = self.get_field(field_name)
        if field is not None:
            prop = field.get_prop(prop_name)
            if prop is not None:
                return prop
            else:
                raise ValueError(f"Property {prop_name} not found in field {field_name} of algorithm {self.name} of module {self.parent.name}.")
        else:
            raise ValueError(f"Field {field_name} not found in algorithm {self.name} of module {self.parent.name} for getting property {prop_name}.")

    def get_prop_value(self, field_or_full_name: str, prop_name: str = None):
        prop = self.get_prop(field_or_full_name, prop_name)
        if prop is not None:
            return prop.value
        else:
            raise ValueError(f"Property {prop_name} not found in field {field_or_full_name} of algorithm {self.name} of module {self.parent.name} for getting property value.")

    def __repr__(self):
        return f"DspModuleAlgo(name={self.name}, detailed_name={self.__detailed_name}, description={self.__description}, params={self.__params})"

    def __eq__(self, other):
        if not super().__eq__(other):
            return False

        if not isinstance(other, DspModuleAlgo):
            return False
        
        if self.algo_type != other.algo_type:
            return False
        
        if self.detailed_name != other.detailed_name:
            return False
        
        if self.description != other.description:
            return False
        
        if len(self.params) != len(other.params):
            return False
        
        if len(self.channels) != len(other.channels):
            return False
        
        if len(self.fields) != len(other.fields):
            return False
        
        for ip in range(len(self.params)):
            if self.params[ip] != other.params[ip]:
                return False
            
        for ich in range(len(self.channels)):
            if self.channels[ich] != other.channels[ich]:
                return False
        
        for ifd in range(len(self.fields)):
            if self.fields[ifd] != other.fields[ifd]:
                return False

        return True



class DspMuxAlgo(DspModuleAlgo):
    def __init__(self, parent: "DspModule", mux_type: DspMuxType, ch_count: int, name: str, detailed_name: str, description: str):
        super().__init__(parent, name, detailed_name, description)
        self.__selected_index_param: DspModuleParam = None
        self.__mux_type = mux_type
        self.__ch_count = ch_count
    
    @property
    def uses_channels(self):
        return False
    
    @property
    def selected_index(self):
        return self.__selected_index_param
    
    @property
    def mux_type(self):
        return self.__mux_type

    @property
    def ch_count(self):
        return self.__ch_count

    def _apply_params(self):
        self._verify_writeable()

        opt_count = self.field_count
        param_count = len(self.params)
        
        if param_count != 1:
            raise ValueError(f"{self.mux_type.value} channel {self.name} expects exactly 1 parameter, got {param_count}.")

        self.__selected_index_param = self.params[0]
    
    def __repr__(self):
        return f"DspMuxChannel(name={self.name}, mux_type={self.mux_type.value}, ch_count={self.ch_count}, selected_index={self.selected_index}, fields={self.fields})"

    def __eq__(self, other):
        if not super().__eq__(other):
            return False

        if not isinstance(other, DspMuxAlgo):
            return False
        
        if self.mux_type != other.mux_type:
            return False
        
        if self.ch_count != other.ch_count:
            return False
        
        if self.selected_index != other.selected_index:
            return False
        
        return True


class DspMonoMuxAlgo(DspMuxAlgo):
    def __init__(self, parent: "DspModule", name: str, detailed_name: str, description: str):
        super().__init__(parent, DspMuxType.MONO, 1, name, detailed_name, description)


class DspStereoMuxAlgo(DspMuxAlgo):
    def __init__(self, parent: "DspModule", name: str, detailed_name: str, description: str):
        super().__init__(parent, DspMuxType.STEREO, 2, name, detailed_name, description)


class DspSignalMixerAlgo(DspModuleAlgo):
    def __init__(self, parent: "DspModule", name: str, detailed_name: str, description: str):
        super().__init__(parent, name, detailed_name, description)
        self.__data: list[int] = []

    @property
    def uses_channels(self):
        return False
    
    @property
    def data(self):
        return self.__data
    
    def _apply_params(self):
        self._verify_writeable()

        if len(self.params) < 1:
            raise ValueError(f"Signal mixer channel {self.name} expects 1 parameter, got {len(self.params)}.")
        
        self.__data.extend(self.params[0].data)
        
    def __eq__(self, other):
        if not super().__eq__(other):
            return False

        if not isinstance(other, DspSignalMixerAlgo):
            return False
        
        if self.data != other.data:
            return False
        
        return True


class DspZeroCompareAlgo(DspModuleAlgo):
    def __init__(self, parent: "DspModule", name: str, detailed_name: str, description: str):
        super().__init__(parent, name, detailed_name, description)
        self.__value: int = 0

    @property
    def uses_channels(self):
        return False
    
    @property
    def value(self):
        return self.__value
    
    def _apply_params(self):
        self._verify_writeable()

        if len(self.params) < 1:
            raise ValueError(f"Signal mixer channel {self.name} expects 1 parameter, got {len(self.params)}.")
        
        self.__value = self.params[0].get_int()
    
    def __eq__(self, other):
        if not super().__eq__(other):
            return False

        if not isinstance(other, DspZeroCompareAlgo):
            return False
        
        if self.value != other.value:
            return False
        
        return True


class DspRegisterAccessAlgo(DspModuleAlgo):
    def __init__(self, parent: "DspModule", access_type: DspRegisterAccessType, name: str, detailed_name: str, description: str):
        super().__init__(parent, name, detailed_name, description)
        self.__access_type = access_type
        self.__address: int = 0

    @property
    def uses_channels(self):
        return False
    
    @property
    def address(self):
        return self.__address
    
    @property
    def access_type(self):
        return self.__access_type
    
    def _apply_params(self):
        self._verify_writeable()

        if len(self.params) != 1:
            raise ValueError(f"DspRegisterAccessAlgo {self.name} expects 1 parameter, got {len(self.params)}.")

        self.__address = self.params[0].get_int()

    def __eq__(self, other):
        if not super().__eq__(other):
            return False

        if not isinstance(other, DspRegisterAccessAlgo):
            return False
        
        if self.address != other.address:
            return False
        
        return True
    
class DspRegisterWriteAlgo(DspRegisterAccessAlgo):
    def __init__(self, parent: "DspModule", name: str, detailed_name: str, description: str):
        super().__init__(parent, DspRegisterAccessType.WRITE, name, detailed_name, description)

class DspRegisterReadAlgo(DspRegisterAccessAlgo):
    def __init__(self, parent: "DspModule", name: str, detailed_name: str, description: str):
        super().__init__(parent, DspRegisterAccessType.READ, name, detailed_name, description)


class DspReadbackAlgo(DspModuleAlgo):
    def __init__(self, parent: "DspModule", name: str, detailed_name: str, description: str):
        super().__init__(parent, name, detailed_name, description)
        self.__value_param: DspModuleParam = None
    
    @property
    def uses_channels(self):
        return False
    
    @property
    def value_int(self):
        return self.__value_param.get_int() if self.__value_param is not None else None
    
    @property
    def value_float(self):
        return self.__value_param.get_float() if self.__value_param is not None else None
    
    @property
    def value_bool(self):
        return self.__value_param.get_bool() if self.__value_param is not None else None
    
    def _apply_params(self):
        self._verify_writeable()

        if len(self.params) != 1:
            raise ValueError(f"DspRegisterAccessAlgo {self.name} expects 1 parameter, got {len(self.params)}.")

        self.__value_param = self.params[0]

    def __eq__(self, other):
        if not super().__eq__(other):
            return False

        if not isinstance(other, DspReadbackAlgo):
            return False
        
        if self.address != other.address:
            return False
        
        return True


class DspSinePhaseGainAlgo(DspModuleAlgo):
    def __init__(self, parent: "DspModule", name: str, detailed_name: str, description: str):
        super().__init__(parent, name, detailed_name, description)
        self.__gain: list[float] = []
        self.__index_fp_hi_0: list[int] = []
        self.__inc: float = 0.0
    
    @property
    def gain(self):
        return self.__gain

    @property
    def index_fp_hi_0(self):
        return self.__index_fp_hi_0
    
    @property
    def inc(self):
        return self.__inc
    
    @property
    def uses_channels(self):
        return False
    
    def _apply_params(self):
        self._verify_writeable()

        if len(self.params) < 3:
            raise ValueError(f"Sine phase gain channel {self.name} expects 3 parameters, got {len(self.params)}.")

        self.__gain = self.params[0].data
        self.__index_fp_hi_0 = self.params[1].data
        self.__inc = self.params[2].get_float()
        
    def __eq__(self, other):
        if not super().__eq__(other):
            return False

        if not isinstance(other, DspSinePhaseGainAlgo):
            return False
        
        if self.gain != other.gain:
            return False
        
        if self.index_fp_hi_0 != other.index_fp_hi_0:
            return False
        
        if self.inc != other.inc:
            return False
        
        return True
    
    
class DspSuperBassAlgo(DspModuleAlgo):
    def __init__(self, parent: "DspModule", name: str, detailed_name: str, description: str):
        super().__init__(parent, name, detailed_name, description)
        self.__decay_param: DspModuleParam = None
        self.__post_gain_param: DspModuleParam = None
        self.__bypass_param: DspModuleParam = None

    @property
    def uses_channels(self):
        return False
    
    @property
    def decay(self):
        return self.__decay_param
    
    @property
    def post_gain(self):
        return self.__post_gain_param
    
    @property
    def bypass(self):
        return self.__bypass_param
    
    def _apply_params(self):
        self.__decay_param = self.get_param("decay")
        self.__post_gain_param = self.get_param("post_gain")
        self.__bypass_param = self.get_param("bypass")        


# DspModule represents a functional block within an IC, such as a filter, mixer, gain stage, etc. 
# It contains one or more algorithms (DspModuleAlgo), which represent different configurations 
# or modes of the module. Each algorithm contains the parameters and channels specific to that configuration.
# Generally, DspModule contains only a single algorithm, therefore it is usually interchangeable 
# with DspModuleAlgo in practice, but the separation allows for the possibility of 
# multiple algorithms per module in the future, as well as to separate the algo-specific parameters 
# and channels from the more general module-level parameters.
class DspModule(DspSchemaNode):
    def __init__(self, parent: "DspIC", cell_name: str):
        super().__init__(parent, cell_name)
        self.__algos: list[DspModuleAlgo] = []
        
    @property
    def parent(self) -> "DspIC":
        return super().parent
    
    @property
    def child_nodes(self) -> list[DspModuleAlgo]:
        return self.algos
    
    @property
    def algos(self):
        return self.__algos
    
    @property
    def algo(self):
        if len(self.__algos) != 1:
            raise ValueError(f"Module {self.name} has {len(self.__algos)} algorithms, expected exactly 1.")
        return self.__algos[0]
    
    @property
    def algo_count(self):
        return len(self.__algos)

    def add_algo(self, algo: DspModuleAlgo):
        self._verify_writeable()

        for existing in self.__algos:
            if existing.name == algo.name:
                error(ValueError(f"Algorithm {algo.name} already exists in module {self.name}."))
                return False
            
        self.__algos.append(algo)
        return True

    def __eq__(self, other):
        if not super().__eq__(other):
            return False

        if not isinstance(other, DspModule):
            return False
        
        if len(self.algos) != len(other.algos):
            return False
        
        for ich in range(len(self.algos)):
            if self.algos[ich] != other.algos[ich]:
                return False
        
        return True


# DspIC is the top-level container in the schema, it represents a physical IC. Most likely, the schema contains only
# one DspIC, but the structure allows for multiple ICs in the future if needed. 
# DspIC contains the hardware register definitions as well as the functional modules (DspModule) that represent the different blocks of functionality within the IC.
class DspIC(DspSchemaNode):
    def __init__(self, parent: "DspSchema", name: str, partnum: str):
        super().__init__(parent, name)
        self.__partnum = partnum
        self.__regs: list[DspReg] = []
        self.__modules: dict[str, DspModule] = {}
        
    @property
    def partnum(self):
        return self.__partnum

    @property
    def parent(self) -> "DspSchema":
        return super().parent
    
    @property
    def child_nodes(self):
        return self.regs + list(self.modules.values())
    
    @property
    def regs(self):
        return self.__regs
    
    @property
    def modules(self):
        return self.__modules
    
    def add_reg(self, reg: DspReg):
        self._verify_writeable()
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
        self._verify_writeable()

        if module.name in self.__modules:
            error(ValueError(f"Module {module.name} already exists in IC {self.name}."))
        else:
            self.__modules[module.name] = module       
            
    def __repr__(self):
        return f"DspIC(name={self.name}, regs={self.__regs}, modules={self.__modules})"

    def __eq__(self, other):
        if not super().__eq__(other):
            return False

        if not isinstance(other, DspIC):
            return False
        
        if self.partnum != other.partnum:
            return False
        
        if len(self.regs) != len(other.regs):
            return False
        
        if len(self.modules) != len(other.modules):
            return False
        
        for ich in range(len(self.regs)):
            if self.regs[ich] != other.regs[ich]:
                return False
        
        for key in self.modules:
            if key not in other.modules:
                return False
            
            if self.modules[key] != other.modules[key]:
                return False
        
        return True


# Contains structure of the entire DSP schema, including all ICs, registers, modules, algorithms, and parameters.
class DspSchema(DspSchemaNode):
    @staticmethod
    def parse(schema_file: PathType, name: str = None, read_only=False) -> "DspSchema":
        schema_file = path(schema_file)
        
        if not schema_file.exists:
            raise FileNotFoundError(f"Schema file {schema_file} does not exist.")
        
        tree = xml.etree.ElementTree.parse(schema_file.absolute)
        root = tree.getroot()
        
        if root.tag != "Schematic":
            raise ValueError(f"Invalid schema file: {schema_file}. Expected root tag 'Schematic', found '{root.tag}'.")

        schema = DspSchema(schema_file, name)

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
                ic.add_reg(DspReg(ic, name, address, addr_incr, size, data))
                
            for module in ic_tag.findall("Module"):
                cell_name = module.find("CellName").text
                dsp_module = DspModule(ic, cell_name)
                
                for algo_node in module.findall("Algorithm"):
                    if algo_node.tag != "Algorithm":
                        error(ValueError(f"Invalid tag {algo_node.tag} in module {cell_name}. Expected 'Algorithm'."))
                        continue

                    algo_name = algo_node.find("AlgoName").text
                    detailed_name = algo_node.find("DetailedName").text
                    description = algo_node.find("Description").text
                    
                    algo_class = DspModuleAlgo.get_algo_class_from_description(description)

                    algo = algo_class(dsp_module, algo_name, detailed_name, description)
                    dsp_module.add_algo(algo)
                    params: list[DspModuleParam] = []

                    param_nodes = algo_node.findall("ModuleParameter")

                    if not param_nodes:
                        error(ValueError(f"No ModuleParameter found in module {cell_name}."))
                        continue
                    
                    # param_nodes.sort(key=lambda x: int(x.find("Address").text))
                    
                    for param in param_nodes:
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
                        addr_incr = None
                        if param.find("AddrIncr") is not None:
                            addr_incr = int(param.find("AddrIncr").text)
                        size = int(param.find("Size").text)
                        data = [int(x, 16) for x in param.find("Data").text.split(",") if x.strip()]
                        
                        params.append(DspModuleParam(algo, name, param_type, address, size, data, value=value, addr_incr=addr_incr))

                    algo.add_params(params)
                    
                ic.add_module(dsp_module)

        schema.__is_read_only = read_only

        return schema

    def __init__(self, schema_file: PathType=None, name: str = None, ics: list[DspIC] = None, sample_rate: int = DEFAULT_SAMPLE_RATE, read_only=False):
        super().__init__(None, name if name else schema_file.name_without_ext if schema_file else "schema")
        self.__file_path = path(schema_file)
        self.__sample_rate = sample_rate
        self.__read_only = False
        self.__ics: dict[str, DspIC] = {}
        
        if ics is not None:
            for ic in ics:
                self.add_ic(ic)
                
        self.__is_read_only = read_only
        
    @property
    def child_nodes(self) -> list[DspIC]:
        return list(self.ics.values())
    
    @property
    def ics(self):
        return self.__ics

    @property
    def sample_rate(self):
        return self.__sample_rate

    @property
    def is_read_only(self):
        return self.__is_read_only

    def add_ic(self, ic: DspIC):
        self._verify_writeable()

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
    
    def find_algo(self, cell_name: str, ic_name: str = None, ic_num: int = None) -> DspModuleAlgo:
        i = 0
        for ic in self.__ics.values():
            if ic_name is not None and ic.name != ic_name:
                continue
            if ic_num is None or i == ic_num:
                if cell_name in ic.modules:
                    return ic.modules[cell_name].algo
            i += 1
        error(ValueError(f"Module {cell_name} not found in schema."))
        return None
    
    def find_module_params(self, mod_name: str, param_name: str, max_results=0) -> list[DspModuleParam]:
        results = []
        iresult = 0
        
        if max_results is None:
            max_results = 0
        
        module = self.find_module(mod_name)
        if module:
            for algo in module.algos:
                params = algo.get_params(param_name)
                if params is not None:
                    if isinstance(params, list):
                        for param in params:
                            results.append(param)
                            iresult += 1           
                            if max_results > 0 and iresult >= max_results:
                                break
                    elif isinstance(params, DspModuleParam):
                        results.append(params)
                        iresult += 1
                    else:
                        error(TypeError(f"Expected list or DspModuleParam, got {type(params)} for parameter {param_name} in module {mod_name}."))
                        continue
                        
                    # TODO: should multi-field params coult as 1 for max_results, or should each field be counted separately?
                    # if max_results > 0 and len(results) >= max_results:
                    if max_results > 0 and iresult >= max_results:
                        break
        else:            
            error(ValueError(f"Module {mod_name} not found in schema."))
            
        return results

    def find_module_param(self, mod_name: str, param_name: str = None) -> DspModuleParam:
        if param_name is None:
            if mod_name.find(".") > 0:
                tokens = mod_name.split(".")
                mod_name = tokens[0]
                param_name = tokens[1]
            else:
                raise ValueError("find_module_param: param_name must be provided, or included in mod_name.param_name")
        
        return first(self.find_module_params(mod_name, param_name, max_results=1))
    
    def search_modules(self, cell_name: str = None, algo_name: str = None, detailed_name: str = None, description: str = None) -> list[DspModule]:
        results = []
        
        cell_name = cell_name.lower() if cell_name else None
        algo_name = algo_name.lower() if algo_name else None
        detailed_name = detailed_name.lower() if detailed_name else None
        description = description.lower() if description else None

        for self.ic in self.ics.values():
            for module in self.ic.modules.values():
                if cell_name and module.name.lower().find(cell_name) < 0:
                    continue
                if algo_name or detailed_name or description:
                    for algo in module.algos:
                        if algo_name and algo.name.lower().find(algo_name) < 0:
                            continue
                        if detailed_name and algo.detailed_name.lower().find(detailed_name) < 0:
                            continue
                        if description and algo.description.lower().find(description) < 0:
                            continue
                results.append(module)
        
        return results
    
    def __repr__(self):
        if self.__file_path:
            return f"DspSchema(file_path={self.__file_path}, ics={self.ics})"
        else:
            return f"DspSchema(ics={self.ics})"

    def __eq__(self, other):
        if not super().__eq__(other):
            return False

        if not isinstance(other, DspSchema):
            return False
        
        if len(self.ics) != len(other.ics):
            return False
        
        for key in self.ics:
            if key not in other.ics:
                return False
            
            if self.ics[key] != other.ics[key]:
                return False
        
        return True


class DspSchemas:
    def __init__(self, dsp_schema_file: PathType):
        self.__schema_orig: DspSchema = None
        self.__schema_live: DspSchema = None
        self.reload(dsp_schema_file)
    
    @property
    def live(self) -> DspSchema:
        return self.__schema_live
    
    @property
    def orig(self) -> DspSchema:
        return self.__schema_orig
    
    def reload(self, dsp_schema_file: PathType = None):
        if dsp_schema_file is not None:
            self.__schema_orig = DspSchema.parse(dsp_schema_file, read_only=True)
            self.__schema_live = DspSchema.parse(dsp_schema_file, read_only=False)
        else:
            self.__schema_orig = DspSchema.parse(TYEFI_DSP_SCHEMA_FILE, read_only=True)
            self.__schema_live = DspSchema.parse(TYEFI_DSP_SCHEMA_FILE, read_only=False)
    
    def is_modified(self, node: DspSchemaNode | str) -> bool:
        """Check if the given node has been modified compared to the original schema."""
        if isinstance(node, DspSchemaNode):
            full_name = node.full_name
        elif isinstance(node, str):
            full_name = node
        else:
            raise ValueError("Node must be a DspSchemaNode or a string representing the full name.")
        
        live_node = self.__schema_live.find_node(full_name)
        orig_node = self.__schema_orig.find_node(full_name)
        
        if live_node is None or orig_node is None:
            raise ValueError(f"Node with path {full_name} not found in live or original schema.")
        
        return live_node != orig_node
    
    def get_nodes(self, node: DspSchemaNode | str) -> (DspSchemaNode, DspSchemaNode):
        """Get the live and original nodes for the given node, in that order."""
        if isinstance(node, DspSchemaNode):
            full_name = node.full_name
        elif isinstance(node, str):
            full_name = node
        else:
            raise ValueError("Node must be a DspSchemaNode or a string representing the full name.")
        
        live_node = self.__schema_live.find_node(full_name)
        orig_node = self.__schema_orig.find_node(full_name)
        
        if live_node is None or orig_node is None:
            raise ValueError(f"Node with path {full_name} not found in live or original schema.")
        
        return live_node, orig_node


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
