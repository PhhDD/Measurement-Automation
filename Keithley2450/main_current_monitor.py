# %% import modules ########################################################
import qcodes as qc
from qcodes.instrument_drivers.tektronix.Keithley_2450 import Keithley2450
from qcodes.dataset import experiments
from pyvisa import VisaIOError

from constant_voltage import Cvoltage
from initialisation import instrument_setup

# %% connect to keithley ###################################################
keithley = Keithley2450("keithley", "GPIB0::18::INSTR")

# %% initialise the working directory and create database ##################
instrument = instrument_setup('C:/Users/Lapo/hewen/Probe_Station_Data', # Parent directory where all the data is saved
                              'MOS2') # Name of the folder, also the sample name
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
curr_monitor = Cvoltage(keithley, station, 'initial_sweep',
               terminal = 'rear',
               
               # Measurement configuration
               voltage = 5,
               runtime = 5,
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
curr_monitor.equipment_set_up() # source function, needs to change range if mode changed
exp = instrument.generate_experiment('TEST') # device index
measurement = curr_monitor.measurement_set_up(exp)
dataset = curr_monitor.current_monitor(measurement)