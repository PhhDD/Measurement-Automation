

stahl = qt.instruments.create('stahl','Stahl_DAC',address='COM15')

stahl.set('dac6', 0) ## set to 5500 to turn on the LED

qt.msleep(0.05)
# Inform wrapper that a measurement has started
qt.mstart()

#stahl.set_dacs_zero()#set DACs to zero
