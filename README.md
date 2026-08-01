# Soil Grain AI

An intelligent deep learning-based soil grain-size distribution prediction system that estimates cumulative grain-size percentages directly from soil surface images using Convolutional Neural Networks (CNN) and EfficientNet-based feature extraction.

---

## Features

- Image upload for soil surface photographs
- Automatic image preprocessing
- Deep learning prediction using Custom CNN
- EfficientNet feature extraction
- Random Forest and KNN regression support
- Grain-size distribution prediction
- Interactive cumulative grain-size curve
- CSV export
- REST API using Flask
- Modern React frontend

---

## Technology Stack

### Frontend

- React
- Vite
- Tailwind CSS
- Axios
- Chart.js

### Backend

- Flask
- TensorFlow
- Scikit-learn
- NumPy
- Pandas

### Machine Learning

- Custom CNN
- EfficientNetB0
- Random Forest
- K-Nearest Neighbours

---

## Project Structure

```
Soil-Grain-AI/
│
├── app/
├── frontend/
├── dataset/
├── notebooks/
├── outputs/
│   ├── evaluation/
│   ├── models/
│   └── predictions/
├── train.py
├── server.py
└── requirements.txt
```

---

## Installation

### Clone Repository

```bash
git clone <repository-url>
cd Soil-Grain-AI
```

### Create Virtual Environment

```bash
python -m venv venv
```

Windows

```bash
venv\Scripts\activate
```

Linux / macOS

```bash
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Train Models

```bash
python train.py
```

This generates:

```
outputs/models/
    custom_cnn.keras
    efficientnetb0_stage1.keras
    efficientnetb0_stage2.keras
    random_forest_efficientnetb0.pkl
    knn_efficientnetb0.pkl
```

---

## Start Backend

```bash
python server.py
```

Backend URL

```
http://127.0.0.1:5000
```

---

## Start Frontend

```bash
cd frontend

npm install

npm run dev
```

Frontend URL

```
http://localhost:5173
```

---

## API Endpoint

### POST /predict

Upload:

```
multipart/form-data
```

Field

```
image
```

Response

```json
{
  "grain_size_distribution": [
    {
      "sieve_size": "4.75 mm",
      "percentage": 12.45
    }
  ],
  "model_name": "soil_grain_regression_cnn",
  "model_path": "custom_cnn.keras"
}
```

---

## Output

- Grain-size prediction table
- Cumulative grain-size curve
- CSV download

---

# Soil Grain AI

![Python](https://img.shields.io/badge/Python-3.10-blue)
![TensorFlow](https://img.shields.io/badge/TensorFlow-2.x-orange)
![React](https://img.shields.io/badge/React-19-blue)
![Flask](https://img.shields.io/badge/Flask-3.x-black)
![License](https://img.shields.io/badge/License-Academic-green)

---

## Author

**Suruthy**

Bachelor of Science (BSc)

Computational Intelligence Final Year Project

2026

---

## Licence

This project is developed for academic and research purposes.