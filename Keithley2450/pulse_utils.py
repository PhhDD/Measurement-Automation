import qcodes as qc
from qcodes.instrument.specialized_parameters import ElapsedTimeParameter
from qcodes.dataset.plotting import plot_dataset
from qcodes.dataset import Measurement, DataSetType
from pyvisa import VisaIOError
from cmath import nan
import numpy as np
import time

class pulse_generator(object):
    '''
    Class for generating different pulse sequences
    '''
    def __init__(self, v_rest):
        '''
        Declare the parameters of the class
        '''
        self.v_rest = v_rest
    
    def single_pulse(self, amplitude, width):
        '''
        Generate a single pulse in the form of a numpy array
        '''
        pulse = np.tile(np.array([float(amplitude), float(self.v_rest)]), (1,1))
        pulse_length = width
        
        return [pulse, pulse_length, 'single_pulse']
            
    def pulse_train(self, amplitude, width, pulse_number, interval):
        '''
        Generate a pulse train in the form of a numpy array
        '''
        pulse = np.tile(np.array([float(amplitude), float(self.v_rest)]),
                        (int(pulse_number), 1)
                        )
        pulse_length = width
        pulse_interval = interval
        
        return [pulse, pulse_length, pulse_interval, 'pulse_train']
    
    def pulse_sequence(self, amplitude, width, pulse_number, interval):
        '''
        Generate a sequence of pulse defined by the user input
        '''
        pulse = np.empty((0,2))
        pulse_length = []
        pulse_interval = []
        if not len(amplitude) == len(width) == len(pulse_number) == len(interval):
            return print('Either amplitude, width, or pulse_number is missing one input')
        else:
            for amplitude, width, pulse_number, interval in zip(amplitude, width, pulse_number, interval):
                pulse = np.append(pulse,
                                  np.tile(np.array([float(amplitude),
                                                    float(self.v_rest)]),
                                          (int(pulse_number), 1)))
                pulse_length.append(width)
                pulse_interval.append(interval)
        
        return [pulse, pulse_length, pulse_interval, 'pulse_sequence']
    
    def switch_pulse(self, v_on, v_off, width_on, width_off, num_cycle):
        '''
        Generate pulse sequences for ON/OFF test
        '''
        pulse_cycle = np.array([float(v_on), float(self.v_rest)],
                               [float(v_off), float(self.v_rest)])
        pulse = np.tile(pulse_cycle, (int(num_cycle), 1))
        pulse_length = [width_on, width_off]
        
        return [pulse, pulse_length, 'switch_pulse']


