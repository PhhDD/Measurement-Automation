# IV measurement before burning.
# use scipy (for fitting)
from scipy import stats
from time import time
import numpy as np


sr570 = qt.instruments.create('sr570', 'SR570', address ='com1')
zi_lockin = qt.instruments.create('zi_lockin','ZI_Lockin',device_id='dev6064')
Merc_Temp = qt.instruments.create('Merc_Temp','MercuryITC',address='COM4')
Merc_Field = qt.instruments.create('Merc_Field','MercuryIPS',address='COM5')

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

def Measure_GVsB(**kwargs):
	vsd_min = kwargs.get('vsd_min')
	vsd_max = kwargs.get('vsd_max')
	vsd_step = kwargs.get('vsd_step')
	vsd_range = kwargs.get('vsd_range')
	vg_set = kwargs.get('vg_set',0)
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

	if vsd_min is None:
		vsd_min=min(vsd_range)
	if vsd_max is None:
		vsd_max=max(vsd_range)
	if vsd_range is None:
		vsd_range = [round(vsd,4) for vsd in linspace(vsd_min,vsd_max,round((vsd_max-vsd_min)/vsd_step+1))]
	if fld_min is None:
		fld_min=min(fld_range)
	if fld_max is None:
		fld_max=max(fld_range)
	if fld_range is None:
		fld_range = [round(fld,4) for fld in linspace(fld_min,fld_max,round((fld_max-fld_min)/fld_step+1))]
	if fld_step is None:
		fld_step = fld_range[1]-fld_range[0]
	if vsd_max/v_div>0.4 or vsd_min/v_div<-0.4:
		print('Vsd is TOO HIGH!!!!!')
		return 'Vsd is TOO HIGH!!!!!'
	if vg_set>4 or vg_set<-4:
		print('Vsd is TOO HIGH!!!!!')
		return 'Vsd is TOO HIGH!!!!!'
	if sigout_amp/v_div>0.01 or sigout_amp/v_div<-0.01:
		print('sigout_amp is TOO HIGH!!!!!')
		return 'sigout_amp is TOO HIGH!!!!!'

	print('Field list',fld_range)

	Merc_Field.set('RFST', ramp_rate)  # sets rate of field change to 0.1 T/min (default is ~0.3)
	Merc_Field.set('ACTN', 'HOLD')  # enter HOLD mode from CLMP mode at zero current
	

	# Create data files
	data_stability = qt.Data(name='G_GVsB_Dev%s_Vs%sV%sV%s_B%sT%sT%s_Vg%sV_gain%s_amp%s' %(base,vsd_min/v_div,vsd_max/v_div,vsd_step/v_div,fld_min,fld_max,fld_step,vg_set,gain,sigout_amp/v_div))

	# Add coordinates and values to the data objects
	data_stability.add_coordinate('Vsd (V)')
	data_stability.add_coordinate('B (T)')
	data_stability.add_value('Gx (S)')
	data_stability.add_value('Gy (S)')
	data_stability.add_value('Gr (S)')
	data_stability.add_value('B_measured (T)')
	data_stability.add_value('T_measured (K)')
	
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

	zi_lockin.set('sigout_range',sigout_range)
	zi_lockin.set('sigout_amplitude',sigout_amp)
	zi_lockin.set('osc_frequency',osc_freq)
	zi_lockin.set('demods_order',flt_order)
	zi_lockin.set('demods_timeconstant',flt_tc)
	zi_lockin.set('sigin_range',sigin_range)
	zi_lockin.set('sigin_scaling',sig_scaling)
	zi_lockin.set('sigout_enable',1)

	zi_lockin.set('auxout3_offset',vg_set)
	print('Vg =' + str(vg_set) + 'V')
	print('setting gate voltage and wait_time for 20s to reduce transient')
	qt.msleep(20)
	
	print('scanning 3 blank curves')
	cycles=[1,2,3]
	for cy in cycles:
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
			qt.msleep(0.1)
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
	
	for set_fld in fld_range:
		t1 = time()
		Merc_Field.set('FSET', set_fld)  # set field set point to m
		print('Ramping to %.4f T' % set_fld)
		Merc_Field.set('ACTN', 'RTOS')  # tell magnet to ramp to set point at ramp rate RFST
		fld = Merc_Field.get('F')
		# while abs(set_fld-fld) > 0.001:
			# fld = Merc_Field.get('F')
			# print('Current Field: %.3f T' % fld)
			# sleep(1)
			# t2 = time()
			# if (t2-t1)>20:
				# Merc_Field.set('ACTN', 'RTOS')
		# t1 = time()
		# while abs(set_fld-fld) > 0.001:
			# fld = Merc_Field.get('F')
			# print('Current Field: %.3f T' % fld)
			# sleep(1)
			# t2 = time()
			# if (t2-t1)>20:
		while abs(fld-set_fld) > 0.00005:
			Merc_Field.set('ACTN', 'RTOS')
			sleep(1)
			fld = Merc_Field.get('F')
			#print('Current Field: %.5f T' % fld)
		sleep(1)
		while abs(fld-set_fld) > 0.00005:
			Merc_Field.set('ACTN', 'RTOS')
			sleep(1)
			fld = Merc_Field.get('F')
			#print('Current Field: %.5f T' % fld)
		sleep(1)
		Merc_Field.set('ACTN', 'HOLD')
		sleep(5)
		print('Wait for 5s...')
		tK = Merc_Temp.get('T')
		print('Temperature: %.2f K' %tK)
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
		print('Measuring: Dev%s at %.4f T' %(base, set_fld))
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
			data_stability.add_data_point(vsd/v_div,set_fld,gx,gy,gr,fld,tK)
		p_trace_gx.update()
		p_trace_gy.update()
		p_trace_gr.update()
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
		data_stability.new_block()
		p_stab_gx.update()
		p_stab_gy.update()
		p_stab_gr.update()
		t2 = time()
		print('Time used: %d s' %(t2-t1))
	# Ramp all dacs to zero
	zi_lockin.set('auxout2_offset',0)
