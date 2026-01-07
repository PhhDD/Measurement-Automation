# IV measurement before burning.
# use scipy (for fitting)
from scipy import stats
from time import time

# ---------- FILE NAME -----------
base = raw_input('Device No ')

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

zi_lockin.set('auxout2_outputselect',-1)
zi_lockin.set('auxout3_outputselect',-1)
zi_lockin.set('auxout2_limitlower',-5.0)
zi_lockin.set('auxout2_limitupper',5.0)
zi_lockin.set('auxout3_limitlower',-5.0)
zi_lockin.set('auxout3_limitupper',5.0)
sr570.set('filter',5)

def Measure_stability(vsd_range,vg_range):

	vsd_min=min(vsd_range)
	vsd_max=max(vsd_range)
	vg_min=min(vg_range)
	vg_max=max(vg_range)
	if vsd_max>0.5 or vsd_min<-0.5:
		print('Vsd is TOO HIGH!!!!!')
		return 'Vsd is TOO HIGH!!!!!'
	if vg_max>5 or vg_min<-5:
		print('Vg is TOO HIGH!!!!!')
		return 'Vg is TOO HIGH!!!!!'

	# Create data files
	data_stability = qt.Data(name='SD_Dev%s_gain%s' %(base,gain))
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
	
	zi_lockin.set('auxout3_offset',vg_min)
	print('setting gate voltage and wait for 10s to reduce transient')
	qt.msleep(10)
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
		qt.msleep(0.1)
	
		for vsd in vsd_range:	   
			zi_lockin.set('auxout2_offset',vsd)
			qt.msleep(0.01)			
			s=zi_lockin.poll(0.01)
			i=mean(s['auxin1'])*gain

		# Add data to the file
			data_stability.add_data_point(vsd,vg,i) 		
		p_trace.update()
		p_stab.update()
		data_stability.new_block()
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

# Define the range of IV sweeps (in V)
vsd_min = -0.4
vsd_max = 0.4
vsd_step = 0.01 #quick 0.01 #detailed 0.002
vsd_range = [round(vsd,4) for vsd in linspace(vsd_min,vsd_max,round((vsd_max-vsd_min)/vsd_step+1))]

#Define the range of gate Sweep (in V)
vg_min = -4
vg_max = 4
vg_step = 0.1 #vg_step=0.1 #for quick #0.004 #for very detailed
vg_range = [round(vg,4) for vg in linspace(vg_min,vg_max,round((vg_max-vg_min)/vg_step+1))]

gain = 1e-9  #unit A/V
sr570.set('gain',sr570_gainlist.index(gain))

print('Measuring: Dev%s' %(base) )
Measure_stability(vsd_range,vg_range)

