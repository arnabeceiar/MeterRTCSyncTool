from utils import *
import time
import asyncio


disconP = "7E A0 0A 00 02 04 01 FD 53 E0 85 7E"
snrm = "7E A0 23 00 02 04 01 FD 93 56 61 81 80 14 05 02 27 0F 06 02 27 0F 07 04 00 00 00 01 08 04 00 00 00 01 BA E4 7E"
aarp = "7E A0 4F 00 02 04 01 FD 10 DA C2 E6 E6 00 60 3E A1 09 06 07 60 85 74 05 08 01 01 8A 02 07 80 8B 07 60 85 74 05 08 02 02 AC 12 80 10 31 31 31 31 31 31 31 31 31 31 31 31 31 31 31 31 BE 10 04 0E 01 00 00 00 06 5F 1F 04 00 1C FF 3F 27 0F AD 12 7E"
assoc = "7E A0 2E 00 02 04 01 FD 32 9A FB E6 E6 00 C3 01 C1 00 0F 00 00 28 00 00 FF 01 01 09 10 FC 91 AE 8C 11 D3 8D 3E 50 19 91 CF D4 30 79 AF D3 D1 7E"

def getDisconP(params=[]):
    return disconP

def getSnrmP(params=[]):
    return snrm

def getAarpP(params=[]):
    return aarp

def getAssocP(params=[]):
    return assoc


def getNextIFControlByte(last_byte):
    control_byte = last_byte
    scnt = (control_byte & 0b00001110) >> 1  # Extract bits 1-3
    # print("Present scnt =", scnt)
    scnt += 1  # Increment scnt
    scnt &= 0b111  # Ensure only the last 3 bits are used
    # print("Next scnt =", scnt)
    # Clear the previous scnt bits before setting the new value
    control_byte &= 0b11110001  # Clear bits 1-3
    control_byte |= (scnt << 1)  # Set the new scnt
    return control_byte

def getTypeLengthFrame(len):
    typeLen = 0
    typeLen = (0xA << 12)
    len = len & 0b11111111111
    typeLen |= len
    return typeLen.to_bytes(2, byteorder='big')

def makeIFrame(last_byte, data):
    #makeSrcDstAddr() # For future use
    addressFrame = bytearray([0,2,4,1,253])
    controlByte = getNextIFControlByte(last_byte)
    payloadFrame = bytearray([230,230,0]) + data
    totalPayloadLen = 2 + len(addressFrame) + 3 + len(payloadFrame) + 2
    headerFrame = getTypeLengthFrame(totalPayloadLen) + addressFrame + bytearray([controlByte])
    hcs = calc_cosem_crc16(headerFrame)
    headerFrame = headerFrame + hcs.to_bytes(2, byteorder='little')
    pduFrame = headerFrame + payloadFrame
    pduCRC = calc_cosem_crc16(pduFrame)
    pduFrame = pduFrame + pduCRC.to_bytes(2, byteorder='little')
    pduFrame = bytearray([126]) + pduFrame + bytearray([126])
    return pduFrame




# async def getResponseDelayed(params=[]):
#     """
#     Async version of getResponseDelayed.
#     Replaces time.sleep(3) with await asyncio.sleep(3).
#     Returns [status, commandByte, bytearray()] as before.
#     """
#     await asyncio.sleep(3)  # non-blocking delay
#     commandByte = 0
#     status = False
#     try:
#         commandByte = params[0][8]
#         if params[1] == 1:
#             if params[0][17] == 0:
#                 status = True
#     except Exception:
#         pass
#     return [status, commandByte, bytearray()]


# async def getResponse(params=[]):
#     """
#     Async version of getResponse.
#     Same logic as original but async, so suitable in async pipelines.
#     """
#     commandByte = 0
#     status = False
#     try:
#         commandByte = params[0][8]
#         if params[1] == 1:
#             if params[0][17] == 0:
#                 status = True
#     except Exception:
#         pass
#     return [status, commandByte, bytearray()]


# async def getResponseVoid(params=[]):
#     """
#     Async version of getResponseVoid.
#     Always returns True status and commandByte.
#     """
#     commandByte = 0
#     try:
#         commandByte = params[0][8]
#     except Exception:
#         pass
#     return [True, commandByte, bytearray()]


def getResponseDelayed(params=[]):
    # 1st item should always be received data packet
    # 2nd item should always be 1 -> response 0 -> no response
    time.sleep(3)
    commandByte = 0
    status = False
    try:
        commandByte = params[0][8]
        if params[1] == 1:
            if params[0][17] == 0:
                status = True
    except Exception as e:
        pass
    return [status, commandByte, bytearray()]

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
    return [status, commandByte, bytearray()]

def getResponseVoid(params=[]):
    commandByte = 0
    try:   
        commandByte = params[0][8]
    except Exception as e:
        pass
    return [True, commandByte, bytearray()]

#For FWActVerify
def getTimeInDLMSFormat(dateTimeStr):
    year = dateTimeStr.year
    month = dateTimeStr.month
    day = dateTimeStr.day
    day_of_week = 255#dateTimeStr.isoweekday() 
    
    #print("Day of week = ",day_of_week)
    hour = dateTimeStr.hour
    minute = dateTimeStr.minute
    second = dateTimeStr.second
    #print(f"Year={year},month={month},day={day},hour={hour},min={minute},sec={second}")
    # Pack the data into a bytearray
    data = struct.pack('>HBBBBBB', year, month, day, day_of_week, hour, minute, second)
    trails = bytearray([255,128,0,0])
    dataBytes = data + trails
    return dataBytes

