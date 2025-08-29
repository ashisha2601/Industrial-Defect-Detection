import pandas as pd
import numpy as np
import tensorflow as tf
import os
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout, Input
from sklearn.preprocessing import MinMaxScaler
from sklearn.model_selection import train_test_split

def create_and_train_lstm(retrain=False):
    """
    Handles loading data, creating sequences, and building/training the LSTM model.
    
    Args:
        retrain (bool): If True, forces retraining even if a saved model exists.
                        If False, loads a saved model if available.

    Returns:
        tuple: A tuple containing the trained Keras model, the fitted scaler object,
               the test sequences (X_test), and the test labels (y_test).
    """
    MODEL_PATH = 'lstm_impact_predictor.keras'

    # --- 1. Load a pre-trained model if it exists and retraining is not forced ---
    if os.path.exists(MODEL_PATH) and not retrain:
        print("✅ Loading existing trained model...")
        lstm_model = tf.keras.models.load_model(MODEL_PATH)
        # Note: If you load a model, you also need to load the scaler and test data.
        # For simplicity in this script, we'll re-process the data to get them.
        # A more robust pipeline would save/load these artifacts as well.
    else:
        print("🚀 Training a new LSTM model...")

    # --- 2. Load and Prepare the Dataset ---
    try:
        df = pd.read_csv('predictive_maintenance.csv')
        print("✅ Dataset loaded successfully.")
    except FileNotFoundError:
        print("❌ Error: 'predictive_maintenance.csv' not found.")
        return None, None, None, None

    features = ['Air temperature [K]', 'Process temperature [K]', 'Rotational speed [rpm]', 'Torque [Nm]', 'Tool wear [min]']
    
    # --- THIS IS THE FIX ---
    # The target column is named 'Target' in the CSV file, not 'Machine failure'.
    target = 'Target' 
    
    X = df[features]
    y = df[target]

    # --- 3. Scale Features and Create Sequences ---
    scaler = MinMaxScaler()
    X_scaled = scaler.fit_transform(X)
    SEQUENCE_LEN = 10
    X_sequences, y_sequences = [], []
    for i in range(len(X_scaled) - SEQUENCE_LEN):
        X_sequences.append(X_scaled[i:i + SEQUENCE_LEN])
        y_sequences.append(y.iloc[i + SEQUENCE_LEN])
    X_sequences, y_sequences = np.array(X_sequences), np.array(y_sequences)
    X_train, X_test, y_train, y_test = train_test_split(X_sequences, y_sequences, test_size=0.2, random_state=42, stratify=y_sequences)

    # --- 4. Build, Compile, and Train the LSTM Model ---
    if not os.path.exists(MODEL_PATH) or retrain:
        print("\nBuilding the LSTM model...")
        lstm_model = Sequential([
            Input(shape=(X_train.shape[1], X_train.shape[2])),
            LSTM(50, return_sequences=False),
            Dropout(0.2),
            Dense(1, activation='sigmoid')
        ])
        lstm_model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])
        lstm_model.summary()

        print("\n🚀 Starting model training...")
        history = lstm_model.fit(X_train, y_train, epochs=10, batch_size=64, validation_split=0.1, verbose=1)
        print("\n✅ Training complete.")
        
        # Save the trained model for future use
        lstm_model.save(MODEL_PATH)
        print(f"✅ Model saved to {MODEL_PATH}")

    # --- 5. Evaluate the Model ---
    print("\nEvaluating model performance on the test set...")
    loss, accuracy = lstm_model.evaluate(X_test, y_test, verbose=0)
    print(f"Test Accuracy: {accuracy:.2%}")
    print(f"Test Loss: {loss:.4f}")

    return lstm_model, scaler, X_test, y_test

# This block allows the script to be run directly to train the model
if __name__ == '__main__':
    print("Running the impact predictor script directly to train the model.")
    # The function is called, which handles training and saving the model.
    create_and_train_lstm(retrain=True)
