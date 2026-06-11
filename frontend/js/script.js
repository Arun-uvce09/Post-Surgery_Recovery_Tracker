// Chat and UI interactions
console.log("Recovery Tracker loaded.");

const CHAT_POLL_INTERVAL = 3000; // ms
let chatPollTimer = null;

function el(id){ return document.getElementById(id); }

function niceTimestamp(ts){
	try{
		const d = new Date(ts);
		return d.toLocaleString();
	}catch(e){ return ts; }
}

function formatMessageRow(msg){
	const div = document.createElement('div');
	const currentId = Number(window.CURRENT_USER_ID || 0);
	const isOutgoing = Number(msg.sender_id) === currentId;
	div.className = 'chat-row ' + (isOutgoing ? 'outgoing' : 'incoming');

	const who = document.createElement('div');
	who.className = 'chat-who';
	who.textContent = isOutgoing ? 'You' : ('User ' + msg.sender_id);

	const bubble = document.createElement('div');
	bubble.className = 'chat-bubble';
	bubble.textContent = msg.message;

	const ts = document.createElement('div');
	ts.className = 'chat-ts';
	ts.textContent = niceTimestamp(msg.sent_at);

	div.appendChild(who);
	div.appendChild(bubble);
	div.appendChild(ts);
	return div;
}

async function fetchPatientChats(){
	const pid = Number(window.CURRENT_USER_ID || 0);
	if(!pid) return;
	try{
		const res = await fetch(`/chats/patient/${pid}`);
		if(!res.ok) return;
		const js = await res.json();
		const list = js.chats || [];
		const container = el('chat-messages');
		container.innerHTML = '';
		let unreadCount = 0;
		list.forEach(m => {
			container.appendChild(formatMessageRow(m));
			if(Number(m.is_read) === 0 && Number(m.receiver_id) === pid) unreadCount += 1;
		});
		// scroll to bottom
		container.scrollTop = container.scrollHeight;

		// update unread badge in navbar if present
		const badge = document.getElementById('nav-unread-count');
		if(badge) badge.textContent = unreadCount > 0 ? unreadCount : '';

		// auto-mark unread messages as read (only those where current user is receiver)
		const unreadIds = list.filter(m => Number(m.is_read) === 0 && Number(m.receiver_id) === pid).map(m => m.id);
		if(unreadIds.length){
			try{
				await fetch('/chats/mark_read', {
					method: 'POST', headers: {'Content-Type':'application/json'},
					body: JSON.stringify({chat_ids: unreadIds})
				});
				// clear badge
				if(badge) badge.textContent = '';
			}catch(e){ console.warn('mark_read failed', e); }
		}
	}catch(e){ console.warn('chat fetch failed', e); }
}

async function sendChat(){
	const receiver = el('chat-receiver').value || null;
	const message = el('chat-text').value || '';
	if(!receiver || !message) return alert('Please provide receiver id and a message');
	try{
		const res = await fetch('/chats/send', {
			method: 'POST', headers: {'Content-Type':'application/json'},
			body: JSON.stringify({ receiver_id: Number(receiver), message: message, patient_id: Number(window.CURRENT_USER_ID || 0) })
		});
		const js = await res.json();
		if(js.status === 'ok'){
			el('chat-text').value = '';
			fetchPatientChats();
		}else{
			alert('Send failed: ' + (js.error || 'unknown'));
		}
	}catch(e){ console.warn('chat send failed', e); }
}

function startChatPoll(){
	if(chatPollTimer) clearInterval(chatPollTimer);
	fetchPatientChats();
	chatPollTimer = setInterval(fetchPatientChats, CHAT_POLL_INTERVAL);
}

document.addEventListener('DOMContentLoaded', ()=>{
	const sendBtn = el('chat-send');
	if(sendBtn) sendBtn.addEventListener('click', sendChat);
	startChatPoll();
});
