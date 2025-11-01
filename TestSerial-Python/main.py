import serial
import time
import random

#Test program to send fake input to the different displays and read what the IO microcontroller sends back


ser = serial.Serial('/dev/ttyACM0', 9600)
print("Serial port opened")

def testDisplay1(ser, delay=1):
    try:
        while True:
            #Send a random value between 1 and 16 followed by
            #that number of random variables, also print the sent values
            n = random.randint(1, 16)
            print("Sending", n, "values")
            ser.write(n)
            for i in range(n):
                value = random.randint(0, 100)
                print(value, end=" ")
                ser.write(value)

            # Wait for a second
            time.sleep(delay)

    except KeyboardInterrupt:
        print("Stopping...")
        ser.close()

def testDisplay2(ser, delay=1):
    try:
        while True:
            #Send 2 random variables between 0 and 100
            ramUsage = random.randint(0, 100)
            gpuUsage = random.randint(0, 100)
            print("Sending", ramUsage, gpuUsage)
            ser.write(ramUsage)
            ser.write(gpuUsage)
            # Wait for a second
            time.sleep(delay)

    except KeyboardInterrupt:
        print("Stopping...")
        ser.close()

def testDisplay3and4(ser, delay=1):
    try:
        while True:
            #Send 4 random variables between 0 and 100
            uploadSpeed = random.randint(0, 100)
            downloadSpeed = random.randint(0, 100)
            readSpeed = random.randint(0, 100)
            writeSpeed = random.randint(0, 100)
            print("Sending", uploadSpeed, downloadSpeed, readSpeed, writeSpeed)
            ser.write(uploadSpeed)
            ser.write(downloadSpeed)
            ser.write(readSpeed)
            ser.write(writeSpeed)

            # Wait for a second
            time.sleep(delay)

    except KeyboardInterrupt:
        print("Stopping...")
        ser.close()

def readIO(ser):
    try:
        while True:
            #Read the values sent by the IO microcontroller
            print("Reading:")
            print(ser.read())
            time.sleep(0.01)

    except KeyboardInterrupt:
        print("Stopping...")
        ser.close()


#testDisplay1(ser)
#testDisplay2(ser)
#testDisplay3and4(ser)
#readIO(ser)
