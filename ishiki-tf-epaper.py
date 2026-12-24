#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os

HOST = os.environ.get("TF_HOST", "127.0.0.1")
PORT = int(os.environ.get("TF_PORT", "4223"))
WIDTH = 296 # pixel width
HEIGHT = 128 # pixel height
INTERVAL = 60 # update interval in seconds
DEBUG = True
VERBOSE = True
READING_INTERVAL = 10.0
LOGO_SCALING = 0.35
PIXEL_SPACING = 2 # PIXEL_SPACING in pixels
FONT_LARGE_SIZE = 15
FONT_MEDIUM_SIZE = 13
FONT_SMALL_SIZE = 10
SENSOR_LINE_SPACING = 2

#send_to_influx = True
#columns_number = 1
logo = "./img/Architectural_Association_School_of_Architecture_logo.png"

from tinkerforge.ip_connection import IPConnection
from tinkerforge.bricklet_ambient_light_v2 import BrickletAmbientLightV2
from tinkerforge.bricklet_temperature import BrickletTemperature
from tinkerforge.bricklet_humidity import BrickletHumidity
from tinkerforge.bricklet_sound_intensity import BrickletSoundIntensity
from tinkerforge.bricklet_e_paper_296x128 import BrickletEPaper296x128
from tinkerforge.bricklet_sound_pressure_level import BrickletSoundPressureLevel
from tinkerforge.bricklet_motion_detector_v2 import BrickletMotionDetectorV2
from tinkerforge.bricklet_humidity_v2 import BrickletHumidityV2

# Optional multi-sensor and newer Tinkerforge bricklet imports
def _optional_import(module_name, class_name):
    try:
        module = __import__(module_name, fromlist=[class_name])
        return getattr(module, class_name)
    except ImportError:
        return None

BrickletAirQuality = _optional_import("tinkerforge.bricklet_air_quality", "BrickletAirQuality")
BrickletAmbientLightV3 = _optional_import("tinkerforge.bricklet_ambient_light_v3", "BrickletAmbientLightV3")
BrickletBarometer = _optional_import("tinkerforge.bricklet_barometer", "BrickletBarometer")
BrickletBarometerV2 = _optional_import("tinkerforge.bricklet_barometer_v2", "BrickletBarometerV2")
BrickletCO2V2 = _optional_import("tinkerforge.bricklet_co2_v2", "BrickletCO2V2")
BrickHATZero = _optional_import("tinkerforge.brick_hat_zero", "BrickHATZero")
BrickletParticulateMatter = _optional_import("tinkerforge.bricklet_particulate_matter", "BrickletParticulateMatter")
BrickletTemperatureIR = _optional_import("tinkerforge.bricklet_temperature_ir", "BrickletTemperatureIR")
BrickletTemperatureIRV2 = _optional_import("tinkerforge.bricklet_temperature_ir_v2", "BrickletTemperatureIRV2")
BrickletTemperatureV2 = _optional_import("tinkerforge.bricklet_temperature_v2", "BrickletTemperatureV2")
BrickletVoltageCurrent = _optional_import("tinkerforge.bricklet_voltage_current", "BrickletVoltageCurrent")
BrickletVoltageCurrentV2 = _optional_import("tinkerforge.bricklet_voltage_current_v2", "BrickletVoltageCurrentV2")

from time import sleep, tzname, daylight, gmtime, strftime, localtime
from os.path import join, splitext
from os import listdir
import math, time, datetime
from PIL import Image, ImageFont, ImageDraw

import netifaces
import schedule
import socket
from socket import gethostname

font_large = ImageFont.truetype('font/DejaVuSans.ttf', FONT_LARGE_SIZE)
font_medium = ImageFont.truetype('font/DejaVuSans.ttf', FONT_MEDIUM_SIZE)
font_small = ImageFont.truetype('font/DejaVuSans.ttf', FONT_SMALL_SIZE)

# convert PIL image to matching color bool list
def bool_list_from_pil_image(image, width=296, height=128, color=(0, 0, 0)):
    image_data = image.load()
    pixels = []

    for row in range(height):
        for column in range(width):
            pixel = image_data[column, row]
            value = (pixel[0] == color[0]) and (pixel[1] == color[1]) and (pixel[2] == color[2])
            pixels.append(value)

    return pixels

tfIDs = [
]

