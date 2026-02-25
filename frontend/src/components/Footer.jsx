import React from 'react';
import { Heart } from 'lucide-react';
import './Footer.css';

export const Footer = ({ 
  year = new Date().getFullYear(),
  links = []
}) => {
  return (
    <footer className="app-footer">
      <div className="footer-content">
        {links.length > 0 && (
          <nav className="footer-links">
            {links.map((link, index) => (
              <a 
                key={index}
                href={link.href}
                className="footer-link"
                target="_blank"
                rel="noopener noreferrer"
              >
                {link.label}
              </a>
            ))}
          </nav>
        )}
        
        <p className="footer-text">
          <span>© {year} Infant Cry Analyser FYP.</span>
          <span className="footer-separator">•</span>
          <span className="footer-made-with">
            Made with <Heart size={14} className="heart-icon" /> for parents everywhere
          </span>
        </p>
      </div>
    </footer>
  );
};
