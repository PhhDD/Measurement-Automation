# IV measurement before burning.
# use scipy (for fitting)
from scipy import stats
from time import time
import numpy as np
# ---------- FILE NAME -----------
Merc_Temp = qt.instruments.create('Merc_Temp','MercuryITC',address='COM4')

#create Data file

set_temp = 20

	# Create data files
dat = qt.Data(name='test_heater_off')
dat.create_file()
dat.add_coordinate('time (s)')
dat.add_value('T (K)')

	# Create 2D plots
p_trace = qt.Plot2D(dat, name='Tt', coorddim=0, valdim=1, traceofs=0)

Merc_Temp.set('Tloop',True)
Merc_Temp.set('Tsetpoint',set_temp)
temp = 0
while abs(set_temp-temp) > 0.05:
    temp = Merc_Temp.get('T')
    print('Current temperature: %.2f K' % (temp))
    sleep(5)


set_time = 3600
t1 = time()
t = 0
while t < set_time:
    tK=Merc_Temp.get('T')
    t2 = time()
    t = t2 - t1
    dat.add_data_point(t,tK)
    print('Temperature is: %.2f K' %tK)    
    p_trace.update()
    sleep(1)
    
Merc_Temp.set('Tsetpoint',0)

qt.mend()
dat.close_file()
p_trace.save_png()
