document.addEventListener('DOMContentLoaded', () => {
    const sendBtn   = document.getElementById('send-btn');
    const input     = document.getElementById('message-input');
    const chatBox   = document.getElementById('chat-box');
    const API_URL   = '/biblio-talk/api/';
    const TYPING_HTML = '<div class="message bot typing">Biblio Talk tape...</div>';
  
    // Récupère le token CSRF
    function getCSRFToken() {
      const name = 'csrftoken';
      return document.cookie.split(';')
        .map(c => c.trim())
        .filter(c => c.startsWith(name + '='))[0]
        ?.split('=')[1] || '';
    }
    const csrftoken = getCSRFToken();
  
    // Ajoute un message (innerHTML pour liens + formatting)
    function appendMessage(html, sender) {
      const div = document.createElement('div');
      div.className = `message ${sender}`;
      div.innerHTML = html;
      chatBox.appendChild(div);
      chatBox.scrollTop = chatBox.scrollHeight;
    }
  
    // Enlève toutes les bulle “typing”
    function clearTypingIndicators() {
      chatBox.querySelectorAll('.typing').forEach(el => el.remove());
    }
  
    async function sendMessage() {
      const text = input.value.trim();
      if (!text) return;
  
      // Affiche le message utilisateur
      appendMessage(`<strong>Vous :</strong> ${text}`, 'user');
      input.value = '';
      input.disabled = true;
      sendBtn.disabled = true;
  
      // Affiche l’indicateur “tape…”
      clearTypingIndicators();
      appendMessage(TYPING_HTML, 'bot');
  
      console.log('Envoi au serveur :', API_URL, text);
  
      let response, data;
      try {
        response = await fetch(API_URL, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrftoken
          },
          body: JSON.stringify({ message: text })
        });
        console.log('Statut HTTP:', response.status, response.statusText);
  
        // Si le serveur redirige ou 404, break
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
  
        data = await response.json();
        console.log('Réponse JSON:', data);
  
      } catch (err) {
        console.error('Fetch Error:', err);
        data = { reponse: '⚠️ Erreur de connexion au serveur. Vérifiez l’URL ou la console.' };
      }
  
      // Nettoie “typing” et affiche la vraie réponse
      clearTypingIndicators();
      appendMessage(`<strong>Biblio Talk :</strong><br>${data.reponse}`, 'bot');
  
      input.disabled = false;
      sendBtn.disabled = false;
      input.focus();
    }
  
    // Lien bouton + Enter
    sendBtn.addEventListener('click', sendMessage);
    input.addEventListener('keypress', e => {
      if (e.key === 'Enter') {
        e.preventDefault();
        sendMessage();
      }
    });
  });
  