from flask import Flask, jsonify
import os
import threading
import sys

# Add NIDS path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../nids prot-2/src')))

try:
    from nids import NetworkIDS
    NIDS_AVAILABLE = True
except ImportError as e:
    print(f"ERROR: Could not import NIDS: {e}")
    NIDS_AVAILABLE = False

app = Flask(__name__)

# Global variable to hold the NIDS instance and thread
nids_instance = None
nids_thread = None

@app.route('/')
def index():
    # Serve index.html from the same directory as app.py
    html_file = os.path.join(os.path.dirname(__file__), 'index.html')
    try:
        with open(html_file, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        return """
        <html>
        <body>
            <h1>ERROR: index.html not found!</h1>
            <p>Make sure index.html is in the same folder as app.py</p>
            <p>Looking for: {}</p>
        </body>
        </html>
        """.format(html_file), 404

@app.route('/run_detection')
def run_detection():
    global nids_instance, nids_thread
    
    if not NIDS_AVAILABLE:
        return jsonify({'result': 'ERROR: NIDS module not found!'})
    
    if nids_thread and nids_thread.is_alive():
        return jsonify({'result': 'Detection is already running.'})
    
    def run_nids():
        global nids_instance
        try:
            print("\n=== Starting NIDS ===")
            nids_instance = NetworkIDS(cli_mode=True)
            nids_instance.run()
        except Exception as e:
            print(f"ERROR in NIDS: {e}")
            import traceback
            traceback.print_exc()
    
    nids_thread = threading.Thread(target=run_nids, daemon=True)
    nids_thread.start()
    print("=== NIDS Thread Started ===\n")
    
    return jsonify({'result': 'Detection started!'})

@app.route('/stop_detection')
def stop_detection():
    global nids_instance
    if nids_instance:
        nids_instance.stop()
        return jsonify({'status': 'Detection stopped!'})
    else:
        return jsonify({'status': 'Detection was not running.'})

@app.route('/logs')
def show_logs():
    log_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '../nids prot-2/logs/intrusion_detection.log'))
    
    if os.path.exists(log_path):
        try:
            with open(log_path, 'r', encoding='utf-8') as f:
                logs = f.read()
            return jsonify({'logs': logs if logs else 'Log file is empty.'})
        except Exception as e:
            return jsonify({'logs': f'Error reading logs: {str(e)}'})
    else:
        return jsonify({'logs': 'No logs found. Start detection first.'})

@app.route('/alerts')
def show_alerts():
    log_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '../nids prot-2/logs/intrusion_detection.log'))
    
    if os.path.exists(log_path):
        try:
            with open(log_path, 'r', encoding='utf-8') as f:
                logs = f.readlines()
            alerts = [line for line in logs if 'ALERT' in line]
            return jsonify({'alerts': ''.join(alerts) if alerts else 'No alerts found.'})
        except Exception as e:
            return jsonify({'alerts': f'Error reading alerts: {str(e)}'})
    else:
        return jsonify({'alerts': 'No alerts found.'})

if __name__ == '__main__':
    print("\n" + "="*60)
    print("NIDS Dashboard Starting...")
    print("="*60)
    print(f"App location: {os.path.dirname(os.path.abspath(__file__))}")
    print(f"NIDS Available: {NIDS_AVAILABLE}")
    print(f"Log path: {os.path.abspath(os.path.join(os.path.dirname(__file__), '../nids prot-2/logs/intrusion_detection.log'))}")
    
    # Check if index.html exists
    html_file = os.path.join(os.path.dirname(__file__), 'index.html')
    if os.path.exists(html_file):
        print(f"✅ index.html found")
    else:
        print(f"❌ index.html NOT FOUND - create it in the same folder as app.py!")
    
    print("="*60 + "\n")
    
    app.run(debug=True, host='127.0.0.1', port=5000, use_reloader=False)