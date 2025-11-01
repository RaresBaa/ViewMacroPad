from pynput.keyboard import Controller as KeyboardController
from pynput.mouse import Controller as MouseController
import serial
import time
import psutil
import subprocess
import threading

from ioMonitoring import create_io_performance_monitor_function
from macroHandling import receiveDataFromSerial

SERIAL_PORT = '/dev/ttyACM0'
BAUD_RATE = 115200

PRINT_DEBUG = False

stop_read_thread = threading.Event()

def getGpuUsage():
    #This function will return the gpu usage, it is in a separate function because
    #there are different ways to get the gpu usage depending on the gpu brand

    #The command to get the gpu usage for my laptop is
    # cat /sys/class/drm/card1/device/gpu_busy_percent
    gpuUsage = subprocess.check_output(["cat", "/sys/class/drm/card1/device/gpu_busy_percent"])
    return int(gpuUsage)


def getTemperatures():
    # Define the order and labels of the temperatures we are looking for.
    # The order here dictates the order in the returned list.
    desired_labels_order = ["Composite", "edge", "Tctl", "temp1"]

    # Initialize a dictionary to store found temperatures,
    # mapping the desired label to its temperature value (defaulting to 0 if not found).
    found_temps = {label: 0 for label in desired_labels_order}

    try:
        # Get all sensor temperatures using psutil.
        # This returns a dictionary where keys are chip names (e.g., 'coretemp', 'k10temp')
        # and values are lists of spsensor objects.
        all_sensor_temps = psutil.sensors_temperatures()

        # Iterate through each chip's sensors
        for chip_name, sensors_list in all_sensor_temps.items():
            for sensor in sensors_list:
                # Check if the sensor's label matches one of our desired labels
                if sensor.label in desired_labels_order:
                    # Get the current temperature value.
                    # Round it to the nearest integer.
                    # Clamp the value between 0 and 100.
                    # We use `int()` to ensure it's an integer after rounding and clamping.
                    clamped_temp = int(max(0, min(round(sensor.current), 100)))

                    # Store the temperature. If multiple sensors share a label,
                    # the last one found will overwrite previous ones.
                    # This typically isn't an issue for unique labels like 'Tctl'.
                    found_temps[sensor.label] = clamped_temp

    except Exception as e:
        # In case of any error during psutil operation (e.g., psutil not installed,
        # or sensor data inaccessible), print an error and return default 0s.
        print(f"Error retrieving temperatures with psutil: {e}")
        return [0, 0, 0, 0]

    # Construct the final list in the specified `desired_labels_order`.
    # This ensures exactly 4 values, with 0 for any unfound sensors.
    temperatures_list = [found_temps[label] for label in desired_labels_order]

    return temperatures_list


def getCpuCoreNumber():
    return psutil.cpu_count(logical=True)



def getCpuCoreUsage():
    cpuCoreUsage = psutil.cpu_percent(interval=1, percpu=True)
    # make sure the cpuCoreUsage is a list of integers
    values = [int(i) for i in cpuCoreUsage]
    #make sure the values are between 0 and 100
    values = [max(0, min(100, i)) for i in values]
    return values


def getRamUsage():
    ramUsage = psutil.virtual_memory().percent
    # make sure the ramUsage is an integer
    return int(ramUsage)


def sendScreen1(ser):
    cpuCoreNR = getCpuCoreNumber()
    cpuCoreUsage = getCpuCoreUsage()
    datastring = f"{cpuCoreNR} " + ' '.join(map(str, cpuCoreUsage)) + '\n'
    ser.write(datastring.encode('UTF-8'))
    if(PRINT_DEBUG):
        print("Screen1 sent data: ", datastring)


def sendScreen2(ser):
    ramUsage = getRamUsage()
    gpuUsage = getGpuUsage()
    datastring = f"{ramUsage} {gpuUsage}\n"
    ser.write(datastring.encode('UTF-8'))
    if(PRINT_DEBUG):
        print("Screen2 sent data: ", datastring)


def sendScreen3(ser):
    ioUsage = getIOUsage()
    datastring = f"{ioUsage[0]} {ioUsage[1]} {ioUsage[2]} {ioUsage[3]}\n"
    ser.write(datastring.encode('UTF-8'))
    if(PRINT_DEBUG):
        print("Screen3 sent data: ", datastring)

def sendScreen4(ser):
    temperatures = getTemperatures()
    #make sure we have 4 temperatures, if less than 4, fill with 0, if more than 4, truncate to 4
    temperature_strings = [str(temp) for temp in temperatures]
    datastring = ' '.join(temperature_strings) + '\n'
    ser.write(datastring.encode('UTF-8'))
    if(PRINT_DEBUG):
        print("Screen4 sent data: ", datastring)


getIOUsage = create_io_performance_monitor_function()

