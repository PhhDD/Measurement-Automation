# IV measurement before burning.
# use scipy (for fitting)
from scipy import stats
from time import time
import numpy as np
# ---------- FILE NAME -----------
base = raw_input('Dev No ')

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

#Create Data File

# Define time array

IT_freq = 1000
IT_Sample = 10000
t_series = linspace(0, float(IT_Sample)/float(IT_freq) , 1.0/float(IT_freq))

def Measure_IT(vsd,vg,Dev_No,gain):

	if vsd>0.5 or vsd<-0.5:
		print('Vsd is TOO HIGH!!!!!')
		return 'Vsd is TOO HIGH!!!!!'
	if vg>5 or vg<-5:
		print('Vg is TOO HIGH!!!!!')
		return 'Vg is TOO HIGH!!!!!'

	# Create data files
	data_IT = qt.Data(name='IT_Dev%s_freq%s_sample%s_Vg%s_Vsd%s_gain%s' %(base,IT_freq,IT_Sample,vg,vsd,gain))
	data_IT.create_file()

	# Create 2D plots
	p_IT = qt.Plot2D(data_IT, name='IT trace', coorddim=0, valdim=1, traceofs=0)
	data_IT.add_coordinate('Time (s)')
	data_IT.add_value('Isd (A)')
	
	t1= time()
	
	i=ni_daq.get('ai0', samples =IT_Sample, freq = IT_freq, trace=True)*gain#samples = 10000, freq = 100000 for high quality #samples = 20000, freq = 100000 for lower quality
	# Add data to the file
	j=0
	while j < len(t_series):
		data_IT.add_data_point(t_series[j],i[j])
		j+=1
	p_IT.update()
	t2 = time()
	print('Time used: %d s' %(t2-t1))
	i_mean = np.mean(i)
	# Inform wrapper that the measurement has ended
	#qt.mend()
	# Close the data file
	data_IT.close_file()
	# Save the plot as a png
	p_IT.save_png()
	return i_mean

def Measure_IT_multiscan(**kwargs):
	vsd_min = kwargs.get('vsd_min')
	vsd_max = kwargs.get('vsd_max')
	vsd_step = kwargs.get('vsd_step')
	vsd_range = kwargs.get('vsd_range')
	vg_min = kwargs.get('vg_min')
	vg_max = kwargs.get('vg_max')
	vg_step = kwargs.get('vg_step')
	vg_range = kwargs.get('vg_range')

	gain = kwargs.get('gain',1e-9)
	if not vsd_min:
		vsd_min=min(vsd_range)
	if not vsd_max:
		vsd_max=max(vsd_range)
	if not vg_min:
		vg_min=min(vg_range)
	if not vg_max:
		vg_max=max(vg_range)
	if not vsd_range:
		vsd_range = round(linspace(vsd_min,vsd_max+vsd_step,vsd_step),4)
	if not vg_range:
		vg_range = round(linspace(vg_min,vg_max+vg_step,vg_step),4)
	if vsd_max>0.5 or vsd_min<-0.5:
		print('Vsd is TOO HIGH!!!!!')
		return 'Vsd is TOO HIGH!!!!!'
	if vg_max>5 or vg_min<-5:
		print('Vg is TOO HIGH!!!!!')
		return 'Vg is TOO HIGH!!!!!'

	sr570.set('gain',sr570_gainlist.index(gain))
	data_stability = qt.Data(name='Stability_%s_R%s' %(base,Dev_No))
	data_stability.create_file()
	p_trace = qt.Plot2D(data_stability, name='IV trace', coorddim=0, valdim=2, traceofs=0)
	p_stab = qt.Plot3D(data_stability, name='Stability', coorddims=(1,0), valdim=2, traceofs=0)
	ni_daq.set('ao1',vg_min)
	qt.msleep(20)
	for vg in vg_range:
		t1= time()
		ni_daq.set('ao1',vg)
		for vsd in vsd_range:
			ni_daq.set('ao0',vsd)
			qt.msleep(1)
			print('vg = %s & vsd = %s' %(vg, vsd)) 
			i_mean=Measure_IT(vsd,vg,Dev_No,gain)
			data_stability.add_data_point(vsd,vg,i_mean)
			p_trace.update()
		data_stability.new_block()
		p_stab.update()
		t2 = time()
		print('Time used: %d s' %(t2-t1))
		
	ni_daq.set('ao0',0)
	ni_daq.set('ao1',0)
	qt.mend()
	data_stability.close_file()
	p_stab.save_png()

print('***************************************************************')

print('Measuring: Dev%s' %(base) )
Measure_IT_multiscan(vsd_range = [-0.1,-0.05,0.05,0.1], vg_min = 0.1,vg_max = 0.4,vg_step = 0.002, gain1 = 5e-10)