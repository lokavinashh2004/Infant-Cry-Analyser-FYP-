import os
import json
import numpy as np
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv1D, LSTM, Dense, Dropout, MaxPooling1D, Flatten
from tensorflow.keras.utils import to_categorical
from sklearn.model_selection import train_test_split

def load_data(data_path):
    """
    Loads features, labels, and label map.
    
    Args:
        data_path (str): Path to the features directory.
        
    Returns:
        tuple: (X, y, label_map)
    """
    X = np.load(os.path.join(data_path, "X.npy"))
    y = np.load(os.path.join(data_path, "y.npy"))
    
    with open(os.path.join(data_path, "label_map.json"), "r") as f:
        label_map = json.load(f)
        
    return X, y, label_map

def build_model(input_shape, num_classes):
    """
    Builds a CNN-LSTM model for MFCC classification.
    
    Args:
        input_shape (tuple): Shape of the input features (time_frames, n_mfcc).
        num_classes (int): Number of output classes.
        
    Returns:
        tf.keras.Model: Compiled Keras model.
    """
    model = Sequential([
        # CNN layer for spatial feature extraction
        Conv1D(64, kernel_size=3, activation='relu', input_shape=input_shape),
        MaxPooling1D(pool_size=2),
        Dropout(0.2),
        
        Conv1D(128, kernel_size=3, activation='relu'),
        MaxPooling1D(pool_size=2),
        Dropout(0.2),
        
        # LSTM layer for temporal modeling
        LSTM(64, return_sequences=False),
        Dropout(0.3),
        
        # Output layers
        Dense(64, activation='relu'),
        Dense(num_classes, activation='softmax')
    ])
    
    model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
    return model

def main():
    # Use parent directory for data and models if running from backend
    root = ".." if os.path.basename(os.getcwd()) == "backend" else "."
    data_path = os.path.join(root, "data", "processed", "features")
    models_dir = os.path.join(root, "models")
    os.makedirs(models_dir, exist_ok=True)
    
    # 1. Load data
    print("Loading data...")
    X, y, label_map = load_data(data_path)
    num_classes = len(label_map)
    
    # 2. Reshape features
    # Current shape: (samples, n_mfcc, time_frames) -> (samples, 40, 128)
    # Target shape for Conv1D: (samples, time_frames, n_mfcc) -> (samples, 128, 40)
    X = np.transpose(X, (0, 2, 1))
    
    # 3. Preprocess labels (One-hot encoding)
    y_one_hot = to_categorical(y, num_classes=num_classes)
    
    # 4. Train-test split
    # Using a small test size and stratify if enough samples exist
    test_size = 0.2
    if len(X) < 5:
        # Fallback for very small datasets (like our dummy test)
        X_train, X_val, y_train, y_val = X, X, y_one_hot, y_one_hot
        print("Warning: Dataset is too small for split. Using same data for train and val.")
    else:
        X_train, X_val, y_train, y_val = train_test_split(X, y_one_hot, test_size=test_size, stratify=y, random_state=42)
    
    # 5. Build model
    print("Building model...")
    input_shape = (X.shape[1], X.shape[2]) # (time_frames, n_mfcc)
    model = build_model(input_shape, num_classes)
    model.summary()
    
    # 6. Train model
    print("Starting training...")
    batch_size = 32
    epochs = 50 # Increase for real data
    
    history = model.fit(
        X_train, y_train,
        validation_data=(X_val, y_val),
        epochs=epochs,
        batch_size=batch_size,
        verbose=1
    )
    
    # 7. Save model
    model_path = os.path.join(models_dir, "final_model.h5")
    model.save(model_path)
    print(f"Model saved to {model_path}")
    
    # 8. Print final accuracy
    train_acc = history.history['accuracy'][-1]
    val_acc = history.history['val_accuracy'][-1]
    print(f"\nTraining Accuracy: {train_acc:.4f}")
    print(f"Validation Accuracy: {val_acc:.4f}")

if __name__ == "__main__":
    main()
