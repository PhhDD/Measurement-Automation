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

def Measure_stability_FD(**kwargs):
	vsd_min = kwargs.get('vsd_min')
	vsd_max = kwargs.get('vsd_max')
	vsd_step = kwargs.get('vsd_step')
	vsd_range = kwargs.get('vsd_range')
	vg_min = kwargs.get('vg_min')
	vg_max = kwargs.get('vg_max')
	vg_step = kwargs.get('vg_step')
	vg_range = kwargs.get('vg_range')
	reverse_vg = kwargs.get('reverse_vg',0)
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

	if vsd_min is None:
		vsd_min=min(vsd_range)
	if vsd_max is None:
		vsd_max=max(vsd_range)
	if vg_min is None:
		vg_min=min(vg_range)
	if vg_max is None:
		vg_max=max(vg_range)
	if vsd_range is None:
		vsd_range = [round(vsd,6) for vsd in linspace(vsd_min,vsd_max,round((vsd_max-vsd_min)/vsd_step+1))]
	if vg_range is None:
		vg_range = [round(vg,4) for vg in linspace(vg_min,vg_max,round((vg_max-vg_min)/vg_step+1))]
	if vsd_max/v_div>0.4 or vsd_min/v_div<-0.4:
		print('Vsd is TOO HIGH!!!!!')
		return 'Vsd is TOO HIGH!!!!!'
	if vg_max>5 or vg_min<-5:
		print('Vg is TOO HIGH!!!!!')
		return 'Vg is TOO HIGH!!!!!'
	if sigout_amp/v_div>0.01 or sigout_amp/v_div<-0.01:
		print('sigout_amp is TOO HIGH!!!!!')
		return 'sigout_amp is TOO HIGH!!!!!'

	if reverse_vg==1:
		vg_range.reverse()

	sr570.set('gain',sr570_gainlist.index(gain))
	sr570.set('highpassfreq',sr570_freqlist.index(hfp))
	sr570.set('lowpassfreq',sr570_freqlist.index(lfp))

	zi_lockin.set('sigout_range',sigout_range)
	zi_lockin.set('sigout_amplitude',sigout_amp)
	zi_lockin.set('osc_frequency',osc_freq)
	zi_lockin.set('demods_order',flt_order)
	zi_lockin.set('demods_timeconstant',flt_tc)
	zi_lockin.set('sigin_range',sigin_range)
	zi_lockin.set('sigin_scaling',sig_scaling)
	zi_lockin.set('sigout_enable',1)

	# Create data files
	data_stability = qt.Data(name='G_SD_Dev%s_%sT_Vs%sV%sV%s_Vg%sV%sV%s_gain%s_amp%s' %(base,set_fld,vsd_min/v_div,vsd_max/v_div,vsd_step/v_div,vg_min,vg_max,vg_step,gain,sigout_amp/v_div))

	# Create data objects
	
	# Add coordinates and values to the data objects
	data_stability.add_coordinate('Vsd (V)')
	data_stability.add_coordinate('Vg (V)')
	data_stability.add_value('Gx (S)')
	data_stability.add_value('Gy (S)')
	data_stability.add_value('Gr (S)')
	data_stability.add_value('B (T)')
	data_stability.add_value('T (K)')
	
	data_stability.create_file()
	
	# Create 2D plots
	p_trace_gx = qt.Plot2D(data_stability, name='GxVsd trace', coorddim=0, valdim=2, traceofs=0)
	p_trace_gy = qt.Plot2D(data_stability, name='GyVsd trace', coorddim=0, valdim=3, traceofs=0)
	p_trace_gr = qt.Plot2D(data_stability, name='GrVsd trace', coorddim=0, valdim=4, traceofs=0)
	p_stab_gx = qt.Plot3D(data_stability, name='Gx Stability', coorddims=(1,0), valdim=2, traceofs=0)
	p_stab_gx.set_palette('bluewhitered')
	p_stab_gy = qt.Plot3D(data_stability, name='Gy Stability', coorddims=(1,0), valdim=3, traceofs=0)
	p_stab_gy.set_palette('bluewhitered')
	p_stab_gr = qt.Plot3D(data_stability, name='Gr Stability', coorddims=(1,0), valdim=4, traceofs=0)
	p_stab_gr.set_palette('bluewhitered')

	zi_lockin.set('auxout3_offset',vg_min)
	print('setting gate voltage and wait_time for 20s to reduce transient')
	qt.msleep(20)
	for vsd in vsd_range:
		zi_lockin.set('auxout2_offset',vsd)
		qt.msleep(0.1)

	for vg in vg_range:
		t1 = time()
		fld = Merc_Field.get('F')
		print('Magnetic Filed: %.3f T' %fld)
		tK = Merc_Temp.get('T')
		print('Temperature: %.2f K' %tK)
		print('Vg =' + str(vg) + 'V')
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
			qt.msleep(flt_tc*5)
			#gx=(ni_daq.get('ai1', samples = 10000, freq = 250000)*gain/sig_scaling)/(sigout_amp/v_div/sqrt(2))
			#gy=(ni_daq.get('ai2', samples = 10000, freq = 250000)*gain/sig_scaling)/(sigout_amp/v_div/sqrt(2))
			s=zi_lockin.poll(0.05)
			gx=(mean(s['x'])*gain/sig_scaling)/(sigout_amp/v_div/sqrt(2))
			gy=(mean(s['y'])*gain/sig_scaling)/(sigout_amp/v_div/sqrt(2))
			gr=sqrt(gx**2+gy**2)*np.sign(gx)
			# Add data to the file
			data_stability.add_data_point(vsd/v_div,vg,gx,gy,gr,fld,tK)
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
		p_trace_gx.update()
		p_trace_gy.update()
		p_trace_gr.update()
		data_stability.new_block()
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
	# Save the plot as a png
	p_stab_gx.save_png()
	p_stab_gy.save_png()
	p_stab_gr.save_png()

