import qcodes as qc
from qcodes.dataset import Measurement
from qcodes.utils.dataset.doNd import plot
from qcodes.dataset.plotting import plot_dataset
from pyvisa import VisaIOError
import numpy as np
from time import sleep
import math

from temperature_counter import Temperature_counter

class Cvoltage(object):
    def __init__(self, instr, station, exp_name, **kwargs):
        '''
        Declare the parameters of the class

        Parameters:
            terminal: the terminal to use for measurement
            start_v: starting voltage, minimum voltage (V)
            stop_v: stopping voltage, maximum voltage (V)
            step_v: voltage changing step (V)
            polarity: unipolar (False) or bipolar (True)
            num_points: number of points per voltage
            num_cycles: number of cycles, each cycle contains two directions sweep
            write_period: number of points after which to write the results

            source_function: sourcing function set-up
            delay: measurement delay time for the source (s)
            read_back: read_back function for keithley
            auto_delay: automatic delay built-in keithley
            source_limit: the sourcing limit (current when source voltage, vice versa)
            source_auto_range: whether or not enable the auto_range function for sourcing
            source_range: the source range if auto_range is disabled

            sense_function: sensing function set-up
            filter: switch for the internal filtering function
            filter_count: the amount of average used for filtering
            nplc: number of power line cycle, larger the more accurate but slower
            auto_zero: internal reference measurement
            sense_auto_range: switch for auto_range function for sensing
            sense_range: the sense range if auto_range is disabled
            four_wires: four probes measurement argument
        '''
        self.instr = instr
        self.station = station
        self.exp_name = exp_name
        self.temp = Temperature_counter('T')
        self.terminal = kwargs.get('terminal', 'rear')

        # Measurement configuration
        self.voltage = kwargs.get('voltage', 0)
        self.runtime = kwargs.get('runtime', 1) # unit is in hour
        self.write_period = kwargs.get('write_period', 0.5)

        # Source configuration
        self.delay = kwargs.get('delay', 1)
        self.read_back = kwargs.get('read_back', True)
        self.auto_delay = kwargs.get('auto_delay', True)
        self.source_limit = kwargs.get('source_limit', 1)
        self.source_range = kwargs.get('source_range', 20)
        self.source_auto_range = kwargs.get('source_auto_range', True)
        self.source_function = kwargs.get('source_function', 'voltage')

        # Sense configuration
        self.nplc = kwargs.get('nplc', 1)
        self.filter = kwargs.get('filter', False)
        self.count = kwargs.get('filter_count', 10)
        self.auto_zero = kwargs.get('auto_zero', True)
        self.sense_range = kwargs.get('sense_range', 1)
        self.four_wires = kwargs.get('four_wires', False)
        self.sense_auto_range = kwargs.get('sense_auto_range', True)
        self.sense_function = kwargs.get('sense_function', 'current')

    def equipment_set_up(self):
        '''
        Set up the equipment parameters and do auto_zero if auto_zero is disabled
        '''
        self.instr.reset()
        self.instr.terminals(self.terminal)
        
        # Sense configuration of the equipment
        self.instr.sense.function(self.sense_function)
        if self.sense_auto_range:
            self.instr.sense.auto_range(self.sense_auto_range)
        else:
            self.instr.sense.range(self.sense_range)
            
        self.instr.sense.nplc(self.nplc)
        self.instr.sense.four_wire_measurement(self.four_wires)
        if self.filter:
            self.instr.sense.count(self.count)
            
        if self.auto_zero:
            self.instr.sense.auto_zero_enabled(self.auto_zero)
        else:
            self.instr.sense.auto_zero_once()
        
        # Source configuration of the equipment
        self.instr.source.function(self.source_function)
        if self.source_auto_range:
            self.instr.source.auto_range(self.source_auto_range)
        else:
            self.instr.source.range(self.source_range)

        self.instr.source.limit(self.source_limit)
        self.instr.source.read_back_enabled(self.read_back)
        if self.auto_delay:
            self.instr.source.auto_delay(self.auto_delay)
        else:
            self.instr.source.delay(self.delay)

    def measurement_set_up(self, experiment):
        '''
        Set up the measurement context manager
        '''
        run_name = f'Constant Voltage-{self.exp_name}_{self.voltage}V'
        meas = Measurement(exp = experiment, station = self.station, name = run_name)
        if self.source_function == 'voltage':
            meas.register_parameter(self.instr.source.voltage)
            meas.register_parameter(self.instr.sense.current, setpoints = (self.instr.source.voltage, ))
            meas.register_parameter(self.temp, setpoints = (self.instr.source.voltage, ))
        else:
            meas.register_parameter(self.instr.source.current)
            meas.register_parameter(self.instr.sense.voltage, setpoints = (self.instr.source.current, ))
            meas.register_parameter(self.temp, setpoints = (self.instr.source.voltage, ))
        meas.write_period = self.write_period

        return meas

    def current_monitor(self, measurement):
        '''
        Do a voltage sweep with user defined parameters
        Return the dataset at the end
        '''
        if self.source_function == 'voltage':
            self.instr.output_enabled.set_to(True)
            with measurement.run() as datasaver, self.instr.output_enabled.set_to(True):
                print('Start measurement')
                self.instr.source.voltage(self.voltage)
                for time in range(self.runtime * 3600):
                    temperature = int(input('type the temperature here'))
                    self.temp(temperature)
                    i = self.instr.sense.current()
                    datasaver.add_result((self.instr.source.voltage, self.voltage),
                                        (self.instr.sense.current, i),
                                        (self.temp, self.temp())
                                        )

        else:
            self.instr.output_enabled.set_to(True)
            with measurement.run() as datasaver, self.instr.output_enabled.set_to(True):
                print('Start measurement')
                self.instr.source.current(self.voltage)
                for time in range(self.runtime * 3600):
                    temperature = int(input('type the temperature here'))
                    self.temp(temperature)
                    v = self.instr.sense.voltage()
                    datasaver.add_result((self.instr.source.current, self.voltage),
                                        (self.instr.sense.voltage, v),
                                        (self.temp, self.temp())
                                        )
        return datasaver.dataset