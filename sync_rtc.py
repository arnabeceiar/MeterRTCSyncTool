# from scripts.benchCom import CalibBench
import serial
#import scripts.utils
import time
import os
#from dboperations import dboperations
#from scripts.calibrateNeutral import calibrateNeutral
import threading
#from scripts.formatter import getSelectedComPortsList
#from CTkMessagebox import CTkMessagebox
#from scripts.formatter import prepareStoreTestResults, getSelectedComPortsList
from utils import *
import csv
#from formlib.shared.sharedResources import *
import datetime
# from scripts.shared import *
import random
# from scripts.shareddata import *

disconP = "7E A0 0A 00 02 04 01 FD 53 E0 85 7E"
snrm = "7E A0 23 00 02 04 01 FD 93 56 61 81 80 14 05 02 27 0F 06 02 27 0F 07 04 00 00 00 01 08 04 00 00 00 01 BA E4 7E"
aarp = "7E A0 4F 00 02 04 01 FD 10 DA C2 E6 E6 00 60 3E A1 09 06 07 60 85 74 05 08 01 01 8A 02 07 80 8B 07 60 85 74 05 08 02 02 AC 12 80 10 31 31 31 31 31 31 31 31 31 31 31 31 31 31 31 31 BE 10 04 0E 01 00 00 00 06 5F 1F 04 00 1C FF 3F 27 0F AD 12 7E"
assoc = "7E A0 2E 00 02 04 01 FD 32 9A FB E6 E6 00 C3 01 C1 00 0F 00 00 28 00 00 FF 01 01 09 10 FC 91 AE 8C 11 D3 8D 3E 50 19 91 CF D4 30 79 AF D3 D1 7E"
readBuildVersion = "7E A0 1C 00 02 04 01 FD 54 5B 1C E6 E6 00 C0 01 C1 00 01 00 00 60 80 08 FF 02 00 40 C4 7E"


def getResponse(params=[]):
    # 1st item should always be received data packet
    # 2nd item should always be 1 -> response 0 -> no response
    commandByte = 0
    status = False
    try:
        commandByte = params[0][8]
        if params[1] == 1:
            if params[0][17] == 0:
                status = True
    except Exception as e:
        pass
    return [status, commandByte]

def getResponseVoid(params=[]):
    commandByte = 0
    try:   
        commandByte = params[0][8]
    except Exception as e:
        pass
    return [True, commandByte]

def getDisconP(params=[]):
    return bytes.fromhex(disconP)

def getSnrmP(params=[]):
    return bytes.fromhex(snrm)

def getAarpP(params=[]):
    return bytes.fromhex(aarp)

def getAssocP(params=[]):
    return bytes.fromhex(assoc)

def getReadBuildVP(params=[]):
    return bytes.fromhex(readBuildVersion)

def getCurrentTimeWriteP(params=[]):
    packet_header = "A0 2A 00 02 04 01 FD 76 CC 90 E6 E6 00 C1 01 C1 00 08 00 00 01 00 00 FF 02 00 09 0C"
    header_bytes = bytes.fromhex(packet_header)
    trailing_bytes = bytearray([255, 128, 0, 255])
    now = datetime.datetime.now()
    # logStartTime(now)
    year = now.year
    month = now.month
    day = now.day
    day_of_week = now.isoweekday() 
    print("Day of week = ",day_of_week)
    hour = now.hour
    minute = now.minute
    second = now.second

    # Pack the data into a bytearray
    data = struct.pack('>HBBBBBB', year, month, day, day_of_week, hour, minute, second)
    #data = struct.pack('>HBBBBB', year, month, day, day_of_week, hour, second)
    completePacket = header_bytes + data + trailing_bytes
    pduCRC = calc_cosem_crc16(completePacket)
    pduFrame = completePacket + pduCRC.to_bytes(2, byteorder='little')
    pduFrame = bytearray([126]) + pduFrame + bytearray([126])
    return pduFrame

packetsRTCWrite = [
    getDisconP,
    getSnrmP,
    getAarpP,
    getAssocP,
    getReadBuildVP,
    getCurrentTimeWriteP,
    getDisconP
]

responsesRTCWrite = [
    getResponseVoid,
    getResponseVoid,
    getResponseVoid,
    getResponse,
    getResponse,
    getResponse,
    getResponseVoid,
]


