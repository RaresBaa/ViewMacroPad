# ViewMacroPad

ViewMacroPad is a highly customizable macro pad with multiple displays for system monitoring. It features a modular design with a main microcontroller and several peripheral microcontrollers for handling inputs and displays.

![Final PCB](Pictures/final%20PCB.jpg)

## Features

- **System Monitoring:** Dedicated displays for monitoring CPU, GPU, RAM, network, and disk usage, as well as system temperatures.
- **Macro Keyboard:** Customizable macros that can be triggered by key presses, rotary encoders, or potentiometers.
- **Modular Design:** The project is split into multiple hardware and software modules.
- **Custom PCB:** A custom-designed PCB that holds multiple microcontrollers and displays.

## Hardware

The ViewMacroPad is built around a custom PCB that houses the following components:

- **Main Microcontroller:** 1x Arduino Due
- **Peripheral Microcontrollers:** 3x Atmega328P
- **Displays:** 4x TFT LCD Displays (Each driven by a separate microcontroller)
- **Inputs:**
    - 4x Rotary Encoders with push-buttons
    - 4x Slide Potentiometers
- **USB Host:** The Arduino Due acts as a USB host, allowing you to connect a keyboard directly to the macro pad.

### PCB Design

The PCB was designed in KiCad. The design files are available in the `board/` directory.

![PCB Front](Pictures/PCB%20front.jpg)
![PCB Back](Pictures/PCB%20back.jpg)

## Firmware

The firmware for the microcontrollers is written in PlatformIO IDE.

### Main Microcontroller (`MainMicrocontroller-PlatformIO/`)

The main microcontroller (Arduino Due) is the brain of the ViewMacroPad. It is responsible for:

- Communicating with the host computer via serial.
- Relaying data to and from the peripheral microcontrollers.
- Reading input from a connected USB keyboard.
- Displaying temperature information on its dedicated screen.

### Display Microcontrollers (`Displays-PlatformIO/`)

There are three display microcontrollers, each responsible for a specific set of system metrics:

- **CPU Screen:** Displays per-core CPU usage and a graph of the average CPU usage over time.
- **Memory/GPU Screen:** Displays RAM and GPU usage graphs.
- **I/O Screen:** Displays network and disk usage graphs.

Each display microcontroller is flashed with the same firmware, but with a different pre-processor directive to enable the correct display mode.

### Input Microcontroller (`Inputs-PlatformIO/`)

The input microcontroller (Arduino Uno) is responsible for reading the state of the rotary encoders and potentiometers and sending the data to the main microcontroller.

## Software (`MacroSoftware-Python/`)

The host software is a Python script that runs on your computer. It is responsible for:

- **Gathering System Information:** Collecting data on CPU, GPU, RAM, network, and disk usage, as well as system temperatures.
- **Sending Data to the Macro Pad:** Sending the collected system information to the main microcontroller to be displayed on the screens.
- **Handling Macros:** Receiving input events from the macro pad and executing the corresponding macros (e.g., opening applications, adjusting volume, etc.).

### Dependencies

The Python script requires the libraries listed in the `MacroSoftware-Python/requirements.txt` file. You can install them using pip:

```bash
pip install -r MacroSoftware-Python/requirements.txt
```

## Customization

### Macros

To customize the macros, edit the `macroHandling.py` file. The `receiveDataFromSerial` function is where you can define your own actions based on the input from the macro pad.

### Display Layout

The display layout can be customized by editing the `main.cpp` files in the `Displays-PlatformIO` and `MainMicrocontroller-PlatformIO` projects.

## License

Shield: [![CC BY-NC-SA 4.0][cc-by-nc-sa-shield]][cc-by-nc-sa]

This work is licensed under a
[Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International License][cc-by-nc-sa].

[![CC BY-NC-SA 4.0][cc-by-nc-sa-image]][cc-by-nc-sa]

[cc-by-nc-sa]: http://creativecommons.org/licenses/by-nc-sa/4.0/
[cc-by-nc-sa-image]: https://licensebuttons.net/l/by-nc-sa/4.0/88x31.png
[cc-by-nc-sa-shield]: https://img.shields.io/badge/License-CC%20BY--NC--SA%204.0-lightgrey.svg
