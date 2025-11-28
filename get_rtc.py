import serial
import time
from utils import *
from dlmsCommons import *


readBuildVersion = "7E A0 1C 00 02 04 01 FD 54 5B 1C E6 E6 00 C0 01 C1 00 01 00 00 60 80 08 FF 02 00 40 C4 7E"
readRTC2 = "7E A0 1C 00 02 04 01 FD 76 4B 1E E6 E6 00 C0 01 C1 00 08 00 80 61 00 01 FF 02 00 77 07 7E"

def getReadBuildVP(params=[]):
    # return bytes.fromhex(readBuildVersion)
    return readBuildVersion

def getReadRTC2(params=[]):
    # return bytes.fromhex(readRTC2)
    return readRTC2

# def getTimeStamp(params=[]):
#     commandByte = 0
#     ts_len = 0
#     ts = bytearray([])
#     status = False
#     try:
#         commandByte = params[0][8]
#         if params[1] == 1:
#             if params[0][17] == 0:
#                 status = True
#                 ts_len = params[0][18]
#                 ts = params[0][19:19+ts_len]
#     except Exception as e:
#         pass
#     return [status, commandByte, ts]

def getTimeStamp(params=None):
    """
    Extract timestamp from serial response parameters.
    
    Args:
        params: List containing [response_bytes, response_len]
    
    Returns:
        [status: bool, commandByte: int, timestamp: bytearray]
    """
    commandByte = 0
    ts_len = 0
    ts = bytearray()
    status = False
    
    if not params or len(params) < 2:
        return [status, commandByte, ts]
    
    try:
        response_bytes = params[0]
        response_len = params[1]
        
        # Validate response_bytes is bytes/bytearray and has enough data
        if not isinstance(response_bytes, (bytes, bytearray)) or len(response_bytes) < 20:
            return [status, commandByte, ts]
        
        commandByte = response_bytes[8]  # Command byte position
        
        if response_len == 1:  # Success response length
            if response_bytes[17] == 0:  # Status byte == 0 (success)
                # print(f"######### STATUS = TRUE ############")
                status = True
                ts_len = response_bytes[19]  # Timestamp length
                # Ensure we don't read beyond buffer
                actual_ts_len = min(ts_len, len(response_bytes) - 20)
                ts = bytearray(response_bytes[20:20 + actual_ts_len])
    
    except (IndexError, TypeError, ValueError) as e:
        print(f"getTimeStamp error: {e}")
        # Don't use bare pass - log the error for debugging

    # print(f"TS RESP = {ts}")
    
    return [status, commandByte, ts]


packets = [
    getDisconP,
    getSnrmP,
    getAarpP,
    getAssocP,
    getReadBuildVP,
    getReadRTC2,
    getDisconP
]

responses = [
    getResponseVoid,
    getResponseVoid,
    getResponseVoid,
    getResponse,
    getResponse,
    getTimeStamp,
    getResponseVoid
]

def getRTCTime(comport, baudrate=9600, timeoutval=5, logEnable = False):
    buffer = bytearray([])
    ts = bytearray([])
    try:
        #serialPort = serial.Serial(port=argP.port, baudrate=argP.baudrate, timeout=timeoutVal)
        serialPort = serial.Serial(port=comport, baudrate=baudrate, timeout=timeoutval)
    except Exception as e:
        print(f"An error occurred while opening Serial port in get_rtc: \n {e}")
        return False
    serialData = bytearray()
    status = False
    for packet, response in zip(packets, responses):
        if logEnable == True:
            #hex_string = ' '.join(format(byte, '02x') for byte in packet)
            # print(f"TX - {packet().hex()}")
            print(f"TX - {packet()}")
            #hex_string = ' '.join(format(byte, '02x') for byte in serialData)
            #print(f"RX - {hex_string}")
        serialPort.write(bytes.fromhex(packet()))
        serialData = readSerialData(serialPort, logEnable, 2)
        if len(serialData) == 0:
            try:
                serialPort.close()
            except:
                pass
            print("Timed out")
            return False
        [status, commandByte, buffer] = response([serialData, 1])
        if response == getTimeStamp:
            ts = buffer
        if status == False:
            try:
                serialPort.close()
            except:
                pass
            return False
    serialPort.close()

    print(f"RTC raw bytes = {ts}")
    year = int.from_bytes(ts[0:2], byteorder='big')
    month = ts[2]
    date = ts[3]
    weekday = ts[4]
    hour = ts[5]
    min = ts[6]
    sec = ts[7]
    # month = int.from_bytes(ts[2], byteorder='big')
    # date = int.from_bytes(ts[3], byteorder='big')
    # weekday = int.from_bytes(ts[4], byteorder='big')
    # hour = int.from_bytes(ts[5], byteorder='big')
    # min = int.from_bytes(ts[6], byteorder='big')
    # sec = int.from_bytes(ts[7], byteorder='big')
    print(f"{date}/{month}/{year} - {weekday} - {hour}:{min}:{sec}")
    unix_ts = convert_to_unix_timestamp(date, month, year, hour, min, sec)
    print(f"UNIX time = {unix_ts}")

    return [status, unix_ts]