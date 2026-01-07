# IV measurement before burning.
# use scipy (for fitting)
from scipy import stats
from time import time
import numpy as np

ni_daq = qt.instruments.create('ni_daq', 'NI_DAQ', id= 'Dev2')
zi_lockin = qt.instruments.create('zi_lockin','ZI_Lockin',device_id='dev6064')

v_div=1

print('v_div= %s' % v_div)
# ---------- FILE NAME -----------
base = raw_input('Dev No ')

#create Data file

def Measure_IV(**kwargs):
	vsd_min = kwargs.get('vsd_min')
	vsd_max = kwargs.get('vsd_max')
	vsd_step = kwargs.get('vsd_step')
	vsd_range = kwargs.get('vsd_range')
	vg_set = kwargs.get('vg_set',0)
	sigout_amp = kwargs.get('sigout_amp')
	osc_freq = kwargs.get('osc_freq')
	flt_order = kwargs.get('flt_order')
	flt_tc = kwargs.get('flt_tc')
	currin_range = kwargs.get('currin_range')
	currin_scaling = kwargs.get('currin_scaling')

	if vsd_min is None:
		vsd_min=min(vsd_range)
	if vsd_max is None:
		vsd_max=max(vsd_range)
	if vsd_range is None:
		vsd_range = [round(vsd,4) for vsd in linspace(vsd_min,vsd_max,round((vsd_max-vsd_min)/vsd_step+1))]
	if vsd_max/v_div>0.5 or vsd_min/v_div<-0.5:
		print('Vsd is TOO HIGH!!!!!')
		return 'Vsd is TOO HIGH!!!!!'
	if vg_set>5 or vg_set<-5:
		print('Vg is TOO HIGH!!!!!')
		return 'Vg is TOO HIGH!!!!!'
	if sigout_amp/v_div>0.01 or sigout_amp/v_div<-0.01:
		print('sigout_amp is TOO HIGH!!!!!')
		return 'sigout_amp is TOO HIGH!!!!!'
		
	zi_lockin.set('sigout_amplitude',sigout_amp)
	zi_lockin.set('osc_frequency',osc_freq)
	zi_lockin.set('demods_order',flt_order)
	zi_lockin.set('demods_timeconstant',flt_tc)
	zi_lockin.set('currin_range',currin_range)
	zi_lockin.set('currin_scaling',currin_scaling)

	# Create data files
	data_IV = qt.Data(name='G_IV_Dev%s_Vs%sV%sV%s_Vg%sV_amp%s_gain%s' %(base,vsd_min/v_div,vsd_max/v_div,vsd_step/v_div,vg_set,sigout_amp/v_div,currin_range))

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
	
	qt.mstart()
	
	if vg_set!=0:
		ni_daq.set('ao1',vg_set)
		print('setting gate voltage and wait for 20s to reduce transient')
		qt.msleep(20)

	t1= time()
	ni_daq.set('ao0',0.2*vsd_min)
	qt.msleep(0.1)
	ni_daq.set('ao0',0.4*vsd_min)
	qt.msleep(0.1)
	ni_daq.set('ao0',0.6*vsd_min)
	qt.msleep(0.1)
	ni_daq.set('ao0',0.8*vsd_min)
	qt.msleep(0.1)
	ni_daq.set('ao0',vsd_min)
	qt.msleep(0.5)
	
	for vsd in vsd_range:
		ni_daq.set('ao0',vsd)
		qt.msleep(flt_tc*10)		
		s=zi_lockin.poll(0.1)
		gx=(mean(s['x'])/currin_scaling)/(sigout_amp/v_div/sqrt(2))
		gy=(mean(s['y'])/currin_scaling)/(sigout_amp/v_div/sqrt(2))
		gr=sqrt(gx**2+gy**2)*np.sign(gx)
		# Add data to the file
		data_IV.add_data_point(vsd/v_div,vg_set,gx,gy,gr)
	ps_gx.update()
	ps_gy.update()
	ps_gr.update()
	t2 = time()
	print('Time used: %d s' %(t2-t1))
	# Ramp all dacs to zero
	ni_daq.set('ao0',0)
	ni_daq.set('ao1',0)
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
Measure_IV(vsd_min=-0.02,vsd_max=0.02,vsd_step=0.001,vg_set=0, sigout_amp=0.001,osc_freq=72.9,flt_order=4,flt_tc=0.1, currin_range=100e-9,currin_scaling=1)
