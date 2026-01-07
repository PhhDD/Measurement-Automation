import pylablib as pll
from pylablib.devices import Thorlabs

def array_generator(start, end, rows, array_type = str, device_pos = str):
    '''
    Parameters:
        start: starting letter
        end: ending letter
        rows: the number of rows
        array_type: types of the device array, chosen from 'planar' and 'crossbar'
        device_pos: for 'crossbar', position of the bottom electrode
    '''
    if array_type.lower() == 'planar':
        letters = [chr(i) for i in range(ord(start),ord(end)+1)]
        numbers = [str(i) for i in range(1,rows+1)]
        array = [f'{i}{t}' for i in letters for t in numbers]
        arraydict = dict.fromkeys(array, False)
        return arraydict
    else:
        array = [f'{device_pos}-{i}' for i in range(1, rows+1)]
        arraydict = dict.fromkeys(array, False)
        return arraydict

def hop_array_generator(letter_list, number_list, array_type = str, device_pos = str):
    '''
    Parameters:
        letter_list: the list of letters to generate device array
        number_list: the list of numbers to generate device array
        array_type: types of the device array, chosen from 'planar' and 'crossbar'
        device_pos: for 'crossbar', position of the bottom electrode
    '''
    if array_type.lower() == 'planar':
        array = [f'{i}{t}' for i in letter_list for t in number_list]
        arraydict = dict.fromkeys(array, False)
        return arraydict
    else:
        array = [f'{device_pos}-{i}' for i in number_list]
        arraydict = dict.fromkeys(array, False)
        return arraydict

