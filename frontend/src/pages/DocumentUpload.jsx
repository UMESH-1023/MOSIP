import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ocrAPI } from '../utils/api';

const DocumentUpload = () => {
  const [file, setFile] = useState(null);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [processingStatus, setProcessingStatus] = useState(null);
  const [documentId, setDocumentId] = useState(null);
  const navigate = useNavigate();

  const handleFileChange = (e) => {
    setFile(e.target.files[0]);
  };

  const handleUpload = async () => {
    if (!file) {
      alert('Please select a file to upload');
      return;
    }

    setIsUploading(true);
    setUploadProgress(0);
    setProcessingStatus('Starting upload...');
    
    try {
      const formData = new FormData();
      formData.append('file', file);

      // Upload file to backend
      const response = await ocrAPI.processDocument(file);
      
      // Update progress manually since we're using the utility function
      setUploadProgress(100);

      setDocumentId(response.data.id);
      setProcessingStatus(`Processing complete. Document ID: ${response.data.id}`);
      
      // Navigate to results page after a short delay
      setTimeout(() => {
        navigate(`/results/${response.data.id}`);
      }, 2000);
      
    } catch (error) {
      console.error('Upload error:', error);
      setProcessingStatus(`Upload failed: ${error.message}`);
    } finally {
      setIsUploading(false);
    }
  };

  const handleDragOver = (e) => {
    e.preventDefault();
  };

  const handleDrop = (e) => {
    e.preventDefault();
    const droppedFile = e.dataTransfer.files[0];
    if (droppedFile) {
      setFile(droppedFile);
    }
  };

  return (
    <div className="upload-container">
      <h2>Upload Document for OCR Processing</h2>
      
      <div 
        className={`upload-area ${isUploading ? 'drag-over' : ''}`}
        onDragOver={handleDragOver}
        onDrop={handleDrop}
        onClick={() => document.getElementById('file-input').click()}
      >
        <div className="upload-icon">📁</div>
        <p className="upload-text">
          {file ? `Selected: ${file.name}` : 'Drag & drop your document here or click to browse'}
        </p>
        <input
          id="file-input"
          type="file"
          accept="image/*,application/pdf"
          onChange={handleFileChange}
          style={{ display: 'none' }}
        />
        <button className="upload-button" disabled={isUploading}>
          {file ? 'Change File' : 'Select File'}
        </button>
      </div>

      {file && !isUploading && (
        <div style={{ marginTop: '20px', textAlign: 'center' }}>
          <button 
            className="btn btn-success" 
            onClick={handleUpload}
            disabled={isUploading}
          >
            {isUploading ? 'Processing...' : 'Process Document'}
          </button>
        </div>
      )}

      {isUploading && (
        <div className="processing-status">
          <p>Uploading and processing document...</p>
          <div className="progress-bar">
            <div 
              className="progress-fill" 
              style={{ width: `${uploadProgress}%` }}
            ></div>
          </div>
          <p>{uploadProgress}% complete</p>
          {processingStatus && <p>{processingStatus}</p>}
        </div>
      )}

      {documentId && !isUploading && (
        <div className="result-card">
          <h3>Processing Complete!</h3>
          <p>Document ID: {documentId}</p>
          <p>Status: Processing finished</p>
        </div>
      )}

      <div style={{ marginTop: '30px' }}>
        <h3>Supported Formats</h3>
        <ul>
          <li>Images: JPG, PNG, TIFF</li>
          <li>Documents: PDF</li>
          <li>Recommended: High resolution (300 DPI) for best results</li>
        </ul>
      </div>
    </div>
  );
};

export default DocumentUpload;