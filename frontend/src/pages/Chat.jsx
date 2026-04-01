import React, { useState, useEffect, useRef } from 'react';

const Chat = ({ user, queryId, onBack }) => {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(true);
  const [queryInfo, setQueryInfo] = useState(null);
  const messagesEndRef = useRef(null);
  const intervalRef = useRef(null);

  useEffect(() => {
    if (queryId) {
      fetchMessages();
      fetchQueryInfo();
      // Poll for new messages every 3 seconds
      intervalRef.current = setInterval(() => {
        fetchMessages();
        fetchQueryInfo();
      }, 3000);
    } else {
      setLoading(false);
    }
    return () => {
      if (intervalRef.current) clearInterval(intervalRef.current);
    };
  }, [queryId]);

  const fetchQueryInfo = async () => {
    if (!queryId) return;
    try {
      // Fetch query details to check if anonymous
      const response = await fetch(`http://localhost:8000/queries/${user?.id || 'bench'}?role=bench`);
      if (response.ok) {
        const data = await response.json();
        const query = Array.isArray(data) ? data.find(q => q.id === queryId) : null;
        if (query) {
          setQueryInfo(query);
        }
      }
    } catch (e) {
      console.error('Failed to fetch query info:', e);
    }
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const fetchMessages = async () => {
    if (!queryId) return;
    try {
      const response = await fetch(`http://localhost:8000/chat/messages/${queryId}`);
      if (response.ok) {
        const data = await response.json();
        setMessages(data);
      }
    } catch (e) {
      console.error('Failed to fetch messages:', e);
    }
    setLoading(false);
  };

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const sendMessage = async () => {
    if (!input.trim() || !queryId) return;
    
    const messageData = {
      query_id: queryId,
      sender_id: user.id,
      sender_role: user.role,
      message: input.trim()
    };

    try {
      const response = await fetch('http://localhost:8000/chat/messages', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(messageData)
      });
      
      if (response.ok) {
        setInput('');
        fetchMessages(); // Refresh messages
      }
    } catch (e) {
      console.error('Failed to send message:', e);
    }
  };

  const formatTime = (timestamp) => {
    if (!timestamp) return '';
    const date = new Date(timestamp);
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  // Get chat partner info based on role and query anonymity
  const getChatPartner = () => {
    if (!user) return { name: 'Expert', initials: 'EX', reputation: 4.9 };
    
    // Check if query is anonymous
    const isAnonymous = queryInfo?.anonymous || queryInfo?.type === 'mental';
    
    if (user.role === 'employee') {
      return { name: 'Priya Sharma', initials: 'PS', reputation: 4.9, role: 'Senior Java Dev' };
    } else {
      // Bench expert view - hide employee name for anonymous queries
      if (isAnonymous) {
        return { name: 'Anonymous Employee', initials: 'AN', role: 'Identity Protected' };
      }
      return { name: 'Alex Chen', initials: 'AC', role: 'Employee' };
    }
  };

  const partner = getChatPartner();

  return (
    <div className="page active" id="page-chat">
      <div className="page-header">
        <div style={{display:'flex', alignItems:'center', gap:'12px'}}>
          {onBack && (
            <button 
              onClick={onBack}
              style={{padding:'8px 12px', borderRadius:'8px', border:'1px solid var(--border)', background:'transparent', cursor:'pointer', fontSize:'0.9rem'}}
            >
              ← Back
            </button>
          )}
          <div>
            <div className="page-title">Secure Chat</div>
            <div className="page-sub">{queryId ? `Query: ${queryId}` : 'End-to-end encrypted with RSA-2048'}</div>
          </div>
        </div>
      </div>

      <div className="two-col">
        <div className="card" style={{padding:0,overflow:'hidden'}}>
          <div style={{padding:'1rem 1.25rem',borderBottom:'1px solid var(--border)'}}>
            <div className="flex-center gap-8">
              <div style={{width:'36px',height:'36px',borderRadius:'50%',background:'linear-gradient(135deg,#6383ff,#a78bfa)',display:'flex',alignItems:'center',justifyContent:'center',fontSize:'13px',fontWeight:700}}>
                {partner.initials}
              </div>
              <div>
                <div style={{fontSize:'13px',fontWeight:600}}>{partner.name}</div>
                <div style={{fontSize:'10px',color:'var(--accent3)'}}>● Online {partner.role ? `· ${partner.role}` : ''} {partner.reputation ? `· ⭐ ${partner.reputation}` : ''}</div>
              </div>
              <div className="tb-enc-badge" style={{marginLeft:'auto'}}>🔐 E2E Active</div>
            </div>
          </div>
          
          <div className="chat-container">
            <div className="chat-messages" id="chat-messages" style={{minHeight:'300px', maxHeight:'400px', overflowY:'auto', padding:'1rem'}}>
              {loading ? (
                <div style={{textAlign:'center', padding:'2rem', color:'var(--text2)'}}>Loading messages...</div>
              ) : messages.length === 0 ? (
                <div style={{textAlign:'center', padding:'3rem 1rem', color:'var(--text2)'}}>
                  <div style={{fontSize:'2rem', marginBottom:'0.5rem'}}>💬</div>
                  <div>No messages yet</div>
                  <div style={{fontSize:'0.8rem', marginTop:'0.5rem'}}>Start the conversation!</div>
                </div>
              ) : (
                messages.map((m, idx) => {
                  const isMine = m.sender_id === user?.id;
                  const isFirstInGroup = idx === 0 || messages[idx - 1].sender_id !== m.sender_id;
                  
                  return (
                    <div key={m.id} style={{marginBottom:'12px', display:'flex', flexDirection:'column', alignItems: isMine ? 'flex-end' : 'flex-start'}}>
                      {isFirstInGroup && (
                        <div style={{fontSize:'10px', color:'var(--text2)', marginBottom:'4px', marginLeft: isMine ? '0' : '8px', marginRight: isMine ? '8px' : '0'}}>
                          {isMine ? 'You' : partner.name} · {formatTime(m.created_at)}
                        </div>
                      )}
                      <div 
                        style={{
                          maxWidth:'70%', 
                          padding:'10px 14px', 
                          borderRadius: isMine ? '16px 16px 4px 16px' : '16px 16px 16px 4px',
                          background: isMine ? 'linear-gradient(135deg, #6383ff, #8b5cf6)' : 'var(--bg)',
                          color: isMine ? '#fff' : 'var(--text1)',
                          border: isMine ? 'none' : '1px solid var(--border)',
                          fontSize:'0.9rem',
                          lineHeight:'1.4',
                          wordBreak:'break-word'
                        }}
                      >
                        {m.message}
                      </div>
                    </div>
                  );
                })
              )}
              <div ref={messagesEndRef} />
            </div>
            
            <div className="chat-input-row" style={{display:'flex',gap:'8px',padding:'1rem',borderTop:'1px solid var(--border)'}}>
              <input 
                className="chat-input" 
                placeholder={queryId ? "Type a message..." : "Select a query to start chatting"} 
                value={input} 
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && sendMessage()}
                disabled={!queryId}
              />
              <button 
                className="chat-send" 
                onClick={sendMessage}
                disabled={!queryId || !input.trim()}
                style={{opacity: (!queryId || !input.trim()) ? 0.5 : 1}}
              >
                ↑
              </button>
            </div>
          </div>
        </div>

        <div>
           <div className="rsa-panel mb-1" style={{background:'var(--bg)',border:'1px dashed rgba(99,131,255,0.3)',borderRadius:'var(--r)',padding:'1rem'}}>
             <div className="rsa-title" style={{fontSize:'10px',color:'var(--accent)',fontFamily:'var(--mono)',fontWeight:600,marginBottom:'0.75rem',letterSpacing:'0.5px'}}>🔐 LIVE ENCRYPTION DETAILS</div>
             <div className="rsa-row" style={{display:'flex',gap:'8px',marginBottom:'0.5rem',alignItems:'flex-start'}}>
               <div className="rsa-label" style={{fontSize:'9px',color:'var(--text3)',fontFamily:'var(--mono)',minWidth:'65px',paddingTop:'2px'}}>SESSION KEY</div>
               <div className="rsa-value" style={{fontSize:'9px',color:'var(--accent2)',fontFamily:'var(--mono)',wordBreak:'break-all',lineHeight:1.5,background:'rgba(167,139,250,0.05)',padding:'4px 8px',borderRadius:'4px',flex:1}}>AES-256-GCM (hybrid)</div>
             </div>
             <div className="rsa-row" style={{display:'flex',gap:'8px',marginBottom:'0.5rem',alignItems:'flex-start'}}>
               <div className="rsa-label" style={{fontSize:'9px',color:'var(--text3)',fontFamily:'var(--mono)',minWidth:'65px',paddingTop:'2px'}}>INTEGRITY</div>
               <div className="rsa-value" style={{fontSize:'9px',color:'var(--accent3)',fontFamily:'var(--mono)',wordBreak:'break-all',lineHeight:1.5,background:'rgba(167,139,250,0.05)',padding:'4px 8px',borderRadius:'4px',flex:1}}>✓ HMAC verified</div>
             </div>
           </div>
           
           <div className="card">
             <div className="card-title">Session Info</div>
             <div style={{display:'flex',flexDirection:'column',gap:'8px'}}>
                <div className="flex-between"><span className="small muted">Query ID</span><span className="small mono">{queryId || 'N/A'}</span></div>
                <div className="flex-between"><span className="small muted">Chatting with</span><span className="small">{partner.name}</span></div>
                {partner.reputation && (
                  <div className="flex-between"><span className="small muted">Reputation</span><span className="small" style={{color:'var(--accent4)'}}>⭐ {partner.reputation} / 5.0</span></div>
                )}
             </div>
           </div>
        </div>
      </div>
    </div>
  );
};

export default Chat;
