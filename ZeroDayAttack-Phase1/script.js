const slider = document.getElementById("threshold");
const thresholdValue = document.getElementById("threshold-value");
const sensitivityLabel = document.getElementById("sensitivity-label");
const loadingEl = document.getElementById("loading");
const loadingText = document.querySelector("#loading p") || document.createElement("p");
const runBtn = document.getElementById("runBtn");
const normalCount = document.getElementById("normal-count");
const anomalyCount = document.getElementById("anomaly-count");
const threatIndicator = document.getElementById("threat-indicator");
const fileInput = document.getElementById("fileInput");
const captureBtn = document.getElementById("captureBtn");

let chartInstance = null;

// Update threshold value and sensitivity label
slider.oninput = () => {
    const value = parseFloat(slider.value);
    thresholdValue.innerText = value.toFixed(2);
    
    if (value < 0.33) {
        sensitivityLabel.textContent = "High";
    } else if (value < 0.66) {
        sensitivityLabel.textContent = "Medium";
    } else {
        sensitivityLabel.textContent = "Low";
    }
};

function updateThreatIndicator(anomalies, total) {
    const percentage = total > 0 ? (anomalies / total) * 100 : 0;
    
    if (percentage === 0) {
        threatIndicator.innerHTML = '<span style="color: #10b981;">✓ No Threats Detected</span>';
    } else if (percentage < 10) {
        threatIndicator.innerHTML = `<span style="color: #f59e0b;">⚠ ${percentage.toFixed(1)}% Threats</span>`;
    } else {
        threatIndicator.innerHTML = `<span style="color: #ef4444;">🛑 ${percentage.toFixed(1)}% Threats</span>`;
    }
}

function createAnomalyChart(results) {
    const ctx = document.getElementById('anomalyChart');
    if (!ctx) return;

    const labels = results.map(r => `${r.index}`);
    const scores = results.map(r => r.score);
    const colors = results.map(r => r.status === "Anomaly" ? "#ef4444" : "#10b981");
    const thresholdLine = parseFloat(slider.value);

    if (chartInstance) {
        chartInstance.destroy();
    }

    chartInstance = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [
                {
                    label: 'Anomaly Score',
                    data: scores,
                    backgroundColor: colors,
                    borderColor: colors,
                    borderWidth: 0,
                    borderRadius: 4,
                },
                {
                    label: 'Threshold',
                    type: 'line',
                    data: Array(results.length).fill(thresholdLine),
                    borderColor: '#0066cc',
                    borderWidth: 2,
                    borderDash: [5, 5],
                    fill: false,
                    pointRadius: 0,
                    pointHoverRadius: 0,
                    tension: 0,
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: true,
                    position: 'top',
                    labels: {
                        padding: 15,
                        font: {
                            size: 12,
                            weight: '600'
                        },
                        color: '#666666'
                    }
                },
                tooltip: {
                    backgroundColor: 'rgba(0, 0, 0, 0.8)',
                    padding: 12,
                    titleFont: {
                        size: 13,
                        weight: '600'
                    },
                    bodyFont: {
                        size: 12
                    },
                    borderColor: '#e5e7eb',
                    borderWidth: 1,
                    displayColors: true,
                    callbacks: {
                        label: function(context) {
                            let label = context.dataset.label || '';
                            if (label) {
                                label += ': ';
                            }
                            if (context.parsed.y !== null) {
                                label += context.parsed.y.toFixed(4);
                            }
                            return label;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    max: 1.0,
                    grid: {
                        color: 'rgba(0, 0, 0, 0.05)',
                        drawBorder: false
                    },
                    ticks: {
                        color: '#999999',
                        font: {
                            size: 11
                        },
                        callback: function(value) {
                            return value.toFixed(2);
                        }
                    }
                },
                x: {
                    grid: {
                        display: false,
                        drawBorder: false
                    },
                    ticks: {
                        color: '#999999',
                        font: {
                            size: 10
                        },
                        maxTicksLimit: 10
                    }
                }
            }
        }
    });
}

