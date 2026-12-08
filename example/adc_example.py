import time
from MotoPi import MotoPi

# open MotoPi as motopi; the analog inputs are available as motopi.adc
with MotoPi(address=0x41, enable_pin=7) as motopi:
    # print values of all adc channels
    while True:
        for channel in range(4):
            value = motopi.adc.read(channel)
            volts = motopi.adc.read_voltage(channel)
            print(f"A{channel}: {value:4d}/1023 => {volts:5.3f} V")
        print("_______________________________________")
        time.sleep(1.5)