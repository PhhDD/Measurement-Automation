# IV measurement before burning.
# use scipy (for fitting)
from scipy import stats
from time import time
import numpy as np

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

v_div=1
print('v_div= %s' % v_div)
# ---------- FILE NAME -----------
base = raw_input('Dev No ')

#Create Data File

# sr570.set('filter',4)
# sr570.set('lowpassfreq',6)
zi_lockin.set('auxout2_outputselect',-1)
zi_lockin.set('auxout3_outputselect',-1)
zi_lockin.set('auxout2_limitlower',-5.0)
zi_lockin.set('auxout2_limitupper',5.0)
zi_lockin.set('auxout3_limitlower',-5.0)
zi_lockin.set('auxout3_limitupper',5.0)

sr570.set('filter',3)
sr570.set('lowpassfreq',7)

def Measure_stability(**kwargs):
	vsd_min = kwargs.get('vsd_min')
	vsd_max = kwargs.get('vsd_max')
	vsd_step = kwargs.get('vsd_step')
	vsd_range = kwargs.get('vsd_range')
	vg_min = kwargs.get('vg_min')
	vg_max = kwargs.get('vg_max')
	vg_step = kwargs.get('vg_step')
	vg_range = kwargs.get('vg_range')
	reverse_vg = kwargs.get('reverse_vg',0)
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
	if vsd_max/v_div>0.5 or vsd_min/v_div<-0.5:
		print('Vsd is TOO HIGH!!!!!')
		return 'Vsd is TOO HIGH!!!!!'
	if vg_max>5 or vg_min<-5:
		print('Vg is TOO HIGH!!!!!')
		return 'Vg is TOO HIGH!!!!!'

	sr570.set('gain',sr570_gainlist.index(gain))

	# Create data files
	data_stability = qt.Data(name='SD_Dev%s_%sK_Vs%sV%sV%s_Vg%sV%sV%s_gain%s' %(base,set_temp,vsd_min/v_div,vsd_max/v_div,vsd_step/v_div,vg_min,vg_max,vg_step,gain))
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
		qt.msleep(0.1)
		zi_lockin.set('auxout2_offset',0.4*vsd_min)
		qt.msleep(0.1)
		zi_lockin.set('auxout2_offset',0.6*vsd_min)
		qt.msleep(0.1)
		zi_lockin.set('auxout2_offset',0.8*vsd_min)
		qt.msleep(0.1)
		zi_lockin.set('auxout2_offset',vsd_min)
		qt.msleep(0.5)

		tK=Merc_Temp.get('T')
		print('Temperature: %.2f K' %tK)
		for vsd in vsd_range:
			zi_lockin.set('auxout2_offset',vsd)
			qt.msleep(0.02)			
			s=zi_lockin.poll(0.05)
			i=mean(s['auxin1'])*gain
			# Add data to the file
			data_stability.add_data_point(vsd/v_div,vg,i,tK) 	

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

def Measure_IV(**kwargs):
	vsd_min = kwargs.get('vsd_min')
	vsd_max = kwargs.get('vsd_max')
	vsd_step = kwargs.get('vsd_step')
	vsd_range = kwargs.get('vsd_range')
	vg_set = kwargs.get('vg_set',0)
	gain = kwargs.get('gain',1e-9)

	if vsd_min is None:
		vsd_min = min(vsd_range)
	if vsd_max is None:
		vsd_max = max(vsd_range)
	if vsd_range is None:
		vsd_range = [round(vsd,4) for vsd in linspace(vsd_min,vsd_max,round((vsd_max-vsd_min)/vsd_step+1))]
	if vsd_max/v_div > 2 or vsd_min/v_div < -2:
		print('Vsd is TOO HIGH!!!!!')
		return 'Vsd is TOO HIGH!!!!!'
	if vg_set > 5 or vg_set < -5:
		print('Vg is TOO HIGH!!!!!')
		return 'Vg is TOO HIGH!!!!!'

	sr570.set('gain', sr570_gainlist.index(gain))

	#zi_lockin.set('auxout3_offset',vg_set)
	#print('setting gate voltage and wait for 30s to reduce transient')
	#qt.msleep(30)

	# Create data files
	data_IV = qt.Data(name = 'IVg_Dev_%s_%sK_Vs%sV%sV%s_Vg%sV_gain%s' % (base,set_temp,vsd_min,vsd_max,vsd_step,vg_set,gain))
	data_IV.create_file()
	
	# Add coordinates and values to the data objects
	data_IV.add_coordinate('Vsd (V)')
	data_IV.add_coordinate('Vg (V)')
	data_IV.add_value('Isd (A)')
	data_IV.add_value('T (K)')

	# Create 2D plots
	ps = qt.Plot2D(data_IV, name='gate trace', coorddim=0, valdim=2, traceofs=0)
	
	if vg_set != 0:
		zi_lockin.set('auxout3_offset',vg_set)
		print('setting gate voltage and wait_time for 10s to reduce transient')
		qt.msleep(20)
	else:
		print('gate voltage is applied, commence measurement')

	for vsd in vsd_range:
		zi_lockin.set('auxout2_offset',vsd)
		qt.msleep(0.01)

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

	tK=Merc_Temp.get('T')
	print('Temperature: %.2f K' %tK)
	for vsd in vsd_range:
		zi_lockin.set('auxout2_offset',vsd)

		# Wait 0.01 second
		qt.msleep(0.02)
		s=zi_lockin.poll(0.05)
		i=mean(s['auxin1'])*gain
		# Add data to the file
		data_IV.add_data_point(vsd/v_div,vg_set,i,tK) # data_IV.add_data_point(vsd,gain*i*1e9)

	# Update the IV plot
	ps.update()

	# Ramp all dacs to zero
	zi_lockin.set('auxout2_offset',0)
	zi_lockin.set('auxout3_offset',0)
	# Inform wrapper that the measurement has ended
	qt.mend()
	# Close the data file
	data_IV.close_file()
	# Save the plot as a png
	ps.save_png()

