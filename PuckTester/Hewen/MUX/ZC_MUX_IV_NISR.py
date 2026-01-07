# IV measurement before burning.
# use scipy (for fitting)
from scipy import stats

# ---------- FILE NAME -----------
base = raw_input('MUX No ')


stahl = qt.instruments.create('stahl','Stahl_DAC',address='COM15')
ni_daq = qt.instruments.create('ni_daq', 'NI_DAQ', id= 'Dev2')
sr570 = qt.instruments.create('sr570', 'SR570', address ='com1')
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
sr570_filterlist = ['6dB_highpass', '12dB_highpass', '6dB_bandpass', '6dB_lowpass', '12dB_lowpass', 'none']
Vp=-800 #in mV
Va=400 #in mV

def Address_Dev(Dev_No, Vp, Va):

	Dev_No_inv=32-Dev_No
	#1L/1R
	if ((Dev_No_inv & 16) == 16): 
		stahl.set('dac1', Vp)
		stahl.set('dac9', Va)
	else:
		stahl.set('dac1', Va)
		stahl.set('dac9', Vp)
	#2L/2R	
	if ((Dev_No_inv & 8) == 8): 
		stahl.set('dac2', Vp)
		stahl.set('dac10', Va)
	else:
		stahl.set('dac2', Va)
		stahl.set('dac10', Vp)
	#3L/3R	
	if ((Dev_No_inv & 4) == 4): 
		stahl.set('dac3', Vp)
		stahl.set('dac11', Va)
	else:
		stahl.set('dac3', Va)
		stahl.set('dac11', Vp)	
	#4L/4R
	if ((Dev_No_inv & 2) == 2): 
		stahl.set('dac4', Vp)
		stahl.set('dac12', Va)
	else:
		stahl.set('dac4', Va)
		stahl.set('dac12', Vp)	
		
	#5L/5R
	if ((Dev_No_inv & 1) == 1): 
		stahl.set('dac5', Vp)
		stahl.set('dac13', Va)
	else:
		stahl.set('dac5', Va)
		stahl.set('dac13', Vp)

#linear fitting to get R values
def lin_fit(Vdata,Idata):
	slope, intercept, r_value, p_value, std_err = stats.linregress(Vdata,Idata)
	return 1/slope #return resistance

# Inform wrapper that a measurement has started
qt.mstart()

def Measure_IV(vsd_max,vsd_min,vsd_step,Dev_No):
	
	if vsd_min is None:
		vsd_min=min(vsd_range)
	if vsd_max is None:
		vsd_max=max(vsd_range)
	if vsd_max>0.5 or vsd_min<-0.5:
		print('Vsd is TOO HIGH!!!!!')
		return 'Vsd is TOO HIGH!!!!!'

	v_vals = [] #create empty arrays...needed for fitting!
	i_vals = []	

	# Create data files
	data_IV = qt.Data(name='IV_NISR_%s_Dev%s' %(base,Dev_No))
	data_IV.create_file()
	

	# Create 2D plots
	ps = qt.Plot2D(data_IV, name='bias trace', coorddim=0, valdim=1, traceofs=0)
	# Create data objects
	

	# Add coordinates and values to the data objects
	data_IV.add_coordinate('Vsd (V)')
	data_IV.add_value('Isd (A)')

	vsd_range = [round(vsd,4) for vsd in linspace(vsd_min,vsd_max,round((vsd_max-vsd_min)/vsd_step+1))]
	ni_daq.set('ao0',0.2*vsd_min)
	qt.msleep(0.1)
	ni_daq.set('ao0',0.4*vsd_min)
	qt.msleep(0.1)
	ni_daq.set('ao0',0.6*vsd_min)
	qt.msleep(0.1)
	ni_daq.set('ao0',0.8*vsd_min)
	qt.msleep(0.1)
	ni_daq.set('ao0',vsd_min)
	qt.msleep(0.1)


	
	for vsd in vsd_range:   
	
		ni_daq.set('ao0',vsd)
	  
		i=ni_daq.get('ai0', samples = 10000, freq = 250000)*gain
	   
		# Wait 0.01 second
		qt.msleep(0.01)

		# Add data to the file
		data_IV.add_data_point(vsd,i) # data_IV.add_data_point(vsd,gain*i*1e9)
		# Add values to array (for fitting)
		v_vals.append(vsd)
		i_vals.append(i)
		# Update the IV plot  
		ps.update()
	# make linear fit an plot Resistance
	Rsd = lin_fit(v_vals,i_vals)
	print 'Dev%s = %s \n' % (Dev_No, Rsd)
	
	# Ramp all dacs to zero
	ni_daq.set('ao0',0)
	# Inform wrapper that the measurement has ended
	qt.mend()
	# Close the data file
	data_IV.close_file()
	# Save the plot as a png
	ps.save_png()


# Define the range of IV sweeps (in V)
vsd_max = 0.05
vsd_min = -0.05
vsd_step = 0.002

gain = 2e-9  #unit A/V
sr570.set('gain',sr570_gainlist.index(gain))

Dev_No_Range=[11]#Dev_No_Range=[i+1 for i in range(32)]
for Dev_No in Dev_No_Range:
	print('***************************************************************')
	print('Measuring: Dev%s' %(Dev_No) )
	Address_Dev (Dev_No, Vp, Va)
	Measure_IV (vsd_max,vsd_min,vsd_step,Dev_No)

#stahl.set_dacs_zero()