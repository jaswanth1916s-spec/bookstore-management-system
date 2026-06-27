// Bookstore AI Assistant JS Controller

document.addEventListener('DOMContentLoaded', () => {
    const chatToggle = document.getElementById('chatbot-toggle');
    const chatClose = document.getElementById('chatbot-close');
    const chatPanel = document.getElementById('chatbot-panel');
    const chatInput = document.getElementById('chatbot-input');
    const chatSend = document.getElementById('chatbot-send');
    const chatMessages = document.getElementById('chatbot-messages');

    if (!chatToggle || !chatPanel) return;

    // Toggle panel visibility
    chatToggle.addEventListener('click', () => {
        chatPanel.classList.toggle('show');
        if (chatPanel.classList.contains('show')) {
            chatInput.focus();
            scrollToBottom();
        }
    });

    chatClose.addEventListener('click', () => {
        chatPanel.classList.remove('show');
    });

    // Send message on click
    chatSend.addEventListener('click', () => {
        sendMessage();
    });

    // Send message on Enter key
    chatInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
            e.preventDefault();
            sendMessage();
        }
    });

    // Auto-scroll to bottom of message list
    function scrollToBottom() {
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    // Convert markdown (lists, links, bold) to HTML format safely
    function parseMarkdown(text) {
        // HTML escape helper
        let escaped = text
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;");

        // Parse Bold (**text**)
        escaped = escaped.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');

        // Parse List Items (• text or * text)
        escaped = escaped.replace(/•\s*(.*?)(?=\n|$)/g, '<li>$1</li>');
        escaped = escaped.replace(/(<li>.*?<\/li>)+/g, '<ul>$&</ul>');

        // Parse Links ([text](url))
        escaped = escaped.replace(/\[(.*?)\]\((.*?)\)/g, '<a href="$2" class="text-primary fw-semibold" target="_blank">$1</a>');

        // Replace newlines with breaks (ignoring inside lists)
        escaped = escaped.replace(/\n/g, '<br>');

        return escaped;
    }

    // Send message function
    function sendMessage() {
        const text = chatInput.value.trim();
        if (!text) return;

        // Display user bubble
        appendMessage(text, 'user');
        chatInput.value = '';

        // Add typing indicator bubble
        const typingId = showTypingIndicator();

        // Get CSRF Token from cookie or input
        let csrfToken = '';
        const csrfInput = document.querySelector('[name=csrfmiddlewaretoken]');
        if (csrfInput) {
            csrfToken = csrfInput.value;
        }

        // Fetch API request
        fetch('/assistant/chat/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken,
                'X-Requested-With': 'XMLHttpRequest'
            },
            body: JSON.stringify({ message: text })
        })
        .then(response => {
            if (!response.ok) {
                throw new Error('Network response was not ok');
            }
            return response.json();
        })
        .then(data => {
            removeTypingIndicator(typingId);
            if (data.response) {
                appendMessage(data.response, 'bot');
            } else {
                appendMessage("I couldn't process that query. Please try again.", 'bot');
            }
        })
        .catch(error => {
            console.error('Error:', error);
            removeTypingIndicator(typingId);
            appendMessage("Sorry, I'm experiencing connection issues right now.", 'bot');
        });
    }

    // Append a message bubble to the container
    function appendMessage(text, sender) {
        const bubble = document.createElement('div');
        bubble.className = `chatbot-msg ${sender}`;
        
        if (sender === 'bot') {
            bubble.innerHTML = `<p class="mb-0">${parseMarkdown(text)}</p>`;
        } else {
            bubble.innerHTML = `<p class="mb-0">${parseMarkdown(text)}</p>`;
        }
        
        chatMessages.appendChild(bubble);
        scrollToBottom();
    }

    // Show typing loader
    function showTypingIndicator() {
        const typingId = 'typing-' + Date.now();
        const bubble = document.createElement('div');
        bubble.className = `chatbot-msg bot typing-indicator-bubble`;
        bubble.id = typingId;
        bubble.innerHTML = `
            <div class="typing-dots">
                <span></span>
                <span></span>
                <span></span>
            </div>
        `;
        chatMessages.appendChild(bubble);
        scrollToBottom();
        return typingId;
    }

    // Remove typing loader
    function removeTypingIndicator(id) {
        const loader = document.getElementById(id);
        if (loader) {
            loader.remove();
        }
    }
});
