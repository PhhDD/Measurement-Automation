from scipy import stats
from time import time
import numpy as np
# ---------- FILE NAME -----------
base = raw_input('Dev No ')

zi_lockin = qt.instruments.create('zi_lockin','ZI_Lockin',device_id='dev6064')
sr570 = qt.instruments.create('sr570', 'SR570', address ='com1')
Merc_Temp = qt.instruments.create('Merc_Temp','MercuryITC',address='COM4')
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

sr570_modelist = [
		'Low_Noise','High_Bandwidth','Low_Drift'
	]

# Gain		|	Bandwidth (3 dB)		|	Noise
# (A/V)		|	High BW		Low Noise	|	Low Noise	High BW 
# 1e-3		|	1.0 MHz		1.0 MHz		|	150 pA		150 pA
# 1e-4		|	1.0 MHz		500 kHz     |	60 pA		100 pA
# 1e-5		|	800 kHz		200 kHz     |	2 pA		60 pA
# 1e-6		|	200 kHz		20 kHz      |	600 fA		2 pA
# 1e-7		|	20 kHz		2 kHz       |	100 fA		600 fA
# 1e-8		|	2 kHz		200 Hz      |	60 fA		100 fA
# 1e-9		|	200 Hz		15 Hz       |	10 fA		60 fA
# 1e-10		|	100 Hz		10 Hz       |	5 fA		10 fA
# 1e-11		|	20 Hz		10 Hz       |	5 fA		10 fA
# 1e-12		|	10 Hz		10 Hz       |	5 fA		5 fA

def Measure_switching_Vg(**kwargs):
	vsd_set = kwargs.get('vsd_set')
	vg_min = kwargs.get('vg_min')
	vg_max = kwargs.get('vg_max')
	gain = kwargs.get('gain',1e-9)
	sw_freq = kwargs.get('sw_freq')
	l_time = kwargs.get('l_time',5)
	hbw = kwargs.get('hbw',0)

	if vg_min>vg_max:
		print('Vg_min > Vg_max!')
		return 'Vg_min > Vg_max!'
	if vsd_set>0.5 or vsd_set<-0.5:
		print('Vsd is TOO HIGH!!!!!')
		return 'Vsd is TOO HIGH!!!!!'
	if vg_max>5 or vg_min<-5:
		print('Vg is TOO HIGH!!!!!')
		return 'Vg is TOO HIGH!!!!!'

	sr570.set('gain',sr570_gainlist.index(gain))
	if hbw==1:
		sr570.set('mode',sr570_modelist.index('High_Bandwidth'))

	da_time=0.5/sw_freq
	a_time=da_time

	zi_lockin.set('auxout3_outputselect',13)
	zi_lockin.set('auxout3_scale',vg_max-vg_min)
	zi_lockin.set('auxout3_offset',vg_min)
	zi_lockin.set('thresholds0_a_time',a_time)
	zi_lockin.set('thresholds0_da_time',da_time)
	zi_lockin.set('auxout2_outputselect',-1)
	zi_lockin.set('auxout2_offset',vsd_set)
	print('setting bias voltage and wait for 5s to reduce transient')
	qt.msleep(5)

	data_IVgt = qt.Data(name='IVgt_Dev%s_%sK_Freq%sHz_Vsd%sV_Vg%sV%sV_gain%s_hbw%s' %(base,set_temp,sw_freq,vsd_set,vg_min,vg_max,gain,hbw))
	data_IVgt.create_file()

	V_trace = qt.Plot2D(data_IVgt, name='Vt trace', coorddim=0, valdim=1, traceofs=0)
	I_trace = qt.Plot2D(data_IVgt, name='It trace', coorddim=0, valdim=2, traceofs=0)
	data_IVgt.add_coordinate('time (s)')
	data_IVgt.add_value('Vg (V)')
	data_IVgt.add_value('Isd (A)')
	
	print('Measuring...')

	zi_lockin.set('sigout_on',1)
	s=zi_lockin.poll(l_time)

	zi_lockin.set('auxout2_offset',0)
	zi_lockin.set('sigout_on',0)
	zi_lockin.set('auxout3_scale',0)
	zi_lockin.set('auxout3_offset',0)
	sr570.set('mode',0)
	
	print('Saving data...')
	demods_rate=zi_lockin.get('demods_rate')
	s['timestamp']=(s['timestamp']-s['timestamp'][0])/60e6
	s['auxin1']=s['auxin1']*gain
	data_IVgt.add_data_point(s['timestamp'],s['auxin0'],s['auxin1'])
	I_trace.update()
	V_trace.update()

	# Inform wrapper that the measurement has ended
	qt.mend()
	# Close the data file
	data_IVgt.close_file()
	# Save the plot as a png
	I_trace.save_png()
	V_trace.save_png()
	

