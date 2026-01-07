# IV measurement before burning.
# use scipy (for fitting)
from scipy import stats
from time import time
import numpy as np

if 'zi_lockin' not in qt.instruments.get_instrument_names():
	zi_lockin = qt.instruments.create('zi_lockin','ZI_Lockin',device_id='dev6064')
if 'sr570' not in qt.instruments.get_instrument_names():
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

v_div=1

print('v_div= %s' % v_div)
# ---------- FILE NAME -----------
base = raw_input('Dev No ')

#Create Data File

zi_lockin.set('auxout2_outputselect',-1)
zi_lockin.set('auxout3_outputselect',-1)
zi_lockin.set('auxout2_limitlower',-5.0)
zi_lockin.set('auxout2_limitupper',5.0)
zi_lockin.set('auxout3_limitlower',-5.0)
zi_lockin.set('auxout3_limitupper',5.0)

sr570.set('filter',3)
sr570.set('lowpassfreq',7)

def Measure_stability(**kwargs):
	vsd_min = kwargs.get('vsd_min')
	vsd_max = kwargs.get('vsd_max')
	vsd_step = kwargs.get('vsd_step')
	vsd_range = kwargs.get('vsd_range')
	vg_min = kwargs.get('vg_min')
	vg_max = kwargs.get('vg_max')
	vg_step = kwargs.get('vg_step')
	vg_range = kwargs.get('vg_range')
	reverse_vg = kwargs.get('reverse_vg',0)
	gain = kwargs.get('gain',1e-9)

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
	if vsd_max/v_div>2 or vsd_min/v_div<-2:
		print('Vsd is TOO HIGH!!!!!')
		return
	if vg_max>5 or vg_min<-5:
		print('Vg is TOO HIGH!!!!!')
		return

	sr570.set('gain',sr570_gainlist.index(gain))

	# Create data files
	data_stability = qt.Data(name='SD_Dev_%s_Vs%sV%sV%s_Vg%sV%sV%s_gain%s' %(base,vsd_min/v_div,vsd_max/v_div,vsd_step/v_div,vg_min,vg_max,vg_step,gain))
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
	
	if reverse_vg==1:
		vg_range.reverse()
	
	zi_lockin.set('auxout3_offset',vg_range[0])
	print('setting gate voltage and wait for 20s to reduce transient')
	qt.msleep(20)
	for vsd in vsd_range:
		zi_lockin.set('auxout2_offset',vsd)
		qt.msleep(0.01)

	for vg in vg_range:
		t1= time()
		print('vg = ' + str(vg) + 'V')
		zi_lockin.set('auxout3_offset',vg)
		zi_lockin.set('auxout2_offset',0.2*vsd_min)
		qt.msleep(0.1)
		zi_lockin.set('auxout2_offset',0.4*vsd_min)
		qt.msleep(0.1)
		zi_lockin.set('auxout2_offset',0.6*vsd_min)
		qt.msleep(0.1)
		zi_lockin.set('auxout2_offset',0.8*vsd_min)
		qt.msleep(0.1)
		zi_lockin.set('auxout2_offset',vsd_min)
		qt.msleep(0.5)
	
		for vsd in vsd_range:
			zi_lockin.set('auxout2_offset',vsd)
			qt.msleep(0.02)		
			s=zi_lockin.poll(0.05)
			i=mean(s['auxin1'])*gain
			# Add data to the file
			data_stability.add_data_point(vsd/v_div,vg,i)

		zi_lockin.set('auxout2_offset',0.8*vsd_max)
		qt.msleep(0.1)
		zi_lockin.set('auxout2_offset',0.6*vsd_max)
		qt.msleep(0.1)
		zi_lockin.set('auxout2_offset',0.4*vsd_max)
		qt.msleep(0.1)
		zi_lockin.set('auxout2_offset',0.2*vsd_max)
		qt.msleep(0.1)
		zi_lockin.set('auxout2_offset',0)
		qt.msleep(0.1)
		p_trace.update()
		p_stab.update()
		data_stability.new_block()
		#qt.msleep(0.5)
		t2 = time()
		print('Time used: %d s' %(t2-t1))
		
	# Ramp all dacs to zero
	zi_lockin.set('auxout2_offset',0)
	zi_lockin.set('auxout3_offset',0)

	# Inform wrapper that the measurement has ended
	qt.mend()
	# Close the data file
	data_stability.close_file()
	# Save the plot as a png
	p_stab.save_png()

print('***************************************************************')

print('Measuring: Dev %s' %(base) )
# Measure_stability(vsd_min=-0.40,vsd_max=0.40,vsd_step=0.01, vg_min=-4,vg_max=4,vg_step=0.05, gain=50e-9)
# Measure_stability(vsd_min=-0.20,vsd_max=0.20,vsd_step=0.01, vg_min=-3,vg_max=3,vg_step=0.1, gain=0.5e-9)
# Measure_stability(vsd_min=-0.10,vsd_max=0.10,vsd_step=0.005, vg_min=-2,vg_max=2,vg_step=0.1, gain=0.1e-9)
# Measure_stability(vsd_min=-0.404,vsd_max=0.404,vsd_step=0.002, vg_min=0,vg_max=3,vg_step=0.001, gain=1e-12)
# Measure_stability(vsd_min=-0.202,vsd_max=0.202,vsd_step=0.001, vg_min=-4,vg_max=4,vg_step=0.002, gain=0.02e-9)
# Measure_stability(vsd_min=-0.102,vsd_max=0.102,vsd_step=0.001, vg_min=-4,vg_max=4,vg_step=0.002, gain=0.01e-9)
# Measure_stability(vsd_min=-0.404,vsd_max=0.404,vsd_step=0.002, vg_min=-4,vg_max=4,vg_step=0.005, gain=0.5e-9)
# Measure_stability(vsd_min=-0.202,vsd_max=0.202,vsd_step=0.001, vg_min=-3,vg_max=2,vg_step=0.002, gain=0.05e-9)
Measure_stability(vsd_min=-2,vsd_max=2,vsd_step=0.005, vg_min=2,vg_max=4,vg_step=0.005, gain=1e-9)
# Measure_stability(vsd_min=-0.202,vsd_max=0.202,vsd_step=0.001, vg_min=-4,vg_max=0,vg_step=0.002, gain=20e-9)
# Measure_stability(vsd_min=-4.0,vsd_max=4.0,vsd_step=0.1, vg_min=-3.0,vg_max=-1.0,vg_step=0.05, gain=5e-11)
# Measure_stability(vsd_min=-2.0,vsd_max=2.0,vsd_step=0.1, vg_min=-2.8,vg_max=-1.2,vg_step=0.05, gain=1e-11)
# Measure_stability(vsd_min=-4.04,vsd_max=4.04,vsd_step=0.02, vg_min=-3.0,vg_max=-1.0,vg_step=0.001, gain=5e-11, reverse_vg=0)
# Measure_stability(vsd_min=-2.02,vsd_max=2.02,vsd_step=0.01, vg_min=-2.6,vg_max=-1.2,vg_step=0.001, gain=1e-11, reverse_vg=0)

sr570.set('filter',5)