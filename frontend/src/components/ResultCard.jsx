import React from 'react';
import { CheckCircle2, AlertCircle, TrendingUp } from 'lucide-react';
import { motion } from 'framer-motion';
import './ResultCard.css';

const RECOMMENDATIONS = {
  hungry: "It's likely time for a feeding. Check if it's been 2-3 hours since the last meal.",
  sleepy: "Your baby might be ready for a nap. Look for other sleepy cues like yawning or eye rubbing.",
  discomfort: "Check for a wet diaper, uncomfortable clothing, or room temperature issues.",
  pain: "Ensure there's nothing causing physical distress. Consult a pediatrician if crying persists.",
  belly_pain: "Could indicate gas or digestive discomfort. Try gentle tummy massage or burping.",
  burping: "Your baby may need to burp. Try holding them upright and gently patting their back.",
};

export const ResultCard = ({ 
  className, 
  confidence,
  recommendations,
  timestamp = new Date()
}) => {
  const confidencePercent = (confidence * 100).toFixed(1);
  const isHighConfidence = confidence >= 0.7;

  return (
    <motion.div 
      className="result-card"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
    >
      {/* Header */}
      <div className="result-header">
        <h3 className="result-title">Analysis Result</h3>
        <span className={`result-badge ${isHighConfidence ? 'high-confidence' : ''}`}>
          {className}
        </span>
      </div>

      {/* Confidence Meter */}
      <div className="confidence-section">
        <div className="confidence-header">
          <div className="confidence-label">
            <TrendingUp size={18} />
            <span>Confidence Level</span>
          </div>
          <span className="confidence-value">{confidencePercent}%</span>
        </div>
        
        <div className="confidence-bar-container">
          <motion.div 
            className="confidence-bar" 
            initial={{ width: 0 }}
            animate={{ width: `${confidencePercent}%` }}
            transition={{ duration: 1, ease: "easeOut" }}
            style={{
              background: isHighConfidence 
                ? 'linear-gradient(90deg, var(--primary), var(--accent))'
                : 'linear-gradient(90deg, #F59E0B, #F97316)'
            }}
          />
        </div>

        <div className="confidence-indicator">
          <span className={`indicator-dot ${isHighConfidence ? 'active' : ''}`}></span>
          <span className="indicator-text">
            {isHighConfidence ? 'High Confidence' : 'Moderate Confidence'}
          </span>
        </div>
      </div>

      {/* Recommendations */}
      <div className="recommendation-section">
        <div className="recommendation-icon">
          {isHighConfidence ? (
            <CheckCircle2 className="icon-success" size={24} />
          ) : (
            <AlertCircle className="icon-warning" size={24} />
          )}
        </div>
        <div className="recommendation-content">
          <h4 className="recommendation-title">What to do:</h4>
          <p className="recommendation-text">
            {recommendations || RECOMMENDATIONS[className] || 
              `Our model has identified this cry as ${className}. Please monitor your baby's behavior.`}
          </p>
        </div>
      </div>

      {/* Metadata */}
      <div className="result-metadata">
        <span className="metadata-item">
          Analyzed at {timestamp.toLocaleTimeString()}
        </span>
      </div>
    </motion.div>
  );
};
