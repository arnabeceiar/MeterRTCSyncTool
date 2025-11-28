from get_rtc import getRTCTime
from sync_rtc import *

comportname = 'COM4'
[status, unixTime] =  getRTCTime(comportname, 9600,5, False)

getDLMSTimeFromUnixTime(unixTime)
print(f"Now syncing .....")
syncRTCwithGivenTime(comportname, unixTime, 9600, 10, True)