def Measure_switching_Vs(**kwargs):
	vsd_min = kwargs.get('vsd_min')
	vsd_max = kwargs.get('vsd_max')
	vg_set = kwargs.get('vg_set')
	gain = kwargs.get('gain',1e-9)
	sw_freq = kwargs.get('sw_freq')
	l_time = kwargs.get('l_time',5)
	hbw = kwargs.get('hbw',0)

	if vsd_min>vsd_max:
		print('Vsd_min > Vsd_max!')
		return 'Vsd_min > Vsd_max!'
	if vsd_max>0.5 or vsd_min<-0.5:
		print('Vsd is TOO HIGH!!!!!')
		return 'Vsd is TOO HIGH!!!!!'
	if vg_set>5 or vg_set<-5:
		print('Vg is TOO HIGH!!!!!')
		return 'Vg is TOO HIGH!!!!!'

	sr570.set('gain',sr570_gainlist.index(gain))
	if hbw==1:
		sr570.set('mode',sr570_modelist.index('High_Bandwidth'))

	da_time=0.5/sw_freq
	a_time=da_time
	zi_lockin.set('auxout2_outputselect',13)
	zi_lockin.set('auxout2_scale',vsd_max-vsd_min)
	zi_lockin.set('auxout2_offset',vsd_min)
	zi_lockin.set('thresholds0_a_time',a_time)
	zi_lockin.set('thresholds0_da_time',da_time)
	zi_lockin.set('auxout3_outputselect',-1)
	zi_lockin.set('auxout3_offset',vg_set)
	print('setting gate voltage and wait for 10s to reduce transient')
	qt.msleep(10)

	
	data_IVsdt = qt.Data(name='IVsdt_Dev%s_%sK_Freq%sHz_Vsd%sV%sV_Vg%sV_gain%s_hbw%s' %(base,set_temp,sw_freq,vsd_min,vsd_max,vg_set,gain,hbw))
	data_IVsdt.create_file()
	
	V_trace = qt.Plot2D(data_IVsdt, name='Vt trace', coorddim=0, valdim=1, traceofs=0)
	I_trace = qt.Plot2D(data_IVsdt, name='It trace', coorddim=0, valdim=2, traceofs=0)
	data_IVsdt.add_coordinate('time (s)')
	data_IVsdt.add_value('Vg (V)')
	data_IVsdt.add_value('Isd (A)')

	print('Measuring...')

	zi_lockin.set('sigout_on',1)
	s=zi_lockin.poll(l_time)

	zi_lockin.set('sigout_on',0)
	zi_lockin.set('auxout3_offset',0)
	zi_lockin.set('auxout2_scale',0)
	zi_lockin.set('auxout2_offset',0)
	sr570.set('mode',0)

	print('Saving data...')
	demods_rate=zi_lockin.get('demods_rate')
	s['timestamp']=(s['timestamp']-s['timestamp'][0])/60e6
	s['auxin1']=s['auxin1']*gain
	data_IVsdt.add_data_point(s['timestamp'],s['auxin0'],s['auxin1'])
	I_trace.update()
	V_trace.update()

	# Inform wrapper that the measurement has ended
	qt.mend()
	# Close the data file
	data_IVsdt.close_file()
	# Save the plot as a png
	I_trace.save_png()
	V_trace.save_png()

