/**
 * Voice Assistant - Web Speech API
 * Use microphone to search, navigate, or get help
 */
(function() {
    'use strict';

    const VoiceAssistant = {
        recognition: null,
        isListening: false,
        isSupported: false,

        init() {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            if (!SpeechRecognition) {
                console.warn('Speech recognition not supported');
                return;
            }
            this.isSupported = true;
            this.recognition = new SpeechRecognition();
            this.recognition.continuous = false;
            this.recognition.interimResults = false;
            this.recognition.lang = 'en-US';

            this.recognition.onresult = (e) => this.handleResult(e);
            this.recognition.onerror = (e) => this.handleError(e);
            this.recognition.onend = () => { this.isListening = false; this.updateButton(); };

            this.createButton();
        },

        createButton() {
            const btn = document.createElement('button');
            btn.id = 'voice-assistant-btn';
            btn.className = 'voice-assistant-btn';
            btn.innerHTML = '<i class="bi bi-mic-fill"></i>';
            btn.title = 'Voice Assistant - Click to speak';
            btn.addEventListener('click', () => this.toggle());
            document.body.appendChild(btn);
        },

        updateButton() {
            const btn = document.getElementById('voice-assistant-btn');
            if (!btn) return;
            btn.classList.toggle('listening', this.isListening);
            btn.innerHTML = this.isListening ? '<i class="bi bi-mic-mute-fill"></i>' : '<i class="bi bi-mic-fill"></i>';
        },

        toggle() {
            if (!this.isSupported) {
                if (typeof showToast === 'function') showToast('Voice not supported in this browser', 'warning');
                return;
            }
            if (this.isListening) {
                this.recognition.stop();
                return;
            }
            this.isListening = true;
            this.updateButton();
            this.recognition.start();
        },

        handleResult(e) {
            const transcript = (e.results[0][0].transcript || '').trim().toLowerCase();
            this.processCommand(transcript);
        },

        handleError(e) {
            this.isListening = false;
            this.updateButton();
            if (e.error !== 'aborted' && typeof showToast === 'function') {
                showToast('Voice error: ' + (e.error || 'Unknown'), 'warning');
            }
        },

        processCommand(text) {
            const t = text;
            let action = null;

            if (t.includes('search') || t.includes('find') || t.includes('look for')) {
                const match = t.match(/(?:search|find|look for)\s+(?:for\s+)?(.+)/i) || t.match(/(.+)/);
                const query = (match && match[1]) ? match[1].trim() : '';
                if (query) {
                    window.location.href = '/search/?q=' + encodeURIComponent(query);
                } else {
                    window.location.href = '/search/';
                }
                return;
            }
            if (t.includes('cart') || t.includes('basket')) {
                window.location.href = '/cart/';
                return;
            }
            if (t.includes('order') || t.includes('my order')) {
                window.location.href = '/orders/';
                return;
            }
            if (t.includes('home') || t.includes('books')) {
                window.location.href = '/';
                return;
            }
            if (t.includes('checkout')) {
                window.location.href = '/orders/create/';
                return;
            }
            if (t.includes('help') || t.includes('what can you do')) {
                this.speak('You can say: search for books, view cart, my orders, go home, or checkout.');
                return;
            }

            // Default: treat as search
            if (t.length > 2) {
                window.location.href = '/search/?q=' + encodeURIComponent(text);
            } else if (typeof showToast === 'function') {
                showToast('Say "search for [book name]", "view cart", "my orders", or "help"', 'info');
            }
        },

        speak(text) {
            if (!window.speechSynthesis) return;
            const u = new SpeechSynthesisUtterance(text);
            u.rate = 0.9;
            u.pitch = 1;
            window.speechSynthesis.speak(u);
        }
    };

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', () => VoiceAssistant.init());
    } else {
        VoiceAssistant.init();
    }
})();
