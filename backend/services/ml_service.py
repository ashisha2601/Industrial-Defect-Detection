"""
ML Service for Defect Detection and Operational Impact Prediction
Integrates PyTorch Autoencoder and TensorFlow LSTM models
"""

import torch
import numpy as np
import os
import io
import base64
from PIL import Image
import logging
from typing import Tuple, Optional
import asyncio
from functools import lru_cache

# Import ML modules
from mvtec_autoencoder import Autoencoder, transform, DEVICE
from impact_predictor import create_and_train_lstm

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MLService:
    """
    Service class for handling ML operations including defect detection and impact prediction
    """
    
    def __init__(self):
        self.lstm_model = None
        self.scaler = None
        self.X_test = None
        self.y_test = None
        self.healthy_sequence_baseline = None
        self.available_categories = []
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize ML models on service startup"""
        try:
            logger.info("🚀 Initializing ML models...")
            
            # Initialize LSTM model
            self.lstm_model, self.scaler, self.X_test, self.y_test = create_and_train_lstm()
            
            if self.lstm_model is None:
                logger.error("❌ FATAL ERROR: Could not load LSTM model")
                raise Exception("LSTM model initialization failed")
            
            # Find baseline sequence
            self._setup_baseline_sequence()
            
            # Get available model categories
            self._load_available_categories()
            
            logger.info("✅ ML models initialized successfully")
            
        except Exception as e:
            logger.error(f"❌ Error initializing ML models: {e}")
            raise
    
    def _setup_baseline_sequence(self):
        """Setup baseline sequence for impact prediction"""
        try:
            logger.info("🔍 Finding realistic baseline scenario...")
            healthy_indices = np.where(self.y_test == 0)[0]
            
            if len(healthy_indices) == 0:
                logger.warning("⚠️ No healthy sequences found, using first sequence")
                self.healthy_sequence_baseline = self.X_test[0:1]
            else:
                healthy_sequences = self.X_test[healthy_indices]
                healthy_predictions = self.lstm_model.predict(healthy_sequences, verbose=0).flatten()
                on_the_edge_index = healthy_indices[np.argmax(healthy_predictions)]
                self.healthy_sequence_baseline = self.X_test[on_the_edge_index:on_the_edge_index+1]
            
            logger.info("✅ Baseline sequence established")
            
        except Exception as e:
            logger.error(f"❌ Error setting up baseline sequence: {e}")
            # Fallback to first sequence
            self.healthy_sequence_baseline = self.X_test[0:1] if self.X_test is not None else None
    
    def _load_available_categories(self):
        """Load available model categories from saved models directory"""
        try:
            save_folder = "saved_models"
            if os.path.exists(save_folder):
                self.available_categories = [
                    f.replace('autoencoder_', '').replace('.pth', '') 
                    for f in os.listdir(save_folder) 
                    if f.startswith('autoencoder_') and f.endswith('.pth')
                ]
                logger.info(f"✅ Found {len(self.available_categories)} model categories: {self.available_categories}")
            else:
                logger.warning("⚠️ Saved models directory not found")
                self.available_categories = []
                
        except Exception as e:
            logger.error(f"❌ Error loading model categories: {e}")
            self.available_categories = []
    
    @lru_cache(maxsize=10)
    def _load_autoencoder_model(self, category: str) -> Optional[torch.nn.Module]:
        """Load and cache autoencoder model for specific category"""
        try:
            model_path = os.path.join("saved_models", f"autoencoder_{category}.pth")
            
            if not os.path.exists(model_path):
                logger.error(f"❌ Model not found for category: {category}")
                return None
            
            model = Autoencoder().to(DEVICE)
            model.load_state_dict(torch.load(model_path, map_location=DEVICE))
            model.eval()
            
            logger.info(f"✅ Loaded autoencoder model for category: {category}")
            return model
            
        except Exception as e:
            logger.error(f"❌ Error loading autoencoder model for {category}: {e}")
            return None
    
    async def analyze_defect(self, image_bytes: bytes, category: str) -> Tuple[float, str]:
        """
        Analyze defect in image using autoencoder
        
        Args:
            image_bytes: Raw image bytes
            category: Object category (bottle, cable, etc.)
            
        Returns:
            Tuple of (defect_percentage, defect_mask_base64)
        """
        try:
            # Validate category
            if category not in self.available_categories:
                raise ValueError(f"Category '{category}' not available. Available: {self.available_categories}")
            
            # Load model
            model = self._load_autoencoder_model(category)
            if model is None:
                raise ValueError(f"Could not load model for category: {category}")
            
            # Process image
            img = Image.open(io.BytesIO(image_bytes)).convert('RGB')
            img_tensor = transform(img).unsqueeze(0).to(DEVICE)
            
            # Run inference
            with torch.no_grad():
                reconstruction = model(img_tensor)
                
                # Calculate error map
                error_map = torch.mean((reconstruction - img_tensor)**2, dim=1).squeeze().cpu().numpy()
                error_map_normalized = (error_map - error_map.min()) / (error_map.max() - error_map.min() + 1e-8)
                
                # Create defect mask
                threshold = 0.15
                defect_mask_array = (error_map_normalized > threshold).astype(np.uint8) * 255
                defect_percentage = np.sum(defect_mask_array > 0) / defect_mask_array.size * 100
            
            # Convert mask to base64
            mask_image = Image.fromarray(defect_mask_array)
            buffered = io.BytesIO()
            mask_image.save(buffered, format="PNG")
            mask_image_base64 = base64.b64encode(buffered.getvalue()).decode('utf-8')
            
            logger.info(f"✅ Defect analysis complete for {category}: {defect_percentage:.2f}% defect")
            return defect_percentage, f"data:image/png;base64,{mask_image_base64}"
            
        except Exception as e:
            logger.error(f"❌ Error in defect analysis: {e}")
            raise
    
    async def predict_operational_impact(self, defect_percentage: float) -> float:
        """
        Predict operational impact based on defect percentage
        
        Args:
            defect_percentage: Percentage of defect detected
            
        Returns:
            Operational impact as percentage (0-100)
        """
        try:
            if self.lstm_model is None or self.healthy_sequence_baseline is None:
                raise ValueError("LSTM model not properly initialized")
            
            # Get baseline risk
            baseline_risk = self.lstm_model.predict(self.healthy_sequence_baseline, verbose=0)[0][0]
            
            # Calculate impact using exponential scaling
            remaining_risk_potential = 1.0 - baseline_risk
            impact_factor = (defect_percentage / 100) ** 2
            realized_risk = remaining_risk_potential * impact_factor
            final_impact = baseline_risk + realized_risk
            
            # Cap at realistic maximum
            final_impact = min(final_impact, 0.999)
            
            impact_percentage = final_impact * 100
            
            logger.info(f"✅ Impact prediction: {impact_percentage:.2f}% (baseline: {baseline_risk*100:.2f}%)")
            return impact_percentage
            
        except Exception as e:
            logger.error(f"❌ Error in impact prediction: {e}")
            raise
    
    async def full_analysis(self, image_bytes: bytes, category: str) -> dict:
        """
        Perform complete defect detection and impact analysis
        
        Args:
            image_bytes: Raw image bytes
            category: Object category
            
        Returns:
            Dictionary with analysis results
        """
        try:
            logger.info(f"🔍 Starting full analysis for category: {category}")
            
            # Step 1: Defect detection
            defect_percentage, defect_mask_image = await self.analyze_defect(image_bytes, category)
            
            # Step 2: Impact prediction
            operational_impact = await self.predict_operational_impact(defect_percentage)
            
            result = {
                'defect_percentage': round(defect_percentage, 2),
                'defect_mask_image': defect_mask_image,
                'operational_impact_percent': round(operational_impact, 2),
                'category': category,
                'status': 'success'
            }
            
            logger.info(f"✅ Full analysis complete: {defect_percentage:.2f}% defect, {operational_impact:.2f}% impact")
            return result
            
        except Exception as e:
            logger.error(f"❌ Error in full analysis: {e}")
            return {
                'error': str(e),
                'status': 'error'
            }
    
    def get_available_categories(self) -> list:
        """Get list of available model categories"""
        return self.available_categories.copy()
    
    def health_check(self) -> dict:
        """Check health of ML service"""
        return {
            'lstm_model_loaded': self.lstm_model is not None,
            'baseline_sequence_ready': self.healthy_sequence_baseline is not None,
            'available_categories': len(self.available_categories),
            'categories': self.available_categories,
            'device': str(DEVICE)
        }

# Global ML service instance
ml_service = None

async def get_ml_service() -> MLService:
    """Get or create ML service instance"""
    global ml_service
    if ml_service is None:
        ml_service = MLService()
    return ml_service

async def initialize_ml_service():
    """Initialize ML service on startup"""
    global ml_service
    try:
        logger.info("🚀 Initializing ML Service...")
        ml_service = MLService()
        logger.info("✅ ML Service initialized successfully")
    except Exception as e:
        logger.error(f"❌ Failed to initialize ML Service: {e}")
        raise
