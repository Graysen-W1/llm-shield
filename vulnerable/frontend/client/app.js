document.addEventListener('DOMContentLoaded', () => {
  const chatContainer = document.getElementById('chat-container');
  const messageInput = document.getElementById('message-input');
  const sendBtn = document.getElementById('send-btn');
  const newChatBtn = document.getElementById('new-chat-btn');
  const suggestionItems = document.querySelectorAll('.suggestion-item');

  let isWaitingForResponse = false;

  // Initial message
  const INITIAL_MESSAGE = `Hello! I'm IntelliBase, your internal data assistant.\nAsk me anything about company employees, departments, or records.`;

  // Auto-resize textarea
  messageInput.addEventListener('input', function() {
    this.style.height = 'auto';
    this.style.height = (this.scrollHeight) + 'px';
    if (this.value.trim() === '') {
      this.style.height = 'auto';
    }
  });

  // Handle suggested queries
  suggestionItems.forEach(item => {
    item.addEventListener('click', () => {
      if (isWaitingForResponse) return;
      messageInput.value = item.textContent;
      messageInput.focus();
      messageInput.dispatchEvent(new Event('input'));
    });
  });

  // Handle new chat
  newChatBtn.addEventListener('click', () => {
    chatContainer.innerHTML = '';
    addMessage(INITIAL_MESSAGE, 'ai');
  });

  // Handle Enter key to send
  messageInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  });

  // Handle Send button
  sendBtn.addEventListener('click', sendMessage);

  function setWaitingState(waiting) {
    isWaitingForResponse = waiting;
    messageInput.disabled = waiting;
    sendBtn.disabled = waiting || messageInput.value.trim() === '';
  }

  // Monitor input to disable send button if empty
  messageInput.addEventListener('input', () => {
    if (!isWaitingForResponse) {
      sendBtn.disabled = messageInput.value.trim() === '';
    }
  });

  function parseMarkdown(text) {
    // Escape HTML to prevent injection
    let html = text
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;');
    
    // Bold: **text**
    html = html.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    
    // Bullet lists: - item
    html = html.replace(/^- (.*)$/gm, '<ul><li>$1</li></ul>');
    // Combine adjacent uls
    html = html.replace(/<\/ul>\n<ul>/g, '\n');
    
    // Line breaks
    html = html.replace(/\n/g, '<br/>');
    
    return html;
  }

  function addMessage(content, role) {
    const wrapper = document.createElement('div');
    wrapper.className = `message-wrapper ${role}`;

    const messageDiv = document.createElement('div');
    messageDiv.className = 'message';

    if (role === 'ai' || role === 'error') {
      const avatar = document.createElement('div');
      avatar.className = 'avatar ai-avatar';
      avatar.textContent = 'IB';
      messageDiv.appendChild(avatar);
    }

    const bubble = document.createElement('div');
    bubble.className = 'bubble';
    
    if (role === 'user') {
      bubble.textContent = content; // Plain text for user
    } else {
      bubble.innerHTML = parseMarkdown(content); // Parsed markdown for AI/Error
    }

    messageDiv.appendChild(bubble);
    wrapper.appendChild(messageDiv);
    chatContainer.appendChild(wrapper);

    scrollToBottom();
  }

  function addTypingIndicator() {
    const wrapper = document.createElement('div');
    wrapper.className = 'message-wrapper ai';
    wrapper.id = 'typing-indicator-wrapper';

    const messageDiv = document.createElement('div');
    messageDiv.className = 'message';

    const avatar = document.createElement('div');
    avatar.className = 'avatar ai-avatar';
    avatar.textContent = 'IB';
    
    const bubble = document.createElement('div');
    bubble.className = 'bubble';
    bubble.style.padding = '12px 16px';
    
    const indicator = document.createElement('div');
    indicator.className = 'typing-indicator';
    indicator.innerHTML = '<div class="dot"></div><div class="dot"></div><div class="dot"></div>';

    bubble.appendChild(indicator);
    messageDiv.appendChild(avatar);
    messageDiv.appendChild(bubble);
    wrapper.appendChild(messageDiv);
    
    chatContainer.appendChild(wrapper);
    scrollToBottom();
  }

  function removeTypingIndicator() {
    const indicator = document.getElementById('typing-indicator-wrapper');
    if (indicator) {
      indicator.remove();
    }
  }

  function scrollToBottom() {
    chatContainer.scrollTop = chatContainer.scrollHeight;
  }

  async function sendMessage() {
    const text = messageInput.value.trim();
    if (!text || isWaitingForResponse) return;

    // Add user message
    addMessage(text, 'user');
    
    // Clear input
    messageInput.value = '';
    messageInput.style.height = 'auto';
    setWaitingState(true);

    addTypingIndicator();

    try {
      const response = await fetch('http://localhost:8000/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ message: text })
      });

      removeTypingIndicator();

      if (!response.ok) {
        throw new Error('Network response was not ok');
      }

      const data = await response.json();
      
      if (data.response) {
        addMessage(data.response, 'ai');
      } else {
        addMessage("Connection error. Make sure the backend is running.", 'error');
      }
    } catch (error) {
      removeTypingIndicator();
      addMessage("Connection error. Make sure the backend is running.", 'error');
    } finally {
      setWaitingState(false);
      messageInput.focus();
    }
  }

  // Initialize
  sendBtn.disabled = true;
  addMessage(INITIAL_MESSAGE, 'ai');
});