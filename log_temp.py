from machine import I2C, Pin
import struct, time

PERIOD = 10
# stop after 24 hours
DURATION = 24 * 3600
# number of readings averaged into each row
N = 20

i2c = I2C(0, sda=Pin(4), scl=Pin(5), freq=100_000)
A = 0x35
LSB_PER_MT = 425


def setup_device():
    global LSB_PER_MT
    i2c.writeto_mem(A, 0x00, b'\x14')
    i2c.writeto_mem(A, 0x02, b'\x70')
    i2c.writeto_mem(A, 0x03, b'\x03')
    # turn temperature on
    i2c.writeto_mem(A, 0x07, b'\x01')
    i2c.writeto_mem(A, 0x01, b'\x02')
    ver = i2c.readfrom_mem(A, 0x0D, 1)[0] & 3
    LSB_PER_MT = 132 if ver == 2 else 425
    time.sleep(0.3)


def read():
    try:
        t, x, y, z = struct.unpack('>hhhh', i2c.readfrom_mem(A, 0x10, 8))
        # sensor restarted
        if t == 0:
            setup_device()
            return None
        return t, x, y, z
    except OSError:
        # sensor not answering
        return None


led = Pin("LED", Pin.OUT)
try:
    setup_device()
except OSError:
    pass
time.sleep(1)

try:
    open("log.csv").close()
except OSError:
    with open("log.csv", "w") as f:
        f.write("seconds,temp_C,bx_mT,by_mT,bz_mT,b_mT\n")

t0 = time.time()
while time.time() - t0 <= DURATION:
    st = sx = sy = sz = n = 0
    for _ in range(N):
        r = read()
        if r:
            st += r[0]; sx += r[1]; sy += r[2]; sz += r[3]
            n += 1
        time.sleep(0.05)
    # skip the row if every reading failed
    if n > 0:
        temp = 25 + (st / n - 17508) / 58
        bx = sx / n / LSB_PER_MT
        by = sy / n / LSB_PER_MT
        bz = sz / n / LSB_PER_MT
        b = (bx*bx + by*by + bz*bz) ** 0.5
        line = "%d,%.2f,%.3f,%.3f,%.3f,%.3f" % (time.time() - t0, temp, bx, by, bz, b)
        with open("log.csv", "a") as f:
            f.write(line + "\n")
        print(line)
    led.toggle()
    time.sleep(PERIOD - N * 0.05)
