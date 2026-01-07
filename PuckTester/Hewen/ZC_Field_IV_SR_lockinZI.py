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

# sr570.set('filter',4)
# sr570.set('lowpassfreq',7)
zi_lockin.set('auxout2_outputselect',-1)
zi_lockin.set('auxout3_outputselect',-1)
zi_lockin.set('auxout2_limitlower',-5.0)
zi_lockin.set('auxout2_limitupper',5.0)
zi_lockin.set('auxout3_limitlower',-5.0)
zi_lockin.set('auxout3_limitupper',5.0)

sr570.set('filter',3)
sr570.set('lowpassfreq',7)

def Measure_IV(**kwargs):
	vsd_min = kwargs.get('vsd_min')
	vsd_max = kwargs.get('vsd_max')
	vsd_step = kwargs.get('vsd_step')
	vsd_range = kwargs.get('vsd_range')
	gain = kwargs.get('gain')
	vg_set = kwargs.get('vg_set')
	set_fld = kwargs.get('set_fld')
	vsd_range = [round(vsd,6) for vsd in linspace(vsd_min,vsd_max,round((vsd_max-vsd_min)/vsd_step+1))]
	if vsd_max/v_div>0.025 or vsd_min/v_div<-0.025:
		print('Vsd is TOO HIGH!!!!!')
		return 'Vsd is TOO HIGH!!!!!'
	if vg_set>5 or vg_set<-5:
		print('Vg is TOO HIGH!!!!!')
		return 'Vg is TOO HIGH!!!!!'

	t1 = time()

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
		data_IV.add_data_point(vsd/v_div,vg_set,i,fld,tK) # data_IV.add_data_point(vsd,gain*i*1e9)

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
	
	# Update the IV plot  
	ps.update()
	
	# Ramp all dacs to zero
	zi_lockin.set('auxout2_offset',0)
	
	t2 = time()
	print('Time used: %d s' %(t2-t1))
	
	# Inform wrapper that the measurement has ended
	qt.mend()
	# Close the data file
	data_IV.close_file()
	# Save the plot as a png
	ps.save_png()

