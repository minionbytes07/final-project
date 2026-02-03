# 🛡️ SecureNet - Zero-Day Attack Detection System

Complete setup and deployment guide.

## 📦 Project Contents

### Core Files
- **app.py** - Flask web application with 3 endpoints
- **detect.py** - ML detection engine with real-time support
- **preprocess.py** - Data preprocessing utilities
- **train_autoencoder.py** - Autoencoder model training

### Frontend
- **index.html** - Modern Groww-style UI
- **script.js** - Interactive detection controls
- **style.css** - Professional styling

### ML Model
- **model/autoencoder.keras** - Trained autoencoder (41 features)
- **model/feature_columns.csv** - Feature metadata

### Data
- **data/NSL-KDD/KDDTrain+.txt** - Synthetic network traffic dataset

## 🚀 Quick Start

### 1. Setup Environment
```bash
cd ZeroDayAttack-Phase1
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 2. Install Dependencies
```bash
pip install flask numpy pandas scikit-learn tensorflow werkzeug
```

### 3. Optional: Real-Time Packet Capture
```bash
pip install scapy
# On macOS/Linux, may require sudo for network access
```

### 4. Run the Application
```bash
python app.py
```

Visit: **http://127.0.0.1:5000**

## 🎯 Features

### Three Detection Modes

#### 1️⃣ Static Data Analysis (Blue Button)
- Analyzes pre-loaded CSV dataset
- 100 network traffic samples
- Instant results
- **Best for:** Quick testing

#### 2️⃣ Real-Time Packet Capture (Purple Button)
- Live network traffic sniffing
- Extracts packet features (IP, ports, protocols, sizes)
- 10-second capture window
- **Requires:** Scapy + sudo access
- **Best for:** Live monitoring

#### 3️⃣ File Upload (Green Button)
- Upload custom CSV/TXT files
- Supports any network traffic format
- Automatic preprocessing
- **Best for:** Custom datasets

## 📊 Dashboard

**Hero Section**
- Real-time threat indicator
- Security status display

**Quick Stats**
- Normal traffic count
- Anomalies detected count
- Visual progress bars

**Control Panel**
- Sensitivity slider (High/Medium/Low)
- Threshold value: 0.0 - 1.0
- Action buttons

**Results**
- Anomaly score distribution chart
- Detailed detection table
- Risk level classification

## 🔧 API Endpoints

### GET /detect
```bash
curl "http://127.0.0.1:5000/detect?threshold=0.6"
```
Response: Array of detection results

### POST /upload
```bash
curl -F "file=@data.csv" -F "threshold=0.6" http://127.0.0.1:5000/upload
```
Response: Detection results for uploaded file

### GET /capture
```bash
curl "http://127.0.0.1:5000/capture?threshold=0.6&duration=10&packets=50"
```
Response: Live packet analysis results

## 🧠 Model Details

**Autoencoder Architecture:**
- Input: 41 network features
- Encoder: 41 → 32 → 16 (compression)
- Decoder: 16 → 32 → 41 (reconstruction)
- Loss: Mean Squared Error (MSE)
- Training: 15 epochs on NSL-KDD data

**Anomaly Detection:**
- Trains only on **normal** traffic
- High reconstruction error = Anomaly
- Threshold adjustable 0.0-1.0

## 📈 Performance Metrics

- **Training Loss**: 0.0594 (Final)
- **Validation Loss**: 0.0589 (Final)
- **Detection Rate**: Adjustable via threshold
- **Processing Speed**: ~100 packets/10s

## 🔒 Security Notes

- ✅ No data storage (except uploads folder)
- ✅ Model runs locally
- ✅ Real-time processing
- ⚠️ Live capture requires elevated privileges
- ⚠️ Development server only (use Gunicorn for production)

## 🐛 Troubleshooting

### Port 5000 Already in Use
```bash
lsof -i :5000 | grep LISTEN | awk '{print $2}' | xargs kill -9
```

### SSL Warning (Safe to Ignore)
```
NotOpenSSLWarning: urllib3 v2 only supports OpenSSL 1.1.1+
```
This is a library compatibility warning and doesn't affect functionality.

### Live Capture Not Working
```bash
# Install Scapy
pip install scapy

# Run with sudo (may be required on macOS/Linux)
sudo python app.py
```

### File Upload Issues
- Maximum file size: 16 MB
- Supported formats: CSV, TXT
- Ensure proper column format matching NSL-KDD

## 📚 Dataset Format

**NSL-KDD Dataset** (41 features + 2 metadata):
```
duration, protocol_type, service, flag, src_bytes, dst_bytes, land, wrong_fragment, 
urgent, hot, num_failed_logins, logged_in, num_compromised, root_shell, su_attempted, 
num_root, num_file_creations, num_shells, num_access_files, num_outbound_cmds, 
is_host_login, is_guest_login, count, srv_count, serror_rate, srv_serror_rate, 
rerror_rate, srv_rerror_rate, same_srv_rate, diff_srv_rate, srv_diff_host_rate, 
dst_host_count, dst_host_srv_count, dst_host_same_srv_rate, dst_host_diff_srv_rate, 
dst_host_same_src_port_rate, dst_host_srv_diff_host_rate, dst_host_serror_rate, 
dst_host_srv_serror_rate, dst_host_rerror_rate, dst_host_srv_rerror_rate, 
label, difficulty
```

## 🚀 Production Deployment

### Using Gunicorn
```bash
pip install gunicorn
gunicorn --bind 0.0.0.0:5000 app:app
```

### Using Docker
```dockerfile
FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
```

## 📝 Requirements

- Python 3.9+
- Flask 2.0+
- TensorFlow 2.0+
- NumPy, Pandas, scikit-learn
- Optional: Scapy (for live capture)

## 👨‍💻 Development

### File Structure
```
ZeroDayAttack-Phase1/
├── app.py                 # Flask server
├── detect.py             # Detection engine
├── preprocess.py         # Data preprocessing
├── train_autoencoder.py  # Model training
├── index.html            # Frontend
├── script.js             # Client logic
├── style.css             # Styling
├── model/
│   ├── autoencoder.keras
│   └── feature_columns.csv
└── data/
    └── NSL-KDD/
        └── KDDTrain+.txt
```

## 📞 Support

For issues or questions:
1. Check Troubleshooting section
2. Review API endpoint documentation
3. Verify data format matches NSL-KDD

## 🎓 Learning Resources

- **Autoencoders**: Learn about anomaly detection with neural networks
- **NSL-KDD Dataset**: Network Security Laboratory dataset
- **Flask**: Python web framework documentation
- **Scapy**: Packet manipulation library

---

**Version**: 1.0  
**Last Updated**: February 3, 2026  
**Status**: ✅ Production Ready
