import psutil
import time
from typing import List, Callable

def create_io_performance_monitor_function() -> Callable[[], List[int]]:
    """
    Creates and returns a stateful Python function that monitors system I/O performance
    (network and disk) and returns metrics as percentages.

    The returned function maintains its internal state across calls to calculate speeds.
    It does not use sleep() within its execution, making it suitable for frequent polling.

    The percentage is calculated such that 100% for any metric represents
    a speed of 1000 MB/s or greater.

    Returns:
        Callable[[], list[int]]: A function that, when called, returns a list
                                   containing four integer values:
                                   [upload_speed_%, download_speed_%, disk_read_%, disk_write_%].
                                   On the very first call of the returned function, all values
                                   will typically be 0 as there's no previous data to compare against.
    """
    # Internal state for the closure, initialized to None
    _last_state = {
        'time': None,
        'net_bytes_sent': None,
        'net_bytes_recv': None,
        'disk_read_bytes': None,
        'disk_write_bytes': None,
    }

    # Define the target speed that corresponds to 100%
    # 1000 MB/s converted to bytes/second (1 MB = 1024 * 1024 bytes)
    TARGET_SPEED_BYTES_PER_SEC = 1000 * 1024 * 1024

    def get_io_performance_percentage() -> List[int]:
        """
        Calculates and returns current I/O performance metrics as percentages.

        This function measures the difference in cumulative byte counters
        since its last invocation and divides by the elapsed time to get a rate.

        Returns:
            list[int]: A list containing four integer values, each between 0 and 100,
                         representing the percentage of upload speed, download speed,
                         disk read speed, and disk write speed, respectively.
        """
        nonlocal _last_state # Allows modification of the _last_state dictionary in the outer scope

        # Get current time using a monotonic clock (suitable for measuring intervals)
        current_time = time.monotonic()

        # Get current cumulative network and disk I/O counters
        net_io = psutil.net_io_counters()
        disk_io = psutil.disk_io_counters()

        current_net_bytes_sent = net_io.bytes_sent
        current_net_bytes_recv = net_io.bytes_recv
        current_disk_read_bytes = disk_io.read_bytes
        current_disk_write_bytes = disk_io.write_bytes

        # Initialize percentage values to 0
        upload_speed_percent = 0
        download_speed_percent = 0
        disk_read_percent = 0
        disk_write_percent = 0

        # Only calculate speeds if there's a previous state to compare against
        if _last_state['time'] is not None:
            delta_time = current_time - _last_state['time']

            # Ensure a positive time interval to prevent division by zero
            if delta_time > 0:
                # Calculate network speed deltas
                delta_net_sent = current_net_bytes_sent - _last_state['net_bytes_sent']
                delta_net_recv = current_net_bytes_recv - _last_state['net_bytes_recv']

                # Calculate network speeds in bytes per second
                upload_speed_Bps = delta_net_sent / delta_time
                download_speed_Bps = delta_net_recv / delta_time

                # Calculate disk speed deltas
                delta_disk_read = current_disk_read_bytes - _last_state['disk_read_bytes']
                delta_disk_write = current_disk_write_bytes - _last_state['disk_write_bytes']

                # Calculate disk speeds in bytes per second
                disk_read_Bps = delta_disk_read / delta_time
                disk_write_Bps = delta_disk_write / delta_time

                # Convert calculated speeds to percentages, capped at 100%
                # The 'min' function ensures that any speed equal to or greater than
                # TARGET_SPEED_BYTES_PER_SEC results in exactly 100%.
                # The 'round' function rounds to the nearest integer.
                upload_speed_percent = int(min((upload_speed_Bps / TARGET_SPEED_BYTES_PER_SEC) * 100, 100.0))
                download_speed_percent = int(min((download_speed_Bps / TARGET_SPEED_BYTES_PER_SEC) * 100, 100.0))
                disk_read_percent = int(min((disk_read_Bps / TARGET_SPEED_BYTES_PER_SEC) * 100, 100.0))
                disk_write_percent = int(min((disk_write_Bps / TARGET_SPEED_BYTES_PER_SEC) * 100, 100.0))


        # Update the last state with current values for the next call
        _last_state['time'] = current_time
        _last_state['net_bytes_sent'] = current_net_bytes_sent
        _last_state['net_bytes_recv'] = current_net_bytes_recv
        _last_state['disk_read_bytes'] = current_disk_read_bytes
        _last_state['disk_write_bytes'] = current_disk_write_bytes

        # Return the calculated percentages as integers
        return [
            upload_speed_percent,
            download_speed_percent,
            disk_read_percent,
            disk_write_percent
        ]

    # Return the inner function, which now "remembers" its state
    return get_io_performance_percentage