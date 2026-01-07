import qcodes as qc
from qcodes.instrument.parameter import Parameter
from qcodes.utils import validators

class Cycle_counter(Parameter):
    def __init__(self, name):
        super().__init__(name,
                         label = 'Voltage sweeping cycles',
                         vals = validators.Ints(min_value = 0),
                         docstring = 'Obtain the cycle number'
                        )
        self._cycle = 0
        
    def get_raw(self):
        return self._cycle
    
    def set_raw(self, val):
        self._cycle = val
        return self._cycle