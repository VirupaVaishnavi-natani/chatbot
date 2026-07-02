function sendMessage() {
    const inputField = document.getElementById('user-input');
    const query = inputField.value.trim();
    if (!query) return;

    // Hide welcome card on first message
    const welcomeCard = document.querySelector('.welcome-card');
    if (welcomeCard) {
        welcomeCard.style.display = 'none';
    }

    // Append user message
    appendMessage(query, 'user-message');
    inputField.value = '';

    // Show typing indicator
    const typingIndicator = document.getElementById('typing-indicator');
    typingIndicator.style.display = 'flex';
    scrollToBottom();

    // Disable input and send button during query processing
    const sendBtn = document.getElementById('send-button');
    inputField.disabled = true;
    sendBtn.disabled = true;

    fetch('/get_response', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ message: query })
    })
    .then(response => response.json())
    .then(data => {
        // Hide typing indicator
        typingIndicator.style.display = 'none';
        // Append bot response
        appendMessage(data.response, 'bot-message', data.source);
    })
    .catch(error => {
        console.error('Error:', error);
        typingIndicator.style.display = 'none';
        appendMessage('Error processing request. Ensure the backend server is running.', 'bot-message', 'System Error');
    })
    .finally(() => {
        // Re-enable input and button
        inputField.disabled = false;
        sendBtn.disabled = false;
        inputField.focus();
        scrollToBottom();
    });
}

function sendSuggested(query) {
    const inputField = document.getElementById('user-input');
    inputField.value = query;
    sendMessage();
}

function appendMessage(text, className, source = null) {
    const chatBox = document.getElementById('chat-box');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${className}`;
    
    // Create text wrapper to separate from meta tags
    const textSpan = document.createElement('span');
    textSpan.innerText = text;
    messageDiv.appendChild(textSpan);

    if (source) {
        const breakEl = document.createElement('br');
        messageDiv.appendChild(breakEl);
        
        const sourceSpan = document.createElement('span');
        sourceSpan.className = 'source-tag';
        
        // Pick an icon based on source
        let iconHtml = '<i class="fa-solid fa-microchip"></i> ';
        if (source.includes('NLTK')) {
            iconHtml = '<i class="fa-solid fa-brain"></i> ';
        } else if (source.includes('Transformers')) {
            iconHtml = '<i class="fa-solid fa-wand-magic-sparkles"></i> ';
        } else if (source.includes('Wikipedia')) {
            iconHtml = '<i class="fa-brands fa-wikipedia-w"></i> ';
        } else if (source.includes('Fallback')) {
            iconHtml = '<i class="fa-solid fa-circle-info"></i> ';
        }
        
        sourceSpan.innerHTML = `${iconHtml}${source}`;
        messageDiv.appendChild(sourceSpan);
    }

    chatBox.appendChild(messageDiv);
    scrollToBottom();
}

function scrollToBottom() {
    const chatBox = document.getElementById('chat-box');
    chatBox.scrollTop = chatBox.scrollHeight;
}

function clearChat() {
    const chatBox = document.getElementById('chat-box');
    chatBox.innerHTML = '';
    
    // Recreate welcome card
    const welcomeCard = document.createElement('div');
    welcomeCard.className = 'welcome-card';
    welcomeCard.innerHTML = `
        <i class="fa-solid fa-comments welcome-icon"></i>
        <h2>Welcome to Aethera Support</h2>
        <p>Ask me frequently asked questions, greet me, or ask general queries. If the answers aren't in the FAQ repository, I'll consult Wikipedia and extract the answer using Hugging Face QA Models.</p>
        <div class="suggested-queries">
            <button class="suggested-btn" onclick="sendSuggested('who created you')">Who created you?</button>
            <button class="suggested-btn" onclick="sendSuggested('what is Python language')">What is Python language?</button>
            <button class="suggested-btn" onclick="sendSuggested('what services do you offer')">What services do you offer?</button>
        </div>
    `;
    chatBox.appendChild(welcomeCard);
}