def Measure_IVg_cycle(**kwargs):
	vsd_set = kwargs.get('vsd_set')
	vg_min = kwargs.get('vg_min')
	vg_max = kwargs.get('vg_max')
	vg_step = kwargs.get('vg_step')
	vg_range = kwargs.get('vg_range')
	gain = kwargs.get('gain',1e-9)
	n_cycle = kwargs.get('n_cycle',1)

	if vsd_set>0.5 or vsd_set<-0.5:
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

	sr570.set('mode',0)
	sr570.set('gain',sr570_gainlist.index(gain))

	zi_lockin.set('sigout_on',0)
	zi_lockin.set('auxout2_outputselect',-1)
	zi_lockin.set('auxout3_outputselect',-1)
	zi_lockin.set('auxout2_offset',0)
	zi_lockin.set('auxout3_offset',0)

	# Create data files
	data_IVg = qt.Data(name='IVg_Dev%s_%sK_Vs%sV_Vg%sV%sV%s_gain%s' %(base,set_temp,vsd_set,vg_min,vg_max,vg_step,gain))
	data_IVg.create_file()

	# Create 2D plots
	ps = qt.Plot2D(data_IVg, name='gate trace', coorddim=1, valdim=2, traceofs=0)
	# Create data objects

	# Add coordinates and values to the data objects
	data_IVg.add_value('Vsd (V)')
	data_IVg.add_coordinate('Vg (V)')
	data_IVg.add_value('Isd (A)')
	data_IVg.add_value('T (K)')
	
	zi_lockin.set('sigout_on',1)

	print('number of cycles: %d' % n_cycle)

	print('setting bias voltage and wait for 5s to reduce transient')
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
		qt.msleep(0.02)
	t2 = time()
	print('Time used: %d s' %(t2-t1))

	vg_range.reverse()
	print('cycle 0, negative scan')
	t1= time()
	for vg in vg_range:
		zi_lockin.set('auxout3_offset',vg)
		qt.msleep(0.02)
	t2 = time()
	print('Time used: %d s' %(t2-t1))
	vg_range.reverse()

	tK=Merc_Temp.get('T')
	print('Temperature: %.2f K' %tK)
	print('measuring...')
	for n in n_cycle_range:
		n_cycle=n_cycle+1
		print('cycle: %d, positive scan' % n)
		tK=Merc_Temp.get('T')
		print('Temperature: %.2f K' %tK)
		t1= time()
		for vg in vg_range:
			zi_lockin.set('auxout3_offset',vg)	
			# Wait 0.01 second
			qt.msleep(0.01)
			s=zi_lockin.poll(0.05)
			i=mean(s['auxin1'])*gain
			# Add data to the file
			data_IVg.add_data_point(vsd_set,vg,i,tK)
			# Update the IV plot
			ps.update()
		data_IVg.new_block()
		qt.msleep(0.05)
		t2 = time()
		print('Time used: %d s' %(t2-t1))
		
		vg_range.reverse()
		print('cycle: %d, negative scan' % n)
		tK=Merc_Temp.get('T')
		print('Temperature: %.2f K' %tK)
		t1= time()
		for vg in vg_range:
			zi_lockin.set('auxout3_offset',vg)
			# Wait 0.01 second
			qt.msleep(0.01)
			s=zi_lockin.poll(0.04)
			i=mean(s['auxin1'])*gain
			# Add data to the file
			data_IVg.add_data_point(vsd_set,vg,i,tK)
			# Update the IV plot
			ps.update()
		data_IVg.new_block()
		qt.msleep(0.05)
		t2 = time()
		print('Time used: %d s' %(t2-t1))
		vg_range.reverse()

	# Ramp all dacs to zero
	zi_lockin.set('sigout_on',0)
	zi_lockin.set('auxout2_offset',0)
	zi_lockin.set('auxout3_offset',0)
	# Inform wrapper that the measurement has ended
	qt.mend()
	# Close the data file
	data_IVg.close_file()
	# Save the plot as a png
	ps.save_png()

