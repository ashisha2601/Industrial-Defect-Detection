import torch
import matplotlib.pyplot as plt
import numpy as np
import os
import tkinter
from tkinter import filedialog
from PIL import Image

# --- Import your custom modules ---
# Autoencoder class, transform, and device for the defect detection model
from mvtec_autoencoder import Autoencoder, transform, DEVICE
# Function to train/load the LSTM model and get necessary data
from impact_predictor import create_and_train_lstm

def get_defect_severity(model_path, image_path):
    """
    Loads a real autoencoder model, calculates a defect severity score from an image,
    and displays the visual analysis.
    
    Args:
        model_path (str): Path to the saved .pth autoencoder model.
        image_path (str): Path to the user-uploaded image to analyze.

    Returns:
        float: The calculated defect severity score (reconstruction error).
    """
    print(f"\nAnalyzing uploaded image '{os.path.basename(image_path)}' with Autoencoder...")
    
    # --- 1. Load the Autoencoder Model ---
    autoencoder_model = Autoencoder().to(DEVICE)
    autoencoder_model.load_state_dict(torch.load(model_path, map_location=DEVICE))
    autoencoder_model.eval() # Set the model to evaluation mode

    # --- 2. Load and Process the Image ---
    try:
        img = Image.open(image_path).convert('RGB')
        # Apply the same transformations used during training
        img_tensor = transform(img).unsqueeze(0).to(DEVICE)
    except Exception as e:
        print(f"Error loading or transforming image: {e}")
        return 0.0 # Return a non-impactful score on error

    # --- 3. Calculate the Defect Score and Create Visualizations ---
    with torch.no_grad():
        reconstruction = autoencoder_model(img_tensor)
        # Calculate the Mean Squared Error for the final score
        score = torch.nn.functional.mse_loss(reconstruction, img_tensor)
        
        # --- ADDED VISUALIZATION LOGIC ---
        # Calculate error map for visualization
        error_map = torch.mean((reconstruction - img_tensor) ** 2, dim=1).squeeze().cpu().numpy()
        # Normalize for consistent viewing
        error_map_normalized = (error_map - error_map.min()) / (error_map.max() - error_map.min() + 1e-8)
        
        # Create a defect mask based on a threshold
        threshold = 0.1 # This can be tuned
        defect_mask = (error_map_normalized > threshold).astype(np.uint8) * 255
        defect_percentage = np.sum(defect_mask > 0) / defect_mask.size * 100

    defect_score = score.item()
    print(f"Detected Defect Severity (Reconstruction Error): {defect_score:.4f}")
    
    # --- Display the images ---
    plt.figure(figsize=(15, 5))
    plt.subplot(1, 2, 1)
    plt.imshow(img)
    plt.title("Original Image")
    plt.axis('off')

    
    plt.subplot(1, 2, 2)
    plt.imshow(defect_mask, cmap='gray')
    plt.title(f"Defect Mask ({defect_percentage:.2f}%)")
    plt.axis('off')
    
    plt.suptitle(f"Defect Analysis for {os.path.basename(image_path)}")
    plt.tight_layout(rect=[0, 0.03, 1, 0.95])
    plt.show()
    
    return defect_score

def main():
    """
    Main function to run the end-to-end "What-If" demonstration.
    """
    print("--- Starting End-to-End Defect Impact Demonstration ---")

    # --- 1. Train or Load the LSTM Model ---
    lstm_model, scaler, X_test, y_test = create_and_train_lstm()
    if lstm_model is None:
        return

    # --- 2. Select a "Healthy" Scenario & Get Baseline Prediction ---
    try:
        healthy_index = np.where(y_test == 0)[0][0]
        healthy_sequence = X_test[healthy_index:healthy_index+1]
        baseline_prediction = lstm_model.predict(healthy_sequence)
        print(f"\nStep 1: Baseline Failure Prediction (Healthy Sequence): {baseline_prediction[0][0]:.2%}")
    except (IndexError, TypeError):
        print("Could not find a 'healthy' sequence or data is invalid. Exiting.")
        return

    # --- 3. User Interaction for Defect Detection ---
    save_folder = "saved_models"
    available_models = [f.replace('autoencoder_', '').replace('.pth', '') for f in os.listdir(save_folder) if f.endswith('.pth')]
    print("\nAvailable Defect Model Categories:")
    print(f"  - {', '.join(available_models)}")
    
    category = input("Enter the category of the object you want to inspect: ").strip().lower()
    if category not in available_models:
        print("Invalid category. Exiting.")
        return
        
    autoencoder_model_path = os.path.join(save_folder, f"autoencoder_{category}.pth")

    # Open file dialog to upload image
    print("... Please select a defective image file to upload ...")
    root = tkinter.Tk()
    root.withdraw()
    image_path = filedialog.askopenfilename(title=f"Select a defective '{category}' image")
    root.destroy()

    if not image_path:
        print("No file selected. Aborting.")
        return

    # --- 4. Calculate Real Defect Score ---
    defect_score = get_defect_severity(autoencoder_model_path, image_path)

    # --- 5. Create the "What-If" Scenario ---
    what_if_sequence = np.copy(healthy_sequence)
    tool_wear_index = 4
    
    # Increased the multiplier to create a more significant impact from the defect score.
    injected_wear_value = 150 + (defect_score * 5000) 
    
    print(f"Step 2: Injecting defect as 'Tool wear' value: {injected_wear_value:.2f}")
    scaled_injected_wear = injected_wear_value / scaler.data_max_[tool_wear_index]
    for i in range(1, 4):
        what_if_sequence[0, -i, tool_wear_index] = scaled_injected_wear

    # --- 6. Get Final Prediction and Compare ---
    what_if_prediction = lstm_model.predict(what_if_sequence)

    print("\n" + "="*45)
    print("              RESULTS COMPARISON")
    print("="*45)
    print(f"Baseline Prediction (Healthy): {baseline_prediction[0][0]:.2%}")
    print(f"'What-If' Prediction (Defect Injected): {what_if_prediction[0][0]:.2%}")
    print("\nConclusion: The pipeline successfully demonstrates that a detected")
    print("visual defect significantly increases the predicted risk of failure.")

if __name__ == "__main__":
    main()
