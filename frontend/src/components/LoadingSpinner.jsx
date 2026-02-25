import React from 'react';
import { motion } from 'framer-motion';
import './LoadingSpinner.css';

export const LoadingSpinner = ({ 
  size = 'md',
  text = 'Analyzing audio...'
}) => {
  return (
    <div className="loading-spinner-container">
      <motion.div 
        className={`loading-spinner loading-spinner-${size}`}
        animate={{ rotate: 360 }}
        transition={{ duration: 1, repeat: Infinity, ease: "linear" }}
      >
        <div className="spinner-ring"></div>
        <div className="spinner-ring"></div>
        <div className="spinner-ring"></div>
      </motion.div>
      {text && <p className="loading-text">{text}</p>}
    </div>
  );
};