def Measure_stability(**kwargs):
	vsd_min = kwargs.get('vsd_min')
	vsd_max = kwargs.get('vsd_max')
	vsd_step = kwargs.get('vsd_step')
	vsd_range = kwargs.get('vsd_range')
	vg_min = kwargs.get('vg_min')
	vg_max = kwargs.get('vg_max')
	vg_step = kwargs.get('vg_step')
	vg_range = kwargs.get('vg_range')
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
	if vsd_max>0.5 or vsd_min<-0.5:
		print('Vsd is TOO HIGH!!!!!')
		return 'Vsd is TOO HIGH!!!!!'
	if vg_max>5 or vg_min<-5:
		print('Vg is TOO HIGH!!!!!')
		return 'Vg is TOO HIGH!!!!!'

	sr570.set('mode',0)
	sr570.set('gain',sr570_gainlist.index(gain))
	
	zi_lockin.set('sigout_on',0)
	zi_lockin.set('auxout2_outputselect',-1)
	zi_lockin.set('auxout3_outputselect',-1)
	zi_lockin.set('auxout2_offset',0)
	zi_lockin.set('auxout3_offset',0)

	# Create data files
	data_stability = qt.Data(name='SD_Dev%s_%sK_Vs%sV%sV%s_Vg%sV%sV%s_gain%s' %(base,set_temp,vsd_min,vsd_max,vsd_step,vg_min,vg_max,vg_step,gain))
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
	data_stability.add_value('T (K)')
	
	zi_lockin.set('sigout_on',1)

	zi_lockin.set('auxout3_offset',vg_min)
	print('setting gate voltage and wait for 30s to reduce transient')
	qt.msleep(30)
	for vsd in vsd_range:
		zi_lockin.set('auxout2_offset',vsd)
		qt.msleep(0.01)

	for vg in vg_range:
		t1= time()
		print('vg =' + str(vg) + 'V')
		zi_lockin.set('auxout3_offset',vg)
		zi_lockin.set('auxout2_offset',0.2*vsd_min)
		sleep(0.1)
		zi_lockin.set('auxout2_offset',0.4*vsd_min)
		sleep(0.1)
		zi_lockin.set('auxout2_offset',0.6*vsd_min)
		sleep(0.1)
		zi_lockin.set('auxout2_offset',0.8*vsd_min)
		sleep(0.1)
		zi_lockin.set('auxout2_offset',vsd_min)
		sleep(0.5)

		tK=Merc_Temp.get('T')
		print('Temperature: %.2f K' %tK)
		for vsd in vsd_range:
			zi_lockin.set('auxout2_offset',vsd)
			qt.msleep(0.01)			
			s=zi_lockin.poll(0.05)
			i=mean(s['auxin1'])*gain
			# Add data to the file
			data_stability.add_data_point(vsd,vg,i,tK) 		
		p_trace.update()
		p_stab.update()
		data_stability.new_block()
		t2 = time()
		print('Time used: %d s' %(t2-t1))
	# Ramp all dacs to zero
	zi_lockin.set('sigout_on',0)
	zi_lockin.set('auxout2_offset',0)
	zi_lockin.set('auxout3_offset',0)

	# Inform wrapper that the measurement has ended
	qt.mend()
	# Close the data file
	data_stability.close_file()
	# Save the plot as a png
	p_stab.save_png()

print('***************************************************************')

print('Measuring: Dev%s' %(base) )

set_temp=0