def sendStatistics(ser):
    """
    This function will send the statistics to the serial port.
    It will send the data for each screen in order, but give it a small delay
    """
    delayBetween = 0.6
    ser.write('2\n'.encode('UTF-8'))
    sendScreen2(ser)
    time.sleep(delayBetween)
    ser.write('3\n'.encode('UTF-8'))
    sendScreen3(ser)
    time.sleep(delayBetween)
    ser.write('4\n'.encode('UTF-8'))
    sendScreen4(ser)
    time.sleep(delayBetween)
    ser.write('1\n'.encode('UTF-8'))
    sendScreen1(ser)
    time.sleep(delayBetween)


def serial_read_thread_function(ser: serial.Serial, keyboard: KeyboardController, mouse: MouseController) -> None:
    """
    Dedicated thread function to continuously read data from the serial port.
    It reads line by line, assuming incoming data is newline-terminated.

    Args:
        ser (serial.Serial): The PySerial object for communication.
        keyboard (KeyboardController): An instance of pynput's KeyboardController.
        mouse (MouseController): An instance of pynput's MouseController.
    """
    if(PRINT_DEBUG):
        print(f"[Read Thread] Started listening on {ser.port}...")
    while not stop_read_thread.is_set():
        try:
            # Readline will block until a newline is received or timeout occurs.
            # The timeout on the serial port object itself makes this non-blocking
            # from the thread's perspective, allowing it to periodically check stop_read_thread.
            if ser.in_waiting > 0:
                line_bytes = ser.readline()
                if line_bytes:
                    try:
                        # Decode the bytes to a string. Adjust encoding if needed.
                        received_string = line_bytes.decode('utf-8')
                        receiveDataFromSerial(received_string, keyboard, mouse) # Pass keyboard and mouse
                    except UnicodeDecodeError:
                        print(f"[Read Thread] Could not decode bytes: {line_bytes!r}")
            time.sleep(0.01) # Small delay to prevent busy-waiting and allow other threads to run
        except serial.SerialException as e:
            print(f"[Read Thread Error] Serial communication error: {e}")
            break # Exit loop on serial error
        except Exception as e:
            print(f"[Read Thread Error] An unexpected error occurred: {e}")
            break # Exit loop on other errors
    print("[Read Thread] Exiting.")


def main_loop(ser: serial.Serial, interval_seconds: float = 1.0) -> None:
    """
    Loop to run sendStatistics and manage timing.
    """
    iteration_count = 0
    while True:
        iteration_count += 1
        loop_start_time = time.monotonic()
        if(PRINT_DEBUG):
            print(f"\n--- Main Loop Iteration {iteration_count} ---")

        # Call the sendStatistics function.
        # This will run in the main thread.
        sendStatistics(ser)

        # Calculate elapsed time and sleep for the remainder of the interval
        elapsed_time = time.monotonic() - loop_start_time
        remaining_time = interval_seconds - elapsed_time

        if remaining_time > 0:
            print(f"Loop took {elapsed_time:.3f}s. Sleeping for {remaining_time:.3f}s")
            time.sleep(remaining_time)
        else:
            print(f"Loop took {elapsed_time:.3f}s,longer than the {interval_seconds}s.")


def main():
    # Initialize serial port
    serial_port = None
    read_thread = None

    # Initialize pynput controllers
    keyboard_controller = KeyboardController()
    mouse_controller = MouseController()

    try:
        # Open the serial port
        # Set a small timeout for reading so readline() doesn't block indefinitely
        # in the reading thread, allowing it to periodically check stop_read_thread.
        serial_port = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=0.05)
        print(f"Opened serial port: {SERIAL_PORT}")

        # Start the dedicated serial reading thread, passing keyboard and mouse controllers
        read_thread = threading.Thread(
            target=serial_read_thread_function,
            args=(serial_port, keyboard_controller, mouse_controller),  # Pass controllers here
            daemon=True
        )
        read_thread.start()

        # Start the main application loop
        # This loop will run sendStatistics and manage the 1-second timing
        main_loop(serial_port, interval_seconds=5.0)

    except serial.SerialException as e:
        print(f"Error: Could not open serial port {SERIAL_PORT}. Please check:")
    except KeyboardInterrupt:
        print("\nCtrl+C detected. Shutting down...")
    except ImportError:
        print("\nError: 'pynput' package not found.")
    except Exception as e:
        print(f"An unhandled error occurred: {e}")
    finally:
        # Ensure the reading thread is stopped and serial port is closed gracefully
        if read_thread is not None:
            stop_read_thread.set()  # Signal the thread to stop
            read_thread.join(timeout=2)  # Wait for the thread to finish (with a timeout)
            if read_thread.is_alive():
                print("[Main] Warning: Read thread did not terminate gracefully.")

        if serial_port and serial_port.is_open:
            serial_port.close()
            print("Serial port closed.")

if __name__ == "__main__":
    main()