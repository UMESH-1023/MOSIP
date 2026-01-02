from typing import Dict, Any, List, Optional
from config.settings import Config
import json
import re
import logging


class AIVerifier:
    """
    AI verification layer to validate and correct OCR-extracted fields
    """
    
    def __init__(self):
        # Using local processing instead of cloud AI
        self.model = "local_processing"
    
    def validate_and_correct(self, extracted_fields: Dict[str, Any], ocr_text: str = "") -> Dict[str, Any]:
        """
        Validate and correct extracted fields using local processing
        """
        # Local validation and correction logic
        validated_data = extracted_fields.copy()
        issues_detected = []
        corrections_made = {}
        
        # Perform local validation and correction
        for field_name, value in extracted_fields.items():
            if value is not None and str(value).strip() != "":
                corrected_value, issue_found, correction_desc = self._local_correct_field(field_name, value, ocr_text)
                
                if corrected_value != value:
                    validated_data[field_name] = corrected_value
                    corrections_made[field_name] = f"{value} -> {corrected_value}"
                
                if issue_found:
                    issues_detected.append(issue_found)
        
        # Calculate a confidence score based on corrections made
        total_fields = len(extracted_fields)
        corrected_fields = len(corrections_made)
        
        # Base confidence on number of corrections (fewer corrections = higher confidence)
        if total_fields > 0:
            confidence_score = max(0.5, 1.0 - (corrected_fields / total_fields * 0.5))  # Min 50% confidence
        else:
            confidence_score = 0.8  # Default confidence
        
        return {
            "validated_data": validated_data,
            "confidence_score": confidence_score,
            "issues_detected": issues_detected,
            "corrections_made": corrections_made
        }
    
    def _local_correct_field(self, field_name: str, value: Any, ocr_text: str) -> tuple:
        """
        Perform local correction on a single field
        """
        original_value = str(value)
        corrected_value = original_value
        issue_found = None
        
        if field_name == "name":
            # Correct common OCR errors in names
            corrected_value = self._correct_name(original_value)
            if corrected_value != original_value:
                issue_found = f"Name OCR correction: {original_value} -> {corrected_value}"
        
        elif field_name == "dob":
            # Validate and correct date format
            corrected_value = self._correct_date(original_value)
            if corrected_value != original_value:
                issue_found = f"Date format correction: {original_value} -> {corrected_value}"
        
        elif field_name == "id_number":
            # Validate and correct ID number format
            corrected_value = self._correct_id_number(original_value)
            if corrected_value != original_value:
                issue_found = f"ID number correction: {original_value} -> {corrected_value}"
        
        elif field_name == "address":
            # Correct common OCR errors in addresses
            corrected_value = self._correct_address(original_value)
            if corrected_value != original_value:
                issue_found = f"Address correction: {original_value} -> {corrected_value}"
        
        return corrected_value, issue_found, f"{original_value} -> {corrected_value}" if corrected_value != original_value else None
    
    def _correct_name(self, name: str) -> str:
        """
        Correct common OCR errors in names
        """
        # Replace common OCR mistakes
        corrections = {
            '0': 'O',  # Zero to capital O
            '1': 'I',  # One to capital I
            '5': 'S',  # Five to S
            '@': 'O',  # At symbol to O
        }
        
        corrected = str(name)
        for wrong_char, right_char in corrections.items():
            corrected = corrected.replace(wrong_char, right_char)
        
        # Remove extra characters that might be OCR artifacts
        corrected = re.sub(r'[^a-zA-Z\s\-\']', '', corrected)
        
        # Capitalize properly
        corrected = corrected.strip().title()
        
        return corrected
    
    def _correct_date(self, date_str: str) -> str:
        """
        Correct date format from OCR
        """
        # Try to extract date from various formats
        date_str = str(date_str)
        
        # Common OCR errors in dates
        date_str = date_str.replace('O', '0').replace('l', '1').replace('I', '1')
        
        # Try to match YYYY-MM-DD format
        date_match = re.search(r'(\d{4})[-/\s:.](\d{1,2})[-/\s:.](\d{1,2})', date_str)
        if date_match:
            year, month, day = date_match.groups()
            return f"{int(year):04d}-{int(month):02d}-{int(day):02d}"
        
        # Try DD/MM/YYYY or DD-MM-YYYY
        date_match = re.search(r'(\d{1,2})[-/\s:.](\d{1,2})[-/\s:.](\d{4})', date_str)
        if date_match:
            day, month, year = date_match.groups()
            return f"{int(year):04d}-{int(month):02d}-{int(day):02d}"
        
        # If no pattern matches, return original
        return date_str
    
    def _correct_id_number(self, id_num: str) -> str:
        """
        Correct ID number format from OCR
        """
        id_num = str(id_num).upper().replace(' ', '').replace('-', '')
        
        # Common OCR corrections
        corrections = {
            '0': 'O',
            '1': 'I',
            '5': 'S',
            '@': 'O',
        }
        
        for wrong_char, right_char in corrections.items():
            id_num = id_num.replace(wrong_char, right_char)
        
        # Return corrected ID number
        return id_num
    
    def _correct_address(self, address: str) -> str:
        """
        Correct address format from OCR
        """
        address = str(address)
        
        # Common OCR corrections
        corrections = {
            '0': 'O',
            '5': 'S',
            '@': 'O',
        }
        
        for wrong_char, right_char in corrections.items():
            address = address.replace(wrong_char, right_char)
        
        # Clean up extra punctuation
        address = re.sub(r'\s+', ' ', address)  # Replace multiple spaces with single space
        address = address.strip()
        
        return address
    
    def _create_validation_prompt(self, extracted_fields: Dict[str, Any], ocr_text: str) -> str:
        """
        Create a validation prompt for the AI model
        """
        prompt = f"""
        Please validate and correct the following OCR-extracted document fields:
        
        Extracted Fields:
        {json.dumps(extracted_fields, indent=2)}
        
        Original OCR Text:
        {ocr_text[:1000]}  # Limit to first 1000 characters
        
        Validate each field for:
        1. Format correctness (dates, ID numbers, etc.)
        2. Logical consistency (e.g., age based on DOB)
        3. Common OCR errors (numbers mistaken for letters, etc.)
        4. Data normalization (standardize formats)
        
        Return your response in the following JSON format:
        {{
            "validated_data": {{
                "name": "...",
                "dob": "...",
                "id_number": "...",
                "address": "...",
                "document_type": "..."
            }},
            "confidence_score": 0.x,
            "issues_detected": ["list", "of", "issues"],
            "corrections_made": {{
                "field_name": "original_value -> corrected_value"
            }}
        }}
        
        If a field is missing or invalid, return it as null in validated_data.
        Ensure the confidence_score is between 0 and 1, reflecting your confidence in the corrections.
        """
        
        return prompt
    
    def calculate_combined_confidence(self, ocr_confidence: float, ai_confidence: float, 
                                     validation_results: Dict[str, bool]) -> float:
        """
        Calculate combined confidence score from OCR and rule validation (local processing)
        """
        # Weighted average of confidences
        # OCR confidence: 50%, Local AI confidence: 30%, Rule validation: 20%
        rule_confidence = sum(validation_results.values()) / len(validation_results) if validation_results else 1.0
        
        combined_confidence = (
            ocr_confidence * 0.5 + 
            ai_confidence * 0.3 + 
            rule_confidence * 0.2
        )
        
        return min(combined_confidence, 1.0)  # Cap at 1.0


