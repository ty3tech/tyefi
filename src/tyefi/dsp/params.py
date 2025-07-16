
from tyefi.__init__ import *
from ty3.fs import *
from ty3.log import *
from ty3.proc import *
from ty3.env import *


SPEAKER_EQ_CELL = "Loudspeaker EQ"
SPDIF_EQ_CELL = "SPDIF EQ"
FRONT_EQ_NAME = "IIR_Front"
REAR_EQ_NAME = "IIR_Rear"
MIDS_EQ_NAME = "IIR_Mids"
SUB_EQ_NAME = "IIR_Sub"

class DspParam:
    CELL_NAME = "Cell Name"
    PARAMETER_NAME = "Parameter Name"
    PARAMETER_ADDRESS = "Parameter Address"
    PARAMETER_VALUE = "Parameter Value"
    PARAMETER_DATA = "Parameter Data"
    
    def __init__(self, cell_name: str, param_name: str, param_addr: str, param_value: str, param_data: str):
        tokens = cell_name.split('.')
        self.__name = param_name.strip()
        
        #TODO: try to parse the module name and param from self.__name
        # SignalDetectAlgS3003counterdown
        # for i in len(self.__name):
            
        
        if len(tokens) > 1:
            self.__board_name = tokens[0].strip()
            self.__cell_name = tokens[1].strip()
        elif len(tokens) == 1:
            self.__board_name = None
            self.__cell_name = tokens[0].strip()
        else:
            raise ValueError(f"Invalid cell name {cell_name}. Must be in the format 'BoardName.CellName'.")
        
        self.__addr = int(param_addr.strip(), 10)
        self.__value = float(param_value.strip())
        self.__data = []
        
        tokens = param_data.split(',')
        
        for token in tokens:
            if not token.strip():
                continue
            num = int(token.strip(), 16)  # Ensure it's a valid hex number
            if num < 0 or num > 255:
                raise ValueError(f"Invalid data value {num} in {param_data}. Must be between 0 and 255.")
            self.__data.append(num)
    
    @property
    def board_name(self):
        return self.__board_name
    
    @property
    def cell_name(self):
        return self.__cell_name
    
    @property
    def name(self):
        return self.__name
    
    @property
    def full_name(self):
        return f"{self.board_name}.{self.cell_name}.{self.name}"
    
    @property
    def addr(self):
        return self.__addr
        
    @property
    def value(self):
        return self.__value

    @property
    def data(self):
        return self.__data
        
    def __repr__(self):
        return f"DspCell(name={self.full_name})"
    

class DspCell:
    def __init__(self, cell_name: str, board_name: str):
        self.__board_name = board_name
        self.__name = cell_name
        self.params: dict[str, DspParam] = {}

    @property
    def board_name(self):
        return self.__board_name
        
    @property
    def name(self):
        return self.__name

    def add_param(self, param: DspParam):
        if param.name in self.params:
            error(ValueError(f"Parameter {param.name} already exists in cell {self.name}."))
        else:
            self.params[param.name] = param

    def __repr__(self):
        return f"DspCell(name={self.name}, params={self.params})"
    

class DspBoard:
    def __init__(self, name: str):
        self.name = name
        self.cells: dict[str, DspCell] = {}

    def add_param(self, param: DspParam):
        if param.cell_name not in self.cells:
            self.add_cell(DspCell(param.cell_name, param.board_name))
        self.cells[param.cell_name].add_param(param)

    def add_cell(self, cell: DspCell):
        if cell.name in self.cells:
            error(ValueError(f"Cell {cell.name} already exists in board {self.name}."))
        else:
            self.cells[cell.name] = cell

    def __repr__(self):
        return f"DspBoard(name={self.name}, cells={self.cells})"


class DspParams:
    @staticmethod
    def parse(params_file: PathType) -> 'DspParams':
        params_file = path(params_file)
        
        if not params_file.exists:
            raise FileNotFoundError(f"Parameters file {params_file} does not exist.")
        
        dsp_params = DspParams()
        
        with params_file.open('r') as f:
            params_lines = f.read().strip().split('\n')
        params_lines = [line.strip() for line in params_lines if line.strip() and not line.startswith('#')]
        current_param = None

        cell_name = None
        param_name = None
        param_addr = None
        param_value = None
        param_data = None
        param_data_next = False
        
        for line in params_lines:
            if line.startswith(DspParam.CELL_NAME):
                if current_param is not None:
                    dsp_params.add_param(DspParam(cell_name, param_name, param_addr, param_value, param_data))
                cell_name = line.split('=')[1].strip()
                current_param = cell_name
            elif param_data_next:
                param_data = line.strip()
                param_data_next = False
            elif line.startswith(DspParam.PARAMETER_NAME):
                param_name = line.split('=')[1].strip()
            elif line.startswith(DspParam.PARAMETER_ADDRESS):
                param_addr = line.split('=')[1].strip()
            elif line.startswith(DspParam.PARAMETER_VALUE):
                param_value = line.split('=')[1].strip()
            elif line.startswith(DspParam.PARAMETER_DATA):
                param_data_next = True
            # elif line.strip() == "" and current_param is None:
            #     current_param = DspParam(cell_name, param_name, param_addr, param_value, param_data)
            #     dsp_params.add_param(current_param)

        if current_param is not None:
            dsp_params.add_param(DspParam(cell_name, param_name, param_addr, param_value, param_data))
            current_param = None
            
        return dsp_params
    
    def __init__(self):
        self.boards: dict[str, DspBoard] = {}
        self.cells: dict[str, DspCell] = {}
        self.params_dict = {}
    
    def add_param(self, param: DspParam):
        if param.cell_name not in self.cells:
            self.add_cell(DspCell(param.cell_name, param.board_name))
        self.cells[param.cell_name].add_param(param)
        
        if param.board_name is not None:
            if param.board_name not in self.boards:
                self.add_board(DspBoard(param.board_name))
            self.boards[param.board_name].add_param(param)
        
        if param.full_name in self.params_dict:
            error(ValueError(f"Parameter {param.full_name} already exists."))
        else:
            self.params_dict[param.full_name] = param
        
    def add_cell(self, cell: DspCell):
        if cell.board_name not in self.boards:
            self.add_board(DspBoard(cell.board_name))
        self.boards[cell.board_name].add_cell(cell)
        
        if cell.name in self.cells:
            error(ValueError(f"Cell {cell.name} already exists."))
        else:
            self.cells[cell.name] = cell
            
    def add_board(self, board: DspBoard):
        if board.name in self.boards:
            error(ValueError(f"Board {board.name} already exists."))
        else:
            self.boards[board.name] = board
        


    
    

def gen_dsp_params(params_file, output_file):
    dsp_params = parse_dsp_params(params_file)
    
    with output_file.open('w') as f:
        f.write("# Generated DSP Parameters\n")
        f.write("# This file is auto-generated from the parameters file.\n\n")
        for board in dsp_params.boards.values():
            f.write(f"Board[Name={board.name}]\n")
            for cell in board.cells.values():
                f.write(f"    Cell[Name={cell.name}]\n")
                for key, value in cell.params.items():
                    f.write(f"        Param[name={key},addr={value.addr},value={value},data={value.data}]\n")
                f.write("\n")

  
if __name__ == "__main__":
    gen_dsp_params(TYEFI_ROOT["dsp/params/tyefi2.params"], TYEFI_ROOT["dsp/params/output/tyefi2.dsp"])