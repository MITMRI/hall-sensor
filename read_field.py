from machine import I2C, Pin
import struct, time

# open Pico i2c bus on GP4 (data) and GP5 (clock) at 100 kHz
i2c = I2C(0, sda=Pin(4), scl=Pin(5), freq=100_000)
# sensor's address on the bus
A = 0x35

# device config: average 32 samples for less noise
i2c.writeto_mem(A, 0x00, b'\x14')
# sensor config: turn on x, y, and z channels
i2c.writeto_mem(A, 0x02, b'\x70')
# sensor config: set to wider measurement range
i2c.writeto_mem(A, 0x03, b'\x03')
# device config: measure continuously
i2c.writeto_mem(A, 0x01, b'\x02')

ver = i2c.readfrom_mem(A, 0x0D, 1)[0] & 3
LSB_PER_MT = 132 if ver == 2 else 425

while True:
    # start reading at 0x12 (X) instead of 0x10 (temperature)
    x, y, z = struct.unpack(">hhh", i2c.readfrom_mem(A, 0x12, 6))
    bx, by, bz = x / LSB_PER_MT, y / LSB_PER_MT, z / LSB_PER_MT
    mag = (bx*bx + by*by + bz*bz) ** 0.5
    print("%.2f  %.2f  %.2f   |B| = %.2f mT" % (bx, by, bz, mag))
    time.sleep(0.2)