from flask import Flask, render_template, request
import joblib
import numpy as np
import os

app = Flask(__name__)

# Load Model and Scaler
MODEL_PATH = os.path.join('model', 'breast_cancer_model.pkl')
SCALER_PATH = os.path.join('model', 'scaler.pkl')

try:
    model = joblib.load(MODEL_PATH)
    scaler = joblib.load(SCALER_PATH)
    print("Model and Scaler loaded successfully.")
except FileNotFoundError:
    print("Error: Model or Scaler file not found. Please train the model first.")
    model = None
    scaler = None

@app.route('/', methods=['GET', 'POST'])
def index():
    prediction_text = ""
    result_class = ""
    
    if request.method == 'POST':
        if not model or not scaler:
            return render_template('index.html', prediction_text="Error: Model not loaded.", result_class="error")
        
        try:
            # Get values from form
            features = [
                float(request.form['radius_mean']),
                float(request.form['texture_mean']),
                float(request.form['perimeter_mean']),
                float(request.form['area_mean']),
                float(request.form['smoothness_mean'])
            ]
            
            # Preprocess
            features_array = np.array([features])
            features_scaled = scaler.transform(features_array)
            
            # Predict
            prediction = model.predict(features_scaled)[0]
            
            # Decode Recommendation: 0 = Malignant, 1 = Benign
            # (Based on sklearn breast_cancer dataset target names: class 0 is malignant, class 1 is benign)
            if prediction == 0:
                prediction_text = "Prediction: Malignant (Cancerous)"
                result_class = "malignant"
            else:
                prediction_text = "Prediction: Benign (Non-Cancerous)"
                result_class = "benign"
            
        except ValueError:
            prediction_text = "Error: Please enter valid numerical values."
            result_class = "error"
        except Exception as e:
            prediction_text = f"Error: {str(e)}"
            result_class = "error"

    return render_template('index.html', prediction_text=prediction_text, result_class=result_class)

if __name__ == '__main__':
    app.run(debug=True)
