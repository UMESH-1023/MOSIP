import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { ocrAPI } from '../utils/api';

const DocumentResults = () => {
  const { documentId } = useParams();
  const [documentData, setDocumentData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [manualCorrections, setManualCorrections] = useState({});
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    fetchDocumentResults();
  }, [documentId]);

  const fetchDocumentResults = async () => {
    try {
      setLoading(true);
      // In a real implementation, this would call the backend API
      // For now, we'll simulate with mock data
      setTimeout(() => {
        setDocumentData({
          id: documentId,
          status: "ai_review",
          extracted_fields: {
            name: "RAMESH KUMAR",
            dob: "1999-04-12",
            id_number: "ABCDE1234F",
            address: "123 Main Street, City, State",
            document_type: "PAN Card"
          },
          confidence_score: 0.92,
          processing_time: 4.2,
          ocr_engine_used: "tesseract",
          issues_detected: ["Name capitalization", "Address formatting"],
          corrections_made: {
            "dob": "1999-04-11 -> 1999-04-12"
          }
        });
        setLoading(false);
      }, 1000);
      
      // Uncomment the following for real API call:
      /*
      const response = await ocrAPI.getOCRResult(documentId);
      setDocumentData(response.data);
      setLoading(false);
      */
    } catch (err) {
      setError('Failed to fetch document results');
      setLoading(false);
      console.error('Error fetching document results:', err);
    }
  };

  const handleFieldChange = (fieldName, value) => {
    setManualCorrections(prev => ({
      ...prev,
      [fieldName]: value
    }));
  };

  const handleSubmitCorrections = async () => {
    if (Object.keys(manualCorrections).length === 0) {
      alert('No corrections to submit');
      return;
    }

    setIsSubmitting(true);
    try {
      // In a real implementation, this would submit corrections to the backend
      console.log('Submitting corrections:', manualCorrections);
      
      // Mock API call
      setTimeout(() => {
        alert('Corrections submitted successfully!');
        setIsSubmitting(false);
        setManualCorrections({});
      }, 1000);
      
      // Uncomment the following for real API call:
      /*
      await ocrAPI.validateDocument(documentId, manualCorrections);
      
      alert('Corrections submitted successfully!');
      setIsSubmitting(false);
      setManualCorrections({});
      */
    } catch (err) {
      console.error('Error submitting corrections:', err);
      alert('Failed to submit corrections');
      setIsSubmitting(false);
    }
  };

  const getConfidenceClass = (confidence) => {
    if (confidence >= 0.99) return 'confidence-high';
    if (confidence >= 0.95) return 'confidence-medium';
    return 'confidence-low';
  };

  const getStatusClass = (status) => {
    if (status && status.toLowerCase().includes('auto')) return 'status-auto-approved';
    if (status && status.toLowerCase().includes('ai')) return 'status-ai-review';
    if (status && status.toLowerCase().includes('manual')) return 'status-manual-review';
    return 'status-ai-review'; // default
  };

  if (loading) {
    return (
      <div className="results-container">
        <div className="processing-status">
          <h2>Loading Document Results...</h2>
          <div className="progress-bar">
            <div className="progress-fill" style={{ width: '60%' }}></div>
          </div>
          <p>Please wait while we load your document results</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="results-container">
        <div className="result-card">
          <h3>Error Loading Results</h3>
          <p>{error}</p>
          <button className="btn btn-secondary" onClick={fetchDocumentResults}>
            Retry
          </button>
        </div>
      </div>
    );
  }

  if (!documentData) {
    return (
      <div className="results-container">
        <div className="result-card">
          <h3>Document Not Found</h3>
          <p>The requested document could not be found.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="results-container">
      <div className="result-card">
        <h2 className="result-title">Document Processing Results</h2>
        
        <div style={{ marginBottom: '20px' }}>
          <span className="status-badge {getStatusClass(documentData.status)}">
            {documentData.status}
          </span>
          <span className={`confidence-badge ${getConfidenceClass(documentData.confidence_score)}`}>
            Confidence: {(documentData.confidence_score * 100).toFixed(1)}%
          </span>
        </div>
        
        <div className="field-item">
          <div className="field-label">Document ID</div>
          <div className="field-value">{documentData.id || documentId}</div>
        </div>
        
        <div className="field-item">
          <div className="field-label">OCR Engine Used</div>
          <div className="field-value">{documentData.ocr_engine_used || 'Unknown'}</div>
        </div>
        
        <div className="field-item">
          <div className="field-label">Processing Time</div>
          <div className="field-value">{documentData.processing_time?.toFixed(2) || '0.00'} seconds</div>
        </div>
        
        <div className="field-item">
          <div className="field-label">Issues Detected</div>
          <div className="field-value">
            {documentData.issues_detected && documentData.issues_detected.length > 0 
              ? documentData.issues_detected.join(', ') 
              : 'None'}
          </div>
        </div>
        
        <div className="field-item">
          <div className="field-label">Corrections Made</div>
          <div className="field-value">
            {documentData.corrections_made && Object.keys(documentData.corrections_made).length > 0 
              ? Object.entries(documentData.corrections_made).map(([field, correction]) => 
                  <div key={field}>{field}: {correction}</div>
                ).join(', ')
              : 'None'}
          </div>
        </div>
      </div>
      
      <div className="result-card">
        <h3>Extracted Fields</h3>
        
        {Object.entries(documentData.extracted_fields).map(([field, value]) => (
          <div key={field} className="field-item">
            <div className="field-label">
              {field.replace('_', ' ').toUpperCase()}
              {manualCorrections[field] && (
                <span style={{ color: 'orange', marginLeft: '10px' }}>Modified</span>
              )}
            </div>
            <input
              type="text"
              value={manualCorrections[field] || value || ''}
              onChange={(e) => handleFieldChange(field, e.target.value)}
              className="field-value"
              style={{
                width: '100%',
                padding: '8px',
                border: '1px solid #ccc',
                borderRadius: '4px',
                marginTop: '5px'
              }}
            />
          </div>
        ))}
        
        <div style={{ marginTop: '20px', textAlign: 'center' }}>
          <button 
            className="btn btn-success" 
            onClick={handleSubmitCorrections}
            disabled={isSubmitting || Object.keys(manualCorrections).length === 0}
          >
            {isSubmitting ? 'Submitting...' : 'Submit Corrections'}
          </button>
        </div>
      </div>
    </div>
  );
};

export default DocumentResults;