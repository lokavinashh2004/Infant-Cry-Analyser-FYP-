import React, { useState } from 'react';
import axios from 'axios';
import { Music, AlertCircle } from 'lucide-react';
import { AnimatePresence, motion } from 'framer-motion';

// Import components
import { Header } from './components/Header';
import { Footer } from './components/Footer';
import { UploadCard } from './components/UploadCard';
import { Button } from './components/Button';
import { ResultCard } from './components/ResultCard';
import { LoadingSpinner } from './components/LoadingSpinner';

function App() {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const classifyAudio = async () => {
    if (!file) return;

    setLoading(true);
    setResult(null);
    setError(null);

    const formData = new FormData();
    formData.append('audio', file);

    try {
      const response = await axios.post('http://localhost:5000/predict', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setResult(response.data);
    } catch (err) {
      console.error(err);
      setError(err.response?.data?.error || 'Failed to classify audio. Is the backend running?');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app-container">
      <Header />

      <main className="container">
        <div className="glass-card">
          <UploadCard
            file={file}
            onFileSelect={(selectedFile) => {
              setFile(selectedFile);
              setResult(null);
              setError(null);
            }}
            onFileRemove={() => {
              setFile(null);
              setResult(null);
              setError(null);
            }}
            disabled={loading}
          />

          <div style={{ marginTop: 'var(--space-8)', textAlign: 'center' }}>
            <Button
              variant="primary"
              size="lg"
              onClick={classifyAudio}
              disabled={!file}
              loading={loading}
              icon={!loading && <Music size={20} />}
            >
              {loading ? 'Analyzing...' : 'Classify Cry'}
            </Button>
          </div>

          {loading && <LoadingSpinner text="Analyzing your baby's cry..." />}

          <AnimatePresence>
            {error && (
              <motion.div
                className="error-message"
                style={{ marginTop: 'var(--space-6)' }}
                initial={{ opacity: 0, height: 0 }}
                animate={{ opacity: 1, height: 'auto' }}
                exit={{ opacity: 0, height: 0 }}
              >
                <AlertCircle size={20} />
                {error}
              </motion.div>
            )}

            {result && !loading && (
              <motion.div
                style={{ marginTop: 'var(--space-8)' }}
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
              >
                {/* Age Classification Section */}
                {result.age_classification && (
                  <motion.div
                    className="result-card"
                    style={{
                      marginBottom: 'var(--space-6)',
                      background: result.age_classification.age_group === 'adult'
                        ? 'linear-gradient(135deg, rgba(239, 68, 68, 0.15), rgba(220, 38, 38, 0.1))'
                        : 'linear-gradient(135deg, rgba(34, 197, 94, 0.15), rgba(22, 163, 74, 0.1))',
                      border: result.age_classification.age_group === 'adult'
                        ? '1px solid rgba(239, 68, 68, 0.3)'
                        : '1px solid rgba(34, 197, 94, 0.3)'
                    }}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.5 }}
                  >
                    <div className="result-header">
                      <h3 className="result-title" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                        {result.age_classification.age_group === 'child' ? '👶' : result.age_classification.age_group === 'adult' ? '👤' : '❓'}
                        Age Classification
                      </h3>
                      <span
                        className="result-badge"
                        style={{
                          backgroundColor: result.age_classification.age_group === 'adult'
                            ? 'rgba(239, 68, 68, 0.2)'
                            : 'rgba(34, 197, 94, 0.2)',
                          color: result.age_classification.age_group === 'adult'
                            ? '#fca5a5'
                            : '#86efac'
                        }}
                      >
                        {result.age_classification.age_group.toUpperCase()}
                      </span>
                    </div>

                    <div className="recommendation-section" style={{ marginTop: 'var(--space-4)' }}>
                      <div className="recommendation-content" style={{ padding: '0' }}>
                        <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem', marginBottom: 'var(--space-3)' }}>
                          Confidence: <strong>{(result.age_classification.confidence * 100).toFixed(1)}%</strong>
                        </p>

                        {result.age_classification.key_features && (
                          <div style={{
                            display: 'grid',
                            gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))',
                            gap: 'var(--space-3)',
                            marginTop: 'var(--space-3)'
                          }}>
                            <div style={{
                              padding: 'var(--space-2)',
                              background: 'rgba(255, 255, 255, 0.05)',
                              borderRadius: '8px'
                            }}>
                              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '4px' }}>
                                Mean Pitch
                              </div>
                              <div style={{ fontSize: '0.9rem', color: 'var(--text-primary)', fontWeight: '600' }}>
                                {result.age_classification.key_features.mean_pitch.toFixed(0)} Hz
                              </div>
                            </div>
                            <div style={{
                              padding: 'var(--space-2)',
                              background: 'rgba(255, 255, 255, 0.05)',
                              borderRadius: '8px'
                            }}>
                              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '4px' }}>
                                Median Pitch
                              </div>
                              <div style={{ fontSize: '0.9rem', color: 'var(--text-primary)', fontWeight: '600' }}>
                                {result.age_classification.key_features.median_pitch.toFixed(0)} Hz
                              </div>
                            </div>
                            <div style={{
                              padding: 'var(--space-2)',
                              background: 'rgba(255, 255, 255, 0.05)',
                              borderRadius: '8px'
                            }}>
                              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '4px' }}>
                                Spectral Centroid
                              </div>
                              <div style={{ fontSize: '0.9rem', color: 'var(--text-primary)', fontWeight: '600' }}>
                                {result.age_classification.key_features.spectral_centroid.toFixed(0)} Hz
                              </div>
                            </div>
                          </div>
                        )}

                        {result.warning && (
                          <div style={{
                            marginTop: 'var(--space-4)',
                            padding: 'var(--space-3)',
                            background: 'rgba(251, 191, 36, 0.1)',
                            border: '1px solid rgba(251, 191, 36, 0.3)',
                            borderRadius: '8px',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '8px'
                          }}>
                            <AlertCircle size={18} style={{ color: '#fbbf24', flexShrink: 0 }} />
                            <span style={{ color: '#fde68a', fontSize: '0.9rem' }}>
                              {result.warning}
                            </span>
                          </div>
                        )}
                      </div>
                    </div>
                  </motion.div>
                )}

                <ResultCard
                  className={result.class}
                  confidence={result.confidence}
                />

                {/* Gemini Model Result Section */}
                {result.gemini_model && (
                  <motion.div
                    className="result-card"
                    style={{ marginTop: 'var(--space-6)', background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.1), rgba(255, 255, 255, 0.05))' }}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.5, delay: 0.2 }}
                  >
                    <div className="result-header">
                      <h3 className="result-title" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                        ✨ Gemini Advanced Analysis (Model 2.0 Flash)
                      </h3>
                      <span className="result-badge" style={{ backgroundColor: 'rgba(124, 58, 237, 0.2)', color: '#a78bfa' }}>
                        {result.gemini_model.category || "Processing..."}
                      </span>
                    </div>

                    <div className="recommendation-section" style={{ marginTop: 'var(--space-4)' }}>
                      <div className="recommendation-content" style={{ padding: '0' }}>
                        <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem', lineHeight: '1.6', whiteSpace: 'pre-line' }}>
                          {result.gemini_model.raw || "No detailed explanation available."}
                        </p>
                      </div>
                    </div>
                  </motion.div>
                )}
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </main>

      <Footer
        links={[
          { label: 'About', href: '#about' },
          { label: 'Privacy', href: '#privacy' },
          { label: 'Contact', href: '#contact' }
        ]}
      />
    </div>
  );
}

export default App;