function populateTable(results) {
    const tableBody = document.querySelector("#results tbody");
    tableBody.innerHTML = "";

    if (results.length === 0) {
        tableBody.innerHTML = '<tr><td colspan="4" class="no-data">No results available</td></tr>';
        return;
    }

    results.forEach(result => {
        const row = document.createElement("tr");
        
        let statusBadge = `<span class="status-normal">✓ Normal</span>`;
        let riskLevel = `<span class="risk-low">Low</span>`;
        
        if (result.status === "Anomaly") {
            statusBadge = `<span class="status-anomaly">⚠ Anomaly</span>`;
            
            const score = result.score;
            if (score > 0.7) {
                riskLevel = `<span class="risk-high">High</span>`;
            } else if (score > 0.5) {
                riskLevel = `<span class="risk-medium">Medium</span>`;
            } else {
                riskLevel = `<span class="risk-low">Low</span>`;
            }
        }
        
        row.innerHTML = `
            <td>${result.index}</td>
            <td>${result.score.toFixed(4)}</td>
            <td>${statusBadge}</td>
            <td>${riskLevel}</td>
        `;
        tableBody.appendChild(row);
    });
}

function updateStats(results) {
    const normal = results.filter(r => r.status === "Normal").length;
    const anomalies = results.filter(r => r.status === "Anomaly").length;
    
    normalCount.textContent = normal;
    anomalyCount.textContent = anomalies;
    
    // Update threat indicator
    updateThreatIndicator(anomalies, results.length);
    
    // Update stat bars
    const totalNormalBar = document.querySelector('.stat-box:nth-child(1) .stat-bar-fill');
    const totalAnomalyBar = document.querySelector('.stat-box:nth-child(2) .stat-bar-fill');
    
    if (results.length > 0) {
        const normalPercent = (normal / results.length) * 100;
        const anomalyPercent = (anomalies / results.length) * 100;
        
        totalNormalBar.style.width = normalPercent + '%';
        totalAnomalyBar.style.width = anomalyPercent + '%';
    }
}

async function runDetection() {
    const threshold = parseFloat(slider.value);
    
    runBtn.disabled = true;
    loadingEl.style.display = 'flex';
    
    try {
        const response = await fetch(`/detect?threshold=${threshold}`);
        const results = await response.json();
        
        if (results.error) {
            alert("Error: " + results.error);
        } else {
            createAnomalyChart(results);
            populateTable(results);
            updateStats(results);
        }
    } catch (error) {
        console.error("Error:", error);
        alert("Failed to run detection");
    } finally {
        loadingEl.style.display = 'none';
        runBtn.disabled = false;
    }
}

runBtn.addEventListener("click", runDetection);

// Allow Enter key to run detection
slider.addEventListener("keypress", (e) => {
    if (e.key === "Enter") runDetection();
});


document.addEventListener("DOMContentLoaded", () => {
    // Initialize with default state
    thresholdValue.textContent = "0.6";
    sensitivityLabel.textContent = "Medium";
    updateThreatIndicator(0, 0);
    
    // Add event listeners
    setupEventListeners();
});

function setupEventListeners() {
    // File upload handler
    const uploadButton = document.querySelector('.upload-button');
    if (uploadButton) {
        uploadButton.addEventListener('click', () => {
            fileInput.click();
        });
    }
    
    if (fileInput) {
        fileInput.addEventListener('change', handleFileUpload);
    }
    
    // Capture button
    if (captureBtn) {
        captureBtn.addEventListener('click', captureLivePackets);
    }
}

async function handleFileUpload(event) {
    const file = event.target.files[0];
    if (!file) return;
    
    const threshold = parseFloat(slider.value);
    const formData = new FormData();
    formData.append('file', file);
    formData.append('threshold', threshold);
    
    loadingEl.style.display = 'flex';
    loadingText.textContent = 'Processing uploaded file...';
    
    try {
        const response = await fetch('/upload', {
            method: 'POST',
            body: formData
        });
        
        const results = await response.json();
        
        if (results.error) {
            alert("Error: " + results.error);
        } else {
            createAnomalyChart(results);
            populateTable(results);
            updateStats(results);
        }
    } catch (error) {
        console.error("Error:", error);
        alert("Failed to upload file");
    } finally {
        loadingEl.style.display = 'none';
        fileInput.value = '';
    }
}

async function captureLivePackets() {
    const threshold = parseFloat(slider.value);
    
    captureBtn.disabled = true;
    loadingEl.style.display = 'flex';
    loadingText.textContent = 'Capturing live network packets...';
    
    try {
        const response = await fetch(`/capture?threshold=${threshold}&duration=10&packets=50`);
        const results = await response.json();
        
        if (results.error) {
            alert("Error: " + results.error + "\n\nNote: Live packet capture requires scapy library.\nInstall with: pip install scapy");
        } else {
            createAnomalyChart(results);
            populateTable(results);
            updateStats(results);
        }
    } catch (error) {
        console.error("Error:", error);
        alert("Failed to capture packets");
    } finally {
        loadingEl.style.display = 'none';
        captureBtn.disabled = false;
    }
}
