# IV measurement before burning.
# use scipy (for fitting)
from scipy import stats
from time import time
import numpy as np

Merc_Temp = qt.instruments.create('Merc_Temp','MercuryITC',address='COM4')
Merc_Field = qt.instruments.create('Merc_Field','MercuryIPS',address='COM5')


dat = qt.Data(name='T_F')
dat.create_file()
dat.add_coordinate('time (s)')
dat.add_value('T (K)')
dat.add_coordinate('B (T)')

# Create 2D plots
p_trace = qt.Plot2D(dat, name='Tt', coorddim=0, valdim=1, traceofs=0)


set_fld_min=0
set_fld_max=3
set_fld_step=0.01
set_fld_list = [round(fld,4) for fld in linspace(set_fld_min,set_fld_max,(set_fld_max-set_fld_min)/set_fld_step+1)]

ramp_rate = 0.1 # T/min
Merc_Field.set('Floop',True)
Merc_Field.set('RFST', ramp_rate)  # sets rate of field change to 0.1 T/min (default is ~0.3)
Merc_Field.set('ACTN', 'HOLD')  # enter HOLD mode from CLMP mode at zero current


set_time = 60

for FD_set_fld in FD_set_fld_list:
	Merc_Field.set('FSET', FD_set_fld)  # set field set point to m
	print('Ramping to %.2f T' % FD_set_fld)
	Merc_Field.set('ACTN', 'RTOS')  # tell magnet to ramp to set point at ramp rate RFST
	fld = Merc_Field.get('F')
	while abs(FD_set_fld-fld) > 0.001:
		fld = Merc_Field.get('F')
		print('Current Field: %.3f T' % (fld))
		sleep(2)
	while abs(FD_set_fld-fld) > 0.001:
		fld = Merc_Field.get('F')
		print('Current Field: %.3f T' % (fld))
		sleep(2)
	sleep(5)
	print('Wait for 5s...')

	t1 = time()
	t = 0

	while t < set_time:
		tK = Merc_Temp.get('T')
		t2 = time()
		t = t2 - t1
		dat.add_data_point(t,tK,fld)
		print('Temperature is: %.2f K' %tK)	
		p_trace.update()
		sleep(1)
		
	qt.msleep(0.1)

qt.mend()
dat.close_file()
p_trace.save_png()