##############################################################################################
#	zi_lockin.set('auxout3_offset',0)
	zi_lockin.set('sigout_amplitude',0)

	# Inform wrapper that the measurement has ended
	qt.mend()
	# Close the data file
	data_stability.close_file()
	# Save the plot as a png
	p_stab_gx.save_png()
	p_stab_gy.save_png()
	p_stab_gr.save_png()

# set_vg_min=1.950
# set_vg_max=2.160
# set_vg_step=0.010
# set_vg_list1 = [round(set_vg,4) for set_vg in linspace(set_vg_min,set_vg_max,round((set_vg_max-set_vg_min)/set_vg_step+1))]
# print('Vg list1',set_vg_list1)

# for set_vg in set_vg_list1:
	# Measure_GVsB(vsd_min=-0.408,vsd_max=0.408,vsd_step=0.004, vg_set=set_vg, fld_range=set_fld_list,ramp_rate=0.1, gain=1e-12,hfp='1_Hz',lfp='30_Hz', sigout_range=0.1,sigout_amp=0.020,osc_freq=9.1,flt_order=4,flt_tc=0.1,sigin_range=0.3,sig_scaling=50)
	# set_fld_list.reverse()



set_fld_min=0
set_fld_max=3
set_fld_step=0.01
set_fld_list = [round(set_fld,4) for set_fld in linspace(set_fld_min,set_fld_max,(set_fld_max-set_fld_min)/set_fld_step+1)]
print('Field list',set_fld_list)
set_fld_list.reverse()

vg_set_list = [-1.8,1.85,-1.9,-2.3,-2.4]

for set_vg in set_vg_list:
	set_fld_list.reverse()
	Measure_GVsB((vsd_min=-4.08, vsd_max=4.08, vsd_step=0.02, vg_set=set_vg, fld_range=set_fld_list,ramp_rate=0.1, gain=2e-12,hfp='1_Hz',lfp='30_Hz', sigout_range=0.1,sigout_amp=0.020,osc_freq=9.1,flt_order=4,flt_tc=0.1,sigin_range=0.3,sig_scaling=50)



# set_fld_min=0
# set_fld_max=0.2
# set_fld_step=0.001
# set_fld_list = [round(set_fld,4) for set_fld in linspace(set_fld_min,set_fld_max,(set_fld_max-set_fld_min)/set_fld_step+1)]
# print('Field list',set_fld_list)
# Measure_GVsB(vsd_min=-0.408,vsd_max=0.408,vsd_step=0.004, vg_set=1.374, fld_range=set_fld_list,ramp_rate=0.1, gain=1e-12,hfp='1_Hz',lfp='30_Hz', sigout_range=0.1,sigout_amp=0.020,osc_freq=9.1,flt_order=4,flt_tc=0.1,sigin_range=0.3,sig_scaling=50)
# set_fld_list.reverse()
# Measure_GVsB(vsd_min=-0.408,vsd_max=0.408,vsd_step=0.004, vg_set=1.374, fld_range=set_fld_list,ramp_rate=0.1, gain=1e-12,hfp='1_Hz',lfp='30_Hz', sigout_range=0.1,sigout_amp=0.020,osc_freq=9.1,flt_order=4,flt_tc=0.1,sigin_range=0.3,sig_scaling=50)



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