def Measure_IVg_cycle(**kwargs):
	vsd_set = kwargs.get('vsd_set')
	vg_min = kwargs.get('vg_min')
	vg_max = kwargs.get('vg_max')
	vg_step = kwargs.get('vg_step')
	vg_range = kwargs.get('vg_range')
	gain = kwargs.get('gain',1e-9)
	n_cycle = kwargs.get('n_cycle',1)

	if vsd_set/v_div>0.5 or vsd_set/v_div<-0.5:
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

	sr570.set('gain',sr570_gainlist.index(gain))

	# Create data files
	data_IVg = qt.Data(name='IVg_Dev%s_%sK_Vs%sV_Vg%sV%sV%s_gain%s' %(base,set_temp,vsd_set/v_div,vg_min,vg_max,vg_step,gain))
	data_IVg.create_file()

	# Create 2D plots
	ps = qt.Plot2D(data_IVg, name='gate trace', coorddim=1, valdim=2, traceofs=0)
	# Create data objects

	# Add coordinates and values to the data objects
	data_IVg.add_value('Vsd (V)')
	data_IVg.add_coordinate('Vg (V)')
	data_IVg.add_value('Isd (A)')
	data_IVg.add_value('T (K)')

	print('number of cycles: %d' % n_cycle)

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
		qt.msleep(0.01)
	t2 = time()
	print('Time used: %d s' %(t2-t1))
	
	vg_range.reverse()
	print('cycle 0, negative scan')
	t1= time()
	for vg in vg_range:
		zi_lockin.set('auxout3_offset',vg)
		qt.msleep(0.01)
	t2 = time()
	print('Time used: %d s' %(t2-t1))
	vg_range.reverse()

	tK=Merc_Temp.get('T')
	print('Temperature: %.2f K' %tK)
	print('measuring...')
	for n in n_cycle_range:
		n_cycle=n_cycle+1
		print('cycle: %d, positive scan' % n)
		t1= time()
		for vg in vg_range:
			zi_lockin.set('auxout3_offset',vg)

			# Wait 0.01 second
			qt.msleep(0.02)
			s=zi_lockin.poll(0.05)
			i=mean(s['auxin1'])*gain

			# Add data to the file
			data_IVg.add_data_point(vsd_set/v_div,vg,i,tK)
			# Update the IV plot
			ps.update()
		data_IVg.new_block()
		qt.msleep(0.05)
		t2 = time()
		print('Time used: %d s' %(t2-t1))
		
		vg_range.reverse()
		print('cycle: %d, negative scan' % n)
		t1= time()
		for vg in vg_range:
			zi_lockin.set('auxout3_offset',vg)

			# Wait 0.01 second
			qt.msleep(0.02)
			s=zi_lockin.poll(0.05)
			i=mean(s['auxin1'])*gain
			# Add data to the file
			data_IVg.add_data_point(vsd_set/v_div,vg,i,tK)

		# Update the IV plot
		ps.update()
		data_IVg.new_block()
		qt.msleep(0.05)
		t2 = time()
		print('Time used: %d s' %(t2-t1))
		vg_range.reverse()

	# Ramp all dacs to zero
	zi_lockin.set('auxout2_offset',0)
	zi_lockin.set('auxout3_offset',0)
	# Inform wrapper that the measurement has ended
	qt.mend()
	# Close the data file
	data_IVg.close_file()
	# Save the plot as a png
	ps.save_png()