def getDLMSTimeFromUnixTime(unixTime):
    dt = datetime.datetime.fromtimestamp(unixTime)
    year = dt.year
    month = dt.month
    day = dt.day
    weekday = dt.isoweekday()  # Mon=1, Sun=7 (DLMS standard)
    hour = dt.hour
    minute = dt.minute
    second = dt.second
    millisecond = dt.microsecond // 1000
    print(f"📅 DLMS Components:")
    print(f"  Year: {year}")
    print(f"  Month: {month:02d}")
    print(f"  Day: {day:02d}")
    print(f"  Weekday: {weekday} (Mon=1...Sun=7)")
    print(f"  Hour: {hour:02d}")
    print(f"  Minute: {minute:02d}")
    print(f"  Second: {second:02d}")
    print(f"  Millisecond: {millisecond:03d}")
    dlms_bytes = bytearray(12)
    dlms_bytes[0:2] = struct.pack('>H', year)      # Year (2 bytes BE)
    dlms_bytes[2] = month                           # Month
    dlms_bytes[3] = day                             # Day
    dlms_bytes[4] = weekday                         # Weekday
    dlms_bytes[5] = hour                            # Hour
    dlms_bytes[6] = minute                          # Minute
    dlms_bytes[7] = second                          # Second
    dlms_bytes[8:12] = b'\xFF\x80\x00\xFF'
    # dlms_bytes[8:10] = struct.pack('>H', millisecond)  # ms (2 bytes BE)
    # dlms_bytes[10:12] = b'\xFF\xFF'                 # UTC deviation (FF FF)
    print(f"DLMS hex = {dlms_bytes.hex()}")
    return dlms_bytes


def getGivenTimeWriteP(params=[]):
    unixTime = params[0]
    data = getDLMSTimeFromUnixTime(unixTime)
    packet_header = "A0 2A 00 02 04 01 FD 76 CC 90 E6 E6 00 C1 01 C1 00 08 00 80 61 00 01 FF 02 00 09 0C"
    header_bytes = bytes.fromhex(packet_header)
    # trailing_bytes = bytearray([255, 128, 0, 255])
    # now = datetime.datetime.now()
    # # logStartTime(now)
    # year = now.year
    # month = now.month
    # day = now.day
    # day_of_week = now.isoweekday() 
    # print("Day of week = ",day_of_week)
    # hour = now.hour
    # minute = now.minute
    # second = now.second

    # Pack the data into a bytearray
    # data = struct.pack('>HBBBBBB', year, month, day, day_of_week, hour, minute, second)
    #data = struct.pack('>HBBBBB', year, month, day, day_of_week, hour, second)
    # completePacket = header_bytes + data + trailing_bytes
    completePacket = header_bytes + data
    pduCRC = calc_cosem_crc16(completePacket)
    pduFrame = completePacket + pduCRC.to_bytes(2, byteorder='little')
    pduFrame = bytearray([126]) + pduFrame + bytearray([126])
    return pduFrame


packetsRTCSyncGivenTime = [
    getDisconP,
    getSnrmP,
    getAarpP,
    getAssocP,
    getReadBuildVP,
    getGivenTimeWriteP,
    getDisconP
]

responsesRTCSyncGivenTime = [
    getResponseVoid,
    getResponseVoid,
    getResponseVoid,
    getResponse,
    getResponse,
    getResponse,
    getResponseVoid,
]


def syncRTCwithGivenTime(comport, unixtime, baudrate=9600, timeoutVal=10, logEnable=False):
    try:
        #serialPort = serial.Serial(port=argP.port, baudrate=argP.baudrate, timeout=timeoutVal)
        serialPort = serial.Serial(port=comport, baudrate=baudrate, timeout=timeoutVal)
    except Exception as e:
        print(f"An error occurred while opening Serial port in writeRTC: \n {e}")
        return False
    serialData = bytearray()
    status = False
    for packet, response in zip(packetsRTCSyncGivenTime, responsesRTCSyncGivenTime):
        if logEnable == True:
            #hex_string = ' '.join(format(byte, '02x') for byte in packet)
            print(f"TX - {packet([unixtime,]).hex()}")
            #hex_string = ' '.join(format(byte, '02x') for byte in serialData)
            #print(f"RX - {hex_string}")
        serialPort.write(packet([unixtime,]))
        serialData = readSerialData(serialPort, logEnable, 2)
        if len(serialData) == 0:
            try:
                serialPort.close()
            except:
                pass
            print("Timed out")
            return False
        [status, commandByte] = response([serialData, 1])
        if status == False:
            try:
                serialPort.close()
            except:
                pass
            return False
    serialPort.close()
    return status


