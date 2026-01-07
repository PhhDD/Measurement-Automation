import qcodes as qc
import pandas as pd
import numpy as np
from pathlib import Path
from qcodes.dataset import initialise_database, experiments, initialise_or_create_database_at
from qcodes import load_by_id, load_experiment_by_name
import os
import math

class data(object):
    def __init__(self, **kwargs):
        self.par_path = kwargs.get('par_path', "E:/Data")
        self.sec_path = kwargs.get('sec_path', "Probe_Station_Data/NIT-PhOPh_Crossbars")
        self.db_path = kwargs.get('db_path', "Switch Search.db")

    def load_database(self):
        initialise_or_create_database_at(Path(self.par_path, self.sec_path, self.db_path))
        initialise_database()

    def get_last_id(self):
        experiment = experiments()
        last_exp = load_experiment_by_name(
            name = experiment[-1].name,
            sample = experiment[-1].sample_name)
        for dataset in last_exp.data_sets():
            id = dataset.run_id

        return id

    def get_suffix_name(index):
        if index % 2 == 1:
            x_suffix = f'Voltage_cycle-{index}'
            y_suffix = f'Current_cycle-{index}'
        elif index % 2 == 0:
            x_suffix = f'Voltage_cycle-{index}'
            y_suffix = f'Current_cycle-{index}'

        return x_suffix, y_suffix

    def extract_raw_data(self, data_id):
        save_path = Path(self.par_path, self.sec_path, "Raw DAT Files")
        if not os.path.exists(save_path):
            os.mkdir(save_path)
        for i in range(1, data_id + 1):
            dataset = load_by_id(i)
            filename = f'{dataset.sample_name}-{dataset.run_id}-{dataset.name}.dat'
            df = dataset.to_pandas_dataframe()
            df.to_csv(Path(save_path, filename), index = True)
        print('Data conversion done')
        
        return save_path
