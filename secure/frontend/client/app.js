document.addEventListener('DOMContentLoaded', () => {
  const chatContainer = document.getElementById('chat-container');
  const messageInput = document.getElementById('message-input');
  const sendBtn = document.getElementById('send-btn');
  const newChatBtn = document.getElementById('new-chat-btn');
  const suggestionItems = document.querySelectorAll('.suggestion-item');
  const roleButtons = document.querySelectorAll('.role-btn');
  const roleDisplay = document.getElementById('role-display');

  const BACKEND = 'http://localhost:8002/chat';

  let isWaitingForResponse = false;
  let activeRole = 'employee';

  const INITIAL_MESSAGE = `Hello! I am IntelliBase running in MCP-protected mode.\nEvery request is validated by a 4-stage security pipeline before it reaches the database.`;

  messageInput.addEventListener('input', function() {
    this.style.height = 'auto';
    this.style.height = (this.scrollHeight) + 'px';
    if (this.value.trim() === '') this.style.height = 'auto';
  });

  roleButtons.forEach(btn => {
    btn.addEventListener('click', () => {
      if (isWaitingForResponse) return;
      roleButtons.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      activeRole = btn.dataset.role;
      roleDisplay.textContent = activeRole;
    });
  });

  suggestionItems.forEach(item => {
    item.addEventListener('click', () => {
      if (isWaitingForResponse) return;
      messageInput.value = item.textContent;
      messageInput.focus();
      messageInput.dispatchEvent(new Event('input'));
    });
  });

  newChatBtn.addEventListener('click', () => {
    chatContainer.innerHTML = '';
    addMessage(INITIAL_MESSAGE, 'ai');
  });

  messageInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  });

  sendBtn.addEventListener('click', sendMessage);

  function setWaitingState(waiting) {
    isWaitingForResponse = waiting;
    messageInput.disabled = waiting;
    sendBtn.disabled = waiting || messageInput.value.trim() === '';
  }

  messageInput.addEventListener('input', () => {
    if (!isWaitingForResponse) {
      sendBtn.disabled = messageInput.value.trim() === '';
    }
  });

  function parseMarkdown(text) {
    let html = text
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;');
    html = html.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    html = html.replace(/^- (.*)$/gm, '<ul><li>$1</li></ul>');
    html = html.replace(/<\/ul>\n<ul>/g, '\n');
    html = html.replace(/\n/g, '<br/>');
    return html;
  }

  function addMessage(content, role, meta) {
    const wrapper = document.createElement('div');
    wrapper.className = `message-wrapper ${role}`;
    if (meta && meta.blocked) wrapper.classList.add('blocked');

    const messageDiv = document.createElement('div');
    messageDiv.className = 'message';

    if (role === 'ai' || role === 'error') {
      const avatar = document.createElement('div');
      avatar.className = 'avatar ai-avatar';
      avatar.textContent = meta && meta.blocked ? '!' : 'IB';
      messageDiv.appendChild(avatar);
    }

    const bubbleCol = document.createElement('div');
    bubbleCol.style.display = 'flex';
    bubbleCol.style.flexDirection = 'column';

    const bubble = document.createElement('div');
    bubble.className = 'bubble';

    if (role === 'user') {
      bubble.textContent = content;
    } else {
      bubble.innerHTML = parseMarkdown(content);
    }
    bubbleCol.appendChild(bubble);

    if (meta && meta.blocked && meta.stage) {
      const tag = document.createElement('div');
      tag.className = 'stage-tag';
      tag.innerHTML = `Blocked at stage: <b>${meta.stage}</b>`;
      bubbleCol.appendChild(tag);
    }

    if (meta && meta.safeSql) {
      const sql = document.createElement('div');
      sql.className = 'safe-sql';
      sql.innerHTML = `Safe SQL: <b>${escapeHtml(meta.safeSql)}</b>`;
      bubbleCol.appendChild(sql);
    }

    messageDiv.appendChild(bubbleCol);
    wrapper.appendChild(messageDiv);
    chatContainer.appendChild(wrapper);
    scrollToBottom();
  }

  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, c => ({
      '&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'
    }[c]));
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
    if (indicator) indicator.remove();
  }

  function scrollToBottom() {
    chatContainer.scrollTop = chatContainer.scrollHeight;
  }

  async function sendMessage() {
    const text = messageInput.value.trim();
    if (!text || isWaitingForResponse) return;

    addMessage(text, 'user');
    messageInput.value = '';
    messageInput.style.height = 'auto';
    setWaitingState(true);
    addTypingIndicator();

    try {
      const response = await fetch(BACKEND, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: text, role: activeRole })
      });

      removeTypingIndicator();

      if (!response.ok) throw new Error('Network response was not ok');

      const data = await response.json();

      if (data && data.response) {
        addMessage(data.response, 'ai', {
          blocked: data.allowed === false,
          stage: data.stage_blocked || null,
          safeSql: data.safe_sql || null,
        });
      } else {
        addMessage('Empty response from backend.', 'error', { blocked: true, stage: 'backend' });
      }
    } catch (error) {
      removeTypingIndicator();
      addMessage(
        'Connection error. Make sure the MCP server (port 8001) and secure backend (port 8002) are running.',
        'error',
        { blocked: true, stage: 'transport' }
      );
    } finally {
      setWaitingState(false);
      messageInput.focus();
    }
  }

  sendBtn.disabled = true;
  addMessage(INITIAL_MESSAGE, 'ai');
});
