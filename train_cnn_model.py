# train_cnn_model.py
# An upgraded training script using transfer learning with MobileNetV2 for superior accuracy,
# data augmentation for robustness, early stopping, and model checkpointing.
import numpy as np
import pandas as pd
from pathlib import Path
import tensorflow as tf
from tensorflow.keras.preprocessing import image
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout
from tensorflow.keras.models import Model
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
import os

# --- 1. CONFIGURATION ---
DATASET_DIR = Path("./dataset")
IMAGE_DIR = DATASET_DIR / "Images"
TRAIN_CSV_PATH = DATASET_DIR / "train.csv"
MODEL_OUTPUT_PATH = "pokemon_cnn_model.h5"  # Keras models are often saved with .h5
IMG_SIZE = (128, 128)  # Higher resolution for better feature extraction
BATCH_SIZE = 32
EPOCHS = 50  # More epochs, but with early stopping

# --- 2. DATA LOADING AND PREPROCESSING ---
def load_data_for_cnn():
    """Loads images and labels, preparing them for a CNN with transfer learning."""
    print("Loading data for CNN training...")
    if not IMAGE_DIR.exists() or not TRAIN_CSV_PATH.exists():
        print("Error: Dataset files not found. Please ensure your data is in the 'dataset' folder.")
        exit()
    train_df = pd.read_csv(TRAIN_CSV_PATH)
    
    img_data = []
    labels_text = []
    for index, row in train_df.iterrows():
        img_path = IMAGE_DIR / row['ImageId']
        img = image.load_img(img_path, target_size=IMG_SIZE)
        img_array = image.img_to_array(img)
        img_data.append(img_array)
        labels_text.append(row['NameOfPokemon'])
    
    # Normalize image data
    img_data = np.array(img_data) / 255.0
    
    # Encode text labels to numbers
    label_encoder = LabelEncoder()
    labels_numeric = label_encoder.fit_transform(labels_text)
    
    # Save the label encoder classes for use in the app
    np.save('pokemon_classes.npy', label_encoder.classes_)
    
    # Split data into training and validation sets
    X_train, X_val, y_train, y_val = train_test_split(
        img_data, labels_numeric, test_size=0.2, random_state=42, stratify=labels_numeric
    )
    
    print(f"Data loaded. Training samples: {len(X_train)}, Validation samples: {len(X_val)}")
    return X_train, X_val, y_train, y_val, len(label_encoder.classes_), label_encoder

# --- 3. DATA AUGMENTATION ---
def create_data_generators(X_train, y_train, X_val, y_val):
    """Creates data generators with augmentation for training."""
    train_datagen = ImageDataGenerator(
        rotation_range=20,
        width_shift_range=0.2,
        height_shift_range=0.2,
        shear_range=0.2,
        zoom_range=0.2,
        horizontal_flip=True,
        fill_mode='nearest'
    )
    val_datagen = ImageDataGenerator()  # No augmentation for validation
    
    train_generator = train_datagen.flow(X_train, y_train, batch_size=BATCH_SIZE)
    val_generator = val_datagen.flow(X_val, y_val, batch_size=BATCH_SIZE)
    
    return train_generator, val_generator

# --- 4. MODEL DEFINITION WITH TRANSFER LEARNING ---
def create_transfer_learning_model(num_classes):
    """Creates a model using MobileNetV2 as base with fine-tuning."""
    base_model = MobileNetV2(weights='imagenet', include_top=False, input_shape=(*IMG_SIZE, 3))
    base_model.trainable = True  # Fine-tune the base model
    
    x = base_model.output
    x = GlobalAveragePooling2D()(x)
    x = Dense(256, activation='relu')(x)
    x = Dropout(0.5)(x)
    predictions = Dense(num_classes, activation='softmax')(x)
    
    model = Model(inputs=base_model.input, outputs=predictions)
    
    model.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=0.0001),
                  loss='sparse_categorical_crossentropy',
                  metrics=['accuracy'])
    return model

# --- 5. MAIN EXECUTION ---
if __name__ == "__main__":
    X_train, X_val, y_train, y_val, num_classes, label_encoder = load_data_for_cnn()
    
    train_generator, val_generator = create_data_generators(X_train, y_train, X_val, y_val)
    
    model = create_transfer_learning_model(num_classes)
    
    print("\nModel Summary:")
    model.summary()
    
    # Callbacks for better training
    early_stopping = EarlyStopping(monitor='val_loss', patience=10, restore_best_weights=True)
    checkpoint = ModelCheckpoint(MODEL_OUTPUT_PATH, monitor='val_accuracy', save_best_only=True)
    
    print("\nStarting CNN model training with transfer learning...")
    history = model.fit(
        train_generator,
        epochs=EPOCHS,
        validation_data=val_generator,
        callbacks=[early_stopping, checkpoint]
    )
    
    # Save the best model (already saved by checkpoint, but ensure)
    model.save(MODEL_OUTPUT_PATH)
    
    print(f"\nTraining complete! Improved CNN model saved to '{MODEL_OUTPUT_PATH}'")