def get_ipaddresses(adapters):
    addresses = []
    for adapter in adapters:
        if adapter in ('eth0','wlan0'):
            mac_addr = netifaces.ifaddresses(adapter)[netifaces.AF_LINK][0]['addr']
            try:
                ip_addr = netifaces.ifaddresses(adapter)[netifaces.AF_INET][0]['addr']
            except:
                ip_addr = 'disconnected'
            #print(mac_addr, ip_addr)
            addresses.append((adapter,mac_addr,ip_addr))
    return(addresses)

def print_ipaddresses():
    adapters = netifaces.interfaces()
    addresses = get_ipaddresses(adapters)
    print(addresses)

tfConnect = True

if tfConnect:
    tfIDs = []

imgPath = 'img'

deviceIdentifiersDict = {
    112: {
        "name": "HAT Zero Brick",
        "type": "HAT Zero Brick",
        "device_type": "brick",
        "class": BrickHATZero,
        "metrics": [],
    },
    27: {
        "name": "Humidity",
        "type": "Humidity Bricklet",
        "device_type": "sensor",
        "class": BrickletHumidity,
        "metrics": [
            {
                "name": "Humidity",
                "quantity": "humidity",
                "unit": "%RH",
                "brick_tag": "Humidity",
                "value_func": "get_humidity",
                "correction": lambda v: 0.1 * v,
                "callback_func": "CALLBACK_HUMIDITY",
            },
        ],
    },
    216: {
        "name": "Temperature",
        "type": "Temperature Bricklet",
        "device_type": "sensor",
        "class": BrickletTemperature,
        "metrics": [
            {
                "name": "Temperature",
                "quantity": "temperature",
                "unit": "ºC",
                "brick_tag": "Temperature_Sensor",
                "value_func": "get_temperature",
                "correction": lambda v: 0.01 * v,
                "callback_func": "CALLBACK_TEMPERATURE",
                "variance": 1,
            },
        ],
    },
    217: {
        "name": "Temperature IR",
        "type": "Temperature IR Bricklet",
        "device_type": "sensor",
        "class": BrickletTemperatureIR,
        "metrics": [
            {
                "name": "Ambient Temp",
                "quantity": "ambient_temperature",
                "unit": "ºC",
                "brick_tag": "Ambient_Temperature_Sensor",
                "value_func": "get_ambient_temperature",
                "correction": lambda v: 0.1 * v,
                "callback_func": "CALLBACK_AMBIENT_TEMPERATURE",
            },
            {
                "name": "Object Temp",
                "quantity": "object_temperature",
                "unit": "ºC",
                "brick_tag": "Object_Temperature_Sensor",
                "value_func": "get_object_temperature",
                "correction": lambda v: 0.1 * v,
                "callback_func": "CALLBACK_OBJECT_TEMPERATURE",
            },
        ],
    },
    221: {
        "name": "Barometer",
        "type": "Barometer Bricklet",
        "device_type": "sensor",
        "class": BrickletBarometer,
        "metrics": [
            {
                "name": "Air Pressure",
                "quantity": "air_pressure",
                "unit": "hPa",
                "brick_tag": "Air_Pressure_Sensor",
                "value_func": "get_air_pressure",
                "correction": lambda v: 0.001 * v,
                "callback_func": "CALLBACK_AIR_PRESSURE",
            },
            {
                "name": "Altitude",
                "quantity": "altitude",
                "unit": "m",
                "brick_tag": "Altitude_Sensor",
                "value_func": "get_altitude",
                "correction": lambda v: 0.01 * v,
                "callback_func": "CALLBACK_ALTITUDE",
            },
            {
                "name": "Temperature",
                "quantity": "temperature",
                "unit": "ºC",
                "brick_tag": "Temperature_Sensor",
                "value_func": "get_chip_temperature",
                "correction": lambda v: 0.01 * v,
            },
        ],
    },
    227: {
        "name": "Voltage/Current",
        "type": "Voltage/Current Bricklet",
        "device_type": "sensor",
        "class": BrickletVoltageCurrent,
        "metrics": [
            {
                "name": "Voltage",
                "quantity": "voltage",
                "unit": "V",
                "brick_tag": "Voltage_Sensor",
                "value_func": "get_voltage",
                "correction": lambda v: 0.001 * v,
                "callback_func": "CALLBACK_VOLTAGE",
            },
            {
                "name": "Current",
                "quantity": "current",
                "unit": "A",
                "brick_tag": "Current_Sensor",
                "value_func": "get_current",
                "correction": lambda v: 0.001 * v,
                "callback_func": "CALLBACK_CURRENT",
            },
            {
                "name": "Power",
                "quantity": "power",
                "unit": "W",
                "brick_tag": "Power_Sensor",
                "value_func": "get_power",
                "correction": lambda v: 0.001 * v,
                "callback_func": "CALLBACK_POWER",
            },
        ],
    },
    238: {
        "name": "Sound Intensity",
        "type": "Sound Intensity Bricklet",
        "device_type": "sensor",
        "class": BrickletSoundIntensity,
        "metrics": [
            {
                "name": "Sound Intensity",
                "quantity": "sound_level",
                "unit": "dB",
                "brick_tag": "Noise_Sensor",
                "value_func": "get_intensity",
                "correction": lambda v: 20 * math.log10(max(v, 1)),
                "callback_func": "CALLBACK_INTENSITY",
                "publish_limit": 30,
                "variance": 400,
            },
        ],
    },
    259: {
        "name": "Ambient Light",
        "type": "Ambient Light Bricklet 2.0",
        "device_type": "sensor",
        "class": BrickletAmbientLightV2,
        "metrics": [
            {
                "name": "Ambient Light",
                "quantity": "illuminance",
                "unit": "lux",
                "brick_tag": "LightingSystem_Illuminance_Sensor",
                "value_func": "get_illuminance",
                "correction": lambda v: 0.01 * v,
                "callback_func": "CALLBACK_ILLUMINANCE",
            },
        ],
    },
    283: {
        "name": "Humidity",
        "type": "Humidity Bricklet 2.0",
        "device_type": "sensor",
        "class": BrickletHumidityV2,
        "metrics": [
            {
                "name": "Humidity",
                "quantity": "humidity",
                "unit": "RH (%)",
                "brick_tag": "Humidity",
                "value_func": "get_humidity",
                "correction": lambda v: v / 100.0,
                "callback_func": "CALLBACK_HUMIDITY",
            },
            {
                "name": "Temperature",
                "quantity": "temperature",
                "unit": "ºC",
                "brick_tag": "Temperature_Sensor",
                "value_func": "get_temperature",
                "correction": lambda v: 0.01 * v,
                "callback_func": "CALLBACK_TEMPERATURE",
            },
        ],
    },
    290: {
        "name": "Sound Pressure",
        "type": "Sound Pressure Level Bricklet",
        "device_type": "sensor",
        "class": BrickletSoundPressureLevel,
        "metrics": [
            {
                "name": "Sound Pressure",
                "quantity": "decibel",
                "unit": "dB (A)",
                "brick_tag": "",
                "value_func": "get_decibel",
                "correction": lambda v: 0.1 * v,
                "callback_func": "CALLBACK_DECIBEL",
            },
        ],
    },
    291: {
        "name": "Temperature IR 2.0",
        "type": "Temperature IR Bricklet 2.0",
        "device_type": "sensor",
        "class": BrickletTemperatureIRV2,
        "metrics": [
            {
                "name": "Ambient Temp",
                "quantity": "ambient_temperature",
                "unit": "ºC",
                "brick_tag": "Ambient_Temperature_Sensor",
                "value_func": "get_ambient_temperature",
                "correction": lambda v: 0.1 * v,
                "callback_func": "CALLBACK_AMBIENT_TEMPERATURE",
            },
            {
                "name": "Object Temp",
                "quantity": "object_temperature",
                "unit": "ºC",
                "brick_tag": "Object_Temperature_Sensor",
                "value_func": "get_object_temperature",
                "correction": lambda v: 0.1 * v,
                "callback_func": "CALLBACK_OBJECT_TEMPERATURE",
            },
        ],
    },
    292: {
        "name": "Motion Detection",
        "type": "Motion Detector Bricklet 2.0",
        "device_type": "sensor",
        "class": BrickletMotionDetectorV2,
        "metrics": [
            {
                "name": "Motion Detection",
                "quantity": "motion",
                "unit": "",
                "brick_tag": "",
                "value_func": "get_motion_detected",
                "correction": lambda v: v,
                "callback_func": "CALLBACK_MOTION_DETECTED",
            },
        ],
    },
    297: {
        "name": "Air Quality",
        "type": "Air Quality Bricklet",
        "device_type": "sensor",
        "class": BrickletAirQuality,
        "metrics": [
            {
                "name": "IAQ Index",
                "quantity": "iaq_index",
                "unit": "IAQ",
                "brick_tag": "IAQ_Sensor",
                "value_func": "get_all_values",
                "value_index": 0,
                "correction": lambda v: v,
                "callback_func": "CALLBACK_ALL_VALUES",
            },
            {
                "name": "Temperature",
                "quantity": "temperature",
                "unit": "ºC",
                "brick_tag": "Temperature_Sensor",
                "value_func": "get_all_values",
                "value_index": 2,
                "correction": lambda v: 0.01 * v,
                "callback_func": "CALLBACK_ALL_VALUES",
            },
            {
                "name": "Humidity",
                "quantity": "humidity",
                "unit": "RH (%)",
                "brick_tag": "Humidity",
                "value_func": "get_all_values",
                "value_index": 3,
                "correction": lambda v: 0.01 * v,
                "callback_func": "CALLBACK_ALL_VALUES",
            },
            {
                "name": "Air Pressure",
                "quantity": "air_pressure",
                "unit": "hPa",
                "brick_tag": "Air_Pressure_Sensor",
                "value_func": "get_all_values",
                "value_index": 4,
                "correction": lambda v: 0.01 * v,
                "callback_func": "CALLBACK_ALL_VALUES",
            },
        ],
    },
    2105: {
        "name": "Voltage/Current 2.0",
        "type": "Voltage/Current Bricklet 2.0",
        "device_type": "sensor",
        "class": BrickletVoltageCurrentV2,
        "metrics": [
            {
                "name": "Voltage",
                "quantity": "voltage",
                "unit": "V",
                "brick_tag": "Voltage_Sensor",
                "value_func": "get_voltage",
                "correction": lambda v: 0.001 * v,
                "callback_func": "CALLBACK_VOLTAGE",
            },
            {
                "name": "Current",
                "quantity": "current",
                "unit": "A",
                "brick_tag": "Current_Sensor",
                "value_func": "get_current",
                "correction": lambda v: 0.001 * v,
                "callback_func": "CALLBACK_CURRENT",
            },
            {
                "name": "Power",
                "quantity": "power",
                "unit": "W",
                "brick_tag": "Power_Sensor",
                "value_func": "get_power",
                "correction": lambda v: 0.001 * v,
                "callback_func": "CALLBACK_POWER",
            },
        ],
    },
    2110: {
        "name": "Particulate Matter",
        "type": "Particulate Matter Bricklet",
        "device_type": "sensor",
        "class": BrickletParticulateMatter,
        "metrics": [
            {
                "name": "PM1.0",
                "quantity": "pm10",
                "unit": "µg/m³",
                "brick_tag": "PM10_Sensor",
                "value_func": "get_pm_concentration",
                "value_index": 0,
                "correction": lambda v: v,
                "callback_func": "CALLBACK_PM_CONCENTRATION",
            },
            {
                "name": "PM2.5",
                "quantity": "pm25",
                "unit": "µg/m³",
                "brick_tag": "PM25_Sensor",
                "value_func": "get_pm_concentration",
                "value_index": 1,
                "correction": lambda v: v,
                "callback_func": "CALLBACK_PM_CONCENTRATION",
            },
            {
                "name": "PM10",
                "quantity": "pm100",
                "unit": "µg/m³",
                "brick_tag": "PM100_Sensor",
                "value_func": "get_pm_concentration",
                "value_index": 2,
                "correction": lambda v: v,
                "callback_func": "CALLBACK_PM_CONCENTRATION",
            },
        ],
    },
    2113: {
        "name": "Temperature 2.0",
        "type": "Temperature Bricklet 2.0",
        "device_type": "sensor",
        "class": BrickletTemperatureV2,
        "metrics": [
            {
                "name": "Temperature",
                "quantity": "temperature",
                "unit": "ºC",
                "brick_tag": "Temperature_Sensor",
                "value_func": "get_temperature",
                "correction": lambda v: 0.01 * v,
                "callback_func": "CALLBACK_TEMPERATURE",
            },
        ],
    },
    2117: {
        "name": "Barometer 2.0",
        "type": "Barometer Bricklet 2.0",
        "device_type": "sensor",
        "class": BrickletBarometerV2,
        "metrics": [
            {
                "name": "Air Pressure",
                "quantity": "air_pressure",
                "unit": "hPa",
                "brick_tag": "Air_Pressure_Sensor",
                "value_func": "get_air_pressure",
                "correction": lambda v: 0.001 * v,
                "callback_func": "CALLBACK_AIR_PRESSURE",
            },
            {
                "name": "Altitude",
                "quantity": "altitude",
                "unit": "m",
                "brick_tag": "Altitude_Sensor",
                "value_func": "get_altitude",
                "correction": lambda v: 0.001 * v,
                "callback_func": "CALLBACK_ALTITUDE",
            },
            {
                "name": "Temperature",
                "quantity": "temperature",
                "unit": "ºC",
                "brick_tag": "Temperature_Sensor",
                "value_func": "get_temperature",
                "correction": lambda v: 0.01 * v,
                "callback_func": "CALLBACK_TEMPERATURE",
            },
        ],
    },
    2131: {
        "name": "Ambient Light 3.0",
        "type": "Ambient Light Bricklet 3.0",
        "device_type": "sensor",
        "class": BrickletAmbientLightV3,
        "metrics": [
            {
                "name": "Ambient Light",
                "quantity": "illuminance",
                "unit": "lux",
                "brick_tag": "LightingSystem_Illuminance_Sensor",
                "value_func": "get_illuminance",
                "correction": lambda v: 0.01 * v,
                "callback_func": "CALLBACK_ILLUMINANCE",
            },
        ],
    },
    2146: {
        "name": "E-Paper 296x128",
        "type": "E-Paper 296x128 Bricklet",
        "device_type": "display",
        "class": BrickletEPaper296x128,
        "quantity": "",
        "unit": "",
        "brick_tag": "",
        "value_func": "get_draw_status",
        "correction": "%s",
        "callback_func": "CALLBACK_DRAW_STATUS",
    },
    2147: {
        "name": "CO2 2.0",
        "type": "CO2 Bricklet 2.0",
        "device_type": "sensor",
        "class": BrickletCO2V2,
        "metrics": [
            {
                "name": "CO2",
                "quantity": "co2_concentration",
                "unit": "ppm",
                "brick_tag": "CO2_Sensor",
                "value_func": "get_all_values",
                "value_index": 0,
                "correction": lambda v: v,
                "callback_func": "CALLBACK_ALL_VALUES",
            },
            {
                "name": "Temperature",
                "quantity": "temperature",
                "unit": "ºC",
                "brick_tag": "Temperature_Sensor",
                "value_func": "get_all_values",
                "value_index": 1,
                "correction": lambda v: 0.01 * v,
                "callback_func": "CALLBACK_ALL_VALUES",
            },
            {
                "name": "Humidity",
                "quantity": "humidity",
                "unit": "RH (%)",
                "brick_tag": "Humidity",
                "value_func": "get_all_values",
                "value_index": 2,
                "correction": lambda v: 0.01 * v,
                "callback_func": "CALLBACK_ALL_VALUES",
            },
        ],
    },
}

