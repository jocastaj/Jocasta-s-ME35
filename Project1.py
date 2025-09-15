#project 1: clock and api call
from machine import Pin, PWM
import network
import urequests as requests
import ujson
import utime
import time

#servo & led setup

servo = PWM(Pin(4), freq=50)  # servo

led_mbta = Pin(12, Pin.OUT)   # mbta led
led_clock = Pin(15, Pin.OUT)  # clock led

def set_servo_angle(angle):
# Flip the angle so 0 becomes 180, 180 becomes 0
angle = 180 - angle

# Adjust these numbers to your servo
min_duty = 26   # ~0.5 ms pulse (0°)
max_duty = 128  # ~2.5 ms pulse (180°)
duty = int(min_duty + (angle / 180) * (max_duty - min_duty))
servo.duty(duty)

# wifi

SSID = "iPhone"
PWD = "hellokitty"

print("Connecting to WiFi...")
wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(SSID, PWD)

timeout = 20
while not wlan.isconnected() and timeout > 0:
print("Waiting for WiFi...")

if wlan.isconnected():
print("Connected to WiFi:", wlan.ifconfig())
else:
print("Failed to connect to WiFi")

# mbta api

def call_api():
try:
url = "[https://api-v3.mbta.com/predictions?filter[stop]=place-north&filter[route]=Green-E&sort=arrival_time](https://api-v3.mbta.com/predictions?filter%5Bstop%5D=place-north&filter%5Broute%5D=Green-E&sort=arrival_time)"
print("Fetching arrivals from MBTA (Green Line E at North Station)...")

    response = requests.get(url)
    data = response.json()
    response.close()

    # arrival time predictions
    arrivals = [d["attributes"]["arrival_time"] for d in data["data"] if d["attributes"]["arrival_time"]]

    if not arrivals:
        print("No upcoming arrivals")
        return None

    next_arrival = arrivals[0]
    print("Next arrival timestamp:", next_arrival)

    # crude ISO8601 parsing
    from ure import match
    m = match(r"(\\d+)-(\\d+)-(\\d+)T(\\d+):(\\d+):(\\d+)", next_arrival)
    if not m:
        return None

    year, month, day, hour, minute, second = [int(m.group(i)) for i in range(1, 7)]
    train_epoch = utime.mktime((year, month, day, hour, minute, second, 0, 0))
    now_epoch = utime.time()
    diff_seconds = train_epoch - now_epoch
    minutes = int(diff_seconds / 60)

    if minutes < 0:
        return None  # already passed

    return minutes

except Exception as e:
    print("Error fetching API:", e)
    return None

# clock

def run_clock_mode():
print("Clock mode: sweeping servo for 60 seconds")
for angle in range(0, 181, 6):
set_servo_angle(angle)
utime.sleep(1)
for angle in range(180, -1, -6):
set_servo_angle(angle)
utime.sleep(1)
set_servo_angle(90)  # set to center

#buttons

btn_mbta = Pin(34, [Pin.IN](http://pin.in/), Pin.PULL_UP)
btn_clock = Pin(35, [Pin.IN](http://pin.in/), Pin.PULL_UP)

# button loop

print("Ready to start! Press a button to trigger an action.")

while True:
if not btn_mbta.value():  # api button pressed
print("Button A: Fetching MBTA prediction...")
minutes = call_api()

    if minutes is not None:
        print("Next outbound train in", minutes, "minutes")
        # servo 0–10 minutes to 0–180 degrees
        angle = 180 if minutes >= 10 else int((minutes / 10) * 180)
        print("Moving servo to", angle, "degrees and turning on MBTA LED")

        # green led while servo moves
        led_mbta.value(1)
        set_servo_angle(angle)

        # hold for 5 seconds
        utime.sleep(5)

        # turn off led and reset servo
        led_mbta.value(0)
        set_servo_angle(90)
    else:
        print("No valid prediction")
        set_servo_angle(90)

    utime.sleep(1)

if not btn_clock.value():  # clock button pressed
    led_clock.value(1)  # white led while servo moves
    print("Button B: Running servo clock mode")
    run_clock_mode()
    led_clock.value(0)  # led off
    utime.sleep(1)

utime.sleep(0.1)  # the end :3 <3 <3 <3
