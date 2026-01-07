# IV measurement before burning.
# use scipy (for fitting)
from scipy import stats
from time import time
import numpy as np


sr570 = qt.instruments.create('sr570', 'SR570', address ='com1')
Merc_Temp = qt.instruments.create('Merc_Temp','MercuryITC',address='COM4')
Merc_Field = qt.instruments.create('Merc_Field','MercuryIPS',address='COM5')
zi_lockin = qt.instruments.create('zi_lockin','ZI_Lockin',device_id='dev6064')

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

sr570_filterlist = [
		'6_dB_highpass','12_dB_highpass','6_dB_bandpass','6_dB_lowpass','12_dB_lowpass','none'
	]

sr570_freqlist = [
		'0.03_Hz',
		'0.1_Hz','0.3_Hz',
		'1_Hz','3_Hz',
		'10_Hz','30_Hz',
		'100_Hz','300_Hz',
		'1_kHz','3_kHz',
		'10_kHz','30_kHz',
		'100_kHz','300_kHz'
		'1_MHz'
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

v_div=1

print('v_div= %s' % v_div)
# ---------- FILE NAME -----------
base = raw_input('Dev No ')

#sr570.set('filterreset')
#sr570.set('mode',sr570_modelist.index('High_Bandwidth'))
sr570.set('filter',sr570_filterlist.index('6_dB_bandpass'))
zi_lockin.set('auxout2_outputselect',-1)
zi_lockin.set('auxout3_outputselect',-1)
zi_lockin.set('auxout2_limitlower',-5.0)
zi_lockin.set('auxout2_limitupper',5.0)
zi_lockin.set('auxout3_limitlower',-5.0)
zi_lockin.set('auxout3_limitupper',5.0)

#create Data file

def Measure_GBVg(**kwargs):
	vg_min = kwargs.get('vg_min')
	vg_max = kwargs.get('vg_max')
	vg_step = kwargs.get('vg_step')
	vg_range = kwargs.get('vg_range')
	vsd_set = kwargs.get('vsd_set',0)
	fld_min = kwargs.get('fld_min')
	fld_max = kwargs.get('fld_max')
	fld_step = kwargs.get('fld_step')
	fld_range = kwargs.get('fld_range')
	ramp_rate = kwargs.get('ramp_rate') # T/min
	gain = kwargs.get('gain')
	hfp = kwargs.get('hfp')
	lfp = kwargs.get('lfp')
	sigout_range = kwargs.get('sigout_range')
	sigout_amp = kwargs.get('sigout_amp')
	osc_freq = kwargs.get('osc_freq')
	flt_order = kwargs.get('flt_order')
	flt_tc = kwargs.get('flt_tc')
	sigin_range = kwargs.get('sigin_range')
	sig_scaling = kwargs.get('sig_scaling')

	if vg_min is None:
		vg_min=min(vg_range)
	if vg_max is None:
		vg_max=max(vg_range)
	if vg_range is None:
		vg_range = [round(vg,4) for vg in linspace(vg_min,vg_max,round((vg_max-vg_min)/vg_step+1))]
	if fld_range is None:
		fld_range = [round(fld,4) for fld in linspace(fld_min,fld_max,round((fld_max-fld_min)/fld_step+1))]
	if vg_max>5 or vg_min<-5:
		print('Vg is TOO HIGH!!!!!')
		return 'Vg is TOO HIGH!!!!!'
	if vsd_set/v_div>0.4 or vsd_set/v_div<-0.4:
		print('Vsd is TOO HIGH!!!!!')
		return 'Vsd is TOO HIGH!!!!!'
	if sigout_amp/v_div>0.01 or sigout_amp/v_div<-0.01:
		print('sigout_amp is TOO HIGH!!!!!')
		return 'sigout_amp is TOO HIGH!!!!!'

	print('Field list',fld_range)

	Merc_Field.set('RFST', ramp_rate)  # sets rate of field change to 0.1 T/min (default is ~0.3)
	Merc_Field.set('ACTN', 'HOLD')  # enter HOLD mode from CLMP mode at zero current
	

	# Create data files
	data_stability = qt.Data(name='G_GBVg_Dev%s_B%sT%sT%s_Vg%sV%sV%s_Vs%sV_gain%s_amp%s' %(base,fld_min,fld_max,fld_step,vg_min,vg_max,vg_step,vsd_set/v_div,gain,sigout_amp/v_div))
	plot_data_stability = qt.Data(name='plot_G_GBVg_Dev%s_B%sT%sT%s_Vg%sV%sV%s_Vs%sV_gain%s_amp%s' %(base,fld_min,fld_max,fld_step,vg_min,vg_max,vg_step,vsd_set/v_div,gain,sigout_amp/v_div))

	# Add coordinates and values to the data objects
	data_stability.add_coordinate('B (T)')
	data_stability.add_coordinate('Vg (V)')
	data_stability.add_value('Gx (S)')
	data_stability.add_value('Gy (S)')
	data_stability.add_value('Gr (S)')
	data_stability.add_value('B (T)')
	data_stability.add_value('T (K)')
	plot_data_stability.add_coordinate('B (T)')
	plot_data_stability.add_coordinate('Vg (V)')
	plot_data_stability.add_value('Gx (S)')
	plot_data_stability.add_value('Gy (S)')
	plot_data_stability.add_value('Gr (S)')
	
	data_stability.create_file()
	plot_data_stability.create_file()
	
	# Create 2D plots
	p_trace_gx = qt.Plot2D(data_stability, name='GxB trace', coorddim=0, valdim=2, traceofs=0)
	p_trace_gy = qt.Plot2D(data_stability, name='GyB trace', coorddim=0, valdim=3, traceofs=0)
	p_trace_gr = qt.Plot2D(data_stability, name='GrB trace', coorddim=0, valdim=4, traceofs=0)
	p_stab_gx = qt.Plot3D(plot_data_stability, name='Gx Stability', coorddims=(1,0), valdim=2, traceofs=0)
	p_stab_gx.set_palette('bluewhitered')
	p_stab_gy = qt.Plot3D(plot_data_stability, name='Gy Stability', coorddims=(1,0), valdim=3, traceofs=0)
	p_stab_gy.set_palette('bluewhitered')
	p_stab_gr = qt.Plot3D(plot_data_stability, name='Gr Stability', coorddims=(1,0), valdim=4, traceofs=0)
	p_stab_gr.set_palette('bluewhitered')

	zi_lockin.set('sigout_range',sigout_range)
	zi_lockin.set('sigout_amplitude',sigout_amp)
	zi_lockin.set('osc_frequency',osc_freq)
	zi_lockin.set('demods_order',flt_order)
	zi_lockin.set('demods_timeconstant',flt_tc)
	zi_lockin.set('sigin_range',sigin_range)
	zi_lockin.set('sigin_scaling',sig_scaling)
	zi_lockin.set('sigout_enable',1)

	zi_lockin.set('auxout3_offset',vg_min)
	zi_lockin.set('auxout2_offset',vsd_set)
	print('setting gate voltage and wait_time for 20s to reduce transient')
	qt.msleep(20)

	# print('scanning an empty cycle')
	# for fld in fld_range:
		# Merc_Field.set('FSET', fld)
		# Merc_Field.set('ACTN', 'RTOS')
		# #qt.msleep(fld_step*60/ramp_rate)
		# fld_get = Merc_Field.get('F')
		# while abs(fld_get-fld) > 0.00005:
			# fld_get = Merc_Field.get('F')
			# Merc_Field.set('ACTN', 'RTOS')
			# sleep(0.05)
		# sleep(0.5)
	fld_range.reverse()
	for vg in vg_range:
		fld_range.reverse()
		t1 = time()
		tK = Merc_Temp.get('T')
		print('Temperature: %.2f K' %tK)
		print('Vg =' + str(vg) + 'V')
		sleep(0.5)
		gxs=[]
		gys=[]
		grs=[]
		for fld in fld_range:
			Merc_Field.set('FSET', fld)
			Merc_Field.set('ACTN', 'RTOS')
			fld_get = Merc_Field.get('F')
			while abs(fld_get-fld) > 0.00005:
				fld_get = Merc_Field.get('F')
				Merc_Field.set('ACTN', 'RTOS')
				sleep(0.05)
			qt.msleep(flt_tc*5)
			fld_get = Merc_Field.get('F')
			#gx=(ni_daq.get('ai1', samples = 10000, freq = 250000)*gain/sig_scaling)/(sigout_amp/v_div/sqrt(2))
			#gy=(ni_daq.get('ai2', samples = 10000, freq = 250000)*gain/sig_scaling)/(sigout_amp/v_div/sqrt(2))
			s=zi_lockin.poll(0.05)
			gx=(mean(s['x'])*gain/sig_scaling)/(sigout_amp/v_div/sqrt(2))
			gy=(mean(s['y'])*gain/sig_scaling)/(sigout_amp/v_div/sqrt(2))
			gr=sqrt(gx**2+gy**2)*np.sign(gx)
			gxs.append(gx)
			gys.append(gy)
			grs.append(gr)
			# Add data to the file
			data_stability.add_data_point(fld,vg,gx,gy,gr,fld_get,tK)
		if fld_range[1]<fld_range[0]:
			gxs.reverse()
			gys.reverse()
			grs.reverse()
			fld_range.reverse()
			plot_data_stability.add_data_point(fld_range,vg*np.ones(len(fld_range)),gxs,gys,grs)
			fld_range.reverse()
		else:
			plot_data_stability.add_data_point(fld_range,vg*np.ones(len(fld_range)),gxs,gys,grs)
		p_trace_gx.update()
		p_trace_gy.update()
		p_trace_gr.update()
		data_stability.new_block()
		plot_data_stability.new_block()
		p_stab_gx.update()
		p_stab_gy.update()
		p_stab_gr.update()
		t2 = time()
		print('Time used: %d s' %(t2-t1))
	# Ramp all dacs to zero
	zi_lockin.set('auxout2_offset',0)
	zi_lockin.set('auxout3_offset',0)
	zi_lockin.set('sigout_amplitude',0)

	# Inform wrapper that the measurement has ended
	qt.mend()
	# Close the data file
	data_stability.close_file()
	plot_data_stability.close_file()
	# Save the plot as a png
	p_stab_gx.save_png()
	p_stab_gy.save_png()
	p_stab_gr.save_png()

	print('Setting Field to zero')
	Merc_Field.set('ACTN', 'RTOZ')
	fld = Merc_Field.get('F')
	while abs(fld) > 0.001:
		fld = Merc_Field.get('F')
	print('Current field: %.2f T' % (fld))
	sleep(5)

def Measure_GB(**kwargs):
	vg_set = kwargs.get('vg_set',0)
	vsd_set = kwargs.get('vsd_set',0)
	fld_min = kwargs.get('fld_min')
	fld_max = kwargs.get('fld_max')
	fld_step = kwargs.get('fld_step')
	fld_range = kwargs.get('fld_range')
	ramp_rate = kwargs.get('ramp_rate') # T/min
	gain = kwargs.get('gain')
	hfp = kwargs.get('hfp')
	lfp = kwargs.get('lfp')
	sigout_range = kwargs.get('sigout_range')
	sigout_amp = kwargs.get('sigout_amp')
	osc_freq = kwargs.get('osc_freq')
	flt_order = kwargs.get('flt_order')
	flt_tc = kwargs.get('flt_tc')
	sigin_range = kwargs.get('sigin_range')
	sig_scaling = kwargs.get('sig_scaling')
	fld_scan_reverse = kwargs.get('fld_scan_reverse')

	if fld_range is None:
		fld_range = [round(fld,4) for fld in linspace(fld_min,fld_max,round((fld_max-fld_min)/fld_step+1))]
	if vg_set>5 or vg_set<-5:
		print('Vg is TOO HIGH!!!!!')
		return 'Vg is TOO HIGH!!!!!'
	if vsd_set/v_div>0.4 or vsd_set/v_div<-0.4:
		print('Vsd is TOO HIGH!!!!!')
		return 'Vsd is TOO HIGH!!!!!'
	if sigout_amp/v_div>0.01 or sigout_amp/v_div<-0.01:
		print('sigout_amp is TOO HIGH!!!!!')
		return 'sigout_amp is TOO HIGH!!!!!'

	Merc_Field.set('RFST', ramp_rate)  # sets rate of field change to 0.1 T/min (default is ~0.3)
	#Merc_Field.set('ACTN', 'HOLD')  # enter HOLD mode from CLMP mode at zero current
	

	# Create data files
	data_gb = qt.Data(name='G_GBVg_Dev%s_B%sT%sT%s_Vg%sV_Vs%sV_gain%s_amp%s' %(base,fld_min,fld_max,fld_step,vg_set,vsd_set/v_div,gain,sigout_amp/v_div))

	# Add coordinates and values to the data objects
	data_gb.add_value('Vsd (V)')
	data_gb.add_coordinate('Vg (V)')
	data_gb.add_value('Gx (S)')
	data_gb.add_value('Gy (S)')
	data_gb.add_value('Gr (S)')
	data_gb.add_coordinate('B (T)')
	data_gb.add_value('T (K)')
	
	data_gb.create_file()
	
	# Create 2D plots
	p_trace_gx = qt.Plot2D(data_gb, name='GxB trace', coorddim=0, valdim=2, traceofs=0)
	p_trace_gy = qt.Plot2D(data_gb, name='GyB trace', coorddim=0, valdim=3, traceofs=0)
	p_trace_gr = qt.Plot2D(data_gb, name='GrB trace', coorddim=0, valdim=4, traceofs=0)

	zi_lockin.set('sigout_range',sigout_range)
	zi_lockin.set('sigout_amplitude',sigout_amp)
	zi_lockin.set('osc_frequency',osc_freq)
	zi_lockin.set('demods_order',flt_order)
	zi_lockin.set('demods_timeconstant',flt_tc)
	zi_lockin.set('sigin_range',sigin_range)
	zi_lockin.set('sigin_scaling',sig_scaling)
	zi_lockin.set('sigout_enable',1)

	zi_lockin.set('auxout3_offset',vg_set)
	zi_lockin.set('auxout2_offset',vsd_set)
	print('setting gate voltage and wait_time for 20s to reduce transient')
	qt.msleep(20)

	if fld_scan_reverse==1:
		fld_range.reverse()	
	print('Field list',fld_range)

	t1 = time()
	tK = Merc_Temp.get('T')
	print('Temperature: %.2f K' %tK)

	for fld in fld_range:
		Merc_Field.set('FSET', fld)
		print('Ramping to %.4f T' % fld)
		Merc_Field.set('ACTN', 'RTOS')
		#qt.msleep(fld_step*60*2/ramp_rate)
		fld_get = Merc_Field.get('F')
		while abs(fld_get-fld) > 0.00005:
			fld_get = Merc_Field.get('F')
			Merc_Field.set('ACTN', 'RTOS')
			sleep(0.1)
		qt.msleep(flt_tc*5)
		#gx=(ni_daq.get('ai1', samples = 10000, freq = 250000)*gain/sig_scaling)/(sigout_amp/v_div/sqrt(2))
		#gy=(ni_daq.get('ai2', samples = 10000, freq = 250000)*gain/sig_scaling)/(sigout_amp/v_div/sqrt(2))
		s=zi_lockin.poll(0.05)
		gx=(mean(s['x'])*gain/sig_scaling)/(sigout_amp/v_div/sqrt(2))
		gy=(mean(s['y'])*gain/sig_scaling)/(sigout_amp/v_div/sqrt(2))
		gr=sqrt(gx**2+gy**2)*np.sign(gx)
		# Add data to the file
		data_gb.add_data_point(fld,vg_set,gx,gy,gr,fld_get,tK)
	p_trace_gx.update()
	p_trace_gy.update()
	p_trace_gr.update()
	t2 = time()
	print('Time used: %d s' %(t2-t1))
	# Ramp all dacs to zero
	zi_lockin.set('auxout2_offset',0)
	zi_lockin.set('auxout3_offset',0)
	zi_lockin.set('sigout_amplitude',0)

	# Inform wrapper that the measurement has ended
	qt.mend()
	# Close the data file
	data_gb.close_file()
	# Save the plot as a png
	p_trace_gx.save_png()
	p_trace_gy.save_png()
	p_trace_gr.save_png()

	# print('Setting Field to zero')
	# Merc_Field.set('ACTN', 'RTOZ')
	# fld = Merc_Field.get('F')
	# while abs(fld) > 0.001:
		# fld = Merc_Field.get('F')
	# print('Current field: %.2f T' % (fld))
	# sleep(5)

Measure_GBVg(vg_min=-4,vg_max=4,vg_step=0.005, vsd_set=0.0012, fld_min=0,fld_max=0.1,fld_step=0.001,ramp_rate=0.3, gain=1e-9,hfp='1_Hz',lfp='100_Hz', sigout_range=0.01,sigout_amp=0.002, osc_freq=13.5,flt_order=4,flt_tc=0.1, sigin_range=0.100,sig_scaling=100)
#Measure_GB(vg_set=0, vsd_set=0, fld_min=0,fld_max=0.1,fld_step=0.001,ramp_rate=0.3,fld_scan_reverse=0, gain=1e-9,hfp='1_Hz',lfp='100_Hz', sigout_range=0.01,sigout_amp=0.002, osc_freq=13.5,flt_order=4,flt_tc=0.1, sigin_range=0.100,sig_scaling=100)

zi_lockin.set('auxout2_offset',0)
zi_lockin.set('auxout3_offset',0)
zi_lockin.set('sigout_amplitude',0)
zi_lockin.set('sigout_enable',0)

sr570.set('mode',0)
sr570.set('filter',5)
