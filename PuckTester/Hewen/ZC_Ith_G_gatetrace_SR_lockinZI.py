# IV measurement before burning.
# use scipy (for fitting)
from scipy import stats
from time import time
import numpy as np


sr570 = qt.instruments.create('sr570', 'SR570', address ='com1')
zi_lockin = qt.instruments.create('zi_lockin','ZI_Lockin',device_id='dev6064') #S
zi_lockin_M = qt.instruments.create('zi_lockin_M','ZI_LockinMD',device_id='dev6014') #M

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

v_div=20

print('v_div= %s' % v_div)
# ---------- FILE NAME -----------
base = raw_input('Dev No ')

#sr570.set('filterreset')
sr570.set('filter',5)
zi_lockin.set('auxout2_outputselect',-1) # -1 means manual mode
zi_lockin.set('auxout3_outputselect',-1)
zi_lockin.set('auxout2_limitlower',-5.0) #setting range for safety of device and ME
zi_lockin.set('auxout2_limitupper',5.0)
zi_lockin.set('auxout3_limitlower',-5.0)
zi_lockin.set('auxout3_limitupper',5.0)



#create Data file

def Measure_gatetrace(**kwargs):

	vg_min = kwargs.get('vg_min')
	vg_max = kwargs.get('vg_max')
	vg_step = kwargs.get('vg_step')
	vg_range = kwargs.get('vg_range')
	vsd_set = kwargs.get('vsd_set',0)
	reverse_vg = kwargs.get('reverse_vg',0)
	gain = kwargs.get('gain')
	hfp = kwargs.get('hfp')
	lfp = kwargs.get('lfp')

	flt_order = kwargs.get('flt_order')
	flt_tc = kwargs.get('flt_tc')
	sigin_range = kwargs.get('sigin_range')
	sigout_range = kwargs.get('sigout_range')
	sigout_amp = kwargs.get('sigout_amp')

	sig_scaling = kwargs.get('sig_scaling')

	tc_M = kwargs.get('tc_M')
	sigin_range_M = kwargs.get('sigin_range_M')
	sigout_range_M = kwargs.get('sigout_range_M')
	Vheater = kwargs.get('Vheater')

	if vg_min is None:
		vg_min=min(vg_range)
	if vg_max is None:
		vg_max=max(vg_range)
	if vg_range is None:
		vg_range = [round(vg,4) for vg in linspace(vg_min,vg_max,round((vg_max-vg_min)/vg_step+1))]
	if vg_max>4 or vg_min<-4:
		print('Vg is TOO HIGH!!!!!')
		return 'Vg is TOO HIGH!!!!!'
	if vsd_set/v_div>0.4 or vsd_set/v_div<-0.4:
		print('Vsd is TOO HIGH!!!!!')
		return 'Vsd is TOO HIGH!!!!!'
	if sigout_amp/v_div>0.01 or sigout_amp/v_div<-0.01:
		print('sigout_amp is TOO HIGH!!!!!')
		return 'sigout_amp is TOO HIGH!!!!!'
	if Vheater>2:
		print('Vheater is TOO HIGH!!!!!')
		return 'Vheater is TOO HIGH!!!!!'

	sr570.set('gain',sr570_gainlist.index(gain))
	sr570.set('filter',sr570_filterlist.index('6_dB_bandpass'))
	sr570.set('highpassfreq',sr570_freqlist.index(hfp))
	sr570.set('lowpassfreq',sr570_freqlist.index(lfp))

	zi_lockin.set('demods_order', flt_order)
	zi_lockin.set('demods_timeconstant',flt_tc)
	zi_lockin.set('sigin_range',sigin_range)
	zi_lockin.set('sigin_scaling',sig_scaling)
	zi_lockin.set('sigout_range',sigout_range)
	zi_lockin.set('sigout_amplitude',sigout_amp)
	zi_lockin.set('sigout_enable',1)


	zi_lockin_M.set('demods_order', flt_order)
	zi_lockin_M.set('demods_timeconstant', tc_M)
	zi_lockin_M.set('sigin_range',sigin_range_M)
	zi_lockin_M.set('sigin_scaling', sig_scaling)
	zi_lockin_M.set('sigout_range', sigout_range_M)
	zi_lockin_M.set('sigout_enable', 1)

	# Create data files
	data_stability = qt.Data(name='Ith_G_gatetrace_Dev%s_Vg%sV%sV%s_Vs%sV_gain%s_amp%s_Vheater%s' %(base,vg_min,vg_max,vg_step,vsd_set/v_div,gain,sigout_amp/v_div,Vheater))

	# Create data objects
	
	# Add coordinates and values to the data objects
	data_stability.add_coordinate('Vsd (V)')
	data_stability.add_coordinate('Vg (V)')
	data_stability.add_value('Gx (S)')
	data_stability.add_value('Gy (S)')
	data_stability.add_value('Gr (S)')
	data_stability.add_value('Ithx (A)')
	data_stability.add_value('Ithy (A)')
	data_stability.add_value('Ithr (A)')
	data_stability.add_value('Ihx (A)')
	data_stability.add_value('Ihy (A)')
	data_stability.add_value('Ihr (A)')

	
	data_stability.create_file()
	
	# Create 2D plots
	p_trace_gx = qt.Plot2D(data_stability, name='GxVsd trace', coorddim=1, valdim=2, traceofs=0)
	p_trace_gy = qt.Plot2D(data_stability, name='GyVsd trace', coorddim=1, valdim=3, traceofs=0)
	p_trace_gr = qt.Plot2D(data_stability, name='GrVsd trace', coorddim=1, valdim=4, traceofs=0)

	p_trace_Ithx = qt.Plot2D(data_stability, name='IthxVsd trace', coorddim=1, valdim=5, traceofs=0)
	p_trace_Ithy = qt.Plot2D(data_stability, name='IthyVsd trace', coorddim=1, valdim=6, traceofs=0)
	p_trace_Ithr = qt.Plot2D(data_stability, name='IthrVsd trace', coorddim=1, valdim=7, traceofs=0)

	if reverse_vg==1:
		vg_range.reverse()

	zi_lockin_M.set('sigout_amplitude', Vheater)
	qt.msleep(10)

	zi_lockin.set('auxout3_offset',vg_range[0])
	zi_lockin.set('auxout2_offset',vsd_set)
	print('setting gate voltage and wait for 20s to reduce transient')
	qt.msleep(20)
	
	for vg in vg_range:
		t1= time()
		print('vg =' + str(vg) + 'V')
		zi_lockin.set('auxout3_offset',vg)
		
		qt.msleep(tc_M*10) #5 or 10 times?
		
		s1 =zi_lockin.poll(0.05)
		s0 = zi_lockin_M.poll(0,0.05) #heater current
		s2 = zi_lockin_M.poll(2,0.05) #thermal current
		
		# normal conductance
		gx=(mean(s1['x'])*gain/sig_scaling)/(sigout_amp/v_div/sqrt(2))
		gy=(mean(s1['y'])*gain/sig_scaling)/(sigout_amp/v_div/sqrt(2))
		gr=sqrt(gx**2+gy**2)*np.sign(gx)
		# thermal current
		Ithx=mean(s2['x']*gain/sig_scaling)
		Ithy=mean(s2['y']*gain/sig_scaling)
		Ithr=sqrt(Ithx**2+Ithy**2)*np.sign(Ithy)
		# heat current
		Ihx=mean(s0['x']/sig_scaling) 
		Ihy=mean(s0['y']/sig_scaling)
		Ihr=sqrt(Ihx**2+Ihy**2)*np.sign(Ihx)
		
		# Add data to the file
		data_stability.add_data_point(0,vg,gx,gy,gr,Ithx,Ithy,Ithr,Ihx,Ihy,Ihr)

		p_trace_gx.update()
		p_trace_gy.update()
		p_trace_gr.update()
		p_trace_Ithx.update()
		p_trace_Ithy.update()
		p_trace_Ithr.update()
		t2 = time()
		print('Time used: %d s' %(t2-t1))
	# Ramp all dacs to zero
	zi_lockin.set('auxout2_offset',0)
	zi_lockin.set('auxout3_offset',0)
	zi_lockin.set('sigout_amplitude',0)
	zi_lockin_M.set('sigout_amplitude',0)
	sr570.set('filter',5)
	sr570.set('mode',0)

	# Inform wrapper that the measurement has ended
	qt.mend()
	# Close the data file
	data_stability.close_file()
	# Save the plot as a png
	p_trace_gx.save_png()
	p_trace_gy.save_png()
	p_trace_gr.save_png()
	p_trace_Ithx.save_png()
	p_trace_Ithy.save_png()
	p_trace_Ithr.save_png()



print('***************************************************************')

print('Measuring: Dev%s' %(base) )

Measure_gatetrace(vg_min=-2.0,vg_max=2.0,vg_step=0.005, vsd_set=0, gain=20e-9,hfp='0.1_Hz', lfp='100_Hz', sigout_range=0.010,sigout_amp=0.010, flt_order=4,flt_tc=0.1,tc_M=1, sigin_range=0.3,sigin_range_M=0.3,sig_scaling=1, sigout_range_M=1.0,Vheater = 0.7)

zi_lockin.set('auxout2_offset',0)
zi_lockin.set('auxout3_offset',0)
zi_lockin.set('sigout_amplitude',0)
sr570.set('mode',0)
sr570.set('filter',5)
zi_lockin.set('sigout_enable',0)
zi_lockin_M.set('sigout_enable', 0)