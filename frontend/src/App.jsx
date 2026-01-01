import React from 'react';
import { Routes, Route } from 'react-router-dom';
import OCRDashboard from './pages/OCRDashBoard';
import DocumentUpload from './pages/DocumentUpload';
import DocumentResults from './pages/DocumentResults';
import './App.css';

function App() {
  return (
    <div className="App">
      <header className="app-header">
        <h1>Smart OCR & Verification Engine</h1>
      </header>
      
      <main className="app-main">
        <Routes>
          <Route path="/" element={<OCRDashboard />} />
          <Route path="/upload" element={<DocumentUpload />} />
          <Route path="/results/:documentId" element={<DocumentResults />} />
        </Routes>
      </main>
      
      <footer className="app-footer">
        <p>© 2024 Smart OCR & Verification Engine</p>
      </footer>
    </div>
  );
}

export default App;