def Measure_IV_FD(**kwargs):
	vsd_min = kwargs.get('vsd_min')
	vsd_max = kwargs.get('vsd_max')
	vsd_step = kwargs.get('vsd_step')
	vsd_range = kwargs.get('vsd_range')
	vg_set = kwargs.get('vg_set',0)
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
	
	if vsd_min is None:
		vsd_min = min(vsd_range)
	if vsd_max is None:
		vsd_max = max(vsd_range)
	if vsd_range is None:
		vsd_range = [round(vsd,6) for vsd in linspace(vsd_min/v_div,vsd_max,round((vsd_max-vsd_min)/vsd_step+1))]
	if vsd_max/v_div>0.5 or vsd_min/v_div<-0.5:
		print('Vsd is TOO HIGH!!!!!')
		return 'Vsd is TOO HIGH!!!!!'
	if vg_set>5 or vg_set<-5:
		print('Vg is TOO HIGH!!!!!')
		return 'Vg is TOO HIGH!!!!!'
	if sigout_amp>0.1 or sigout_amp<-0.1:
		print('sigout_amp is TOO HIGH!!!!!')
		return 'sigout_amp is TOO HIGH!!!!!'
	
	sr570.set('gain',sr570_gainlist.index(gain))
	sr570.set('highpassfreq',sr570_freqlist.index(hfp))
	sr570.set('lowpassfreq',sr570_freqlist.index(lfp))

	# Create data files
	data_IV = qt.Data(name='G_IV_Dev%s_%sT_Vs%sV%sV%s_Vg%sV_gain%s_amp%s' %(base,set_fld,vsd_min/v_div,vsd_max/v_div,vsd_step/v_div,vg_set,gain,sigout_amp/v_div))

	# Add coordinates and values to the data objects
	data_IV.add_value('Vsd (V)')
	data_IV.add_coordinate('Vg (V)')
	data_IV.add_value('Gx (S)')
	data_IV.add_value('Gy (S)')
	data_IV.add_value('Gr (S)')
	data_IV.add_value('B (T)')
	data_IV.add_value('T (K)')
	
	data_IV.create_file()

	# Create 2D plots
	ps_gx = qt.Plot2D(data_IV, name='GxVsd trace', coorddim=0, valdim=2, traceofs=0)
	ps_gy = qt.Plot2D(data_IV, name='GyVsd trace', coorddim=0, valdim=3, traceofs=0)
	ps_gr = qt.Plot2D(data_IV, name='GrVsd trace', coorddim=0, valdim=4, traceofs=0)
	# Create data objects

	#zi_lockin.set('auxout3_offset',vg_set)
	#print('setting gate voltage and wait_time for 20s to reduce transient')
	#qt.msleep(20)
	
	#for vsd in vsd_range:
	#	zi_lockin.set('auxout2_offset',vsd)
	#	qt.msleep(0.01)

	zi_lockin.set('sigout_range',sigout_range)
	zi_lockin.set('sigout_amplitude',sigout_amp)
	zi_lockin.set('osc_frequency',osc_freq)
	zi_lockin.set('demods_order',flt_order)
	zi_lockin.set('demods_timeconstant',flt_tc)
	zi_lockin.set('sigin_range',sigin_range)
	zi_lockin.set('sigin_scaling',sig_scaling)
	zi_lockin.set('sigout_enable',1)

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
	
	fld = Merc_Field.get('F')
	print('Magnetic Filed: %.3f T' %fld)
	tK = Merc_Temp.get('T')
	print('Temperature: %.2f K' %tK)
	for vsd in vsd_range:   

		zi_lockin.set('auxout2_offset',vsd)
		qt.msleep(flt_tc*5)
		#gx=(ni_daq.get('ai1', samples = 10000, freq = 250000)*gain/sig_scaling)/(sigout_amp/v_div/sqrt(2))
		#gy=(ni_daq.get('ai2', samples = 10000, freq = 250000)*gain/sig_scaling)/(sigout_amp/v_div/sqrt(2))
		s=zi_lockin.poll(0.05)
		gx=(mean(s['x'])*gain/sig_scaling)/(sigout_amp/v_div/sqrt(2))
		gy=(mean(s['y'])*gain/sig_scaling)/(sigout_amp/v_div/sqrt(2))
		gr=sqrt(gx**2+gy**2)*np.sign(gx)

		# Add data to the file
		data_IV.add_data_pointt(vsd/v_div,vg,gx,gy,gr,fld,tK) # data_IV.add_data_point(vsd,gain*i*1e9)
		
		# Update the IV plot
	ps_gx.update()
	ps_gy.update()
	ps_gr.update()
	
	# Ramp all dacs to zero
	zi_lockin.set('auxout2_offset',0)
	zi_lockin.set('sigout_amplitude',0)
	##############################################################################################
	#zi_lockin.set('auxout3_offset',0)
	# Inform wrapper that the measurement has ended
	qt.mend()
	# Close the data file
	data_IV.close_file()
	# Save the plot as a png
	ps_gx.save_png()
	ps_gy.save_png()
	ps_gr.save_png()


