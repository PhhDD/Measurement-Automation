# %% import modules ########################################################
import qcodes as qc
from qcodes.instrument_drivers.tektronix.Keithley_2450 import Keithley2450
from qcodes.dataset import experiments
from pyvisa import VisaIOError

from initialisation import instrument_setup
from pulse_utils import pulse_generator, pulse_measurement
from motor_utils import array_generator, hop_array_generator, Motor

# %% connect to keithley and set up station #################################
keithley = Keithley2450("keithley", "GPIB0::18::INSTR")
keithley.reset()

# %% initialise the working directory and create database ###################
instrument = instrument_setup('C:/Users/Lapo/hewen/Data', # Parent directory where all the data is saved
                              'Au-only-1213') # Name of the folder, also the sample name
station = instrument.load_station(keithley)
data_path = instrument.generate_database('Switch Search') # experiment name

# %% pulse class ###########################################################
exp = instrument.generate_experiment('C5') # device index
pulse_gen = pulse_generator(0.01)
pulse_measure = pulse_measurement(keithley, exp, station, 'pulse_test',
                                  terminal = 'rear',
                                  four_wires = False,
                                  in_memory = False,
                                  write_period = 1,
                                  source_limit = 0.1)

pulse_info = pulse_gen.single_pulse(5, 1)

pulse_measure.equipment_set_up('current', 'voltage')
measurement, t = pulse_measure.measurement_set_up(pulse_info, 'single_pulse_test')
#dataset = pulse_measure.run_single_pulse(pulse_info, measurement, t)
dataset = pulse_measure.in_memory_single_pulse(pulse_info, measurement, t)
pulse_measure.automatic_raw_data(dataset, data_path)

# %% check experiments ####################################################
'''
Gives the list of the measurements that have been carried out in the following format:
    [folder_name/sample_name#device_name#experiment_number@database path
    --------------------------------------------------------------------
    experimental_run_id-experiment_name-experimental_run_id-input,output-number of data points
'''
experiments()

# %% automate stage move and measure ######################################
dev_array = array_generator('A', # starting letter
                            'A', # ending letter, keep the same for the same column
                            12, # the number of rows
                            'Planar', # the type of the device array
                            'None' # only used for crossbar
                            )

stage = Motor(dev_array, # device array
              0, # the interval in micrometer between columns, unit in micrometers
              600, # the interval in micrometer between rows, unit in micrometers
              current_position = 'A1')

for key in stage.arraydict:
    exp = instrument.generate_experiment(key) # device index
    stage.planar_stage_move(key)
    print(f'Stage moved to {stage.current_pos}, start the measurement')
    
    try:
        pass
    except:
        print('Experiments didn\'t perform')
        continue
    
print(stage.arraydict)
# %% manual stage move ###################################################
stage.planar_stage_move('A1')

# %%
print(dataset.to_pandas_dataframe())
