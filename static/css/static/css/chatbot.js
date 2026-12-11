// =====================================================================
// FinAI Chatbot Interactive Logic
// Connects to /api/chatbot
// =====================================================================

document.addEventListener('DOMContentLoaded', function () {
    const bubble = document.getElementById('chatbotBubble');
    const windowEl = document.getElementById('chatbotWindow');
    const closeBtn = document.getElementById('closeChatbot');
    const sendBtn = document.getElementById('sendChatBtn');
    const inputEl = document.getElementById('chatInput');
    const messagesEl = document.getElementById('chatMessages');
    const chips = document.querySelectorAll('.chat-chip');

    if (!bubble || !windowEl) return;

    // Toggle chat window
    function toggleChat() {
        windowEl.classList.toggle('hidden');
        if (!windowEl.classList.contains('hidden')) {
            inputEl.focus();
            scrollToBottom();
        }
    }

    bubble.addEventListener('click', toggleChat);
    closeBtn.addEventListener('click', toggleChat);

    function scrollToBottom() {
        messagesEl.scrollTop = messagesEl.scrollHeight;
    }

    function formatBotMessage(text) {
        // Simple markdown parsing for bold and bullet points
        let formatted = text
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/\*(.*?)\*/g, '<em>$1</em>')
            .replace(/\n/g, '<br>');
        return formatted;
    }

    function appendMessage(text, sender) {
        const msgDiv = document.createElement('div');
        msgDiv.className = `chat-msg ${sender}`;
        if (sender === 'bot') {
            msgDiv.innerHTML = formatBotMessage(text);
        } else {
            msgDiv.textContent = text;
        }
        messagesEl.appendChild(msgDiv);
        scrollToBottom();
    }

    function showTypingIndicator() {
        const id = 'typingIndicator';
        const typingDiv = document.createElement('div');
        typingDiv.id = id;
        typingDiv.className = 'chat-msg bot text-muted';
        typingDiv.innerHTML = '<em>FinAI is thinking...</em>';
        messagesEl.appendChild(typingDiv);
        scrollToBottom();
        return id;
    }

    function removeTypingIndicator(id) {
        const el = document.getElementById(id);
        if (el) el.remove();
    }

    async function sendQuery(queryText) {
        if (!queryText.trim()) return;

        appendMessage(queryText, 'user');
        inputEl.value = '';

        const typingId = showTypingIndicator();

        try {
            const resp = await fetch('/api/chatbot', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ query: queryText })
            });
            const data = await resp.json();
            removeTypingIndicator(typingId);
            appendMessage(data.response || "I could not process that request. Please try again.", 'bot');
        } catch (err) {
            removeTypingIndicator(typingId);
            appendMessage("⚠️ Connection error with FinAI server. Please try again.", 'bot');
        }
    }

    sendBtn.addEventListener('click', () => sendQuery(inputEl.value));
    inputEl.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            sendQuery(inputEl.value);
        }
    });

    chips.forEach(chip => {
        chip.addEventListener('click', function () {
            const text = this.getAttribute('data-query') || this.textContent;
            sendQuery(text);
        });
    });
});
