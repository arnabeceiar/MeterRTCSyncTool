# #!/usr/bin/env python3
# # -*- coding: utf-8 -*-
# import sys
# import os

# # === CRITICAL: Fix ALL Windows Charmap Errors ===
# if sys.platform.startswith('win'):
#     # Force UTF-8 for stdout/stderr
#     sys.stdout.reconfigure(encoding='utf-8')
#     sys.stderr.reconfigure(encoding='utf-8')
    
#     # Set environment variables
#     os.environ['PYTHONIOENCODING'] = 'utf-8'
#     os.environ['PYTHONUTF8'] = '1'

# # Force UTF-8 mode globally
# import locale
# locale.setlocale(locale.LC_ALL, 'en_US.UTF-8')

import threading
import time
import webview
from flask import Flask, render_template, jsonify, request
import requests
import serial.tools.list_ports
from get_rtc import getRTCTime
from sync_rtc import *

app = Flask(__name__)

# Simulated device RTC (replace with your proprietary commands)
device_rtc_time = int(time.time())


# GLOBAL VARIABLE to store selected COM port
selected_com_port = None


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/get_com_ports')
def get_com_ports():
    ports = serial.tools.list_ports.comports()
    port_list = [port.device for port in ports]
    return jsonify({'ports': port_list})



@app.route('/api/set_comport', methods=['POST'])
def set_comport():
    """Set selected COM port globally"""
    global selected_com_port
    try:
        data = request.get_json()
        port = data.get('port')
        
        if not port:
            return jsonify({'success': False, 'error': 'No port provided'})
        
        selected_com_port = port
        print(f"✅ Selected COM port: {selected_com_port}")  # Debug log
        
        return jsonify({
            'success': True, 
            'port': selected_com_port,
            'message': f'COM port set to {port}'
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})



@app.route('/api/read_rtc')
def read_rtc():
    """Read RTC from device"""
    print(f"RTC API called at backend with port = {selected_com_port}")
    global device_rtc_time
    try:
        # Replace with your proprietary READ RTC command
        [status, device_rtc_time] = getRTCTime(selected_com_port)
        device_rtc_time += 1  # Simulate tick
        return jsonify({
            'success': True,
            'datetime': device_rtc_time,
            'device_time': time.ctime(device_rtc_time)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})



@app.route('/api/sync_rtc', methods=['POST'])
def sync_rtc():
    """Sync RTC to device - ROBUST NoneType handling"""
    print("RTC Sync API Called")
    
    try:
        # ✅ STEP 1: Safely get JSON data
        data = request.get_json()
        print(f"RAW DATA RECEIVED: {data}")
        
        if not data:
            print("❌ No JSON data received")
            return jsonify({
                'success': False, 
                'error': 'No data provided'
            }), 400
        
        # ✅ STEP 2: Extract & validate datetime
        raw_datetime = data.get('datetime')
        print(f"Raw datetime: {raw_datetime} (type: {type(raw_datetime)})")
        
        if raw_datetime is None:
            print("❌ datetime is None")
            return jsonify({
                'success': False, 
                'error': 'No datetime provided'
            }), 400
        
        # ✅ STEP 3: Handle string vs number
        if isinstance(raw_datetime, str):
            if not raw_datetime.strip():
                print("❌ Empty string datetime")
                return jsonify({
                    'success': False, 
                    'error': 'Empty datetime provided'
                }), 400
            try:
                target_time = int(float(raw_datetime.strip()))
            except (ValueError, TypeError) as e:
                print(f"❌ Invalid string datetime '{raw_datetime}': {e}")
                return jsonify({
                    'success': False, 
                    'error': f'Invalid datetime format: {raw_datetime}'
                }), 400
        elif isinstance(raw_datetime, (int, float)):
            target_time = int(raw_datetime)
        else:
            print(f"❌ Unexpected datetime type: {type(raw_datetime)}")
            return jsonify({
                'success': False, 
                'error': f'Invalid datetime type: {type(raw_datetime).__name__}'
            }), 400
        
        print(f"✅ Parsed target_time: {target_time}")
        
        # ✅ STEP 4: Validate reasonable time range
        if target_time < 0 or target_time > 2**31 - 1:
            print(f"❌ Unrealistic timestamp: {target_time}")
            return jsonify({
                'success': False, 
                'error': 'Timestamp out of valid range'
            }), 400
        
        # ✅ STEP 5: Your business logic (SAFE NOW)
        global device_rtc_time
        device_rtc_time = target_time
        
        # Check COM port
        if not selected_com_port:
            print("❌ No COM port selected")
            return jsonify({
                'success': False, 
                'error': 'No COM port selected'
            }), 400
        
        status = syncRTCwithGivenTime(selected_com_port, target_time, 9600, 10, True)
        print(f"Device sync result: {status}")
        
        # ✅ STEP 6: Success response
        return jsonify({
            'success': status,
            'synced_time': target_time,
            'human_time': datetime.datetime.fromtimestamp(target_time).strftime('%Y-%m-%d %H:%M:%S')
        })
        
    except Exception as e:
        print(f"❌ UNEXPECTED ERROR: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False, 
            'error': 'Internal server error'
        }), 500



# @app.route('/api/sync_rtc', methods=['POST'])
# def sync_rtc():
#     """Sync RTC to device"""
#     print(f"RTC Sync API Called")
#     status = False
#     try:
#         data = request.get_json()
#         # print(f"data = {data}")
#         print(f"RAW DATA RECEIVED: {data}")  # DEBUG
#         print(f"Type: {type(data)}, datetime: {data.get('datetime')}, type: {type(data.get('datetime'))}")
#         target_time = int(data.get('datetime', time.time()))

#         print(f"target time = {target_time}")
        
#         # Replace with your proprietary WRITE RTC command
#         global device_rtc_time
#         device_rtc_time = target_time

#         status = syncRTCwithGivenTime(selected_com_port, target_time, 9600, 10, True)
        
#         return jsonify({
#             'success': status,
#             'synced_time': target_time
#         })
#     except Exception as e:
#         return jsonify({'success': False, 'error': str(e)})


def run_flask():
    """Flask background server"""
    app.run(host='127.0.0.1', port=5020, debug=False, use_reloader=False)

def main():
    # Start Flask
    flask_thread = threading.Thread(target=run_flask, daemon=True)
    flask_thread.start()
    time.sleep(1.5)  # Wait for Flask startup
    
    # ✅ FIXED: Use js_api= parameter instead of expose_api()
    # api = RTCAPI()
    window = webview.create_window(
        '🕐 RTC Sync Tool',
        'http://127.0.0.1:5020/',
        width=520,
        height=700,
        resizable=True,
        # js_api=api  # ← This exposes the API to JavaScript
    )
    
    webview.start(debug=False)

if __name__ == '__main__':
    main()
