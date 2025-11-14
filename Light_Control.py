import time
import spidev      # For MCP3008 ADC
import RPi.GPIO as GPIO

# ----------------------------
# Raspberry Pi Setup
# ----------------------------

GPIO.setmode(GPIO.BCM)
LED_PIN = 18  # PWM pin for LED brightness

GPIO.setup(LED_PIN, GPIO.OUT)
pwm = GPIO.PWM(LED_PIN, 1000)  # 1 kHz frequency
pwm.start(0)

# ----------------------------
# MCP3008 ADC Setup
# ----------------------------
spi = spidev.SpiDev()
spi.open(0, 0)  # bus 0, device 0 (CE0)
spi.max_speed_hz = 1350000

def read_adc(channel):
    """Read ADC value from MCP3008 channel (0–7)."""
    adc = spi.xfer2([1, (8 + channel) << 4, 0])
    value = ((adc[1] & 3) << 8) + adc[2]
    return value

# ----------------------------
# Brightness Calculation
# ----------------------------
def map_value(x, in_min, in_max, out_min, out_max):
    """Map sensor value to LED brightness."""
    return int((x - in_min) * (out_max - out_min) / (in_max - in_min) + out_min)

# ----------------------------
# Main Loop
# ----------------------------
try:
    while True:
        light_value = read_adc(0)  # Channel 0 for LDR
        print("Light Sensor Value:", light_value)

        # Map ambient light to LED brightness
        # Lower light → Higher LED brightness (inverse)
        brightness = map_value(light_value, 0, 1023, 100, 0)

        # Clamp values between 0–100
        brightness = max(0, min(100, brightness))

        pwm.ChangeDutyCycle(brightness)
        print("LED Brightness:", brightness)

        time.sleep(0.1)

except KeyboardInterrupt:
    print("Stopping...")
finally:
    pwm.stop()
    GPIO.cleanup()
    spi.close()
