# IV measurement before burning.
# use scipy (for fitting)
from scipy import stats
from time import time
import numpy as np

zi_lockin = qt.instruments.create('zi_lockin','ZI_Lockin',device_id='dev6064')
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

#sr570.set('filter',4)
#sr570.set('lowpassfreq',6)
zi_lockin.set('auxout2_outputselect',-1)
zi_lockin.set('auxout3_outputselect',-1)
zi_lockin.set('auxout2_limitlower',-5.0)
zi_lockin.set('auxout2_limitupper',5.0)
zi_lockin.set('auxout3_limitlower',-5.0)
zi_lockin.set('auxout3_limitupper',5.0)

def Measure_IVg_cycle(**kwargs):
	vsd_set = kwargs.get('vsd_set')
	vg_min = kwargs.get('vg_min')
	vg_max = kwargs.get('vg_max')
	vg_step = kwargs.get('vg_step')
	vg_range = kwargs.get('vg_range')
	gain = kwargs.get('gain',1e-9)
	n_cycle = kwargs.get('n_cycle',1)

	if vsd_set/v_div>0.5 or vsd_set/v_div<-0.5:
		print('Vsd is TOO HIGH!!!!!')
		return 'Vsd is TOO HIGH!!!!!'
	if vg_min is None:
		vg_min=max(vg_range)
	if vg_max is None:
		vg_max=max(vg_range)
	if vg_range is None:
		vg_range = [round(vg,4) for vg in linspace(vg_min,vg_max,round((vg_max-vg_min)/vg_step+1))]
	if vg_max>5 or vg_min<-5:
		print('Vg is TOO HIGH!!!!!')
		return 'Vg is TOO HIGH!!!!!'
	n_cycle_range = [round(n) for n in linspace(1,n_cycle,n_cycle)]

	sr570.set('gain',sr570_gainlist.index(gain))

	# Create data files
	data_IVg = qt.Data(name='IVg_Dev%s_Vs%sV_Vg%sV%sV%s_gain%s' %(base,vsd_set/v_div,vg_min,vg_max,vg_step,gain))
	data_IVg.create_file()

	# Create 2D plots
	ps = qt.Plot2D(data_IVg, name='gate trace', coorddim=1, valdim=2, traceofs=0)
	# Create data objects

	# Add coordinates and values to the data objects
	data_IVg.add_value('Vsd (V)')
	data_IVg.add_coordinate('Vg (V)')
	data_IVg.add_value('Isd (A)')

	print('number of cycles: %d' % n_cycle)

	zi_lockin.set('auxout2_offset',vsd_set)
	qt.msleep(5)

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

	print('scanning a cycle to reduce transient')
	print('cycle 0, positive scan')
	t1= time()
	for vg in vg_range:
		zi_lockin.set('auxout3_offset',vg)
		qt.msleep(0.01)
	data_IVg.new_block()
	qt.msleep(0.05)
	t2 = time()
	print('Time used: %d s' %(t2-t1))
	
	vg_range.reverse()
	print('cycle 0, negative scan')
	t1= time()
	for vg in vg_range:
		zi_lockin.set('auxout3_offset',vg)
		qt.msleep(0.01)
	data_IVg.new_block()
	qt.msleep(0.05)
	t2 = time()
	print('Time used: %d s' %(t2-t1))
	vg_range.reverse()
	
	print('measuring...')
	for n in n_cycle_range:
		print('cycle: %d, positive scan' % n)
		t1= time()
		for vg in vg_range:
			zi_lockin.set('auxout3_offset',vg)

			# Wait 0.01 second
			qt.msleep(0.02)

			s=zi_lockin.poll(0.05)
			i=mean(s['auxin1'])*gain

			# Add data to the file
			data_IVg.add_data_point(vsd_set/v_div,vg,i)
			# Update the IV plot
		ps.update()
		t2 = time()
		print('Time used: %d s' %(t2-t1))
		
		vg_range.reverse()
		print('cycle: %d, negative scan' % n)
		t1= time()
		for vg in vg_range:
			zi_lockin.set('auxout3_offset',vg)

			# Wait 0.01 second
			qt.msleep(0.02)

			s=zi_lockin.poll(0.05)
		i=mean(s['auxin1'])*gain

			# Add data to the file
			data_IVg.add_data_point(vsd_set/v_div,vg,i)
			# Update the IV plot
			ps.update()
		t2 = time()
		print('Time used: %d s' %(t2-t1))
		vg_range.reverse()

	# Ramp all dacs to zero
	zi_lockin.set('auxout2_offset',0)
	zi_lockin.set('auxout3_offset',0)
	# Inform wrapper that the measurement has ended
	qt.mend()
	# Close the data file
	data_IVg.close_file()
	# Save the plot as a png
	ps.save_png()

print('***************************************************************')

print('Measuring: Dev%s' %(base) )

# Measure_IVg_cycle(vsd_set=0.01, vg_min=-2,vg_max=2,vg_step=0.005, gain=5e-10, n_cycle=1)
# Measure_IVg_cycle(vsd_set=0.02, vg_min=-2,vg_max=2,vg_step=0.005, gain=1e-9, n_cycle=1)
# Measure_IVg_cycle(vsd_set=0.05, vg_min=-2,vg_max=2,vg_step=0.005, gain=2e-9, n_cycle=1)
# Measure_IVg_cycle(vsd_set=0.1, vg_min=-2,vg_max=2,vg_step=0.005, gain=5e-9, n_cycle=1)

sr570.set('filter',5)