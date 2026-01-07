# IV measurement before burning.
# use scipy (for fitting)
from scipy import stats
from time import time
import numpy as np
# ---------- FILE NAME -----------
base = raw_input('MUX No ')

stahl = qt.instruments.create('stahl','Stahl_DAC',address='COM15')
ni_daq = qt.instruments.create('ni_daq', 'NI_DAQ', id= 'Dev2')
sr570 = qt.instruments.create('sr570', 'SR570', address ='com1')
Merc_Temp = qt.instruments.create('Merc_Temp','MercuryITC',address='COM5')
Merc_Field = qt.instruments.create('Merc_Field','MercuryIPS',address='COM8')
sr570_gainlist = [
		1e-12, 2e-12, 5e-12,
		10e-12, 20e-12, 50e-12,
		100e-12, 200e-12, 500e-12,
		1e-9, 2e-9, 5e-9,
		10e-9, 20e-9, 50e-9,
		100e-9, 200e-9, 500e-9,
		1e-6, 2e-6, 5e-6,
		10e-6, 20e-6, 50e-6,
		100e-6, 200e-6, 500e-6,
		1e-3
	]
Vp=-800 #in mV
Va=400 #in mV

#create Data file

def Address_Dev(Dev_No, Vp, Va):

	Dev_No_inv=32-Dev_No
	#1L/1R
	if ((Dev_No_inv & 16) == 16): 
		stahl.set('dac1', Vp)
		stahl.set('dac9', Va)
	else:
		stahl.set('dac1', Va)
		stahl.set('dac9', Vp)
	#2L/2R	
	if ((Dev_No_inv & 8) == 8): 
		stahl.set('dac2', Vp)
		stahl.set('dac10', Va)
	else:
		stahl.set('dac2', Va)
		stahl.set('dac10', Vp)
	#3L/3R	
	if ((Dev_No_inv & 4) == 4): 
		stahl.set('dac3', Vp)
		stahl.set('dac11', Va)
	else:
		stahl.set('dac3', Va)
		stahl.set('dac11', Vp)	
	#4L/4R
	if ((Dev_No_inv & 2) == 2): 
		stahl.set('dac4', Vp)
		stahl.set('dac12', Va)
	else:
		stahl.set('dac4', Va)
		stahl.set('dac12', Vp)	
		
	#5L/5R
	if ((Dev_No_inv & 1) == 1): 
		stahl.set('dac5', Vp)
		stahl.set('dac13', Va)
	else:
		stahl.set('dac5', Va)
		stahl.set('dac13', Vp)


def Measure_IV(**kwargs):
	vsd_min = kwargs.get('vsd_min')
	vsd_max = kwargs.get('vsd_max')
	vsd_step = kwargs.get('vsd_step')
	vsd_range = kwargs.get('vsd_range')
	gain = kwargs.get('gain')
	vg_set = kwargs.get('vg_set')
	set_fld = kwargs.get('set_fld')
	
	vsd_range = [round(vsd,4) for vsd in linspace(vsd_min,vsd_max,round((vsd_max-vsd_min)/vsd_step+1))]
	if vsd_max>0.5 or vsd_min<-0.5:
		print('Vsd is TOO HIGH!!!!!')
		return 'Vsd is TOO HIGH!!!!!'
	if vg_set>5 or vg_set<-5:
		print('Vg is TOO HIGH!!!!!')
		return 'Vg is TOO HIGH!!!!!'

	v_vals = [] #create empty arrays...needed for fitting!
	i_vals = []

	# Create data files
	data_IV = qt.Data(name='IV_%s_Dev%s_%sT_Vs%sV%sV%s_Vg%sV_gain%s' %(base,Dev_No,set_fld,vsd_min,vsd_max,vsd_step,vg_set,gain))
	data_IV.create_file()

	# Create 2D plots
	ps = qt.Plot2D(data_IV, name='bias trace', coorddim=0, valdim=2, traceofs=0)
	# Create data objects

	# Add coordinates and values to the data objects
	data_IV.add_coordinate('Vsd (V)')
	data_IV.add_coordinate('Vg (V)')
	data_IV.add_value('Isd (A)')
	data_IV.add_coordinate('B (T)')

	ni_daq.set('ao0',0.2*vsd_min)
	qt.msleep(0.1)
	ni_daq.set('ao0',0.4*vsd_min)
	qt.msleep(0.1)
	ni_daq.set('ao0',0.6*vsd_min)
	qt.msleep(0.1)
	ni_daq.set('ao0',0.8*vsd_min)
	qt.msleep(0.1)
	ni_daq.set('ao0',vsd_min)
	qt.msleep(0.5)
	
	fld = Merc_Field.get('F')
	print('Magnetic Filed = %.3f T' %fld)
	for vsd in vsd_range:   

		ni_daq.set('ao0',vsd)
		i=ni_daq.get('ai0', samples = 10000, freq = 250000)*gain

		# Wait 0.01 second
		qt.msleep(0.01)

		# Add data to the file
		data_IV.add_data_point(vsd,vg_set,i,fld) # data_IV.add_data_point(vsd,gain*i*1e9)
		# Add values to array (for fitting)
		v_vals.append(vsd)
		i_vals.append(i)
		# Update the IV plot  
		ps.update()
	
	# Ramp all dacs to zero
	ni_daq.set('ao0',0)
	# Inform wrapper that the measurement has ended
	qt.mend()
	# Close the data file
	data_IV.close_file()
	# Save the plot as a png
	ps.save_png()

