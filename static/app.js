/**
 * Alexa Voice Assistant - Frontend JavaScript
 * Handles voice recognition, text-to-speech, and chat functionality
 */

class VoiceAssistant {
    constructor() {
        // Try to restore session from localStorage, or generate new one
        this.sessionId = localStorage.getItem('voiceAssistantSessionId') || this.generateSessionId();
        localStorage.setItem('voiceAssistantSessionId', this.sessionId);
        this.isListening = false;
        this.isSpeaking = false;
        this.isProcessing = false;
        
        // Web Speech API
        this.recognition = null;
        this.synthesis = window.speechSynthesis;
        
        // DOM elements
        this.chatHistory = document.getElementById('chatHistory');
        this.textInput = document.getElementById('textInput');
        this.sendButton = document.getElementById('sendButton');
        this.micButton = document.getElementById('micButton');
        this.clearButton = document.getElementById('clearButton');
        this.statusIndicator = document.getElementById('statusIndicator');
        this.statusText = document.getElementById('statusText');
        this.healthButton = document.getElementById('healthButton');
        this.healthModal = document.getElementById('healthModal');
        this.healthIndicator = document.getElementById('healthIndicator');
        
        this.initializeSpeechRecognition();
        this.bindEvents();
        this.updateStatus('Ready');
        this.checkSystemHealth();
        
        console.log('Voice Assistant initialized with session:', this.sessionId);
    }
    
    generateSessionId() {
        return 'session_' + Math.random().toString(36).substr(2, 9) + '_' + Date.now();
    }
    
    initializeSpeechRecognition() {
        if ('webkitSpeechRecognition' in window) {
            this.recognition = new webkitSpeechRecognition();
        } else if ('SpeechRecognition' in window) {
            this.recognition = new SpeechRecognition();
        } else {
            console.warn('Speech recognition not supported');
            this.micButton.disabled = true;
            this.micButton.title = 'Speech recognition not supported in this browser';
            return;
        }
        
        this.recognition.continuous = false;
        this.recognition.interimResults = false;
        this.recognition.lang = 'en-US';
        
        this.recognition.onstart = () => {
            this.isListening = true;
            this.updateMicButton();
            this.updateStatus('Listening...', 'listening');
        };
        
        this.recognition.onresult = (event) => {
            const transcript = event.results[0][0].transcript;
            console.log('Speech recognized:', transcript);
            this.textInput.value = transcript;
            this.sendMessage();
        };
        
        this.recognition.onerror = (event) => {
            console.error('Speech recognition error:', event.error);
            this.isListening = false;
            this.updateMicButton();
            
            let errorMessage = 'Speech recognition error';
            switch (event.error) {
                case 'no-speech':
                    errorMessage = "I couldn't hear you clearly. Please try speaking again or type your message.";
                    break;
                case 'audio-capture':
                    errorMessage = "Microphone access denied. Please check your browser settings.";
                    break;
                case 'not-allowed':
                    errorMessage = "Microphone permission denied. Please allow microphone access.";
                    break;
                default:
                    errorMessage = "Speech recognition failed. Please try typing your message.";
            }
            
            this.showError(errorMessage);
            this.updateStatus('Ready');
        };
        
        this.recognition.onend = () => {
            this.isListening = false;
            this.updateMicButton();
            if (!this.isProcessing) {
                this.updateStatus('Ready');
            }
        };
    }
    
