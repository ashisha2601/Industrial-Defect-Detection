import os
import zipfile
import matplotlib.pyplot as plt
from PIL import Image
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import torchvision.transforms as transforms
import pickle
import cv2

# ========== CONFIG ==========
DATASET_ZIP = "mvtec-ad.zip"
DATASET_FOLDER = "mvtec-ad"
SAVE_FOLDER = "saved_models"
EPOCHS = 20 # Increased epochs for better training of the deeper model
BATCH_SIZE = 16
DEVICE = torch.device("mps" if torch.backends.mps.is_available() else "cpu")

transform = transforms.Compose([
    transforms.Resize((256, 256)),
    transforms.ToTensor(),
])

# --- NEW, DEEPER AUTOENCODER MODEL ---
class Autoencoder(nn.Module):
    def __init__(self):
        super().__init__()
        # Encoder gets deeper: 3 -> 64 -> 128 -> 256 -> 512
        self.encoder = nn.Sequential(
            nn.Conv2d(3, 64, 4, stride=2, padding=1), nn.ReLU(),
            nn.Conv2d(64, 128, 4, stride=2, padding=1), nn.ReLU(),
            nn.Conv2d(128, 256, 4, stride=2, padding=1), nn.ReLU(),
            nn.Conv2d(256, 512, 4, stride=2, padding=1), nn.ReLU() # Added layer
        )
        # Decoder gets deeper to match: 512 -> 256 -> 128 -> 64 -> 3
        self.decoder = nn.Sequential(
            nn.ConvTranspose2d(512, 256, 4, stride=2, padding=1), nn.ReLU(), # Added layer
            nn.ConvTranspose2d(256, 128, 4, stride=2, padding=1), nn.ReLU(),
            nn.ConvTranspose2d(128, 64, 4, stride=2, padding=1), nn.ReLU(),
            nn.ConvTranspose2d(64, 3, 4, stride=2, padding=1), nn.Sigmoid()
        )
    def forward(self, x):
        x = self.encoder(x)
        x = self.decoder(x)
        return x

# Dataset class remains the same, as it correctly loads only 'good' images for training
class MVTecGoodDataset(Dataset):
    def __init__(self, image_paths, transform=None):
        self.image_paths = image_paths
        self.transform = transform
    def __len__(self):
        return len(self.image_paths)
    def __getitem__(self, idx):
        img = Image.open(self.image_paths[idx]).convert('RGB')
        return self.transform(img) if self.transform else img

# ============================
if __name__ == "__main__":
    # Unzip dataset if not already done
    if not os.path.exists(DATASET_FOLDER):
        print("🔄 Unzipping dataset...")
        with zipfile.ZipFile(DATASET_ZIP, 'r') as zip_ref:
            zip_ref.extractall(".")
        print("✅ Unzipped.")

    # Get all categories
    categories = [
        cat for cat in os.listdir(DATASET_FOLDER)
        if os.path.isdir(os.path.join(DATASET_FOLDER, cat))
    ]
    print("📂 Found categories:", categories)

    # Make save folder
    os.makedirs(SAVE_FOLDER, exist_ok=True)
    trained_models = {}

    # === Train ===
    for category in categories:
        try:
            # The training path correctly points only to the 'good' images
            train_path = os.path.join(DATASET_FOLDER, category, "train", "good")
            if not os.path.exists(train_path):
                continue
            
            print(f"\n🚀 Training deeper autoencoder for: {category}")
            image_paths = [os.path.join(train_path, f) for f in os.listdir(train_path) if f.endswith(('.png', '.jpg', '.jpeg'))]
            
            if not image_paths:
                print(f"⚠️ No training images found for {category}, skipping.")
                continue

            dataset = MVTecGoodDataset(image_paths, transform=transform)
            dataloader = DataLoader(dataset, batch_size=BATCH_SIZE, shuffle=True)
            
            model = Autoencoder().to(DEVICE)
            optimizer = optim.Adam(model.parameters(), lr=1e-4) # Lower learning rate can be better for deeper models
            criterion = nn.MSELoss()
            
            for epoch in range(EPOCHS):
                model.train()
                total_loss = 0
                for imgs in dataloader:
                    imgs = imgs.to(DEVICE)
                    optimizer.zero_grad()
                    outputs = model(imgs)
                    loss = criterion(outputs, imgs)
                    loss.backward()
                    optimizer.step()
                    total_loss += loss.item() * imgs.size(0)
                
                print(f"Epoch {epoch+1}/{EPOCHS}, Loss: {total_loss / len(dataset):.6f}")
            
            model_path = os.path.join(SAVE_FOLDER, f"autoencoder_{category}.pth")
            torch.save(model.state_dict(), model_path)
            trained_models[category] = model_path
            print(f"✅ Model saved: {model_path}")
        
        except Exception as e:
            print(f"⚠️ An error occurred with {category}: {e}")

    # Save paths dictionary
    with open(os.path.join(SAVE_FOLDER, "model_paths.pkl"), "wb") as f:
        pickle.dump(trained_models, f)
    
    print("\n🏁 All training done!")
