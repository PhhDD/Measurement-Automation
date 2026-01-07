# IV measurement before burning.
# use scipy (for fitting)
from scipy import stats
from time import time

# ---------- FILE NAME -----------
base = raw_input('Device No ')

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

gain = 5e-9 #unit A/V
sr570.set('gain',sr570_gainlist.index(gain))

# Define the range of IV sweeps (in V)
vsd_max = 0.4
vsd_min = -0.4
vsd_step = 0.005
vsd_range = [round(vsd,4) for vsd in linspace(vsd_min,vsd_max,round((vsd_max-vsd_min)/vsd_step+1))]


# vg=input('back gate voltage :')
# #vg=0
# adwin_daq.set('dac2',vg)

# Create data objects
data_IV = qt.Data(name='IV_Dev%s' % (base))

# Add coordinates and values to the data objects
data_IV.add_coordinate('Vsd (V)')
data_IV.add_value('Isd (A)')

# Create data files
data_IV.create_file()

# Create 2D plots
ps = qt.Plot2D(data_IV, name='bias trace', coorddim=0, valdim=1, traceofs=0)

while vsd_max>0.5 or vsd_min<-0.5:
	print('Vg is TOO HIGH!!!!!')
	sleep(5)

#Set FEMTO gain
#femto_dlpca_200.set('gain',FEMTOgain)
#femto_dlpca_200.set('coupling','DC')   

#linear fitting to get R values
def lin_fit(Vdata,Idata):
	slope, intercept, r_value, p_value, std_err = stats.linregress(Vdata,Idata)
	return 1/slope #return resistance


# Inform wrapper that a measurement has started
qt.mstart()

v_vals = [] #create empty arrays...needed for fitting!
i_vals = []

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

t1= time()

for vsd in vsd_range:
	# Set dac2 of the ADwin (source-drain)

	ni_daq.set('ao0',vsd)
	  
	i=ni_daq.get('ai0', samples = 5000, freq = 250000)*gain
	   
	# Wait 0.01 second
	qt.msleep(0.01)
	# Read channel adc1 of ADwin
	######i = adwin_daq.get('adc1')*gain
	#i=adwin_daq.do_get_adc(1)*gain
	
	# Add data to the file
	data_IV.add_data_point(vsd,i) # data_IV.add_data_point(vsd,gain*i*1e9)
	# Add values to array (for fitting)
	v_vals.append(vsd)
	i_vals.append(i)
	# Update the IV plot
	
t2 = time()
print('Time used: %d s' %(t2-t1))	

ps.update()
# make linear fit an plot Resistance
Rsd = lin_fit(v_vals,i_vals)
print Rsd

# Ramp all dacs to zero
ni_daq.set('ao0',0)

# Inform wrapper that the measurement has ended
qt.mend()

# Close the data file
data_IV.close_file()

# Save the plot as a png	
ps.save_png()

# flag = input('stop annealing? (1/0)\n')
# if flag:
	# adwin_daq.set('dac1',0)
	# adwin_daq.set('dac2',0)