    bindEvents() {
        // Send button
        this.sendButton.addEventListener('click', () => this.sendMessage());
        
        // Text input
        this.textInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });
        
        // Microphone button
        this.micButton.addEventListener('click', () => this.toggleListening());
        
        // Clear button
        this.clearButton.addEventListener('click', () => this.clearConversation());
        
        // Health button
        this.healthButton.addEventListener('click', () => this.showHealthModal());
        
        // Health modal close
        document.getElementById('closeHealthModal').addEventListener('click', () => {
            this.healthModal.style.display = 'none';
        });
        
        // Close modal on outside click
        this.healthModal.addEventListener('click', (e) => {
            if (e.target === this.healthModal) {
                this.healthModal.style.display = 'none';
            }
        });
        
        // Stop speech on click
        this.chatHistory.addEventListener('click', () => {
            if (this.isSpeaking) {
                this.stopSpeech();
            }
        });
    }
    
    updateMicButton() {
        if (this.isListening) {
            this.micButton.classList.add('recording');
            this.micButton.querySelector('.mic-text').textContent = 'Record';
        } else {
            this.micButton.classList.remove('recording');
            this.micButton.querySelector('.mic-text').textContent = 'Speak';
        }
    }
    
    updateStatus(text, className = '') {
        this.statusText.textContent = text;
        this.statusIndicator.className = 'status-indicator';
        if (className) {
            this.statusIndicator.classList.add(className);
        }
    }
    
    toggleListening() {
        if (!this.recognition) {
            this.showError('Speech recognition not available');
            return;
        }
        
        if (this.isListening) {
            this.recognition.stop();
        } else {
            if (this.isSpeaking) {
                this.stopSpeech();
            }
            this.recognition.start();
        }
    }
    
    async sendMessage() {
        const message = this.textInput.value.trim();
        if (!message || this.isProcessing) return;
        
        this.isProcessing = true;
        this.textInput.value = '';
        this.updateStatus('Processing...', 'processing');
        this.setButtonsDisabled(true);
        
        // Add user message to chat
        this.addMessage(message, 'user');
        
        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    message: message,
                    session_id: this.sessionId
                })
            });
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            const data = await response.json();
            
            if (data.success) {
                // Add assistant response to chat
                this.addMessage(data.response, 'assistant');
                
                // Speak the response
                this.speakText(data.response);
                
                // Log safety status
                if (data.safety_status === 'filtered') {
                    console.warn('Response was filtered:', data.violation_type);
                }
                
            } else {
                this.showError(data.error_message || 'Failed to get response');
            }
            
        } catch (error) {
            console.error('Error sending message:', error);
            this.showError('Failed to send message. Please check your connection and try again.');
        } finally {
            this.isProcessing = false;
            this.setButtonsDisabled(false);
            this.updateStatus('Ready');
        }
    }
    
    addMessage(content, sender) {
        const messageDiv = document.createElement('div');
        messageDiv.className = 'message';
        
        const messageClass = sender === 'user' ? 'user-message' : 'assistant-message';
        messageDiv.classList.add(messageClass);
        
        const now = new Date();
        const timeString = now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        
        // For assistant messages, parse markdown. For user messages, escape HTML
        const processedContent = sender === 'assistant' ? 
            this.parseMarkdown(content) : 
            `<p>${this.escapeHtml(content)}</p>`;
            
        // Debug: Log markdown processing for assistant messages
        if (sender === 'assistant') {
            console.log('Original content:', content);
            console.log('Processed content:', processedContent);
        }
        
        messageDiv.innerHTML = `
            <div class="message-content">
                ${processedContent}
            </div>
            <div class="message-time">${timeString}</div>
        `;
        
        this.chatHistory.appendChild(messageDiv);
        this.scrollToBottom();
    }
    
    speakText(text) {
        if (!this.synthesis) {
            console.warn('Speech synthesis not supported');
            return;
        }
        
        // Stop any current speech
        this.stopSpeech();
        
        // Clean markdown for speech synthesis
        const cleanText = this.cleanTextForSpeech(text);
        
        const utterance = new SpeechSynthesisUtterance(cleanText);
        
        // Configure for female voice
        utterance.rate = 0.85;        // Slightly slower, more natural
        utterance.pitch = 1.2;       // Higher pitch for female voice
        utterance.volume = 0.8;
        
        // Try to select a female voice
        this.setFemaleVoice(utterance);
        
        utterance.onstart = () => {
            this.isSpeaking = true;
            this.updateStatus('Speaking...', 'speaking');
        };
        
        utterance.onend = () => {
            this.isSpeaking = false;
            this.updateStatus('Ready');
        };
        
        utterance.onerror = (event) => {
            console.error('Speech synthesis error:', event.error);
            this.isSpeaking = false;
            this.updateStatus('Ready');
        };
        
        this.synthesis.speak(utterance);
    }
    
    setFemaleVoice(utterance) {
        // Get available voices
        const voices = this.synthesis.getVoices();
        
        // Preferred female voice names (common across browsers)
        const femaleVoiceNames = [
            'Microsoft Zira Desktop',     // Windows
            'Microsoft Aria Online',      // Windows 11
            'Google UK English Female',   // Chrome
            'Alex',                       // macOS (can be female)
            'Samantha',                   // macOS
            'Victoria',                   // macOS
            'Karen',                      // macOS
            'Moira',                      // macOS
            'Tessa',                      // macOS
            'Veena',                      // macOS
            'Fiona',                      // macOS
            'Female'                      // Generic
        ];
        
        // Try to find a female voice
        let selectedVoice = null;
        
        // First, try exact matches
        for (const voiceName of femaleVoiceNames) {
            selectedVoice = voices.find(voice => 
                voice.name.includes(voiceName) || 
                voice.name.toLowerCase().includes(voiceName.toLowerCase())
            );
            if (selectedVoice) break;
        }
        
        // If no exact match, try to find voices with "female" in the name
        if (!selectedVoice) {
            selectedVoice = voices.find(voice => 
                voice.name.toLowerCase().includes('female') ||
                voice.name.toLowerCase().includes('woman') ||
                voice.name.toLowerCase().includes('aria') ||
                voice.name.toLowerCase().includes('zira') ||
                voice.name.toLowerCase().includes('samantha')
            );
        }
        
        // If still no match, prefer voices from certain languages known to have female defaults
        if (!selectedVoice) {
            selectedVoice = voices.find(voice => 
                voice.lang.startsWith('en-') && 
                (voice.name.includes('Google') || voice.name.includes('Microsoft'))
            );
        }
        
        // Set the selected voice
        if (selectedVoice) {
            utterance.voice = selectedVoice;
            console.log('Selected female voice:', selectedVoice.name);
        } else {
            console.log('No specific female voice found, using default');
        }
    }
    
    stopSpeech() {
        if (this.synthesis && this.synthesis.speaking) {
            this.synthesis.cancel();
            this.isSpeaking = false;
            this.updateStatus('Ready');
        }
    }
    
    async clearConversation() {
        if (this.isProcessing) return;
        
        try {
            const response = await fetch('/api/clear', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    session_id: this.sessionId
                })
            });
            
            if (response.ok) {
                // Clear chat history (keep welcome message)
                const welcomeMessage = this.chatHistory.querySelector('.welcome-message');
                this.chatHistory.innerHTML = '';
                if (welcomeMessage) {
                    this.chatHistory.appendChild(welcomeMessage);
                }
                
                // Generate new session ID
                this.sessionId = this.generateSessionId();
                localStorage.setItem('voiceAssistantSessionId', this.sessionId);
                console.log('Conversation cleared, new session:', this.sessionId);
                
            } else {
                this.showError('Failed to clear conversation');
            }
            
        } catch (error) {
            console.error('Error clearing conversation:', error);
            this.showError('Failed to clear conversation');
        }
    }
    
    async checkSystemHealth() {
        try {
            const response = await fetch('/api/health');
            const health = await response.json();
            
            if (health.status === 'healthy') {
                this.healthIndicator.className = 'health-indicator';
            } else if (health.status === 'warning') {
                this.healthIndicator.className = 'health-indicator warning';
            } else {
                this.healthIndicator.className = 'health-indicator error';
            }
            
        } catch (error) {
            console.error('Health check failed:', error);
            this.healthIndicator.className = 'health-indicator error';
        }
    }
    
    async showHealthModal() {
        this.healthModal.style.display = 'block';
        const modalBody = document.getElementById('healthModalBody');
        modalBody.innerHTML = 'Loading...';
        
        try {
            const response = await fetch('/api/health');
            const health = await response.json();
            
            modalBody.innerHTML = `
                <div class="health-info">
                    <p><strong>Status:</strong> ${health.status}</p>
                    <p><strong>Active Sessions:</strong> ${health.active_sessions || 0}</p>
                    <p><strong>Safety Incidents:</strong> ${health.total_safety_incidents || 0}</p>
                    <p><strong>Timestamp:</strong> ${new Date(health.timestamp).toLocaleString()}</p>
                    ${health.error ? `<p><strong>Error:</strong> ${health.error}</p>` : ''}
                </div>
            `;
            
        } catch (error) {
            modalBody.innerHTML = `<p>Error loading health information: ${error.message}</p>`;
        }
    }
    
    showError(message) {
        this.addMessage(`Error: ${message}`, 'assistant');
    }
    
    setButtonsDisabled(disabled) {
        this.sendButton.disabled = disabled;
        this.micButton.disabled = disabled;
        this.clearButton.disabled = disabled;
        this.textInput.disabled = disabled;
    }
    
    scrollToBottom() {
        this.chatHistory.scrollTop = this.chatHistory.scrollHeight;
    }
    
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
    
    parseMarkdown(text) {
        // Enhanced markdown parser for better formatting
        let html = this.escapeHtml(text);
        
        // Convert line breaks first
        html = html.replace(/\r\n/g, '\n');
        html = html.replace(/\r/g, '\n');
        
        // Headers: # Header (do this before other processing)
        html = html.replace(/^### (.*$)/gm, '<h3>$1</h3>');
        html = html.replace(/^## (.*$)/gm, '<h2>$1</h2>');
        html = html.replace(/^# (.*$)/gm, '<h1>$1</h1>');
        
        // Bold text: **text** (process first to avoid conflicts)
        html = html.replace(/\*\*([^*\n]+?)\*\*/g, '<strong>$1</strong>');
        html = html.replace(/__([^_\n]+?)__/g, '<strong>$1</strong>');
        
        // Italic text: *text* (simple approach, process after bold)
        html = html.replace(/\*([^*\n<]+?)\*/g, '<em>$1</em>');
        html = html.replace(/_([^_\n<]+?)_/g, '<em>$1</em>');
        
        // Code: `code`
        html = html.replace(/`([^`\n]+?)`/g, '<code>$1</code>');
        
        // Lists: Convert - item to bullet points (handle indentation)
        html = html.replace(/^(\s*)- (.+)$/gm, '$1<li>$2</li>');
        
        // Wrap consecutive <li> elements in <ul> (improved)
        html = html.replace(/(<li>.*?<\/li>(?:\n<li>.*?<\/li>)*)/gs, '<ul>$1</ul>');
        
        // Clean up extra newlines in lists
        html = html.replace(/<\/li>\n<li>/g, '</li><li>');
        
        // Convert remaining single line breaks to <br>
        html = html.replace(/\n(?!<\/?(ul|li|h[1-6]|p))/g, '<br>');
        
        // Handle paragraphs: Split by double line breaks
        const sections = html.split(/\n\s*\n/);
        html = sections.map(section => {
            section = section.trim();
            // Don't wrap if it's already HTML tags or empty
            if (!section || section.startsWith('<') || section.includes('<li>') || section.includes('<h')) {
                return section;
            }
            // Don't wrap single line breaks that are now <br>
            if (section.includes('<br>') && !section.includes('<strong>') && !section.includes('<em>')) {
                return `<p>${section}</p>`;
            }
            return section;
        }).filter(s => s).join('\n\n');
        
        // Clean up extra spaces and newlines
        html = html.replace(/\n{3,}/g, '\n\n');
        html = html.replace(/\s+<\/li>/g, '</li>');
        html = html.replace(/<li>\s+/g, '<li>');
        
        return html;
    }
    
    cleanTextForSpeech(text) {
        // Remove markdown formatting for better speech synthesis
        let cleanText = text;
        
        // Remove bold and italic markers
        cleanText = cleanText.replace(/\*\*([^*]+?)\*\*/g, '$1');  // **bold** -> bold
        cleanText = cleanText.replace(/__([^_]+?)__/g, '$1');      // __bold__ -> bold
        cleanText = cleanText.replace(/\*([^*]+?)\*/g, '$1');      // *italic* -> italic
        cleanText = cleanText.replace(/_([^_]+?)_/g, '$1');        // _italic_ -> italic
        
        // Remove code markers
        cleanText = cleanText.replace(/`([^`]+?)`/g, '$1');        // `code` -> code
        
        // Convert bullet points to spoken format
        cleanText = cleanText.replace(/^- /gm, '• ');              // - item -> • item
        cleanText = cleanText.replace(/^\s*- /gm, '• ');           // indented - item -> • item
        
        // Remove headers markers but keep the text
        cleanText = cleanText.replace(/^#{1,6}\s+/gm, '');         // # Header -> Header
        
        // Clean up extra whitespace and line breaks
        cleanText = cleanText.replace(/\n{3,}/g, '\n\n');         // Multiple newlines -> double
        cleanText = cleanText.replace(/\s+/g, ' ');                // Multiple spaces -> single
        cleanText = cleanText.trim();
        
        // Add natural pauses for better speech flow
        cleanText = cleanText.replace(/\n\n/g, '. ');              // Paragraph breaks -> pauses
        cleanText = cleanText.replace(/\n/g, ', ');                // Line breaks -> short pauses
        
        // Fix common speech issues
        cleanText = cleanText.replace(/°C/g, ' degrees Celsius');  // °C -> degrees Celsius
        cleanText = cleanText.replace(/°F/g, ' degrees Fahrenheit'); // °F -> degrees Fahrenheit
        cleanText = cleanText.replace(/m\/s/g, ' meters per second'); // m/s -> meters per second
        cleanText = cleanText.replace(/hPa/g, ' hectopascals');     // hPa -> hectopascals
        cleanText = cleanText.replace(/%/g, ' percent');            // % -> percent
        
        // Remove emojis for cleaner speech
        cleanText = cleanText.replace(/[\u{1F600}-\u{1F64F}]|[\u{1F300}-\u{1F5FF}]|[\u{1F680}-\u{1F6FF}]|[\u{1F1E0}-\u{1F1FF}]|[\u{2600}-\u{26FF}]|[\u{2700}-\u{27BF}]/gu, '');
        
        return cleanText;
    }
}

// Initialize the voice assistant when the page loads
document.addEventListener('DOMContentLoaded', () => {
    window.voiceAssistant = new VoiceAssistant();
});

// Handle page visibility changes
document.addEventListener('visibilitychange', () => {
    if (document.hidden && window.voiceAssistant) {
        window.voiceAssistant.stopSpeech();
    }
});

// Handle beforeunload
window.addEventListener('beforeunload', () => {
    if (window.voiceAssistant) {
        window.voiceAssistant.stopSpeech();
    }
});