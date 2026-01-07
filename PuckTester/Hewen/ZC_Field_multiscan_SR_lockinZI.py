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

#create Data file

sr570.set('filter',3)
sr570.set('lowpassfreq',7)
zi_lockin.set('auxout2_outputselect',-1)
zi_lockin.set('auxout3_outputselect',-1)
zi_lockin.set('auxout2_limitlower',-5.0)
zi_lockin.set('auxout2_limitupper',5.0)
zi_lockin.set('auxout3_limitlower',-5.0)
zi_lockin.set('auxout3_limitupper',5.0)

def Measure_stability_FD(**kwargs):
	vsd_min = kwargs.get('vsd_min')
	vsd_max = kwargs.get('vsd_max')
	vsd_step = kwargs.get('vsd_step')
	vsd_range = kwargs.get('vsd_range')
	vg_min = kwargs.get('vg_min')
	vg_max = kwargs.get('vg_max')
	vg_step = kwargs.get('vg_step')
	vg_range = kwargs.get('vg_range')
	gain = kwargs.get('gain')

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
	if vsd_max/v_div>0.5 or vsd_min/v_div<-0.5:
		print('Vsd is TOO HIGH!!!!!')
		return 'Vsd is TOO HIGH!!!!!'
	if vg_max>5 or vg_min<-5:
		print('Vg is TOO HIGH!!!!!')
		return 'Vg is TOO HIGH!!!!!'

	sr570.set('gain',sr570_gainlist.index(gain))

	# Create data files
	data_stability = qt.Data(name='SD_Dev%s_%sT_Vs%sV%sV%s_Vg%sV%sV%s_gain%s' %(base,set_fld,vsd_min/v_div,vsd_max/v_div,vsd_step/v_div,vg_min,vg_max,vg_step,gain))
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
	data_stability.add_value('B (T)')
	data_stability.add_value('T (K)')

	zi_lockin.set('auxout3_offset',vg_min)
	print('setting gate voltage and wait_time for 20s to reduce transient')
	qt.msleep(20)
	for vsd in vsd_range:
		zi_lockin.set('auxout2_offset',vsd)
		qt.msleep(0.01)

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
			qt.msleep(0.02)			
			s=zi_lockin.poll(0.05)
			i=mean(s['auxin1'])*gain
			# Add data to the file
			data_stability.add_data_point(vsd/v_div,vg,i,fld,tK)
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

def Measure_IV_FD(**kwargs):
	vsd_min = kwargs.get('vsd_min')
	vsd_max = kwargs.get('vsd_max')
	vsd_step = kwargs.get('vsd_step')
	vsd_range = kwargs.get('vsd_range')
	vg_set = kwargs.get('vg_set',0)
	gain = kwargs.get('gain')
	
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
	
	sr570.set('gain',sr570_gainlist.index(gain))

	# Create data files
	data_IV = qt.Data(name='IV_Dev%s_%sT_Vs%sV%sV%s_Vg%sV_gain%s' %(base,set_fld,vsd_min/v_div,vsd_max/v_div,vsd_step/v_div,vg_set,gain))
	data_IV.create_file()

	# Create 2D plots
	ps = qt.Plot2D(data_IV, name='bias trace', coorddim=0, valdim=2, traceofs=0)
	# Create data objects

	# Add coordinates and values to the data objects
	data_IV.add_coordinate('Vsd (V)')
	data_IV.add_coordinate('Vg (V)')
	data_IV.add_value('Isd (A)')
	data_IV.add_value('B (T)')
	data_IV.add_value('T (K)')
	
	#zi_lockin.set('auxout3_offset',vg_set)
	#print('setting gate voltage and wait_time for 20s to reduce transient')
	#qt.msleep(20)
	
	#for vsd in vsd_range:
	#	zi_lockin.set('auxout2_offset',vsd)
	#	qt.msleep(0.01)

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

		# Wait 0.01 second
		qt.msleep(0.02)
		s=zi_lockin.poll(0.05)
		i=mean(s['auxin1'])*gain
		# Add data to the file
		data_IV.add_data_point(vsd,vg_set,i,fld,tK) # data_IV.add_data_point(vsd,gain*i*1e9)
	# Update the IV plot  
	ps.update()
	
	# Ramp all dacs to zero
	zi_lockin.set('auxout2_offset',0)
	#zi_lockin.set('auxout3_offset',0)
	# Inform wrapper that the measurement has ended
	qt.mend()
	# Close the data file
	data_IV.close_file()
	# Save the plot as a png
	ps.save_png()


ramp_rate = 0.1 # T/min
Merc_Field.set('RFST', ramp_rate)  # sets rate of field change to 0.1 T/min (default is ~0.3)
Merc_Field.set('ACTN', 'HOLD')  # enter HOLD mode from CLMP mode at zero current

set_fld_min=0
set_fld_max=3
set_fld_step=0.01
#set_fld_list = [round(fld,4) for set_fld in linspace(set_fld_min,set_fld_max,(set_fld_max-set_fld_min)/set_fld_step+1)]
set_fld_list =[0]

print('Field list',set_fld_list)


for set_fld in set_fld_list:
	Merc_Field.set('FSET', set_fld)  # set field set point to m
	print('Ramping to %.2f T' % set_fld)
	Merc_Field.set('ACTN', 'RTOS')  # tell magnet to ramp to set point at ramp rate RFST
	fld = Merc_Field.get('F')
	while abs(set_fld-fld) > 0.001:
		fld = Merc_Field.get('F')
		print('Current Field: %.3f T' % (fld))
		sleep(2)
	while abs(set_fld-fld) > 0.001:
		fld = Merc_Field.get('F')
		print('Current Field: %.3f T' % (fld))
		sleep(2)
	sleep(20)
	print('Wait for 30s...')

	tK = Merc_Temp.get('T')
	print('Temperature: %.2f K' %tK)
	
	print('Measuring: Dev%s at %.2f T' %(base, set_fld))
	Measure_stability_FD(vsd_min = -0.4, vsd_max = 0.4, vsd_step = 0.05, vg_min = -2, vg_max = 0, vg_step = 0.01, gain = 50e-12)
	#Measure_stability_FD(vsd_min = -0.3, vsd_max = 0.4, vsd_step = 0.001, vg_min = -2, vg_max = 0, vg_step = 0.001, gain = 50e-12)

print('Ramping to zero')
Merc_Field.set('ACTN', 'RTOZ')
fld = Merc_Field.get('F')
while abs(fld) > 0.001:
	fld = Merc_Field.get('F')
	print('Current field: %.2f T' % (fld))
	sleep(5)

wait_time = 60
qt.msleep(wait_time)

#Merc_Field.set('ACTN','RTOZ')

sr570.set('filter',5)