# Keep only devices whose Tinkerforge Python class is available in the installed SDK
deviceIdentifiersDict = {
    dev_id: cfg for dev_id, cfg in deviceIdentifiersDict.items() if cfg.get("class") is not None
}

deviceIdentifiersList = [
[11, "DC Brick",""],
[13, "Master Brick",""],
[14, "Servo Brick",""],
[15, "Stepper Brick",""],
[16, "IMU Brick","sensor",["get_all_data"],[""]],
[17, "RED Brick",""],
[18, "IMU Brick 2.0","sensor",["get_all_data"],[""]],
[19, "Silent Stepper Brick",""],
[21, "Ambient Light Bricklet","sensor",["get_illuminance"],["lux"]],
[23, "Current12 Bricklet","sensor"],
[24, "Current25 Bricklet","sensor"],
[25, "Distance IR Bricklet","sensor"],
[26, "Dual Relay Bricklet","actuator"],
[27, "Humidity Bricklet","sensor",["get_humidity"],["%RH"]],
[28, "IO-16 Bricklet","sensor"],
[29, "IO-4 Bricklet","sensor"],
[210, "Joystick Bricklet","sensor"],
[211, "LCD 16x2 Bricklet","actuator"],
[212, "LCD 20x4 Bricklet","actuator"],
[213, "Linear Poti Bricklet","sensor"],
[214, "Piezo Buzzer Bricklet","actuator"],
[215, "Rotary Poti Bricklet","sensor"],
[216, "Temperature Bricklet","sensor",["get_temperature"],["ºC"]],
[217, "Temperature IR Bricklet","sensor"],
[218, "Voltage Bricklet","sensor"],
[219, "Analog In Bricklet","sensor"],
[220, "Analog Out Bricklet","actuator"],
[221, "Barometer Bricklet","sensor"],
[222, "GPS Bricklet","sensor"],
[223, "Industrial Digital In 4 Bricklet","sensor"],
[224, "Industrial Digital Out 4 Bricklet","actuator"],
[225, "Industrial Quad Relay Bricklet","actuator"],
[226, "PTC Bricklet","sensor"],
[227, "Voltage/Current Bricklet","sensor"],
[228, "Industrial Dual 0-20mA Bricklet",""],
[229, "Distance US Bricklet","sensor"],
[230, "Dual Button Bricklet","sensor"],
[231, "LED Strip Bricklet","actuator"],
[232, "Moisture Bricklet","sensor"],
[233, "Motion Detector Bricklet","sensor"],
[234, "Multi Touch Bricklet","sensor"],
[235, "Remote Switch Bricklet","sensor"],
[236, "Rotary Encoder Bricklet","sensor"],
[237, "Segment Display 4x7 Bricklet","actuator"],
[238, "Sound Intensity Bricklet","sensor", ["get_intensity"],["dB"]],
[239, "Tilt Bricklet","sensor"],
[240, "Hall Effect Bricklet","sensor"],
[241, "Line Bricklet","sensor"],
[242, "Piezo Speaker Bricklet","actuator"],
[243, "Color Bricklet","sensor"],
[244, "Solid State Relay Bricklet","actuator"],
[245, "Heart Rate Bricklet","sensor"],
[246, "NFC/RFID Bricklet","sensor"],
[249, "Industrial Dual Analog In Bricklet","sensor"],
[250, "Accelerometer Bricklet","sensor"],
[251, "Analog In Bricklet 2.0","sensor"],
[252, "Gas Detector Bricklet","sensor"],
[253, "Load Cell Bricklet","sensor"],
[254, "RS232 Bricklet",""],
[255, "Laser Range Finder Bricklet","sensor"],
[256, "Analog Out Bricklet 2.0","actuator"],
[257, "AC Current Bricklet",""],
[258, "Industrial Analog Out Bricklet",""],
[259, "Ambient Light Bricklet 2.0","",["get_illuminance"],["lux"]],
[260, "Dust Detector Bricklet","sensor"],
[261, "Ozone Bricklet","sensor"],
[262, "CO2 Bricklet","sensor"],
[263, "OLED 128x64 Bricklet","actuator"],
[264, "OLED 64x48 Bricklet","actuator"],
[265, "UV Light Bricklet","sensor"],
[266, "Thermocouple Bricklet","sensor"],
[267, "Motorized Linear Poti Bricklet","sensor"],
[268, "Real-Time Clock Bricklet",""],
[269, "Pressure Bricklet","sensor"],
[270, "CAN Bricklet",""],
[271, "RGB LED Bricklet","actuator"],
[272, "RGB LED Matrix Bricklet","actuator"],
[276, "GPS Bricklet 2.0","sensor"],
[277, "RS485 Bricklet",""],
[278, "Thermal Imaging Bricklet",""],
[282, "RGB LED Button Bricklet","sensor"],
[283, "Humidity Bricklet 2.0","sensor"],
[284, "Dual Relay Bricklet 2.0","actuator"],
[285, "DMX Bricklet","actuator"],
[286, "NFC Bricklet","sensor"],
[287, "Moisture Bricklet 2.0","sensor"],
[288, "Outdoor Weather Bricklet","sensor"],
[289, "Remote Switch Bricklet 2.0","actuator"],
[290, "Sound Pressure Level Bricklet","sensor"],
[291, "Temperature IR Bricklet 2.0","sensor"],
[292, "Motion Detector Bricklet 2.0","sensor"],
[294, "Rotary Encoder Bricklet 2.0","sensor"],
[295, "Analog In Bricklet 3.0","sensor"],
[296, "Solid State Relay Bricklet 2.0","actuator"],
[2146, " E-Paper 296x128 Bricklet", "display"],
[21111, "Stream Test Bricklet",""],
]