def Measure_gatetrace_FD(**kwargs):
	vg_min = kwargs.get('vg_min')
	vg_max = kwargs.get('vg_max')
	vg_step = kwargs.get('vg_step')
	vg_range = kwargs.get('vg_range')
	vsd_set = kwargs.get('vsd_set',0)
	reverse_vg = kwargs.get('reverse_vg',0)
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
	if vg_max>5 or vg_min<-5:
		print('Vg is TOO HIGH!!!!!')
		return 'Vg is TOO HIGH!!!!!'
	if vsd_set>0.4 or vsd_set<-0.4:
		print('Vsd is TOO HIGH!!!!!')
		return 'Vsd is TOO HIGH!!!!!'
	if sigout_amp>0.1 or sigout_amp<-0.1:
		print('sigout_amp is TOO HIGH!!!!!')
		return 'sigout_amp is TOO HIGH!!!!!'

	sr570.set('gain',sr570_gainlist.index(gain))
	sr570.set('highpassfreq',sr570_freqlist.index(hfp))
	sr570.set('lowpassfreq',sr570_freqlist.index(lfp))

	# Create data files
	data_IV = qt.Data(name='G_gatetrace_Dev%s_%sT_Vg%sV%sV%s_Vs%sV_gain%s_amp%s' %(base,set_fld,vg_min,vg_max,vg_step,vsd_set/v_div,gain,sigout_amp/v_div))
	
	# Add coordinates and values to the data objects
	data_IV.add_value('Vsd (V)')
	data_IV.add_coordinate('Vg (V)')
	data_IV.add_value('Gx (S)')
	data_IV.add_value('Gy (S)')
	data_IV.add_value('Gr (S)')
	data_IV.add_coordinate('B (T)')
	data_IV.add_value('T (K)')
	
	data_IV.create_file()	

	# Create 2D plots
	ps_gx = qt.Plot2D(data_IV, name='GxVg trace', coorddim=1, valdim=2, traceofs=0)
	ps_gy = qt.Plot2D(data_IV, name='GyVg trace', coorddim=1, valdim=3, traceofs=0)
	ps_gr = qt.Plot2D(data_IV, name='GrVg trace', coorddim=1, valdim=4, traceofs=0)
	
	if reverse_vg==1:
		vg_range.reverse()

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
	print('setting gate voltage and wait for 20s to reduce transient')
	qt.msleep(20)

	t1 = time()
	fld = Merc_Field.get('F')
	print('Current Field: %.3f T' % (fld))
	tK=Merc_Temp.get('T')
	print('Temperature: %.2f K' %tK)
	for vg in vg_range:
		zi_lockin.set('auxout3_offset',vg)
		qt.msleep(flt_tc*5)
		#gx=(ni_daq.get('ai1', samples = 10000, freq = 250000)*gain/sig_scaling)/(sigout_amp/v_div/sqrt(2))
		#gy=(ni_daq.get('ai2', samples = 10000, freq = 250000)*gain/sig_scaling)/(sigout_amp/v_div/sqrt(2))
		s=zi_lockin.poll(0.05)
		gx=(mean(s['x'])*gain/sig_scaling)/(sigout_amp/v_div/sqrt(2))
		gy=(mean(s['y'])*gain/sig_scaling)/(sigout_amp/v_div/sqrt(2))
		gr=sqrt(gx**2+gy**2)*np.sign(gx)
		# Add data to the file
		data_IV.add_data_point(vsd_set/v_div,vg,gx,gy,gr,fld,tK)
	ps_gx.update()
	ps_gy.update()
	ps_gr.update()
	t2 = time()
	print('Time used: %d s' %(t2-t1))
	# Ramp all dacs to zero

	zi_lockin.set('auxout2_offset',0)