class Motor(object):
    def __init__(self, device_array, x_dis, y_dis, **kwargs):
        '''
        Declare the parameters of the class

        Parameters:
            device_array: the device array generated from the previous function
            x_dis: interval of the array in the x axis, between columns, unit in micrometers
            y_dis: interval of the array in the y axis, between rows, unit in micrometers
            current_pos: the current device label
        Directions:
            Positive number is left, out, and down
        '''
        self.arraydict = device_array
        self.xdis = x_dis * 0.001 # unit in mm
        self.ydis = y_dis * 0.001 # unit in mm
        self.current_pos = kwargs.get('current_position', 'A1')

    def check_even_odd(number):
        return number % 2 == 0 # return True if it's even number

    def planar_stage_move(self, to_pos = str):
        letter_dif = ord(to_pos[0]) - ord(self.current_pos[0])
        number_dif = int(to_pos[1:]) - int(self.current_pos[1:])
        letter_move = letter_dif * self.xdis # unit in mm
        number_move = - number_dif * self.ydis # unit in mm
        with Thorlabs.KinesisMotor("27261658") as LRstage, Thorlabs.KinesisMotor("27261849") as OIstage, Thorlabs.KinesisMotor("27261684") as UDstage:
            UDstage.move_by(distance = 34554.96, scale = True) # 34554.96 is 1 mm, written in the manual
            UDstage.wait_move()
            LRstage.move_by(distance = 34554.96 * letter_move, scale = True)
            LRstage.wait_move()
            OIstage.move_by(distance = 34554.96 * number_move, scale = True)
            OIstage.wait_move()
            UDstage.move_by(distance = -34554.96, scale = True)
            UDstage.wait_move()
            self.current_pos = to_pos

    def crossbar_stage_move(self, to_pos = str):
        dif = int(to_pos[to_pos.find('-')+1:]) - int(self.current_pos[self.current_pos.find('-')+1:])
        if self.current_pos[0] == 'T':
            if Motor.check_even_odd(int(to_pos[to_pos.find('-')+1:])) == Motor.check_even_odd(int(self.current_pos[self.current_pos.find('-')+1:])):
                horizontal_move = 0
                number_move = dif * self.ydis
                with Thorlabs.KinesisMotor("27261658") as LRstage, Thorlabs.KinesisMotor("27261849") as OIstage, Thorlabs.KinesisMotor("27261684") as UDstage:
                    UDstage.move_by(distance = 34554.96, scale = True) # 34554.96 is 1 mm, written in the manual
                    UDstage.wait_move()
                    LRstage.move_by(distance = 34554.96 * horizontal_move, scale = True)
                    LRstage.wait_move()
                    OIstage.move_by(distance = 34554.96 * number_move, scale = True)
                    OIstage.wait_move()
                    UDstage.move_by(distance = -34554.96, scale = True)
                    UDstage.wait_move()
                    self.current_pos = to_pos
            else:
                horizontal_move = self.xdis
                number_move = dif * self.ydis
                if Motor.check_even_odd(int(to_pos[to_pos.find('-')+1:])): # move to even number, move right
                    with Thorlabs.KinesisMotor("27261658") as LRstage, Thorlabs.KinesisMotor("27261849") as OIstage, Thorlabs.KinesisMotor("27261684") as UDstage:
                        UDstage.move_by(distance = 34554.96, scale = True) # 34554.96 is 1 mm, written in the manual
                        UDstage.wait_move()
                        LRstage.move_by(distance = 34554.96 * horizontal_move, scale = True)
                        LRstage.wait_move()
                        OIstage.move_by(distance = 34554.96 * number_move, scale = True)
                        OIstage.wait_move()
                        UDstage.move_by(distance = -34554.96, scale = True)
                        UDstage.wait_move()
                        self.current_pos = to_pos
                else: # move to odd number, move left
                    with Thorlabs.KinesisMotor("27261658") as LRstage, Thorlabs.KinesisMotor("27261849") as OIstage, Thorlabs.KinesisMotor("27261684") as UDstage:
                        UDstage.move_by(distance = 34554.96, scale = True) # 34554.96 is 1 mm, written in the manual
                        UDstage.wait_move()
                        LRstage.move_by(distance = -34554.96 * horizontal_move, scale = True)
                        LRstage.wait_move()
                        OIstage.move_by(distance = 34554.96 * number_move, scale = True)
                        OIstage.wait_move()
                        UDstage.move_by(distance = -34554.96, scale = True)
                        UDstage.wait_move()
                        self.current_pos = to_pos
        else:
            if Motor.check_even_odd(int(to_pos[to_pos.find('-')+1:])) == Motor.check_even_odd(int(self.current_pos[self.current_pos.find('-')+1:])):
                horizontal_move = 0
                number_move = dif * self.ydis
                with Thorlabs.KinesisMotor("27261658") as LRstage, Thorlabs.KinesisMotor("27261849") as OIstage, Thorlabs.KinesisMotor("27261684") as UDstage:
                    UDstage.move_by(distance = 34554.96, scale = True) # 34554.96 is 1 mm, written in the manual
                    UDstage.wait_move()
                    LRstage.move_by(distance = 34554.96 * horizontal_move, scale = True)
                    LRstage.wait_move()
                    OIstage.move_by(distance = -34554.96 * number_move, scale = True)
                    OIstage.wait_move()
                    UDstage.move_by(distance = -34554.96, scale = True)
                    UDstage.wait_move()
                    self.current_pos = to_pos
            else:
                horizontal_move = self.xdis
                number_move = dif * self.ydis
                if Motor.check_even_odd(int(to_pos[to_pos.find('-')+1:])): # move to even number, move right
                    with Thorlabs.KinesisMotor("27261658") as LRstage, Thorlabs.KinesisMotor("27261849") as OIstage, Thorlabs.KinesisMotor("27261684") as UDstage:
                        UDstage.move_by(distance = 34554.96, scale = True) # 34554.96 is 1 mm, written in the manual
                        UDstage.wait_move()
                        LRstage.move_by(distance = 34554.96 * horizontal_move, scale = True)
                        LRstage.wait_move()
                        OIstage.move_by(distance = -34554.96 * number_move, scale = True)
                        OIstage.wait_move()
                        UDstage.move_by(distance = -34554.96, scale = True)
                        UDstage.wait_move()
                        self.current_pos = to_pos
                else: # move to odd number, move left
                    with Thorlabs.KinesisMotor("27261658") as LRstage, Thorlabs.KinesisMotor("27261849") as OIstage, Thorlabs.KinesisMotor("27261684") as UDstage:
                        UDstage.move_by(distance = 34554.96, scale = True) # 34554.96 is 1 mm, written in the manual
                        UDstage.wait_move()
                        LRstage.move_by(distance = -34554.96 * horizontal_move, scale = True)
                        LRstage.wait_move()
                        OIstage.move_by(distance = -34554.96 * number_move, scale = True)
                        OIstage.wait_move()
                        UDstage.move_by(distance = -34554.96, scale = True)
                        UDstage.wait_move()
                        self.current_pos = to_pos