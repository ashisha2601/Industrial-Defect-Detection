import torch
import numpy as np
import os
from PIL import Image
import io
import base64
from flask import Flask, request, jsonify
from flask_cors import CORS

# --- Import your custom modules ---
from mvtec_autoencoder import Autoencoder, transform, DEVICE
from impact_predictor import create_and_train_lstm

# --- Initialize the Flask App ---
app = Flask(__name__)
CORS(app) # Enable Cross-Origin Resource Sharing to allow React to call the API

# --- Load Models and Data (Do this once on startup) ---
print("--- Loading models and data, please wait... ---")
LSTM_MODEL, SCALER, X_TEST, Y_TEST = create_and_train_lstm()
if LSTM_MODEL is None:
    print("❌ FATAL ERROR: Could not load or train the LSTM model. The server cannot start.")
    exit()

# --- Find a realistic baseline sequence ---
print("--- Finding a realistic baseline scenario... ---")
healthy_indices = np.where(Y_TEST == 0)[0]
healthy_sequences = X_TEST[healthy_indices]
healthy_predictions = LSTM_MODEL.predict(healthy_sequences, verbose=0).flatten()
on_the_edge_index = healthy_indices[np.argmax(healthy_predictions)]
HEALTHY_SEQUENCE_BASELINE = X_TEST[on_the_edge_index:on_the_edge_index+1]

print("✅ All models and data loaded successfully. Server is ready.")

def analyze_defect(model_path, image_bytes):
    """
    Analyzes an image and returns the defect score as a percentage and the defect mask image.
    """
    autoencoder_model = Autoencoder().to(DEVICE)
    autoencoder_model.load_state_dict(torch.load(model_path, map_location=DEVICE))
    autoencoder_model.eval()

    img = Image.open(io.BytesIO(image_bytes)).convert('RGB')
    img_tensor = transform(img).unsqueeze(0).to(DEVICE)

    with torch.no_grad():
        reconstruction = autoencoder_model(img_tensor)
        
        error_map = torch.mean((reconstruction - img_tensor)**2, dim=1).squeeze().cpu().numpy()
        error_map_normalized = (error_map - error_map.min()) / (error_map.max() - error_map.min() + 1e-8)
        
        threshold = 0.15
        defect_mask_array = (error_map_normalized > threshold).astype(np.uint8) * 255
        
        defect_percentage = np.sum(defect_mask_array > 0) / defect_mask_array.size * 100
    
    mask_image = Image.fromarray(defect_mask_array)
    buffered = io.BytesIO()
    mask_image.save(buffered, format="PNG")
    mask_image_base64 = base64.b64encode(buffered.getvalue()).decode('utf-8')

    return defect_percentage, f"data:image/png;base64,{mask_image_base64}"

# --- Define the API Endpoint ---
@app.route('/predict', methods=['POST'])
def predict():
    # --- 1. Get Data from the Frontend Request ---
    if 'image' not in request.files:
        return jsonify({'error': 'No image file provided'}), 400
    
    image_file = request.files['image']
    category = request.form.get('category')
    
    if not category:
        return jsonify({'error': 'No category provided'}), 400

    image_bytes = image_file.read()
    
    # --- 2. Perform Defect Detection ---
    save_folder = "saved_models"
    autoencoder_model_path = os.path.join(save_folder, f"autoencoder_{category}.pth")
    
    if not os.path.exists(autoencoder_model_path):
        return jsonify({'error': f"Model for category '{category}' not found"}), 404

    defect_percentage, defect_mask_image = analyze_defect(autoencoder_model_path, image_bytes)

    # --- 3. Perform "What-If" Impact Prediction ---
    try:
        # --- THIS IS THE FIX: A new, more logical impact calculation ---
        # 1. Get the baseline risk for our "on the edge" machine
        baseline_risk = LSTM_MODEL.predict(HEALTHY_SEQUENCE_BASELINE, verbose=0)[0][0]
        
        # 2. Define the remaining risk potential (from baseline to 100%)
        remaining_risk_potential = 1.0 - baseline_risk
        
        # 3. Use an exponential factor to determine how much of that potential is realized
        # A power of 1.5 makes the impact grow faster than linear.
        impact_factor = (defect_percentage / 100) ** 2
        
        # 4. Calculate the final predicted impact
        realized_risk = remaining_risk_potential * impact_factor
        final_impact = baseline_risk + realized_risk
        
        # Ensure the final value is capped at a realistic maximum (e.g., 99.9%)
        final_impact = min(final_impact, 0.999)

    except Exception as e:
        print(f"Error during LSTM prediction: {e}")
        return jsonify({'error': 'Failed to calculate operational impact'}), 500

    # --- 4. Prepare and Send the JSON Response ---
    response_data = {
        'defect_percentage': round(defect_percentage, 2),
        'defect_mask_image': defect_mask_image,
        'operational_impact_percent': round(final_impact * 100, 2)
    }
    
    return jsonify(response_data)

if __name__ == '__main__':
    # Run the Flask server
    app.run(debug=True, port=5000)
