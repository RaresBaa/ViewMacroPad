import subprocess
from utils import setVolume, setDisplayBrightness

#Variables to hold slider/encoder values
sliderValues = [0, 0, 0, 0]
encoderValues = [0, 0, 0, 0]

def updateSliderValues(values):
    global sliderValues
    if len(values) == 4:
        sliderValues = values
    else:
        sliderValues = [0, 0, 0, 0]

def updateEncoderValues(values):
    global encoderValues
    if len(values) == 4:
        encoderValues = values
    else:
        encoderValues = [0, 0, 0, 0]

def receiveDataFromSerial(received_string, keyboard, mouse):
    '''
    This function will handle the data received from the serial port.
    So it will read if a key press or a changed value in the analog sliders or encoders is received
    and run the corresonding macro for it.

    If we receive the letter K, followed by a number, the number will represent the code of the key that was pressed.
    If we receive the letter P, followed by 4 numbers, the numbers will represend the updated slider values.
    If we receive the letter E, followed by 4 numbers, the numbers will represent the updated encoder values.
    If we receive the letter B, follower by a number, the number will hold in the first 4bits the encoder button states.
    '''
    print(f"Received Data: {received_string.strip()}")

    if received_string.startswith('P'):
        values = list(map(int, received_string[1:].strip().split()))
        updateSliderValues(values)
        print(f"Updated sliders: {sliderValues}")
    elif received_string.startswith('E'):
        values = list(map(int, received_string[1:].strip().split()))
        updateEncoderValues(values)
        print(f"Updated encoders: {encoderValues}")
    elif received_string.startswith('K'):
        key_code = int(received_string[1:].strip())


        #Example macros:
        
        if(key_code == 102): #if we have pressed f, open firefox
            subprocess.run(['firefox'])
            print("Opening Firefox")
        elif(key_code == 101): #e for dolphin
            subprocess.run(['dolphin'])
            print("Opening Dolphin")
        elif(key_code == 107): #k for kate
            subprocess.run(['kate'])
            print("Opening Kate")
        elif(key_code == 116): #t for terminal
            subprocess.run(['konsole'])
            print("Opening Konsole")
        elif(key_code == 32): #space to change the display brightness
            #use the first slider value to set the brightness
            #the values stored are between 0 and 1024 so we will map them to 0-100
            brightness = int(sliderValues[0] * 100 / 1024)
            setDisplayBrightness(brightness)
            print("Set display brightness to ", brightness)
        elif(key_code == 61): #+ key to set brightness to 100%
            setDisplayBrightness(100)
            print("Set display brightness to 100%")
        elif(key_code == 118): #v for volume
            #use the second slider value to set the volume
            volume = int(sliderValues[1] * 100 / 1024)
            setVolume(volume)
            print("Set volume to ", volume)