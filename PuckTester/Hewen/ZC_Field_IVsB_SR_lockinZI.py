# IV measurement before burning.
# use scipy (for fitting)
from scipy import stats
from time import time
import numpy as np

zi_lockin = qt.instruments.create('zi_lockin','ZI_Lockin',device_id='dev6064')
sr570 = qt.instruments.create('sr570', 'SR570', address ='com1')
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

sr570.set('filter',3)
sr570.set('lowpassfreq',7)
#create Data file

def Measure_IVsB(**kwargs):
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

	print('Field list',fld_range)

	Merc_Field.set('RFST', ramp_rate)  # sets rate of field change to 0.1 T/min (default is ~0.3)
	Merc_Field.set('ACTN', 'HOLD')  # enter HOLD mode from CLMP mode at zero current
	

	# Create data files
	data_stability = qt.Data(name='IVsB_Dev%s_Vs%sV%sV%s_B%sT%sT%s_Vg%sV_gain%s' %(base,vsd_min/v_div,vsd_max/v_div,vsd_step/v_div,fld_min,fld_max,fld_step,vg_set,gain))

	# Add coordinates and values to the data objects
	data_stability.add_coordinate('Vsd (V)')
	data_stability.add_coordinate('B (T)')
	data_stability.add_value('I (A)')
	data_stability.add_value('B_measured (T)')
	data_stability.add_value('T_measured (K)')
	
	data_stability.create_file()
	
	# Create 2D plots
	p_trace = qt.Plot2D(data_stability, name='IVs trace', coorddim=0, valdim=2, traceofs=0)
	p_stab = qt.Plot3D(data_stability, name='IVsB Stability', coorddims=(1,0), valdim=2, traceofs=0)
	p_stab.set_palette('bluewhitered')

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
			qt.msleep(0.05)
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
			qt.msleep(0.02)			
			s=zi_lockin.poll(0.05)
			i=mean(s['auxin1'])*gain
			# Add data to the file
			data_stability.add_data_point(vsd/v_div,set_fld,i,fld,tK) 	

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
		p_trace.update()
		data_stability.new_block()
		p_stab.update()
		t2 = time()
		print('Time used: %d s' %(t2-t1))
	# Ramp all dacs to zero
	zi_lockin.set('auxout2_offset',0)
##############################################################################################
#	zi_lockin.set('auxout3_offset',0)

	# Inform wrapper that the measurement has ended
	qt.mend()
	# Close the data file
	data_stability.close_file()
	# Save the plot as a png
	p_stab.save_png()


set_fld_min=0
set_fld_max=3
set_fld_step=0.01
set_fld_list = [round(set_fld,4) for set_fld in linspace(set_fld_min,set_fld_max,(set_fld_max-set_fld_min)/set_fld_step+1)]
print('Field list',set_fld_list)
set_fld_list.reverse()


set_vg_min=-2.6
set_vg_max=-1.8
set_vg_step=0.05
set_vg_list = [round(set_vg,4) for set_vg in linspace(set_vg_min,set_vg_max,(set_vg_max-set_vg_min)/set_vg_step+1)]
set_vg_list.reverse()

for set_vg in set_vg_list:
	set_fld_list.reverse()
	Measure_IVsB(vsd_min=-4.04, vsd_max=4.04, vsd_step=0.02, vg_set=set_vg, fld_range=set_fld_list,ramp_rate=0.1, gain=1e-11)

zi_lockin.set('auxout2_offset',0)
zi_lockin.set('auxout3_offset',0)

print('Setting Field to zero')
Merc_Field.set('ACTN', 'RTOZ')
fld = Merc_Field.get('F')
while abs(fld) > 0.001:
	Merc_Field.set('ACTN', 'RTOZ')
	sleep(1)
	fld = Merc_Field.get('F')
print('Current field: %.4f T' % (fld))
sleep(5)