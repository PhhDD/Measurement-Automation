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

#Create Data File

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

 
def Measure_stability(**kwargs):
	vsd_min = kwargs.get('vsd_min')
	vsd_max = kwargs.get('vsd_max')
	vsd_step = kwargs.get('vsd_step')
	vsd_range = kwargs.get('vsd_range')
	vg_min = kwargs.get('vg_min')
	vg_max = kwargs.get('vg_max')
	vg_step = kwargs.get('vg_step')
	vg_range = kwargs.get('vg_range')
	gain = kwargs.get('gain',10e-9)

	if vsd_min is None:
		vsd_min=min(vsd_range)
	if vsd_max is None:
		vsd_max=max(vsd_range)
	if vg_min is None:
		vg_min=min(vg_range)
	if vg_max is None:
		vg_max=max(vg_range)
	if vsd_range is None:
		vsd_range = [round(vsd,4) for vsd in linspace(vsd_min,vsd_max,round((vsd_max-vsd_min)/vsd_step+1))]
	if vg_range is None:
		vg_range = [round(vg,4) for vg in linspace(vg_min,vg_max,round((vg_max-vg_min)/vg_step+1))]
	if vsd_max>0.5 or vsd_min<-0.5:
		print('Vsd is TOO HIGH!!!!!')
		return 'Vsd is TOO HIGH!!!!!'
	if vg_max>5 or vg_min<-5:
		print('Vg is TOO HIGH!!!!!')
		return 'Vg is TOO HIGH!!!!!'

	sr570.set('gain',sr570_gainlist.index(gain))
	v_vals = [] #create empty arrays...needed for fitting!
	i_vals = []	

	# Create data files
	data_stability = qt.Data(name='SD_%s_Dev%s_Vs%sV%sV%s_Vg%sV%sV%s_gain%s' %(base,Dev_No,vsd_min,vsd_max,vsd_step,vg_min,vg_max,vg_step,gain))
	data_stability.create_file()
	

	# Create 2D plots
	p_trace = qt.Plot2D(data_stability, name='IV trace', coorddim=0, valdim=2, traceofs=0)
	p_stab = qt.Plot3D(data_stability, name='Stability', coorddims=(1,0), valdim=2, traceofs=0)
	p_stab.set_palette('bluewhitered')
	# Create data objects
	

	# Add coordinates and values to the data objects
	data_stability.add_coordinate('Vsd (V)')
	data_stability.add_coordinate('Vg (V)')
	data_stability.add_value('Isd (A)')
	
	ni_daq.set('ao1',vg_min)
	qt.msleep(20)
	
	ni_daq.set('ao0',0.2*vsd_min)
	sleep(0.1)
	ni_daq.set('ao0',0.4*vsd_min)
	sleep(0.1)
	ni_daq.set('ao0',0.6*vsd_min)
	sleep(0.1)
	ni_daq.set('ao0',0.8*vsd_min)
	sleep(0.1)
	ni_daq.set('ao0',vsd_min)
	sleep(0.5)
	for vsd in vsd_range:
		ni_daq.set('ao0',vsd)
		qt.msleep(0.01)

	for vg in vg_range:
		t1= time()
		print('vg =' + str(vg) + 'V')
		ni_daq.set('ao1',vg)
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
	
		for vsd in vsd_range:
			ni_daq.set('ao0',vsd)
			qt.msleep(0.01)			
			i=ni_daq.get('ai0', samples = 10000, freq = 250000)*gain#samples = 10000, freq = 100000 for high quality #samples = 20000, freq = 100000 for lower quality
			# Add data to the file
			data_stability.add_data_point(vsd,vg,i) 		
			p_trace.update()
		data_stability.new_block()
		p_stab.update()
		t2 = time()
		print('Time used: %d s' %(t2-t1))
	#adwin_daq.set('dac2',0) 
	# Ramp all dacs to zero
	ni_daq.set('ao0',0)
	ni_daq.set('ao1',0)

	# Inform wrapper that the measurement has ended
	qt.mend()
	# Close the data file
	data_stability.close_file()
	# Save the plot as a png
	p_stab.save_png()

print('***************************************************************')

Dev_No=11
Address_Dev (Dev_No, Vp, Va)
print('Addressing: Dev%s' %(Dev_No) )
qt.msleep(20)
print('Measuring: Dev%s' %(Dev_No) )
Measure_stability(vsd_min = -0.102, vsd_max = 0.102, vsd_step = 0.002, vg_min = -4, vg_max = 4, vg_step = 0.005, gain = 20e-9)


stahl.set_dacs_zero()
