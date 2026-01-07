# IV measurement before burning.
# use scipy (for fitting)
# fixed vsd and sweeping backgate 
# Isd vs Vg
from scipy import stats

# ---------- FILE NAME -----------
stahl = qt.instruments.create('stahl','Stahl_DAC',address='COM6')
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
#Define the gain in A/V

addr_gate_level = 1
vsd=-0.4
ni_daq.set('ao0',vsd)

gain = 1e-6

# Create data objects
data_IV = qt.Data(name='XB_MUX_pinch_off_IV_%s_vsd=%s_%s' % (gain,vsd,base))

# Add coordinates and values to the data objects
data_IV.add_coordinate('Vg (V)')
data_IV.add_value('Isd (A)')


# Create data files
data_IV.create_file()

# Create 2D plots
ps = qt.Plot2D(data_IV, name='gate trace', coorddim=0, valdim=1, traceofs=0)

# Call the drivers for the ADwin and femto.



# Define the range of IV sweeps (in mV)
vg_max = -500
vg_min = 0
vg_step = -20
vg_range = linspace(vg_min,vg_max,(vg_max-vg_min)/vg_step+1)


#Set gain
sr570.set('gain',sr570_gainlist.index(gain))  

#linear fitting to get R values
# def lin_fit(Vdata,Idata):
	# slope, intercept, r_value, p_value, std_err = stats.linregress(Vdata,Idata)
	# return 1/slope #return resistance


# Inform wrapper that a measurement has started
qt.mstart()

v_vals = [] #create empty arrays...needed for fitting!
i_vals = []


for channel in range(1,6):
	stahl.set('dac%d' %channel, 0)
for channel in range(9,14):
	stahl.set('dac%d' %channel, 0)	



for vg in vg_range:
	# Set dac2 of the ADwin (source-drain)
	stahl.set('dac%d' %addr_gate_level,vg)
	stahl.set('dac%d' %(addr_gate_level+8),vg)
	
	
	i=ni_daq.get('ai0')*gain
	qt.msleep(0.01)


	
	# Read channel adc1 of ADwin
	######i = ni_daq.get('ai0')*gain
	#i=ni_daq.do_get_adc(1)*gain
	
	# Add data to the file
	data_IV.add_data_point(vg,i) # data_IV.add_data_point(vsd,gain*i*1e9)
	# Add values to array (for fitting)
	v_vals.append(vg)
	i_vals.append(i)
	# Update the IV plot	
	
	ps.update()
# make linear fit an plot Resistance

stahl.set('dac%d' %addr_gate_level,0)
stahl.set('dac%d' %(addr_gate_level+8),0)



# Ramp all dacs to zero
ni_daq.set('ao0',0)

# Inform wrapper that the measurement has ended
qt.mend()

# Close the data file
data_IV.close_file()

# Save the plot as a png	
ps.save_png()