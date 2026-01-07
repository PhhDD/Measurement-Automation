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

def Measure_stability(**kwargs):
	vsd_min = kwargs.get('vsd_min')
	vsd_max = kwargs.get('vsd_max')
	vsd_step = kwargs.get('vsd_step')
	vsd_range = kwargs.get('vsd_range')
	vg_min = kwargs.get('vg_min')
	vg_max = kwargs.get('vg_max')
	vg_step = kwargs.get('vg_step')
	vg_range = kwargs.get('vg_range')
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
	if sigout_amp/v_div>0.01 or sigout_amp/v_div<-0.01:
		print('sigout_amp is TOO HIGH!!!!!')
		return 'sigout_amp is TOO HIGH!!!!!'

	zi_lockin.set('sigout_amplitude',sigout_amp)
	zi_lockin.set('osc_frequency',osc_freq)
	zi_lockin.set('demods_order',flt_order)
	zi_lockin.set('demods_timeconstant',flt_tc)
	zi_lockin.set('curin_range',currin_range)
	zi_lockin.set('currin_scaling',currin_scaling)
	
	# Create data files
	data_stability = qt.Data(name='G_SD_Dev%s_Vs%sV%sV%s_Vg%sV%sV%s_amp%s_gain%s' %(base,vsd_min/v_div,vsd_max/v_div,vsd_step/v_div,vg_min,vg_max,sigout_amp/v_div,vg_step,currin_range))

	# Create data objects
	
	# Add coordinates and values to the data objects
	data_stability.add_coordinate('Vsd (V)')
	data_stability.add_coordinate('Vg (V)')
	data_stability.add_value('Gx (S)')
	data_stability.add_value('Gy (S)')
	data_stability.add_value('Gr (S)')
	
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
	
	ni_daq.set('ao1',vg_min)
	print('setting gate voltage and wait for 20s to reduce transient')
	qt.msleep(20)
	print('scanning a blank curve')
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
		qt.msleep(0.1)
	ni_daq.set('ao0',0.8*vsd_max)
	qt.msleep(0.1)
	ni_daq.set('ao0',0.6*vsd_max)
	qt.msleep(0.1)
	ni_daq.set('ao0',0.4*vsd_max)
	qt.msleep(0.1)
	ni_daq.set('ao0',0.2*vsd_max)
	qt.msleep(0.1)
	ni_daq.set('ao0',0)
	qt.msleep(0.1)

	for vg in vg_range:
		t1= time()
		print('vg =' + str(vg) + 'V')
		ni_daq.set('ao1',vg)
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
			s=zi_lockin.poll(0.1)
			gx=(mean(s['x'])/currin_scaling)/(sigout_amp/v_div/sqrt(2))
			gy=(mean(s['y'])/currin_scaling)/(sigout_amp/v_div/sqrt(2))
			gr=sqrt(gx**2+gy**2)*np.sign(gx)
			# Add data to the file
			data_IV.add_data_point(vsd/v_div,vg_set,gx,gy,gr)		
		ni_daq.set('ao0',0.8*vsd_max)
		qt.msleep(0.1)
		ni_daq.set('ao0',0.6*vsd_max)
		qt.msleep(0.1)
		ni_daq.set('ao0',0.4*vsd_max)
		qt.msleep(0.1)
		ni_daq.set('ao0',0.2*vsd_max)
		qt.msleep(0.1)
		ni_daq.set('ao0',0)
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
	ni_daq.set('ao0',0)
	#ni_daq.set('ao1',0)
	zi_lockin.set('sigout_amplitude',0)	
	sr570.set('filter',5)
	sr570.set('mode',0)

	# Inform wrapper that the measurement has ended
	qt.mend()
	# Close the data file
	data_stability.close_file()
	# Save the plot as a png
	p_stab_gx.save_png()
	p_stab_gy.save_png()
	p_stab_gr.save_png()

print('***************************************************************')

print('Measuring: Dev%s' %(base) )
Measure_stability(vsd_min=-0.102,vsd_max=0.102,vsd_step=0.001,vg_min=0,vg_max=0,vg_step=0.002, sigout_amp=0.001,osc_freq=72.9,flt_order=4,flt_tc=0.1, currin_range=10e-9,currin_scaling=1)