def Measure_FD_IV(**kwargs):
	FD_vsd_min = kwargs.get('vsd_min')
	FD_vsd_max = kwargs.get('vsd_max')
	FD_vsd_step = kwargs.get('vsd_step')
	FD_gain = kwargs.get('gain')
	FD_vg_set = kwargs.get('vg_set')
	FD_set_fld_list = kwargs.get('FD_set_fld_list')

	FD_vsd_range = [round(FD_vsd,4) for FD_vsd in linspace(FD_vsd_min,FD_vsd_max,round((FD_vsd_max-FD_vsd_min)/FD_vsd_step+1))]
	if FD_vsd_max>0.5 or FD_vsd_min<-0.5:
		print('Vsd is TOO HIGH!!!!!')
		return 'Vsd is TOO HIGH!!!!!'
	if FD_vg_set>5 or FD_vg_set<-5:
		print('Vg is TOO HIGH!!!!!')
		return 'Vg is TOO HIGH!!!!!'
	
	sr570.set('gain',sr570_gainlist.index(FD_gain))
	
	ni_daq.set('ao1',FD_vg_set)
	print('setting gate voltage and wait for 20s to reduce transient')
	qt.msleep(20)
	
	ni_daq.set('ao0',0.2*FD_vsd_min)
	qt.msleep(0.1)
	ni_daq.set('ao0',0.4*FD_vsd_min)
	qt.msleep(0.1)
	ni_daq.set('ao0',0.6*FD_vsd_min)
	qt.msleep(0.1)
	ni_daq.set('ao0',0.8*FD_vsd_min)
	qt.msleep(0.1)
	ni_daq.set('ao0',FD_vsd_min)
	qt.msleep(0.1)
	for FD_vsd in FD_vsd_range:
		ni_daq.set('ao0',FD_vsd)
		qt.msleep(0.01)
	qt.msleep(0.1)
	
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
		
		tK = Merc_Temp.get('T')
		print('Temperature = %.2f K' %tK)
		
		ni_daq.set('ao0',0.2*FD_vsd_min)
		qt.msleep(0.1)
		ni_daq.set('ao0',0.4*FD_vsd_min)
		qt.msleep(0.1)
		ni_daq.set('ao0',0.6*FD_vsd_min)
		qt.msleep(0.1)
		ni_daq.set('ao0',0.8*FD_vsd_min)
		qt.msleep(0.1)
		ni_daq.set('ao0',FD_vsd_min)
		qt.msleep(0.1)
		for FD_vsd in FD_vsd_range:
			ni_daq.set('ao0',FD_vsd)
			qt.msleep(0.01)
		qt.msleep(0.1)
		
		Measure_IV(vsd_min=FD_vsd_min, vsd_max=FD_vsd_max, vsd_step=FD_vsd_step, gain=FD_gain, vg_set=FD_vg_set, set_fld=FD_set_fld)


print('***************************************************************')

Dev_No=11
Address_Dev (Dev_No, Vp, Va)
print('Addressing: Dev%s' %(Dev_No) )
qt.msleep(20)
print('Measuring: Dev%s' %(Dev_No) )