Measure_switching_Vg(vsd_set = 0.05, vg_min = 0.58, vg_max = 0.68, gain = 10e-9, sw_freq=10, l_time=2, hbw=1)
Measure_switching_Vg(vsd_set = 0.05, vg_min = 0.59, vg_max = 0.69, gain = 10e-9, sw_freq=10, l_time=2, hbw=1)
Measure_switching_Vg(vsd_set = 0.05, vg_min = 0.60, vg_max = 0.70, gain = 10e-9, sw_freq=10, l_time=2, hbw=1)
Measure_switching_Vg(vsd_set = 0.05, vg_min = 0.58, vg_max = 0.68, gain = 20e-9, sw_freq=100, l_time=2, hbw=1)
Measure_switching_Vg(vsd_set = 0.05, vg_min = 0.59, vg_max = 0.69, gain = 20e-9, sw_freq=100, l_time=2, hbw=1)
Measure_switching_Vg(vsd_set = 0.05, vg_min = 0.60, vg_max = 0.70, gain = 20e-9, sw_freq=100, l_time=2, hbw=1)
Measure_switching_Vg(vsd_set = 0.05, vg_min = 0.58, vg_max = 0.68, gain = 100e-9, sw_freq=1000, l_time=2, hbw=1)
Measure_switching_Vg(vsd_set = 0.05, vg_min = 0.59, vg_max = 0.69, gain = 100e-9, sw_freq=1000, l_time=2, hbw=1)
Measure_switching_Vg(vsd_set = 0.05, vg_min = 0.60, vg_max = 0.70, gain = 100e-9, sw_freq=1000, l_time=2, hbw=1)
Measure_switching_Vg(vsd_set = 0.05, vg_min = 0.58, vg_max = 0.68, gain = 100e-9, sw_freq=2000, l_time=2, hbw=1)
Measure_switching_Vg(vsd_set = 0.05, vg_min = 0.59, vg_max = 0.69, gain = 100e-9, sw_freq=2000, l_time=2, hbw=1)
Measure_switching_Vg(vsd_set = 0.05, vg_min = 0.60, vg_max = 0.70, gain = 100e-9, sw_freq=2000, l_time=2, hbw=1)

Measure_switching_Vg(vsd_set = 0.10, vg_min = 0.61, vg_max = 0.76, gain = 20e-9, sw_freq=10, l_time=2, hbw=1)
Measure_switching_Vg(vsd_set = 0.10, vg_min = 0.62, vg_max = 0.77, gain = 20e-9, sw_freq=10, l_time=2, hbw=1)
Measure_switching_Vg(vsd_set = 0.10, vg_min = 0.63, vg_max = 0.78, gain = 20e-9, sw_freq=10, l_time=2, hbw=1)
Measure_switching_Vg(vsd_set = 0.10, vg_min = 0.61, vg_max = 0.76, gain = 20e-9, sw_freq=100, l_time=2, hbw=1)
Measure_switching_Vg(vsd_set = 0.10, vg_min = 0.62, vg_max = 0.77, gain = 20e-9, sw_freq=100, l_time=2, hbw=1)
Measure_switching_Vg(vsd_set = 0.10, vg_min = 0.63, vg_max = 0.78, gain = 20e-9, sw_freq=100, l_time=2, hbw=1)
Measure_switching_Vg(vsd_set = 0.10, vg_min = 0.61, vg_max = 0.76, gain = 100e-9, sw_freq=1000, l_time=2, hbw=1)
Measure_switching_Vg(vsd_set = 0.10, vg_min = 0.62, vg_max = 0.77, gain = 100e-9, sw_freq=1000, l_time=2, hbw=1)
Measure_switching_Vg(vsd_set = 0.10, vg_min = 0.63, vg_max = 0.78, gain = 100e-9, sw_freq=1000, l_time=2, hbw=1)
Measure_switching_Vg(vsd_set = 0.10, vg_min = 0.61, vg_max = 0.76, gain = 100e-9, sw_freq=2000, l_time=2, hbw=1)
Measure_switching_Vg(vsd_set = 0.10, vg_min = 0.62, vg_max = 0.77, gain = 100e-9, sw_freq=2000, l_time=2, hbw=1)
Measure_switching_Vg(vsd_set = 0.10, vg_min = 0.63, vg_max = 0.78, gain = 100e-9, sw_freq=2000, l_time=2, hbw=1)

