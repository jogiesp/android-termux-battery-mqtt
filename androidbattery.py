import subprocess
import json
import glob
import paho.mqtt.client as mqtt
import time

# --------------------------------------------------
# Configuration
# --------------------------------------------------

# MQTT broker configuration
broker = 'YOUR_MQTT_BROKER_IP'
port = 1883

# MQTT topic prefix for this Android device
topic_prefix = 'android_device'

# Averaging window in seconds (10 minutes)
AVG_WINDOW_S = 600

# Minimum data age before publishing averages (5 minutes)
AVG_MIN_AGE_S = 300

# History: (timestamp, charge_counter in uAh, voltage in mV)
history = []
last_plugged = None


# --------------------------------------------------
# Termux Wake-Lock
# --------------------------------------------------

# Keep the CPU awake while the script is running
try:
    subprocess.run(["termux-wake-lock"], check=True)
    print("Termux Wake-Lock enabled.")
except Exception as e:
    print("Warning: Could not enable Wake-Lock:", e)


# --------------------------------------------------
# Helper functions
# --------------------------------------------------

def format_value(value, max_chars=4):
    """Format a value using four significant digits."""
    s = f"{value:.4g}"
    if len(s) > max_chars:
        s = s[:max_chars]
    return s


def read_thermal(zone_name):
    """Read a thermal zone by name and return its temperature in Celsius."""

    for type_file in glob.glob('/sys/class/thermal/thermal_zone*/type'):
        try:
            with open(type_file) as f:
                if f.read().strip() != zone_name:
                    continue

            with open(type_file.replace('/type', '/temp')) as f:
                value = int(f.read().strip()) / 1000

            # Ignore unavailable sensors (e.g. -40.96 degrees)
            if value < -30:
                return None

            return value

        except Exception:
            return None

    return None


# --------------------------------------------------
# Average current and power calculation
# --------------------------------------------------

def update_average(battery):
    """
    Calculate average current and power from charge_counter
    changes over the averaging window.

    Negative values indicate battery discharge.
    Positive values indicate battery charging.

    Returns (mA, W) or None if insufficient data is available.
    """

    global history, last_plugged

    now = time.time()
    plugged = battery.get('plugged')
    charge = battery.get('charge_counter')
    voltage = battery.get('voltage', 0)

    # Reset history when the charging connection changes
    if plugged != last_plugged:
        history = []
        last_plugged = plugged

    if charge is None:
        return None

    history.append((now, charge, voltage))

    # Remove old entries while keeping the oldest
    # measurement still inside the averaging window
    while len(history) > 1 and now - history[1][0] >= AVG_WINDOW_S:
        history.pop(0)

    t0, charge0, _ = history[0]
    dt = now - t0

    # Wait until enough measurement data is available
    if dt < AVG_MIN_AGE_S:
        return None

    avg_mA = (charge - charge0) / 1000 / (dt / 3600)

    avg_V = sum(v for _, _, v in history) / len(history) / 1000

    return round(avg_mA), round(avg_mA / 1000 * avg_V, 2)


# --------------------------------------------------
# Battery monitoring and MQTT publishing
# --------------------------------------------------

def send_battery_info():

    battery_json = subprocess.check_output(
        ['termux-battery-status']
    )

    battery = json.loads(battery_json)

    # Current in mA
    # Negative = discharge, positive = charging
    current_uA = battery.get('current', 0)
    current_mA = round(current_uA / 1000)

    # Power in watts: current in A * voltage in V
    voltage_mV = battery.get('voltage', 0)

    power_W = round(
        (current_mA / 1000) * (voltage_mV / 1000), 2
    )

    temperature = battery.get('temperature', 0)
    percentage = battery.get('percentage', 0)
    cycle = battery.get('cycle')

    formatted_values = {
        'health': battery.get('health', 'unknown'),
        'percentage': format_value(percentage),
        'plugged': battery.get('plugged', 'unknown'),
        'status': battery.get('status', 'unknown'),
        'temperature': format_value(temperature),
        'current_mA': current_mA,
        'power_W': power_W
    }

    average = update_average(battery)

    # Thermal zone names depend on the Android device
    cpu_temp = read_thermal('cpuss-0')
    charger_temp = read_thermal('charger_therm')

    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2
    )

    try:
        client.connect(broker, port, 60)

        # Battery information
        client.publish(
            f'{topic_prefix}/battery_level',
            str(formatted_values['percentage'])
        )

        client.publish(
            f'{topic_prefix}/battery_temperature',
            str(formatted_values['temperature'])
        )

        client.publish(
            f'{topic_prefix}/battery_health',
            str(formatted_values['health'])
        )

        client.publish(
            f'{topic_prefix}/battery_plugged',
            str(formatted_values['plugged'])
        )

        client.publish(
            f'{topic_prefix}/battery_status',
            str(formatted_values['status'])
        )

        client.publish(
            f'{topic_prefix}/battery_current_mA',
            str(formatted_values['current_mA'])
        )

        client.publish(
            f'{topic_prefix}/battery_power_W',
            str(formatted_values['power_W'])
        )

        # Average current and power
        if average is not None:

            avg_mA, avg_W = average

            client.publish(
                f'{topic_prefix}/battery_current_avg_mA',
                str(avg_mA)
            )

            client.publish(
                f'{topic_prefix}/battery_power_avg_W',
                str(avg_W)
            )

            formatted_values['current_avg_mA'] = avg_mA
            formatted_values['power_avg_W'] = avg_W

        # Battery cycle count
        if cycle is not None:

            client.publish(
                f'{topic_prefix}/battery_cycle',
                str(cycle)
            )

            formatted_values['cycle'] = cycle

        # CPU temperature
        if cpu_temp is not None:

            client.publish(
                f'{topic_prefix}/cpu_temperature',
                format_value(cpu_temp)
            )

            formatted_values['cpu_temperature'] = format_value(cpu_temp)

        # Charger temperature
        if charger_temp is not None:

            client.publish(
                f'{topic_prefix}/charger_temperature',
                format_value(charger_temp)
            )

            formatted_values['charger_temperature'] = format_value(charger_temp)

        client.disconnect()

        print("Data published:", formatted_values)

    except Exception as e:
        print("MQTT connection error:", e)


# --------------------------------------------------
# Main loop
# --------------------------------------------------

if __name__ == "__main__":

    while True:
        send_battery_info()
        time.sleep(30)
