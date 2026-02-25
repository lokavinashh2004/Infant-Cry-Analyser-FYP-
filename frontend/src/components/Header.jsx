import React from 'react';
import { Baby } from 'lucide-react';
import { motion } from 'framer-motion';
import './Header.css';

export const Header = ({ 
  title = "Infant Cry Analyser", 
  subtitle = "Understand your baby's needs with AI",
  showLogo = true,
  className = ""
}) => {
  return (
    <header className={`app-header ${className}`}>
      <motion.div 
        className="header-content"
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6 }}
      >
        {showLogo && (
          <div className="logo-container">
            <Baby className="logo-icon" size={40} />
          </div>
        )}
        <h1 className="header-title">{title}</h1>
        <p className="header-subtitle">{subtitle}</p>
      </motion.div>
    </header>
  );
};