def Measure_FD_IV(**kwargs):
	FD_vsd_min = kwargs.get('vsd_min')
	FD_vsd_max = kwargs.get('vsd_max')
	FD_vsd_step = kwargs.get('vsd_step')
	FD_gain = kwargs.get('gain')
	FD_vg_set = kwargs.get('vg_set')
	FD_set_fld_list = kwargs.get('FD_set_fld_list')
	FD_vsd_range = [round(FD_vsd,6) for FD_vsd in linspace(FD_vsd_min,FD_vsd_max,round((FD_vsd_max-FD_vsd_min)/FD_vsd_step+1))]
	if FD_vsd_max/v_div>0.5 or FD_vsd_min/v_div<-0.5:
		print('FD_Vsd is TOO HIGH!!!!!')
		return 'FD_Vsd is TOO HIGH!!!!!'
	if FD_vg_set>5 or FD_vg_set<-5:
		print('FD_Vg is TOO HIGH!!!!!')
		return 'FD_Vg is TOO HIGH!!!!!'
	
	sr570.set('gain',sr570_gainlist.index(FD_gain))
	
	zi_lockin.set('auxout3_offset',FD_vg_set)
	print('setting gate voltage and wait for 20s to reduce transient')
	qt.msleep(20)
	
	zi_lockin.set('auxout2_offset',0.2*FD_vsd_min)
	qt.msleep(0.1)
	zi_lockin.set('auxout2_offset',0.4*FD_vsd_min)
	qt.msleep(0.1)
	zi_lockin.set('auxout2_offset',0.6*FD_vsd_min)
	qt.msleep(0.1)
	zi_lockin.set('auxout2_offset',0.8*FD_vsd_min)
	qt.msleep(0.1)
	zi_lockin.set('auxout2_offset',FD_vsd_min)
	qt.msleep(0.5)
	for FD_vsd in FD_vsd_range:
		zi_lockin.set('auxout2_offset',FD_vsd)
		qt.msleep(0.01)
	qt.msleep(0.1)
	
	for FD_set_fld in FD_set_fld_list:
		Merc_Field.set('FSET', FD_set_fld)  # set field set point to m
		print('Ramping to %.2f T' % FD_set_fld)
		Merc_Field.set('ACTN', 'RTOS')  # tell magnet to ramp to set point at ramp rate RFST
		fld = Merc_Field.get('F')
		while abs(FD_set_fld-fld) > 0.001:
			fld = Merc_Field.get('F')
			print('Current Field: %.3f T' % (fld))
			sleep(2)
		while abs(FD_set_fld-fld) > 0.001:
			fld = Merc_Field.get('F')
			print('Current Field: %.3f T' % (fld))
			sleep(2)
		sleep(5)
		print('Wait for 5s...')
		
		tK = Merc_Temp.get('T')
		print('Temperature: %.2f K' %tK)
		
		zi_lockin.set('auxout2_offset',0.2*FD_vsd_min)
		qt.msleep(0.1)
		zi_lockin.set('auxout2_offset',0.4*FD_vsd_min)
		qt.msleep(0.1)
		zi_lockin.set('auxout2_offset',0.6*FD_vsd_min)
		qt.msleep(0.1)
		zi_lockin.set('auxout2_offset',0.8*FD_vsd_min)
		qt.msleep(0.1)
		zi_lockin.set('auxout2_offset',FD_vsd_min)
		qt.msleep(0.5)
		for FD_vsd in FD_vsd_range:
			zi_lockin.set('auxout2_offset',FD_vsd)
			qt.msleep(0.01)
		qt.msleep(0.1)
		
		Measure_IV(vsd_min=FD_vsd_min, vsd_max=FD_vsd_max, vsd_step=FD_vsd_step, gain=FD_gain, vg_set=FD_vg_set, set_fld=FD_set_fld)


print('***************************************************************')

set_fld_min=0
set_fld_max=3
set_fld_step=0.01
set_fld_list = [round(set_fld,4) for set_fld in linspace(set_fld_min,set_fld_max,round((set_fld_max-set_fld_min)/set_fld_step+1))]

ramp_rate = 0.1 # T/min
Merc_Field.set('RFST', ramp_rate)  # sets rate of field change to 0.1 T/min (default is ~0.3)
Merc_Field.set('ACTN', 'HOLD')  # enter HOLD mode from CLMP mode at zero current

# set_vg_min=-2
# set_vg_max=2
# set_vg_step=0.1
# vg_list = [round(vg,2) for vg in linspace(set_vg_min,set_vg_max,round((set_vg_max-set_vg_min)/set_vg_step+1))]
# vg_list.reverse()
# print('Vg list',vg_list)

# set_fld_list.reverse()
# for vg in vg_list:
	# print('Vg =',vg)
	# set_fld_list.reverse()
	# print('Field list',set_fld_list)
	# Measure_FD_IV(vsd_min = -1.1, vsd_max = 1.0, vsd_step = 0.005, gain = 1e-9, vg_set=vg, FD_set_fld_list=set_fld_list)



Measure_FD_IV(vsd_min = -1.11, vsd_max = 1.0, vsd_step = 0.005, gain = 0.5e-9, vg_set=-1.35, FD_set_fld_list=set_fld_list)

set_fld_list.reverse()
Measure_FD_IV(vsd_min = -1.11, vsd_max = 1.0, vsd_step = 0.005, gain = 0.5e-9, vg_set=-1.3, FD_set_fld_list=set_fld_list)



zi_lockin.set('auxout2_offset',0)
zi_lockin.set('auxout3_offset',0)

Merc_Field.set('ACTN','RTOZ')

sr570.set('filter',5)