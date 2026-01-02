import cv2
import numpy as np
import pytesseract
from PIL import Image
from typing import Dict, List, Optional, Tuple
from config.settings import Config

class OCREngine:
    def __init__(self):
        # Only local OCR processing - no cloud services
        pass
    
    # Removed cloud service initialization methods
    
    def preprocess_image(self, image_path: str) -> np.ndarray:
        """
        Preprocess image for better OCR results
        """
        # Read image
        img = cv2.imread(image_path)
        
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Apply noise reduction
        denoised = cv2.fastNlMeansDenoising(gray)
        
        # Correct skew
        coords = np.column_stack(np.where(denoised > 0))
        angle = cv2.minAreaRect(coords)[-1]
        if angle < -45:
            angle = -(90 + angle)
        else:
            angle = -angle
            
        (h, w) = denoised.shape[:2]
        center = (w // 2, h // 2)
        M = cv2.getRotationMatrix2D(center, angle, 1.0)
        rotated = cv2.warpAffine(denoised, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        
        # Normalize contrast
        normalized = cv2.equalizeHist(rotated)
        
        # Resize to optimal DPI (300 DPI)
        height, width = normalized.shape
        scale_factor = 300 / 72  # Assuming original was 72 DPI
        new_width = int(width * scale_factor)
        new_height = int(height * scale_factor)
        resized = cv2.resize(normalized, (new_width, new_height), interpolation=cv2.INTER_CUBIC)
        
        return resized
    
    # Removed cloud-based OCR methods
    
    def tesseract_ocr(self, image_path: str) -> Dict[str, any]:
        """
        Perform OCR using Tesseract (offline)
        """
        try:
            # Preprocess image for better results
            processed_img = self.preprocess_image(image_path)
            
            # Convert to PIL Image for pytesseract
            pil_img = Image.fromarray(processed_img)
            
            # Extract text with confidence scores
            data = pytesseract.image_to_data(pil_img, output_type=pytesseract.Output.DICT)
            
            text_parts = []
            confidences = []
            
            for i, text in enumerate(data['text']):
                if int(data['conf'][i]) > 0:  # Only include text with confidence > 0
                    text_parts.append(text)
                    confidences.append(int(data['conf'][i]))
            
            full_text = ' '.join(text_parts)
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0
            
            return {
                "text": full_text,
                "confidence": avg_confidence / 100,  # Convert to 0-1 scale
                "success": True
            }
            
        except Exception as e:
            return {"text": "", "confidence": 0.0, "success": False, "error": str(e)}
    
    def process_with_multiple_engines(self, image_path: str) -> Dict[str, any]:
        """
        Process image using local OCR engine with preprocessing
        """
        results = []
        
        # Try Tesseract with original image
        result = self.tesseract_ocr(image_path)
        result['engine'] = 'tesseract'
        results.append(result)
        
        # Try Tesseract with preprocessed image for better results
        try:
            # Preprocess image for better OCR results
            processed_img = self.preprocess_image(image_path)
            
            # Save processed image temporarily
            import tempfile
            import os
            with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp_file:
                cv2.imwrite(tmp_file.name, processed_img)
                processed_image_path = tmp_file.name
            
            processed_result = self.tesseract_ocr(processed_image_path)
            processed_result['engine'] = 'tesseract_processed'
            results.append(processed_result)
            
            # Clean up temporary file
            os.unlink(processed_image_path)
            
        except Exception as e:
            print(f"Error with preprocessed image: {e}")
            # If preprocessing fails, continue with original result
            pass
        
        # Select the best result based on confidence
        successful_results = [r for r in results if r['success']]
        
        if not successful_results:
            return {
                "text": "",
                "confidence": 0.0,
                "best_engine": "none",
                "all_results": results,
                "success": False
            }
        
        # Find result with highest confidence
        best_result = max(successful_results, key=lambda x: x['confidence'])
        
        return {
            "text": best_result['text'],
            "confidence": best_result['confidence'],
            "best_engine": best_result['engine'],
            "all_results": results,
            "success": True
        }
    
    def _merge_results(self, results: List[Dict]) -> str:
        """
        Merge OCR results from multiple engines to improve accuracy
        """
        # For now, return the text from the highest confidence result
        # In a more advanced implementation, we could implement text comparison
        # and voting mechanisms to merge results
        best_result = max(results, key=lambda x: x['confidence'])
        return best_result['text']


# Example usage
if __name__ == "__main__":
    ocr = OCREngine()
    result = ocr.process_with_multiple_engines("sample_document.jpg")
    print(f"OCR Result: {result}")