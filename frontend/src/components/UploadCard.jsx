import React, { useState, useRef } from 'react';
import { Upload, X, AudioWaveform } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import './UploadCard.css';

export const UploadCard = ({ 
  file, 
  onFileSelect, 
  onFileRemove,
  maxSize = 10,
  acceptedFormats = ['audio/*'],
  disabled = false 
}) => {
  const [dragging, setDragging] = useState(false);
  const fileInputRef = useRef(null);

  const handleDragOver = (e) => {
    e.preventDefault();
    if (!disabled) setDragging(true);
  };

  const handleDragLeave = () => {
    setDragging(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDragging(false);
    
    if (disabled) return;
    
    const droppedFile = e.dataTransfer.files[0];
    if (droppedFile && droppedFile.type.startsWith('audio/')) {
      onFileSelect(droppedFile);
    }
  };

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile) {
      onFileSelect(selectedFile);
    }
  };

  const handleRemove = (e) => {
    e.stopPropagation();
    onFileRemove?.();
  };

  return (
    <div className="upload-card">
      <div 
        className={`upload-zone ${dragging ? 'dragging' : ''} ${file ? 'has-file' : ''} ${disabled ? 'disabled' : ''}`}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        onClick={() => !disabled && fileInputRef.current?.click()}
        role="button"
        tabIndex={0}
        aria-label="Upload audio file"
        onKeyDown={(e) => {
          if (e.key === 'Enter' || e.key === ' ') {
            e.preventDefault();
            !disabled && fileInputRef.current?.click();
          }
        }}
      >
        <input 
          type="file" 
          ref={fileInputRef} 
          onChange={handleFileChange} 
          accept={acceptedFormats.join(',')} 
          className="upload-input"
          disabled={disabled}
          aria-hidden="true"
        />
        
        <AnimatePresence mode="wait">
          {file ? (
            <motion.div
              key="file-preview"
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.9 }}
              className="file-preview"
            >
              <div className="file-icon-wrapper">
                <AudioWaveform className="file-icon" size={48} />
              </div>
              
              <div className="file-info">
                <p className="file-name">{file.name}</p>
                <p className="file-size">{(file.size / 1024 / 1024).toFixed(2)} MB</p>
              </div>
              
              {onFileRemove && (
                <button 
                  className="remove-file-btn"
                  onClick={handleRemove}
                  aria-label="Remove file"
                >
                  <X size={20} />
                </button>
              )}
            </motion.div>
          ) : (
            <motion.div
              key="upload-prompt"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="upload-prompt"
            >
              <Upload className="upload-icon" size={64} />
              <div className="upload-text">
                <p className="upload-title">Click to upload or drag & drop</p>
                <p className="upload-subtitle">WAV, MP3, or OGG (max {maxSize}MB)</p>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
      
      {file && (
        <motion.audio 
          initial={{ opacity: 0, height: 0 }}
          animate={{ opacity: 1, height: 'auto' }}
          exit={{ opacity: 0, height: 0 }}
          className="audio-preview" 
          src={URL.createObjectURL(file)} 
          controls 
          onClick={(e) => e.stopPropagation()}
        />
      )}
    </div>
  );
};