def writeRTC(comport, baudrate, timeoutVal, logEnable=False):
    try:
        #serialPort = serial.Serial(port=argP.port, baudrate=argP.baudrate, timeout=timeoutVal)
        serialPort = serial.Serial(port=comport, baudrate=baudrate, timeout=timeoutVal)
    except Exception as e:
        print(f"An error occurred while opening Serial port in writeRTC: \n {e}")
        return False
    serialData = bytearray()
    status = False
    for packet, response in zip(packetsRTCWrite, responsesRTCWrite):
        if logEnable == True:
            #hex_string = ' '.join(format(byte, '02x') for byte in packet)
            print(f"TX - {packet().hex()}")
            #hex_string = ' '.join(format(byte, '02x') for byte in serialData)
            #print(f"RX - {hex_string}")
        serialPort.write(packet())
        serialData = readSerialData(serialPort, logEnable, 2)
        if len(serialData) == 0:
            try:
                serialPort.close()
            except:
                pass
            print("Timed out")
            return False
        [status, commandByte] = response([serialData, 1])
        if status == False:
            try:
                serialPort.close()
            except:
                pass
            return False
    serialPort.close()
    return status
    
# def writeRTCPlain(serialPort, timeoutVal, logEnable=False):
#     print('RTC')
#     serialData = bytearray()
#     status = False
#     for packet, response in zip(packetsRTCWrite, responsesRTCWrite):
#         if logEnable == True:
#             #hex_string = ' '.join(format(byte, '02x') for byte in packet)
#             print(f"TX - {packet().hex()}")
#             #hex_string = ' '.join(format(byte, '02x') for byte in serialData)
#             #print(f"RX - {hex_string}")
#         serialPort.write(packet())
#         serialData = readSerialData(serialPort, logEnable, 2)
#         if len(serialData) == 0:
#             try:
#                 serialPort.close()
#             except:
#                 pass
#             return False
#         [status, commandByte] = response([serialData, 1])
#         if status == False:
#             try:
#                 serialPort.close()
#             except:
#                 pass
#             return False
#     serialPort.close()
#     return status

def writeRTCPlain(comport, baudrate=9600, timeoutVal=30, logEnable=False):
    # print('RTC')
    progress = 0
    try:
        #updateStatus(index,None, "Writing RTC", progress, "Pending")
        #serialPort = serial.Serial(port=argP.port, baudrate=argP.baudrate, timeout=timeoutVal)
        serialPort = serial.Serial(port=comport, baudrate=baudrate, timeout=timeoutVal)
    except Exception as e:
        #updateStatus(index,None, "Writing RTC", progress, "Failed")
        print(f"An error occurred while opening Serial port in writeRTC: \n {e}")
        return False
    serialData = bytearray()
    status = False
    for packet, response in zip(packetsRTCWrite, responsesRTCWrite):
        if logEnable == True:
            #hex_string = ' '.join(format(byte, '02x') for byte in packet)
            print(f"TX - {packet().hex()}")
            #hex_string = ' '.join(format(byte, '02x') for byte in serialData)
            #print(f"RX - {hex_string}")
        serialPort.write(packet())
        serialData = readSerialData(serialPort, logEnable, 2)
        if len(serialData) == 0:
            #updateStatus(index,None, "Writing RTC", progress, "Failed")
            try:
                serialPort.close()
            except:
                pass
            return False
        [status, commandByte] = response([serialData, 1])
        if status == False:
            #updateStatus(index,None, "Writing RTC", progress, "Failed")
            try:
                serialPort.close()
            except:
                pass
            return False
        # time.sleep(round(random.uniform(0,2),2))
        progress = progress + 14
        #updateStatus(index,None, "Writing RTC", progress, "In progress")
        time.sleep(round(random.uniform(0,0.3),2))
    serialPort.close()
    #updateStatus(index,None, "Writing RTC", 100, "Success")
    return status