#	zi_lockin.set('auxout3_offset',0)
	zi_lockin.set('sigout_amplitude',0)

	# Inform wrapper that the measurement has ended
	qt.mend()
	# Close the data file
	data_IV.close_file()
	# Save the plot as a png
	ps_gx.save_png()
	ps_gy.save_png()
	ps_gr.save_png()


ramp_rate = 0.3 # T/min
Merc_Field.set('RFST', ramp_rate)  # sets rate of field change to 0.1 T/min (default is ~0.3)
Merc_Field.set('ACTN', 'HOLD')  # enter HOLD mode from CLMP mode at zero current

set_fld_min=0
set_fld_max=3
set_fld_step=0.25
set_fld_list = [round(set_fld,4) for set_fld in linspace(set_fld_min,set_fld_max,(set_fld_max-set_fld_min)/set_fld_step+1)]

print('Field list',set_fld_list)


for set_fld in set_fld_list:
	Merc_Field.set('FSET', set_fld)  # set field set point to m
	print('Ramping to %.2f T' % set_fld)
	Merc_Field.set('ACTN', 'RTOS')  # tell magnet to ramp to set point at ramp rate RFST
	fld = Merc_Field.get('F')
	while abs(set_fld-fld) > 0.001:
		fld = Merc_Field.get('F')
		print('Current Field: %.3f T' % (fld))
		sleep(1)
	while abs(set_fld-fld) > 0.001:
		fld = Merc_Field.get('F')
		print('Current Field: %.3f T' % (fld))
		sleep(1)
	sleep(5)
	print('Wait for 5s...')

	tK = Merc_Temp.get('T')
	print('Temperature: %.2f K' %tK)
	
	print('Measuring: Dev%s at %.2f T' %(base, set_fld))
	#Measure_stability_FD(vsd_min = -0.1, vsd_max = 0.1, vsd_step = 0.05, vg_min = -2, vg_max = 0, vg_step = 0.01, gain = 1e-9, hfp='1_Hz', lfp='100_Hz', sigout_range=0.010, sigout_amp=0.001, osc_freq=13.5, flt_order=4, flt_tc=0.1, sigin_range=0.1, sig_scaling=100)
	#Measure_stability_FD(vsd_min = -0.25, vsd_max = 0.315, vsd_step = 0.001, vg_min = -2, vg_max = 0, vg_step = 0.001, gain = 1e-9, hfp='1_Hz', lfp='100_Hz', sigout_range=0.010, sigout_amp=0.001, osc_freq=13.5, flt_order=4, flt_tc=0.1, sigin_range=0.1, sig_scaling=100)
	#Measure_gatetrace_FD(vg_min=-4,vg_max=4,vg_step=0.005, vsd_set=0.0012,  gain=1e-9,hfp='1_Hz',lfp='100_Hz', sigout_range=0.010,sigout_amp=0.002, osc_freq=13.5,flt_order=4,flt_tc=0.1, sigin_range=0.1,sig_scaling=100)
	#Measure_stability_FD(vsd_min=-0.408, vsd_max=0.408, vsd_step=0.004, vg_min=1.9, vg_max=2.1, vg_step=0.001, gain=1e-12, hfp='1_Hz', lfp='30_Hz', sigout_range=0.1, sigout_amp=0.020, osc_freq=9.1, flt_order=4, flt_tc=0.1, sigin_range=0.3, sig_scaling=50)
	Measure_stability_FD(vsd_min=-0.408, vsd_max=0.408, vsd_step=0.004, vg_min=1.47, vg_max=1.67, vg_step=0.001, gain=1e-12, hfp='1_Hz', lfp='30_Hz', sigout_range=0.1, sigout_amp=0.020, osc_freq=9.1, flt_order=4, flt_tc=0.1, sigin_range=0.3, sig_scaling=50,reverse_vg=1)

# print('Ramping to zero')
# Merc_Field.set('ACTN', 'RTOZ')
# fld = Merc_Field.get('F')
# while abs(fld) > 0.001:
	# fld = Merc_Field.get('F')
	# print('Current field: %.2f T' % (fld))
	# sleep(5)

zi_lockin.set('auxout2_offset',0)
#zi_lockin.set('auxout3_offset',0)
zi_lockin.set('sigout_amplitude',0)
zi_lockin.set('sigout_enable',0)

sr570.set('mode',0)
sr570.set('filter',5)

print('Setting Field to zero')
Merc_Field.set('ACTN', 'RTOZ')
fld = Merc_Field.get('F')
while abs(fld) > 0.001:
	Merc_Field.set('ACTN', 'RTOZ')
	sleep(1)
	fld = Merc_Field.get('F')
print('Current field: %.4f T' % (fld))
sleep(5)