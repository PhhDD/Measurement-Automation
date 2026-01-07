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

zi_lockin.set('auxout2_outputselect',-1)
zi_lockin.set('auxout3_outputselect',-1)
zi_lockin.set('auxout2_limitlower',-5.0)
zi_lockin.set('auxout2_limitupper',5.0)
zi_lockin.set('auxout3_limitlower',-5.0)
zi_lockin.set('auxout3_limitupper',5.0)
sr570.set('filter',5)
#Create Data File

def Measure_IVg(**kwargs):
	vsd_set = kwargs.get('vsd_set')
	vg_min = kwargs.get('vg_min')
	vg_max = kwargs.get('vg_max')
	vg_step = kwargs.get('vg_step')
	vg_range = kwargs.get('vg_range')
	gain = kwargs.get('gain',1e-9)

	if vsd_set/v_div>0.5 or vsd_set/v_div<-0.5:
		return 'Vsd is TOO HIGH!!!!!'
	if vg_min is None:
		vg_min=max(vg_range)
	if vg_max is None:
		vg_max=max(vg_range)
	if vg_range is None:
		vg_range = [round(vg,4) for vg in linspace(vg_min,vg_max,round((vg_max-vg_min)/vg_step+1))]
	if vg_max>5 or vg_min<-5:
		return 'Vg is TOO HIGH!!!!!'

	sr570.set('gain',sr570_gainlist.index(gain))

	# Create data files
	data_IVg = qt.Data(name='IVg_Dev_%s_Vs%sV_Vg%sV%sV%s_gain%s' %(base,vsd_set/v_div,vg_min,vg_max,vg_step,gain))
	data_IVg.create_file()

	# Create 2D plots
	ps = qt.Plot2D(data_IVg, name='gate trace', coorddim=1, valdim=2, traceofs=0)
	# Create data objects

	# Add coordinates and values to the data objects
	data_IVg.add_value('Vsd (V)')
	data_IVg.add_coordinate('Vg (V)')
	data_IVg.add_value('Isd (A)')

	zi_lockin.set('auxout2_offset',vsd_set)
	qt.msleep(10)

	zi_lockin.set('auxout3_offset',0.2*vg_min)
	qt.msleep(0.1)
	zi_lockin.set('auxout3_offset',0.4*vg_min)
	qt.msleep(0.1)
	zi_lockin.set('auxout3_offset',0.6*vg_min)
	qt.msleep(0.1)
	zi_lockin.set('auxout3_offset',0.8*vg_min)
	qt.msleep(0.1)
	zi_lockin.set('auxout3_offset',vg_min)
	qt.msleep(0.5)

	print('measuring...')
	t1= time()
	for vg in vg_range:
		zi_lockin.set('auxout3_offset',vg)

		# Wait 0.01 second
		qt.msleep(0.01)
		s=zi_lockin.poll(0.01)
		i=mean(s['auxin1'])*gain

		# Add data to the file
		data_IVg.add_data_point(vsd_set/v_div,vg,i)
		
		# Update the IV plot
		ps.update()
	
	data_IVg.new_block()
	qt.msleep(0.05)
	t2 = time()
	print('Time used: %d s' %(t2-t1))
	# Ramp all dacs to zero
	zi_lockin.set('auxout2_offset',0)
	zi_lockin.set('auxout3_offset',0)
	# Inform wrapper that the measurement has ended
	qt.mend()
	# Close the data file
	data_IVg.close_file()
	# Save the plot as a png
	ps.save_png()

Measure_IVg(vsd_set=0.2, vg_min=-4,vg_max=4,vg_step=0.1, gain=1e-9)
