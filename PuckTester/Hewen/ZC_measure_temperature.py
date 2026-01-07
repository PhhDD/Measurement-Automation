Merc_Temp = qt.instruments.create('Merc_Temp','MercuryITC',address='COM4')
temp = 300
while temp > 0:
	temp = Merc_Temp.get('T')
	print('Current temperature: %.2f K' % (temp))
	sleep(5)