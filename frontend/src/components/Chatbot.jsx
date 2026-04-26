import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';
import { Send, Bot, User, Loader2 } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import './Chatbot.css';

export const Chatbot = ({ cryResult }) => {
    const [messages, setMessages] = useState([
        { id: 1, sender: 'bot', text: "Hi there! I'm your BabyCare Assistant. Do you need help soothing your baby, understanding their needs, or have any other baby-care questions?" }
    ]);
    const [input, setInput] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const messagesEndRef = useRef(null);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages, isLoading]);

    const handleSend = async () => {
        if (!input.trim()) return;

        const userMsg = { id: Date.now(), sender: 'user', text: input.trim() };
        setMessages(prev => [...prev, userMsg]);
        setInput('');
        setIsLoading(true);

        try {
            const response = await axios.post('http://localhost:5000/chat', {
                message: userMsg.text,
                cry_result: cryResult ? {
                    class: cryResult.class,
                    confidence: cryResult.confidence
                } : null
            });

            const botMsg = { id: Date.now() + 1, sender: 'bot', text: response.data.reply };
            setMessages(prev => [...prev, botMsg]);
        } catch (error) {
            console.error("Chat error:", error);
            const errorMsg = { id: Date.now() + 1, sender: 'bot', text: "Sorry, I'm having trouble connecting right now. Please try again." };
            setMessages(prev => [...prev, errorMsg]);
        } finally {
            setIsLoading(false);
        }
    };

    const handleKeyDown = (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSend();
        }
    };

    return (
        <div className="chatbot-container glass-card">
            <div className="chatbot-header">
                <Bot className="chatbot-icon" size={24} />
                <div>
                    <h3>BabyCare Assistant</h3>
                    <p>Ask me for tips & soothing techniques!</p>
                </div>
            </div>

            <div className="chatbot-messages">
                <AnimatePresence>
                    {messages.map((msg) => (
                        <motion.div
                            key={msg.id}
                            initial={{ opacity: 0, y: 10 }}
                            animate={{ opacity: 1, y: 0 }}
                            className={`chat-bubble-wrapper ${msg.sender === 'user' ? 'user-wrapper' : 'bot-wrapper'}`}
                        >
                            {msg.sender === 'bot' && (
                                <div className="avatar bot-avatar">
                                    <Bot size={16} />
                                </div>
                            )}
                            <div className={`chat-bubble ${msg.sender === 'user' ? 'user-bubble' : 'bot-bubble'}`}>
                                {msg.text}
                            </div>
                            {msg.sender === 'user' && (
                                <div className="avatar user-avatar">
                                    <User size={16} />
                                </div>
                            )}
                        </motion.div>
                    ))}
                </AnimatePresence>

                {isLoading && (
                    <motion.div
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 }}
                        className="chat-bubble-wrapper bot-wrapper"
                    >
                        <div className="avatar bot-avatar">
                            <Bot size={16} />
                        </div>
                        <div className="chat-bubble bot-bubble typing-indicator">
                            <Loader2 className="spinner" size={16} />
                            <span>Thinking...</span>
                        </div>
                    </motion.div>
                )}
                <div ref={messagesEndRef} />
            </div>

            <div className="chatbot-input-area">
                <textarea
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    onKeyDown={handleKeyDown}
                    placeholder="Ask a question..."
                    rows={1}
                />
                <button
                    onClick={handleSend}
                    disabled={!input.trim() || isLoading}
                    className="send-button"
                >
                    <Send size={18} />
                </button>
            </div>
        </div>
    );
};
