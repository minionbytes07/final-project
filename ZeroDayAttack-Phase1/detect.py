import os
import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.preprocessing import MinMaxScaler, LabelEncoder
from collections import defaultdict
import socket

BASE_DIR = os.path.dirname(__file__)

MODEL_PATH = os.path.join(BASE_DIR, "model", "autoencoder.keras")
FEATURES_PATH = os.path.join(BASE_DIR, "model", "feature_columns.csv")
DATA_PATH = os.path.join(BASE_DIR, "data", "NSL-KDD", "KDDTrain+.txt")
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Load the trained model
try:
    model = tf.keras.models.load_model(MODEL_PATH)
    print(f"✅ Model loaded from {MODEL_PATH}")
except Exception as e:
    print(f"❌ Error loading model: {e}")
    model = None

# Load feature columns
try:
    feature_columns = pd.read_csv(FEATURES_PATH, header=None)[0].tolist()
except Exception as e:
    print(f"⚠️ Could not load feature columns: {e}")
    feature_columns = None

COLUMNS = [
    "duration","protocol_type","service","flag","src_bytes","dst_bytes","land",
    "wrong_fragment","urgent","hot","num_failed_logins","logged_in",
    "num_compromised","root_shell","su_attempted","num_root",
    "num_file_creations","num_shells","num_access_files","num_outbound_cmds",
    "is_host_login","is_guest_login","count","srv_count","serror_rate",
    "srv_serror_rate","rerror_rate","srv_rerror_rate","same_srv_rate",
    "diff_srv_rate","srv_diff_host_rate","dst_host_count","dst_host_srv_count",
    "dst_host_same_srv_rate","dst_host_diff_srv_rate",
    "dst_host_same_src_port_rate","dst_host_srv_diff_host_rate",
    "dst_host_serror_rate","dst_host_srv_serror_rate",
    "dst_host_rerror_rate","dst_host_srv_rerror_rate",
    "label","difficulty"
]

def preprocess_data(df):
    """Preprocess data for anomaly detection"""
    try:
        # Label encode categorical columns
        for col in ["protocol_type", "service", "flag"]:
            if col in df.columns:
                le = LabelEncoder()
                df[col] = le.fit_transform(df[col])
        
        # Normalize features
        scaler = MinMaxScaler()
        features = df.drop(columns=["label", "difficulty"], errors="ignore")
        df[features.columns] = scaler.fit_transform(features)
        
        return df
    except Exception as e:
        print(f"⚠️ Preprocessing error: {e}")
        return df

def detect(threshold=0.5):
    """Detect anomalies in network traffic data"""
    results = []
    
    if model is None:
        return {"error": "Model not loaded"}
    
    try:
        # Load test data
        if os.path.exists(DATA_PATH):
            df = pd.read_csv(DATA_PATH, names=COLUMNS)
        else:
            return {"error": f"Data file not found: {DATA_PATH}"}
        
        # Preprocess data
        df = preprocess_data(df)
        
        # Get features for prediction
        X = df.drop(columns=["label", "difficulty"], errors="ignore").astype("float32")
        
        # Limit to 100 samples to avoid RAM issues
        X = X.head(100).values
        
        # Get predictions from model
        predictions = model.predict(X, verbose=0)
        
        # Calculate reconstruction error (MSE) for each sample
        mse = np.mean(np.square(X - predictions), axis=1)
        
        # Create results
        for i, score in enumerate(mse):
            results.append({
                "index": int(i),
                "score": float(score),
                "status": "Anomaly" if score > threshold else "Normal"
            })
        
        return results
    
    except Exception as e:
        return {"error": f"Detection error: {str(e)}"}


def detect_from_file(file_path, threshold=0.5):
    """Detect anomalies from uploaded CSV file"""
    results = []
    
    if model is None:
        return {"error": "Model not loaded"}
    
    try:
        if not os.path.exists(file_path):
            return {"error": f"File not found: {file_path}"}
        
        # Load uploaded file
        df = pd.read_csv(file_path, names=COLUMNS)
        
        # Preprocess data
        df = preprocess_data(df)
        
        # Get features for prediction
        X = df.drop(columns=["label", "difficulty"], errors="ignore").astype("float32")
        
        # Limit to 100 samples
        X = X.head(100).values
        
        # Get predictions
        predictions = model.predict(X, verbose=0)
        mse = np.mean(np.square(X - predictions), axis=1)
        
        # Create results
        for i, score in enumerate(mse):
            results.append({
                "index": int(i),
                "score": float(score),
                "status": "Anomaly" if score > threshold else "Normal"
            })
        
        return results
    
    except Exception as e:
        return {"error": f"File detection error: {str(e)}"}


