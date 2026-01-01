import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import axios from 'axios';

const OCRDashboard = () => {
  const [stats, setStats] = useState({
    totalProcessed: 0,
    autoApproved: 0,
    aiReview: 0,
    manualReview: 0
  });

  useEffect(() => {
    // Fetch dashboard statistics
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      // In a real implementation, this would call the backend API
      // For now, we'll use mock data
      setStats({
        totalProcessed: 142,
        autoApproved: 118,
        aiReview: 18,
        manualReview: 6
      });
    } catch (error) {
      console.error('Error fetching stats:', error);
    }
  };

  return (
    <div className="dashboard-container">
      <div className="card">
        <h3 className="card-title">Total Documents Processed</h3>
        <p className="card-content">{stats.totalProcessed}</p>
      </div>
      
      <div className="card">
        <h3 className="card-title">Auto-Approved</h3>
        <p className="card-content">{stats.autoApproved}</p>
      </div>
      
      <div className="card">
        <h3 className="card-title">AI Review Required</h3>
        <p className="card-content">{stats.aiReview}</p>
      </div>
      
      <div className="card">
        <h3 className="card-title">Manual Review Required</h3>
        <p className="card-content">{stats.manualReview}</p>
      </div>
      
      <div className="card" style={{ gridColumn: '1 / -1' }}>
        <h3 className="card-title">Quick Actions</h3>
        <div className="card-content">
          <Link to="/upload" className="btn btn-success">Upload New Document</Link>
          <Link to="/search" className="btn btn-secondary" style={{ marginLeft: '10px' }}>Search Documents</Link>
        </div>
      </div>
    </div>
  );
};

export default OCRDashboard;