class RuleBasedValidator:
    """
    Rule-based validation layer for deterministic checks
    """
    
    def __init__(self):
        self.patterns = {
            'pan': r'^[A-Z]{5}[0-9]{4}[A-Z]$',
            'aadhaar': r'^\d{12}$',
            'passport': r'^[A-Z]{1}[0-9]{7}$',
            'date': r'^\d{4}-\d{2}-\d{2}$',  # YYYY-MM-DD format
            'email': r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
            'phone': r'^\+?[1-9]\d{1,14}$'
        }
    
    def validate_fields(self, fields: Dict[str, Any]) -> Dict[str, bool]:
        """
        Validate fields using rule-based checks
        """
        results = {}
        
        for field_name, value in fields.items():
            if value is None or value == "":
                results[field_name] = True  # Empty fields are considered valid
                continue
            
            if field_name == 'id_number':
                results[field_name] = self._validate_id_number(value)
            elif field_name == 'dob':
                results[field_name] = self._validate_date(value)
            elif field_name == 'name':
                results[field_name] = self._validate_name(value)
            elif field_name == 'email':
                results[field_name] = self._validate_pattern(value, 'email')
            elif field_name == 'phone':
                results[field_name] = self._validate_pattern(value, 'phone')
            else:
                results[field_name] = True  # Default to valid for unhandled fields
        
        return results
    
    def _validate_id_number(self, id_number: str) -> bool:
        """
        Validate ID number format
        """
        id_number_clean = re.sub(r'[\s\-]+', '', str(id_number).upper())
        
        # Check against PAN format
        if re.match(self.patterns['pan'], id_number_clean):
            return True
        
        # Check against Aadhaar format
        aadhaar_clean = re.sub(r'[\s]+', '', str(id_number))
        if re.match(self.patterns['aadhaar'], aadhaar_clean):
            return True
        
        # Check against Passport format
        if re.match(self.patterns['passport'], id_number_clean):
            return True
        
        return False
    
    def _validate_date(self, date_str: str) -> bool:
        """
        Validate date format and reasonableness
        """
        import datetime
        
        if not re.match(self.patterns['date'], date_str):
            return False
        
        try:
            year, month, day = map(int, date_str.split('-'))
            date_obj = datetime.date(year, month, day)
            
            # Check if date is not in the future
            current_date = datetime.date.today()
            if date_obj > current_date:
                return False
            
            # Check if date is not too far in the past (before 1900)
            if year < 1900:
                return False
            
            return True
        except ValueError:
            return False
    
    def _validate_name(self, name: str) -> bool:
        """
        Validate name format
        """
        name_str = str(name).strip()
        
        # Basic checks: not empty, contains only letters and spaces
        if not name_str:
            return False
        
        # Allow letters, spaces, hyphens, and apostrophes
        if re.match(r"^[A-Za-z\s\'\-]+$", name_str) and len(name_str) >= 2:
            return True
        
        return False
    
    def _validate_pattern(self, value: str, pattern_name: str) -> bool:
        """
        Validate value against a specific pattern
        """
        value_str = str(value).strip()
        pattern = self.patterns.get(pattern_name)
        
        if not pattern:
            return True  # If no pattern exists, consider valid
        
        return bool(re.match(pattern, value_str))


# Example usage
if __name__ == "__main__":
    # Example usage
    verifier = AIVerifier()
    validator = RuleBasedValidator()
    
    sample_fields = {
        "name": "RAMESH KUMAR",
        "dob": "1999-04-12",
        "id_number": "ABCDE1234F",
        "address": "123 Main Street, City, State"
    }
    
    validation_results = validator.validate_fields(sample_fields)
    print("Validation results:", validation_results)
    
    # Note: This would require an OpenAI API key to work
    # ai_result = verifier.validate_and_correct(sample_fields)
    # print("AI verification result:", ai_result)