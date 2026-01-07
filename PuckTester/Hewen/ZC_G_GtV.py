# ---------- FILE NAME -----------

base = raw_input('Dev No ')

v_div=1

def Measure_Gt(**kwargs):
	vsd_set = kwargs.get('vsd_set')
	vg_set = kwargs.get('vg_set')
	gain = kwargs.get('gain')
	sigout_amp = kwargs.get('sigout_amp')
	flt_tc = kwargs.get('flt_tc')
	sig_scaling = kwargs.get('sig_scaling')
	
	data_Gt = qt.Data(name='Gt_Dev%s_Vs%sV_Vg%sV' %(base,vsd_set/v_div,vg_set))
	
	data_Gt.add_coordinate('time (s)')
	data_Gt.add_value('Gx')
	data_Gt.add_value('Gy')
	data_Gt.add_value('Gr')
	
	data_Gt.create_file()
	
	gx_trace = qt.Plot2D(data_Gt, name='Gx trace', coorddim=0, valdim=1, traceofs=0)
	gy_trace = qt.Plot2D(data_Gt, name='Gy trace', coorddim=0, valdim=2, traceofs=0)
	gr_trace = qt.Plot2D(data_Gt, name='Gr trace', coorddim=0, valdim=3, traceofs=0)
	
	ni_daq.set('ao0',vsd_set)
	print('vs =' + str(vsd_set/v_div) + 'V')
	qt.msleep(flt_tc*5)

	s=zi_lockin.poll(0.05)
	gx=(s['x']*gain/sig_scaling)/(sigout_amp/v_div/sqrt(2))
	gy=(s['y']*gain/sig_scaling)/(sigout_amp/v_div/sqrt(2))
	gr=[sqrt(gx[i]**2+gy[i]**2)*np.sign(gx[i]) for i in range(len(gx))]
	
	demods_rate=zi_lockin.get('demods_rate')
	t=(s['timestamp']-s['timestamp'][0])/60e6
	

	data_Gt.add_data_point(t,gx,gy,gr)
	
	gx_trace.update()
	gy_trace.update()
	gr_trace.update()
	
	qt.mend()
	data_Gt.close_file()

	gx_trace.save_png()
	gy_trace.save_png()
	gr_trace.save_png()

	
def Measure_Gt_V(**kwargs):
	vsd_min = kwargs.get('vsd_min')
	vsd_max = kwargs.get('vsd_max')
	vsd_step = kwargs.get('vsd_step')
	vsd_range = kwargs.get('vsd_range')
	vg_set = kwargs.get('vg_set',0)
	gain = kwargs.get('gain')
	sigout_amp = kwargs.get('sigout_amp')
	flt_tc = kwargs.get('flt_tc')
	sig_scaling = kwargs.get('sig_scaling')

	if vsd_min is None:
		vsd_min=min(vsd_range)
	if vsd_max is None:
		vsd_max=max(vsd_range)
	if vsd_range is None:
		vsd_range = [round(vsd,4) for vsd in linspace(vsd_min,vsd_max,round((vsd_max-vsd_min)/vsd_step+1))]
	if vsd_max/v_div>0.4 or vsd_min/v_div<-0.4:
		print('Vsd is TOO HIGH!!!!!')
		return 'Vsd is TOO HIGH!!!!!'
	if vg_set>5 or vg_set<-5:
		print('Vg is TOO HIGH!!!!!')
		return 'Vg is TOO HIGH!!!!!'
	if sigout_amp/v_div>0.01 or sigout_amp/v_div<-0.01:
		print('sigout_amp is TOO HIGH!!!!!')
		return 'sigout_amp is TOO HIGH!!!!!'

	# if vg_set!=0:
		# ni_daq.set('ao1',vg_set)
		# print('setting gate voltage and wait for 20s to reduce transient')
		# qt.msleep(5)
	ni_daq.set('ao0',vsd_min)
	qt.msleep(5)

	for vsd in vsd_range:
		Measure_Gt(vsd_set=vsd,vg_set=vg_set,gain=gain,sigout_amp=sigout_amp,flt_tc=flt_tc,sig_scaling=sig_scaling)

	ni_daq.set('ao0',0)

Measure_Gt_V(vsd_min=0,vsd_max=2,vsd_step=0.02,vg_set=-2.926, gain=1e-9, sigout_amp=0.02,flt_tc=0.1,sigin_range=0.3,sig_scaling=50)