deviceIDs = [i[0] for i in deviceIdentifiersList]
deviceIDs = [item for item in deviceIdentifiersDict]
if DEBUG:
    print(deviceIDs)
    for dID in deviceIDs:
        print(deviceIdentifiersDict[dID])

def getImages(path):
    files = listdir(path)
    imgs = []
    for f in files:
        #print(f, splitext(f)[1])
        # print(splitext(f)[1].lower())
        if splitext(f)[1].lower() in ['.jpg', '.png']:
            # print(f)
            imgs.append(f)
    return(imgs)

def getIdentifier(ID):
    deviceType = ""
    # for t in deviceIdentifiers:
        # if ID[1]==t[0]:
        #     #print(ID,t[0])
        #     deviceType = t[1]
    for t in deviceIDs:
        if ID[1]==t:
            #print(ID,t[0])
            deviceType = deviceIdentifiersDict[t]["type"]
    return(deviceType)

def get_device_metrics(device_config):
    """Return the list of metric definitions for a sensor bricklet config."""
    if "metrics" in device_config:
        return device_config["metrics"]
    return [device_config]


def read_sensor_metrics(bricklet, device_config):
    """Read and convert all metrics exposed by a Tinkerforge sensor bricklet."""
    metrics = get_device_metrics(device_config)
    raw_cache = {}
    readings = []
    for metric in metrics:
        func_name = metric["value_func"]
        if func_name not in raw_cache:
            raw_cache[func_name] = getattr(bricklet, func_name)()
        raw = raw_cache[func_name]
        if "value_index" in metric:
            raw = raw[metric["value_index"]]
        correction = metric.get("correction")
        if callable(correction):
            value = correction(raw)
        elif isinstance(correction, str):
            value = eval(correction % raw)
        else:
            value = raw
        readings.append((metric, value))
    return readings