def capture_network_packets(duration=10, packet_count=100):
    """Capture real-time network packets (requires scapy)"""
    try:
        from scapy.all import sniff, IP, TCP, UDP
        
        packets_data = []
        packet_counter = [0]  # Use list to modify in nested function
        
        def packet_callback(pkt):
            if packet_counter[0] >= packet_count:
                return
            
            try:
                packet_features = extract_packet_features(pkt)
                if packet_features:
                    packets_data.append(packet_features)
                    packet_counter[0] += 1
            except:
                pass
        
        # Start packet capture
        sniff(prn=packet_callback, timeout=duration, store=False)
        
        if not packets_data:
            return {"error": "No packets captured"}
        
        return packets_data
    
    except ImportError:
        return {"error": "Scapy not installed. Install with: pip install scapy"}
    except Exception as e:
        return {"error": f"Packet capture error: {str(e)}"}


def extract_packet_features(pkt):
    """Extract features from a network packet"""
    try:
        from scapy.all import IP, TCP, UDP, Raw
        
        features = {}
        
        if IP in pkt:
            ip_layer = pkt[IP]
            features['src_ip'] = str(ip_layer.src)
            features['dst_ip'] = str(ip_layer.dst)
            features['protocol'] = ip_layer.proto
            features['packet_length'] = len(pkt)
            
            if TCP in pkt:
                tcp_layer = pkt[TCP]
                features['src_port'] = tcp_layer.sport
                features['dst_port'] = tcp_layer.dport
                features['flags'] = tcp_layer.flags
                features['seq'] = tcp_layer.seq
                features['ack'] = tcp_layer.ack
            elif UDP in pkt:
                udp_layer = pkt[UDP]
                features['src_port'] = udp_layer.sport
                features['dst_port'] = udp_layer.dport
            
            if Raw in pkt:
                features['payload_size'] = len(pkt[Raw].load)
            else:
                features['payload_size'] = 0
            
            return features
        
        return None
    
    except Exception as e:
        return None


def detect_from_live_packets(threshold=0.5, duration=10, packet_count=50):
    """Detect anomalies from live network traffic"""
    if model is None:
        return {"error": "Model not loaded"}
    
    try:
        # Capture packets
        packets_data = capture_network_packets(duration, packet_count)
        
        if isinstance(packets_data, dict) and "error" in packets_data:
            return packets_data
        
        if not packets_data:
            return {"error": "No network packets captured"}
        
        # Convert packet features to DataFrame
        df = pd.DataFrame(packets_data)
        
        # Fill missing values
        df = df.fillna(0)
        
        # Select only numeric columns for analysis
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        X = df[numeric_cols].astype("float32").values
        
        if X.shape[0] == 0:
            return {"error": "No valid packet data to analyze"}
        
        # Normalize
        scaler = MinMaxScaler()
        X = scaler.fit_transform(X)
        
        # Pad or truncate to match model input
        expected_features = 41  # NSL-KDD feature count
        if X.shape[1] < expected_features:
            # Pad with zeros
            X = np.pad(X, ((0, 0), (0, expected_features - X.shape[1])), mode='constant')
        elif X.shape[1] > expected_features:
            # Truncate
            X = X[:, :expected_features]
        
        # Get predictions
        predictions = model.predict(X, verbose=0)
        mse = np.mean(np.square(X - predictions), axis=1)
        
        # Create results
        results = []
        for i, score in enumerate(mse):
            results.append({
                "index": int(i),
                "score": float(score),
                "status": "Anomaly" if score > threshold else "Normal",
                "source_ip": packets_data[i].get('src_ip', 'Unknown') if i < len(packets_data) else 'Unknown'
            })
        
        return results
    
    except Exception as e:
        return {"error": f"Live detection error: {str(e)}"}
