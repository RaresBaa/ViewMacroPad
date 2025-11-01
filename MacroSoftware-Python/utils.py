import alsaaudio
import screen_brightness_control as sbc
from pynput.keyboard import Controller as KeyboardController
from pynput.mouse import Controller as MouseController
import serial
import time
import psutil
import subprocess
import re
import random


serialPort = '/dev/ttyACM0'
baudRate = 9600


#Functions used for macros
def setDisplayBrightness(brightness):
    '''
    This function will set the brightness of the display to the value received as parameter.
    '''
    sbc.set_brightness(brightness)

def setVolume(volume):
    '''
    This function will set the volume of the system to the value received as parameter.
    '''
    m = alsaaudio.Mixer()
    m.setvolume(volume)

def debugReceiveInputs():
    #Read all the data from the serial port and print it
    ser = serial.Serial(serialPort, baudRate)
    time.sleep(2)
    while True:
        data = ser.readline()
        print("Received data: ", data)
        decoded = data.decode('UTF-8').strip()
        print("Decoded:", decoded)


def debugSendScreen1():
    #here we will send dummy data for the first screen once a second
    #first the number of cores for the cpu N, then N intgers from 0 to 100 representing the usage of each core
    #simulate core nr and usage but use random values for the usage
    coreNr = 16
    ser = serial.Serial(serialPort, baudRate)
    time.sleep(2)

    while True:
        coreusage = [random.randint(0, 100) for i in range(coreNr)]
        datastring = f"{coreNr} " + ' '.join(map(str, coreusage)) + '\n'
        ser.write(datastring.encode('UTF-8'))
        print("Sent data: ", datastring)
        sleep(1)


def debugSendScreen2():
    #memory and gpu screen
    # send 2 random values between 0 and 100
    ser = serial.Serial(serialPort, baudRate)
    time.sleep(2)
    while True:
        ramUsage = random.randint(0, 100)
        gpuUsage = random.randint(0, 100)
        datastring = f"{ramUsage} {gpuUsage}\n"
        ser.write(datastring.encode('UTF-8'))
        print("Sent data: ", datastring)
        sleep(0.1)

def debugSendScreen3():
    #network and disk screen
    # send 4 random values between 0 and 100
    ser = serial.Serial(serialPort, baudRate)
    time.sleep(2)
    while True:
        uploadSpeed = random.randint(0, 100)
        downloadSpeed = random.randint(0, 100)
        diskReadSpeed = random.randint(0, 100)
        diskWriteSpeed = random.randint(0, 100)
        datastring = f"{uploadSpeed} {downloadSpeed} {diskReadSpeed} {diskWriteSpeed}\n"
        ser.write(datastring.encode('UTF-8'))
        print("Sent data: ", datastring)
        sleep(1)

def debugMainMicrocontroller():
    #send 4 values for the temperature and print any received data
    ser = serial.Serial(serialPort, baudRate)
    time.sleep(2)
    while True:
        temperatures = [random.randint(0, 100) for i in range(4)]
        datastring = ' '.join(map(str, temperatures)) + '\n'
        ser.write(datastring.encode('UTF-8'))
        print("Sent data: ", datastring)
        data = ser.readline()
        print("Received data: ", data.decode('UTF-8').strip())
        sleep(1)

def debugTestReadings():
    print("CPU Core Number: ", getCpuCoreNumber())
    print("CPU Core Usage: ", getCpuCoreUsage())
    print("RAM Usage: ", getRamUsage())
    print("GPU Usage: ", getGpuUsage())
    print("IO Usage: ", getIOUsage())
    print("Temperatures: ", getTemperatures())


def debugTestVolumeBrightness():
    # Test setting volume and brightness
    from utils import setVolume, setDisplayBrightness
    setVolume(100)  # Set volume to 50%
    setDisplayBrightness(100)  # Set brightness to 50%
    print("Volume and brightness set to 50%.")