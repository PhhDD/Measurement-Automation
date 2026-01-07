# %% import modules ########################################################
import qcodes as qc
from qcodes.instrument_drivers.tektronix.Keithley_2450 import Keithley2450
from qcodes.dataset import experiments
from pyvisa import VisaIOError

from sweep_utils import sweeps
from initialisation import instrument_setup
from motor_utils import array_generator, hop_array_generator, Motor

# %% connect to keithley ###################################################
keithley = Keithley2450("keithley", "GPIB0::18::INSTR")

# %% initialise the working directory and create database ##################
instrument = instrument_setup('C:/Users/Lapo/hewen/Probe_Station_Data', # Parent directory where all the data is saved
                              'Test') # Name of the folder, also the sample name
station = instrument.load_station(keithley)
data_path = instrument.generate_database('I-V') # experiment name

#* Sample Naming Convention:
#*      For Crossbars Sample:
#*          [Drying Method]_[Solvent][Spin Speed]_[Molecule Name]_[Date Made]
#*      For Planar Sample:
#*          [Drying Method]_[Solvent][Spin Speed (if spin coated)/Processing Method Name]_[Molecule Name]_[Date Made]
#* Device Naming Convention:
#*      For Crossbars Sample:
#*          [T/B][L/R][50/100/200]-[Label]
#*      For Planar Sample:
#*          [Device Label]

# %% sweep class configure ##################################################
Sweep = sweeps(keithley, station, 'initial_sweep',
               terminal = 'rear',
               
               # Measurement configuration
               polarity = True,
               start_v = -4,
               stop_v = 4,
               step_v = 0.1,
               num_points = 1,
               num_cycles = 0.5,
               write_period = 0.5,
               
               # Source configuration
               source_function = 'voltage',
               read_back = True,
               auto_delay = True,
               source_auto_range = False,
               delay = 1,
               source_limit = 0.000001,
               source_range = 20,
               
               # Sense configuration
               sense_function = 'current',
               filter = False,
               auto_zero = True,
               four_wires = False,
               sense_auto_range = True,
               nplc = 1,
               sense_range = 0.000000001,
               filter_count = 10)

# %% example measurement running code ########################################
Sweep.equipment_set_up() # source function, needs to change range if mode changed
exp = instrument.generate_experiment('1') # device index
measurement = Sweep.measurement_set_up(exp)
dataset = Sweep.sweep(measurement)

# When doing switch search, keeps the start_v as the starting voltage wanted for the final sweep, stop_v should be the initial searching voltage

#switching_v = search.switch_search(20, # Maximum searching voltage
#                                   5, # Step change of the voltage during search
#                                   0.7, # Search confidence
#                                   measurement)

# %% automate array stage move and measure ##################################
dev_array = array_generator('A', # starting letter
                            'A', # ending letter, keep the same for the same column
                            12, # the number of rows
                            'Planar', # the type of the device array
                            'None') # only used for crossbar

stage = Motor(dev_array, # device array
              0, # the interval in micrometer between columns, unit in micrometers
              600, # the interval in micrometer between rows, unit in micrometers
              current_position = 'A1')

for key in stage.arraydict:
    if stage.arraydict[key] == True:
        continue
    if key != stage.current_pos:
        stage.planar_stage_move(key)
        print(f'Stage moved to {stage.current_pos}, start the measurement')
    print(f'Stage at {stage.current_pos}, start the measurement') 
    try:
        Sweep.equipment_set_up()
        exp = instrument.generate_experiment(key) # device index
        measurement = Sweep.measurement_set_up(exp)
        dataset = Sweep.sweep(measurement)
        stage.arraydict[key] = True
    except:
        print('Experiments didn\'t perform')
        continue
print(stage.arraydict)

# %% automate PM1000 array stage move and measure ##################################
dev_array = array_generator('A', # starting letter
                            'K', # ending letter, keep the same for the same column
                            21, # the number of rows
                            'Planar', # the type of the device array
                            'None') # only used for crossbar

stage = Motor(dev_array, # device array
              800, # the interval in micrometer between columns, unit in micrometers
              400, # the interval in micrometer between rows, unit in micrometers
              current_position = 'A1')

for key in stage.arraydict:
    if stage.arraydict[key] == True:
        continue
    if key != stage.current_pos:
        stage.planar_stage_move(key)
        print(f'Stage moved to {stage.current_pos}, start the measurement')
    print(f'Stage at {stage.current_pos}, start the measurement') 
    try:
        Sweep.equipment_set_up()
        exp = instrument.generate_experiment(key) # device index
        measurement = Sweep.measurement_set_up(exp)
        dataset = Sweep.sweep(measurement)
        stage.arraydict[key] = True
    except:
        print('Experiments didn\'t perform')
        continue
print(stage.arraydict)

# %% automate hop stage move and measure ####################################
dev_array = hop_array_generator(['C', 'B'],
                                [1],
                                'planar',
                                'None')

stage = Motor(dev_array,
              0,
              600,
              current_position = 'C1')

for key in stage.arraydict:
    if stage.arraydict[key] == True:
        continue
    print(f'Stage at {stage.current_pos}, start the measurement')
    try:
        Sweep.equipment_set_up()
        exp = instrument.generate_experiment(key) # device index
        measurement = Sweep.measurement_set_up(exp)
        dataset = Sweep.sweep(measurement)
        stage.arraydict[key] = True
    except:
        print('Experiments didn\'t perform')
        continue
    stage.planar_stage_move('C12')
print(stage.arraydict)

# %% automate crossbar stage move and measure ##############################
dev_array = array_generator('A',
                            'A',
                            10,
                            'Crossbar',
                            'BL50') # [T/B][L/R][50/100/200]

stage = Motor(dev_array,
              600,
              600,
              current_position = 'BL50-1')

for key in stage.arraydict:
    if stage.arraydict[key] == True:
        continue
    if key != stage.current_pos:
        stage.planar_stage_move(key)
        print(f'Stage moved to {stage.current_pos}, start the measurement')
    print(f'Stage at {stage.current_pos}, start the measurement')  
    try:
        Sweep.equipment_set_up()
        exp = instrument.generate_experiment(key) # device index
        measurement = Sweep.measurement_set_up(exp)
        dataset = Sweep.sweep(measurement)
        stage.arraydict[key] = True
    except:
        print('Experiments didn\'t perform')
        continue
print(stage.arraydict)

# %% resistance measurement ################################################
R = Sweep.resistance(1, 'direct sense')
if R > 1000000000:
    print(f'{R/1000000000} GOhm')
elif 1000000 < R < 1000000000:
    print(f'{R/1000000} MOhm')
else:
    print(f'{R} Ohm')
    
# %%
dev_array = array_generator('A',
                            'A',
                            10,
                            'Crossbar',
                            'BL50') # [T/B][L/R][50/100/200]

stage = Motor(dev_array, # device array
              0, # the interval in micrometer between columns, unit in micrometers
              600, # the interval in micrometer between rows, unit in micrometers
              current_position = 'A12')

# %% manual stage move #####################################################
#stage.current_pos = 'A4'
stage.planar_stage_move('A1')

# %% print dataset #########################################################
print(dataset.to_pandas_dataframe())

# %% check experiments #####################################################
'''
Gives the list of the measurements that have been carried out in the following format:
    [folder_name/sample_name#device_name#experiment_number@database path
    --------------------------------------------------------------------
    experimental_run_id-experiment_name-experimental_run_id-input,output-number of data points
'''
experiments()