class pulse_measurement(object):
    '''
    Class for running the pulse measurements
    '''
    def __init__(self, instr, exp, station, exp_name, **kwargs):
        '''
        Declare the parameters of the class
        '''
        self.instr = instr
        self.exp = exp
        self.station = station
        self.exp_name = exp_name
        self.terminal = kwargs.get('terminal', 'rear')
        self.four_wires = kwargs.get('four_wires', False)
        self.in_memory = kwargs.get('in_memory', False)
        self.source_limit = kwargs.get('source_limit', 1)
        self.write_period = kwargs.get('write_period', 5)
    
    def equipment_set_up(self, sense_function, source_function):
        '''
        Set up the equipment parameters and do auto_zero
        '''
        self.instr.reset()
        self.instr.terminals(self.terminal)
        self.instr.sense.function(sense_function)
        self.instr.sense.auto_range(True)
        self.instr.source.function(source_function)
        self.instr.source.auto_range(True)
        self.instr.source.limit(self.source_limit)
        self.instr.sense.four_wire_measurement(self.four_wires)
        self.instr.sense.auto_zero_once()
    
    def measurement_set_up(self, pulse_info, run_name):
        '''
        Set up the measurement context manager
        '''
        pulse_type = pulse_info[-1]
        run_name = f'{self.exp_name}_{run_name}_{pulse_type}'

        t = ElapsedTimeParameter('t')
        meas = Measurement(exp = self.exp, station = self.station, name = run_name)
        meas.register_parameter(t)
        meas.register_parameter(self.instr.source.voltage)
        meas.register_parameter(self.instr.sense.current,
                                setpoints = (t, self.instr.source.voltage))
        meas.write_period = self.write_period
        
        return meas, t
    
    def run_single_pulse(self, pulse_info, measurement, t):
        '''
        Apply the pulse and do the measurement
        '''
        if pulse_info[-1] != 'single_pulse':
            return 'This method is for single pulse, please use another method'
        
        pulse = pulse_info[0]
        pulse_length = pulse_info[1]
        
        self.instr.output_enabled.set_to(True)
        with measurement.run() as datasaver, self.instr.output_enabled.set_to(True):
            t.reset_clock()
            for voltage in pulse:
                now = t()
                self.instr.source.voltage(voltage[0])
                before = t()
                datasaver.add_result(
                    (t, now),
                    (self.instr.source.voltage, voltage[0]),
                    (self.instr.sense.current, nan))
                after = t()
                time.sleep(pulse_length - after + before)
                then = t()
                self.instr.source.voltage(voltage[1])
                datasaver.add_result(
                    (t, then),
                    (self.instr.source.voltage, voltage[1]),
                    (self.instr.sense.current, nan))
        
        return datasaver.dataset
    
    def run_pulse_train(self, pulse_info, measurement, t):
        if pulse_info[-1] != 'pulse_train':
            return 'This method is for pulse train, please use another method'
        
        pulse = pulse_info[0]
        pulse_length = pulse_info[1]
        pulse_interval = pulse_info[2]
        
        self.instr.output_enabled.set_to(True)
        with measurement.run() as datasaver, self.instr.output_enabled.set_to(True):
            t.reset_clock()
            for voltage in pulse:
                now = t()
                self.instr.source.voltage(voltage[0])
                before = t()
                datasaver.add_result(
                    (t, now),
                    (self.instr.source.voltage, voltage[0]),
                    (self.instr.sense.current, nan))
                after = t()
                time.sleep(pulse_length - after + before)
                then = t()
                self.instr.source.voltage(voltage[1])
                before = t()
                datasaver.add_result(
                    (t, then),
                    (self.instr.source.voltage, voltage[1]),
                    (self.instr.sense.current, nan))
                after = t()
                time.sleep(pulse_interval - after + before)
        
        return datasaver.dataset
    
    def in_memory_single_pulse(self, pulse_info, measurement, t):
        '''
        In memory pulse measurement to save the time
        '''
        if pulse_info[-1] != 'single_pulse':
            return 'This method is for single pulse, please use another method'
        
        pulse = pulse_info[0]
        pulse_length = pulse_info[1]
        
        self.instr.output_enabled.set_to(True) 
        with measurement.run(dataset_class = DataSetType.DataSetInMem) as datasaver, self.instr.output_enabled.set_to(True):
            t.reset_clock()
            for voltage in pulse:
                now = t()
                self.instr.source.voltage(voltage[0])
                before = t()
                datasaver.add_result(
                    (t, now),
                    (self.instr.source.voltage, voltage[0]),
                    (self.instr.sense.current, nan))
                after = t()
                time.sleep(pulse_length - after + before)
                then = t()
                self.instr.source.voltage(voltage[1])
                datasaver.add_result(
                    (t, then),
                    (self.instr.source.voltage, voltage[1]),
                    (self.instr.sense.current, nan))
        
        return datasaver.dataset
    
    def automatic_raw_data(self, dataset, save_path):
        dataset.export('netcdf', path = save_path)
    
    def current_trace(self, measurement, t):
        '''
        Current traces after the applied voltage pulse
        '''
        self.instr.output_enabled.set_to(True)
        
        with measurement.run() as datasaver, self.instr.output_enabled.set_to(True):
            t.reset_clock()
            now = t()
            self.instr.source.voltage(0.01)
            v = self.instr.source.voltage()
            current = self.instr.sense.current()
            datasaver.add_result(
                (t, now),
                (self.instr.source.voltage, v),
                (self.instr.sense.current, current)
            )
        
        return datasaver.dataset