# Tinkerforge sensors enumeration
def cb_enumerate(uid, connected_uid, position, hardware_version, firmware_version,
                 device_identifier, enumeration_type):
    if enumeration_type == IPConnection.ENUMERATION_TYPE_DISCONNECTED:
        return
    entry = [uid, device_identifier]
    if entry not in tfIDs:
        tfIDs.append(entry)

class tf_App():

    # def cb_illuminance(illuminance):
    #     print("Illuminance: " + str(illuminance/100.0) + " Lux")

    def cb_sensors(self):
        # Retry enumeration if no devices were discovered yet (e.g. brickd still starting)
        if tfConnect and not self.sensors and not self.displays:
            self.discover_devices()

        sensor_lines = []
        for sensor in self.sensors:
            # Turn off status LED (Bricklet 2.0+ uses set_status_led_config; 1.0 uses disable_status_led)
            if hasattr(sensor, "set_status_led_config"):
                sensor.set_status_led_config(sensor.STATUS_LED_CONFIG_OFF)
            elif hasattr(sensor, "disable_status_led"):
                sensor.disable_status_led()

            device_config = deviceIdentifiersDict[sensor.DEVICE_IDENTIFIER]
            if DEBUG:
                print("Sensor type: " + str(sensor.DEVICE_IDENTIFIER))

            for metric, value in read_sensor_metrics(sensor, device_config):
                unit = metric.get("unit", "")
                line = ("%s: %.1f %s" % (metric["name"], value, unit)).rstrip()
                sensor_lines.append(line)

        sensor_text = "\n".join(sensor_lines)

        # Get timestamp
        ts = time.time()
        #print(time.time(), prev_time)
        #datestr = datetime.datetime.fromtimestamp(ts).strftime('%Y-%m-%d %H:%M')
        datestr = strftime("%Y-%m-%d %H:%M %Z", localtime())
        print(f"[{datestr}] Sensor readings:", flush=True)
        if not sensor_lines:
            print(f"  (no sensors detected at {HOST}:{PORT})", flush=True)
        for line in sensor_lines:
            print(f"  {line}", flush=True)

        hostname = gethostname()

        for display in self.displays:
            # Turn off status LED
            display.set_status_led_config(display.STATUS_LED_CONFIG_OFF)
            if display.DEVICE_IDENTIFIER == 2146:
                image = Image.open(logo)

                # Resize image to WIDTH x HEIGHT
                hpercent = (HEIGHT/float(image.size[1]))
                wsize = int((float(image.size[0])*float(hpercent))*LOGO_SCALING)
                img = image.resize((wsize,int(HEIGHT*LOGO_SCALING)))

                # Paste scaled image to new image with WIDTH x HEIGHT canvas size
                image = Image.new(img.mode, (WIDTH, HEIGHT), (0x00, 0x00, 0x00))
                image.paste(img, (0, 0))

                draw = ImageDraw.Draw(image)

                row = 1
                # Write date and time
                draw.multiline_text((int(HEIGHT*LOGO_SCALING+PIXEL_SPACING), PIXEL_SPACING/2), "%s - %s" % (hostname, datestr), fill=(0x99, 0x99, 0x99), font=font_small)

                # Write IP addresses
                adapters = netifaces.interfaces()
                addresses = get_ipaddresses(adapters)
                if DEBUG:
                    print(addresses)
                for i in range(len(addresses)):
                    if DEBUG:
                        print(addresses[i])
                    address = "%s - %s - %s" % (addresses[i][0], addresses[i][1], addresses[i][2])
                    draw.multiline_text((int(HEIGHT*LOGO_SCALING+PIXEL_SPACING), PIXEL_SPACING/2+row*(PIXEL_SPACING+12)), address, fill=(0x00, 0x99, 0x99), font=font_small)
                    row += 1

                # Write sensors values (scale font based on number of metric lines)
                if len(sensor_lines) <= 4:
                    sensor_font = font_large
                elif len(sensor_lines) <= 6:
                    sensor_font = font_medium
                else:
                    sensor_font = font_small
                draw.multiline_text((PIXEL_SPACING, int(HEIGHT*LOGO_SCALING)), sensor_text, fill=(255, 255, 255), font=sensor_font, spacing=SENSOR_LINE_SPACING)

                # Get black/white pixels from image and write them to the Bricklet buffer
                pixels_bw  = bool_list_from_pil_image(image, WIDTH, HEIGHT, (0x00, 0x00, 0x00))
                display.write_black_white(0, 0, WIDTH-1, HEIGHT-1, pixels_bw)

                # Get shade pixels from image and write them to the Bricklet buffer
                pixels_shade = bool_list_from_pil_image(image, WIDTH, HEIGHT, (0x00, 0x99, 0x99))
                display.write_color(0, 0, WIDTH-1, HEIGHT-1, pixels_shade)

                # Draw buffered values to the display
                display.draw()

                # Send value to InfluxDB at instantaneous interval
                #if send_to_influx:
                #    SENSORNAME = SHORT_IDENT+"_"+self.buttons[i].text[0:3]+"_"+deviceIdentifiersDict[sensor.DEVICE_IDENTIFIER]["brick_tag"]
                #    json_body = [
                #        {
                #        "measurement": SENSORNAME,
                #        "tags": {
                #            "sensor": SENSORNAME,
                #        },
                #        "time": datestr,
                #        "fields": {
                #            "value": v,
                #            }
                #        }
                #    ]
                #    if VERBOSE:
                #        print(json_body)
                #    self.influx_client.write_points(json_body)

    def discover_devices(self):
        """Enumerate connected Tinkerforge bricklets and register sensors/displays."""
        if tfConnect and self.ipcon is not None:
            tfIDs.clear()
            self.ipcon.enumerate()
            sleep(2)

        if DEBUG:
            print("Enumerated devices:", tfIDs)

        known_sensor_uids = {s.uid_str for s in self.sensors if hasattr(s, "uid_str")}
        known_display_uids = {d.uid_str for d in self.displays if hasattr(d, "uid_str")}

        for tf in tfIDs:
            if len(tf[0]) <= 4:
                print(tf)
                if tf[1] in deviceIdentifiersDict:
                    device_config = deviceIdentifiersDict[tf[1]]
                    if device_config["device_type"] == "sensor" and tf[0] not in known_sensor_uids:
                        bricklet = device_config["class"](tf[0], self.ipcon)
                        bricklet.uid_str = tf[0]
                        self.sensors.append(bricklet)
                        known_sensor_uids.add(tf[0])
                        if DEBUG:
                            for metric, value in read_sensor_metrics(bricklet, device_config):
                                print(tf[0], getIdentifier(tf), metric["name"], value, metric.get("unit", ""))
                    elif device_config["device_type"] == "display" and tf[0] not in known_display_uids:
                        bricklet = device_config["class"](tf[0], self.ipcon)
                        bricklet.uid_str = tf[0]
                        self.displays.append(bricklet)
                        known_display_uids.add(tf[0])

        print("Sensors:", self.sensors)
        print("Displays:", self.displays)

    def build(self):
        self.title = 'Tinkerforge Sensors'
        self.sensors = []
        self.buttons = []
        self.displays = []
        self.ipcon = None
        self.influx_client = None

        if tfConnect:
            # Create connection and connect to brickd
            self.ipcon = IPConnection()
            self.ipcon.connect(HOST, PORT)

            # Register Enumerate Callback
            self.ipcon.register_callback(IPConnection.CALLBACK_ENUMERATE, cb_enumerate)

        self.discover_devices()

def main():
    global INTERVAL
    tfApp = tf_App()
    tfApp.build()
    tfApp.cb_sensors()
    schedule.every(INTERVAL).seconds.do(tfApp.cb_sensors)
    return(tfApp)

if __name__ == "__main__":
    tfApp = main()
    try:
        while True:
            time.sleep(0.5)
            schedule.run_pending()
    except (KeyboardInterrupt, SystemExit):
        print("\nGoodbye!")
    if tfConnect:
        tfApp.ipcon.disconnect()
