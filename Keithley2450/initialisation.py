import qcodes as qc
from qcodes.dataset import initialise_database, initialise_or_create_database_at
from qcodes import load_or_create_experiment
from pyvisa import VisaIOError
import os
from pathlib import Path

station = qc.Station()

class instrument_setup(object):
    '''
    Generate an instrument class that has methods to take care of the initialisation

    Parameters:
    path: the primary path
    folder_name: the name of the sample, which is also the name of the created data folder

    load_station() method:
        machine_name: the name of the instrument through the GPIB connection

    generate_database() method:
        base_name: the name of the database, or the experiment planned

    generate_experiment() method:
        device_name: device name (could be the index of the device)
    '''

    def __init__(self, path, folder_name):
        self.path = path
        self.folder_name = folder_name
    
    def load_station(self, machine_name):
        if not station.components:
            station.add_component(machine_name)
            while not station.components:
                pass
        else:
            print('keithley already loaded') 
        return station
    
    def generate_database(self, base_name):
        Dpath = Path(self.path, self.folder_name, base_name)
        filename = base_name + '.db'
        if not os.path.exists(Dpath):
            os.makedirs(Dpath)
        initialise_or_create_database_at(Path(Dpath, filename))
        initialise_database()
        print('Database created.')
        return Dpath
    
    def generate_experiment(self, device_name):
        experiment = load_or_create_experiment(
            experiment_name = self.folder_name,
            sample_name = device_name
        )
        print('Experiments created')
        return experiment