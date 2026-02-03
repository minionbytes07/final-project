import sys
import os
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename

# -------------------------------
# FIX PYTHON PATH (VERY IMPORTANT)
# -------------------------------
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(PROJECT_ROOT)

# now Python can see ml/
from detect import detect, detect_from_file, detect_from_live_packets

# -------------------------------
# FLASK APP SETUP
# -------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(
    __name__,
    static_folder=BASE_DIR,
    static_url_path="",
    template_folder=BASE_DIR
)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Allowed file extensions
ALLOWED_EXTENSIONS = {'csv', 'txt'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# -------------------------------
# HOME PAGE
# -------------------------------
@app.route("/")
def home():
    with open(os.path.join(BASE_DIR, "index.html"), "r") as f:
        return f.read()

# -------------------------------
# DETECTION API - Static File
# -------------------------------
@app.route("/detect")
def run_detection():
    try:
        threshold = float(request.args.get("threshold", 0.6))
        results = detect(threshold)
        return jsonify(results)

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# -------------------------------
# FILE UPLOAD ENDPOINT
# -------------------------------
@app.route("/upload", methods=['POST'])
def upload_file():
    try:
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({"error": "No file selected"}), 400
        
        if not allowed_file(file.filename):
            return jsonify({"error": "File type not allowed. Use CSV or TXT"}), 400
        
        threshold = float(request.form.get("threshold", 0.6))
        
        # Save file
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Run detection on uploaded file
        results = detect_from_file(filepath, threshold)
        
        # Clean up
        try:
            os.remove(filepath)
        except:
            pass
        
        return jsonify(results)
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# -------------------------------
# REAL-TIME PACKET CAPTURE
# -------------------------------
@app.route("/capture")
def capture_packets():
    try:
        threshold = float(request.args.get("threshold", 0.6))
        duration = int(request.args.get("duration", 10))
        packet_count = int(request.args.get("packets", 50))
        
        results = detect_from_live_packets(threshold, duration, packet_count)
        return jsonify(results)
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# -------------------------------
# START SERVER
# -------------------------------
if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
