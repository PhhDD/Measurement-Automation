# IV measurement before burning.
# use scipy (for fitting)
from scipy import stats
from time import time
import numpy as np


sr570 = qt.instruments.create('sr570', 'SR570', address ='com1')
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

def Measure_IV(**kwargs):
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
		vsd_min=min(vsd_range)
	if vsd_max is None:
		vsd_max=max(vsd_range)
	if vsd_range is None:
		vsd_range = [round(vsd,4) for vsd in linspace(vsd_min,vsd_max,round((vsd_max-vsd_min)/vsd_step+1))]
	if vsd_max/v_div>0.4 or vsd_min/v_div<-0.4:
		print('Vsd is TOO HIGH!!!!!')
		return 'Vsd is TOO HIGH!!!!!'
	if vg_set>5 or vg_set<-5:
		print('Vg is TOO HIGH!!!!!')
		return 'Vg is TOO HIGH!!!!!'
	if sigout_amp/v_div>0.01 or sigout_amp/v_div<-0.01:
		print('sigout_amp is TOO HIGH!!!!!')
		return 'sigout_amp is TOO HIGH!!!!!'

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
	data_IV = qt.Data(name='G_IV_Dev%s_Vs%sV%sV%s_Vg%sV_gain%s_amp%s' %(base,vsd_min/v_div,vsd_max/v_div,vsd_step/v_div,vg_set,gain,sigout_amp/v_div))

	# Add coordinates and values to the data objects
	data_IV.add_coordinate('Vsd (V)')
	data_IV.add_value('Vg (V)')
	data_IV.add_value('Gx (S)')
	data_IV.add_value('Gy (S)')
	data_IV.add_value('Gr (S)')
	
	data_IV.create_file()	

	# Create 2D plots
	ps_gx = qt.Plot2D(data_IV, name='GxVsd trace', coorddim=0, valdim=2, traceofs=0)
	ps_gy = qt.Plot2D(data_IV, name='GyVsd trace', coorddim=0, valdim=3, traceofs=0)
	ps_gr = qt.Plot2D(data_IV, name='GrVsd trace', coorddim=0, valdim=4, traceofs=0)
	
	if vg_set!=0:
		zi_lockin.set('auxout3_offset',vg_set)
		print('setting gate voltage and wait for 20s to reduce transient')
		qt.msleep(10)
	print('measuring...')

	#for vsd in vsd_range:
	#	zi_lockin.set('auxout2_offset',vsd)
	#	qt.msleep(flt_tc*5)

	t1 = time()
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
		data_IV.add_data_point(vsd/v_div,vg_set,gx,gy,gr)
	ps_gx.update()
	ps_gy.update()
	ps_gr.update()
	t2 = time()
	print('Time used: %d s' %(t2-t1))
	# Ramp all dacs to zero
	zi_lockin.set('auxout2_offset',0)
	#zi_lockin.set('auxout3_offset',0)
	#zi_lockin.set('sigout_amplitude',0)

	# Inform wrapper that the measurement has ended
	qt.mend()
	# Close the data file
	data_IV.close_file()
	# Save the plot as a png
	ps_gx.save_png()
	ps_gy.save_png()
	ps_gr.save_png()

print('***************************************************************')

print('Measuring: Dev%s' %(base) )
#Measure_IV(vsd_min=-0.408, vsd_max=0.408, vsd_step=0.010, vg_set=0, gain=1e-9, hfp='1_Hz', lfp='100_Hz', sigout_range=0.1, sigout_amp=0.020, osc_freq=13.5, flt_order=4, flt_tc=0.1, sigin_range=0.3, sig_scaling=50)
#Measure_IV(vsd_min=-2.0, vsd_max=2.0, vsd_step=0.02, vg_set=-2.915, gain=1e-9, hfp='1_Hz', lfp='100_Hz', sigout_range=0.1, sigout_amp=0.02, osc_freq=13.5, flt_order=4, flt_tc=0.1, sigin_range=0.3, sig_scaling=50)

Measure_IV(vsd_min=0, vsd_max=0.2, vsd_step=0.02, vg_set=0, gain=1e-9, hfp='1_Hz', lfp='100_Hz', sigout_range=0.1, sigout_amp=0.02, osc_freq=13.5, flt_order=4, flt_tc=0.1, sigin_range=0.3, sig_scaling=50)



zi_lockin.set('auxout2_offset',0)
zi_lockin.set('auxout3_offset',0)
zi_lockin.set('sigout_amplitude',0)
zi_lockin.set('sigout_enable',0)

sr570.set('mode',0)
sr570.set('filter',5)