Measure_IVg_cycle(vsd_set=0.01, vg_min=-0.5,vg_max=1.5,vg_step=0.002, gain=2e-9, n_cycle=10)
Measure_IVg_cycle(vsd_set=0.02, vg_min=-0.5,vg_max=1.5,vg_step=0.002, gain=5e-9, n_cycle=10)
Measure_IVg_cycle(vsd_set=0.05, vg_min=-0.5,vg_max=1.5,vg_step=0.002, gain=10e-9, n_cycle=10)
Measure_IVg_cycle(vsd_set=0.1, vg_min=-0.5,vg_max=1.5,vg_step=0.002, gain=20e-9, n_cycle=10)

Measure_stability(vsd_min=-0.204, vsd_max=0.204, vsd_step=0.002, vg_min=-0.5, vg_max=1.5,vg_step=0.01, gain=100e-9)

Merc_Temp.set('Tloop',True)

set_temp_min=10
set_temp_max=40
set_temp_step=5

set_temp_list = [round(set_temp,4) for set_temp in linspace(set_temp_min,set_temp_max,round((set_temp_max-set_temp_min)/set_temp_step+1))]

print('Temperature list',set_temp_list)

for set_temp in set_temp_list:
	Merc_Temp.set('Tsetpoint',set_temp)
	temp = -1
	while abs(set_temp-temp) > 0.05:
		temp = Merc_Temp.get('T')
		print('Current temperature: %.2f K' % (temp))
		sleep(5)
	sleep(10)
	while abs(set_temp-temp) > 0.05:
		temp = Merc_Temp.get('T')
		print('Current temperature: %.2f K' % (temp))
		sleep(5)
	print('Waiting for 10 mins...')
	sleep(600)

	Measure_switching_Vg(vsd_set = 0.05, vg_min = 0.578, vg_max = 0.678, gain = 10e-9, sw_freq=10, l_time=5, hbw=1)
	Measure_switching_Vg(vsd_set = 0.05, vg_min = 0.588, vg_max = 0.688, gain = 10e-9, sw_freq=10, l_time=2, hbw=1)
	Measure_switching_Vg(vsd_set = 0.05, vg_min = 0.598, vg_max = 0.698, gain = 10e-9, sw_freq=10, l_time=2, hbw=1)
	Measure_switching_Vg(vsd_set = 0.05, vg_min = 0.578, vg_max = 0.678, gain = 20e-9, sw_freq=100, l_time=5, hbw=1)
	Measure_switching_Vg(vsd_set = 0.05, vg_min = 0.588, vg_max = 0.688, gain = 20e-9, sw_freq=100, l_time=2, hbw=1)
	Measure_switching_Vg(vsd_set = 0.05, vg_min = 0.598, vg_max = 0.698, gain = 20e-9, sw_freq=100, l_time=2, hbw=1)
	Measure_switching_Vg(vsd_set = 0.05, vg_min = 0.578, vg_max = 0.678, gain = 100e-9, sw_freq=1000, l_time=2, hbw=1)
	Measure_switching_Vg(vsd_set = 0.05, vg_min = 0.588, vg_max = 0.688, gain = 100e-9, sw_freq=1000, l_time=2, hbw=1)
	Measure_switching_Vg(vsd_set = 0.05, vg_min = 0.598, vg_max = 0.698, gain = 100e-9, sw_freq=1000, l_time=2, hbw=1)
	Measure_switching_Vg(vsd_set = 0.05, vg_min = 0.578, vg_max = 0.678, gain = 100e-9, sw_freq=2000, l_time=2, hbw=1)
	Measure_switching_Vg(vsd_set = 0.05, vg_min = 0.588, vg_max = 0.688, gain = 100e-9, sw_freq=2000, l_time=2, hbw=1)
	Measure_switching_Vg(vsd_set = 0.05, vg_min = 0.598, vg_max = 0.698, gain = 100e-9, sw_freq=2000, l_time=2, hbw=1)

	Measure_switching_Vg(vsd_set = 0.10, vg_min = 0.610, vg_max = 0.760, gain = 20e-9, sw_freq=10, l_time=2, hbw=1)
	Measure_switching_Vg(vsd_set = 0.10, vg_min = 0.620, vg_max = 0.770, gain = 20e-9, sw_freq=10, l_time=2, hbw=1)
	Measure_switching_Vg(vsd_set = 0.10, vg_min = 0.630, vg_max = 0.780, gain = 20e-9, sw_freq=10, l_time=2, hbw=1)
	Measure_switching_Vg(vsd_set = 0.10, vg_min = 0.610, vg_max = 0.760, gain = 20e-9, sw_freq=100, l_time=2, hbw=1)
	Measure_switching_Vg(vsd_set = 0.10, vg_min = 0.620, vg_max = 0.770, gain = 20e-9, sw_freq=100, l_time=2, hbw=1)
	Measure_switching_Vg(vsd_set = 0.10, vg_min = 0.630, vg_max = 0.780, gain = 20e-9, sw_freq=100, l_time=2, hbw=1)
	Measure_switching_Vg(vsd_set = 0.10, vg_min = 0.610, vg_max = 0.760, gain = 100e-9, sw_freq=1000, l_time=2, hbw=1)
	Measure_switching_Vg(vsd_set = 0.10, vg_min = 0.620, vg_max = 0.770, gain = 100e-9, sw_freq=1000, l_time=2, hbw=1)
	Measure_switching_Vg(vsd_set = 0.10, vg_min = 0.630, vg_max = 0.780, gain = 100e-9, sw_freq=1000, l_time=2, hbw=1)
	Measure_switching_Vg(vsd_set = 0.10, vg_min = 0.610, vg_max = 0.760, gain = 100e-9, sw_freq=2000, l_time=2, hbw=1)
	Measure_switching_Vg(vsd_set = 0.10, vg_min = 0.620, vg_max = 0.770, gain = 100e-9, sw_freq=2000, l_time=2, hbw=1)
	Measure_switching_Vg(vsd_set = 0.10, vg_min = 0.630, vg_max = 0.780, gain = 100e-9, sw_freq=2000, l_time=2, hbw=1)

	Measure_IVg_cycle(vsd_set=0.01, vg_min=-0.5,vg_max=1.5,vg_step=0.002, gain=2e-9, n_cycle=10)
	Measure_IVg_cycle(vsd_set=0.02, vg_min=-0.5,vg_max=1.5,vg_step=0.002, gain=5e-9, n_cycle=10)
	Measure_IVg_cycle(vsd_set=0.05, vg_min=-0.5,vg_max=1.5,vg_step=0.002, gain=10e-9, n_cycle=10)
	Measure_IVg_cycle(vsd_set=0.1, vg_min=-0.5,vg_max=1.5,vg_step=0.002, gain=20e-9, n_cycle=10)
	
	Measure_stability(vsd_min=-0.204, vsd_max=0.204, vsd_step=0.002, vg_min=-0.5, vg_max=1.5,vg_step=0.01, gain=100e-9)

sr570.set('mode',0)
zi_lockin.set('sigout_on',0)
zi_lockin.set('auxout2_scale',0)
zi_lockin.set('auxout2_offset',0)
zi_lockin.set('auxout3_scale',0)
zi_lockin.set('auxout3_offset',0)