set_fld_min=0
set_fld_max=3
set_fld_step=0.01
set_fld_list = [round(fld,4) for fld in linspace(set_fld_min,set_fld_max,round((set_fld_max-set_fld_min)/set_fld_step+1))]


ramp_rate = 0.1 # T/min
Merc_Field.set('Floop',True)
Merc_Field.set('RFST', ramp_rate)  # sets rate of field change to 0.1 T/min (default is ~0.3)
Merc_Field.set('ACTN', 'HOLD')  # enter HOLD mode from CLMP mode at zero current

#set_fld_list.reverse()
print('Field list',set_fld_list)
Measure_FD_IV(vsd_min = -0.05, vsd_max = 0.05, vsd_step = 0.001, gain = 1e-9, vg_set=-3.7, FD_set_fld_list=set_fld_list)

set_fld_list.reverse()
print('Field list',set_fld_list)
Measure_FD_IV(vsd_min = -0.05, vsd_max = 0.05, vsd_step = 0.001, gain = 1e-9, vg_set=-3.35, FD_set_fld_list=set_fld_list)

set_fld_list.reverse()
print('Field list',set_fld_list)
Measure_FD_IV(vsd_min = -0.05, vsd_max = 0.05, vsd_step = 0.001, gain = 1e-9, vg_set=-2.75, FD_set_fld_list=set_fld_list)

set_fld_list.reverse()
print('Field list',set_fld_list)
Measure_FD_IV(vsd_min = -0.05, vsd_max = 0.05, vsd_step = 0.001, gain = 2e-9, vg_set=-1.95, FD_set_fld_list=set_fld_list)

set_fld_list.reverse()
print('Field list',set_fld_list)
Measure_FD_IV(vsd_min = -0.05, vsd_max = 0.05, vsd_step = 0.001, gain = 5e-10, vg_set=-1.1, FD_set_fld_list=set_fld_list)

set_fld_list.reverse()
print('Field list',set_fld_list)
Measure_FD_IV(vsd_min = -0.05, vsd_max = 0.05, vsd_step = 0.001, gain = 5e-11, vg_set=-0.3, FD_set_fld_list=set_fld_list)

set_fld_list.reverse()
print('Field list',set_fld_list)
Measure_FD_IV(vsd_min = -0.05, vsd_max = 0.05, vsd_step = 0.001, gain = 1e-10, vg_set=0, FD_set_fld_list=set_fld_list)

set_fld_list.reverse()
print('Field list',set_fld_list)
Measure_FD_IV(vsd_min = -0.05, vsd_max = 0.05, vsd_step = 0.001, gain = 1e-10, vg_set=0.1, FD_set_fld_list=set_fld_list)

set_fld_list.reverse()
print('Field list',set_fld_list)
Measure_FD_IV(vsd_min = -0.05, vsd_max = 0.05, vsd_step = 0.001, gain = 5e-11, vg_set=0.6, FD_set_fld_list=set_fld_list)

set_fld_list.reverse()
print('Field list',set_fld_list)
Measure_FD_IV(vsd_min = -0.05, vsd_max = 0.05, vsd_step = 0.001, gain = 1e-10, vg_set=1.75, FD_set_fld_list=set_fld_list)

set_fld_list.reverse()
print('Field list',set_fld_list)
Measure_FD_IV(vsd_min = -0.05, vsd_max = 0.05, vsd_step = 0.001, gain = 5e-10, vg_set=3.35, FD_set_fld_list=set_fld_list)

set_fld_list.reverse()
print('Field list',set_fld_list)
Measure_FD_IV(vsd_min = -0.05, vsd_max = 0.05, vsd_step = 0.001, gain = 5e-10, vg_set=3.5, FD_set_fld_list=set_fld_list)

set_fld_list.reverse()
print('Field list',set_fld_list)
Measure_FD_IV(vsd_min = -0.05, vsd_max = 0.05, vsd_step = 0.001, gain = 5e-10, vg_set=3.75, FD_set_fld_list=set_fld_list)

ni_daq.set('ao0',0)
ni_daq.set('ao1',0)

print('Ramping to zero')
Merc_Field.set('ACTN', 'RTOZ')
fld = Merc_Field.get('F')
while abs(fld) > 0.01:
	fld = Merc_Field.get('F')
	print('Current field: %.2f T' % (fld))
	sleep(5)

wait_time = 60
qt.msleep(wait_time)

stahl.set_dacs_zero()