Merc_Temp.set('Tloop',True)
# set_temp_min=5
# set_temp_max=50
# set_temp_step=5

# set_temp_list = [round(set_temp,4) for set_temp in linspace(set_temp_min,set_temp_max,round((set_temp_max-set_temp_min)/set_temp_step+1))]

# print('Temperature list',set_temp_list)

# for set_temp in set_temp_list:
	# Merc_Temp.set('Tsetpoint',set_temp)
	# temp = -1
	# while abs(temp-set_temp) > 0.05:
		# temp = Merc_Temp.get('T')
		# print('Current temperature: %.2f K' % (temp))
		# sleep(5)
	# sleep(10)
	# while abs(temp-set_temp) > 0.05:
		# temp = Merc_Temp.get('T')
		# print('Current temperature: %.2f K' % (temp))
		# sleep(5)
	# print('Waiting for 10 mins...')
	# sleep(600)

	# print('Measuring: Dev%s at %.2f K' % (base,set_temp))
	# Measure_IVg_cycle(vsd_set=0.01, vg_min=-2,vg_max=2,vg_step=0.005, gain=5e-10, n_cycle=10)
	# Measure_IVg_cycle(vsd_set=0.02, vg_min=-2,vg_max=2,vg_step=0.005, gain=1e-9, n_cycle=10)
	# Measure_IVg_cycle(vsd_set=0.05, vg_min=-2,vg_max=2,vg_step=0.005, gain=2e-9, n_cycle=10)
	# #Measure_IVg_cycle(vsd_set=0.1, vg_min=-2,vg_max=2,vg_step=0.005, gain=5e-9, n_cycle=7)
	# #Measure_stability(vsd_min=-0.104, vsd_max=0.104, vsd_step=0.002, vg_min=-4, vg_max=4,vg_step=0.005, gain=5e-9)

#set_temp=70
#Measure_stability(vsd_min=-4.08, vsd_max=4.08, vsd_step=0.02, vg_min=-3, vg_max=-1.5,vg_step=0.002, gain=2e-11)

# set_temp_min=50
# set_temp_max=75
# set_temp_step=5
# set_temp_list = [round(set_temp,4) for set_temp in linspace(set_temp_min,set_temp_max,round((set_temp_max-set_temp_min)/set_temp_step+1))]

set_temp_list = [5,10,15,20,25,30,35,40,50,60, 70, 80, 90, 100]
#set_temp_list.reverse()
for set_temp in set_temp_list:
	Merc_Temp.set('Tsetpoint', set_temp)
	temp = -1
	while abs(temp-set_temp) > 0.05:
		temp = Merc_Temp.get('T')
		print('Current temperature: %.2f K' % (temp))
		sleep(10)
	print('Waiting for 3 mins...')
	sleep(180)
	print('Measuring: Dev %s at %.2f K' % (base, set_temp))
	Measure_IV(vsd_min=-2, vsd_max=2, vsd_step=0.02, gain=1e-9)
	#Measure_stability(vsd_min=-0.104, vsd_max=0.104, vsd_step=0.002, vg_min=-4, vg_max=3,vg_step=0.005, gain=1e-11)

#Merc_Temp.set('Tsetpoint',0)

#set_temp=0
#sleep(600)
#Measure_stability(vsd_min=-4.08, vsd_max=4.08, vsd_step=0.02, vg_min=-3, vg_max=-1.5,vg_step=0.002, gain=2e-11)

# temp = -1
# while abs(temp-3) > 0.05:
	# temp = Merc_Temp.get('T')
	# print('Current temperature: %.2f K' % (temp))
	# sleep(5)
# sleep(120)
# temp = Merc_Temp.get('T')

Merc_Temp.set('Tsetpoint', 0)
set_temp = Merc_Temp.get('T')
while set_temp < 293.15:
	mea_temp1 = Merc_Temp.get('T')
	Measure_IV(vsd_min = -2, vsd_max = 2, vsd_step = 0.02, gain = 1e-9)
	mea_temp2 = Merc_Temp.get('T')
	set_temp = (mea_temp1 + mea_temp2) / 2
sr570.set('filter',5)