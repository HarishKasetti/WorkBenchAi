import React, { useState, useEffect, useRef } from 'react';
import { authFetch } from '../api';

const RaiseQuery = ({ user }) => {
  const [priority, setPriority] = useState('low');
  const [title, setTitle] = useState('');
  const [desc, setDesc] = useState('');
  const [aiAnalysis, setAiAnalysis] = useState(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState(null);
  const [attachments, setAttachments] = useState([]);
  const debounceTimer = useRef(null);

  // Auto-analyze with debounce when title + description are both filled
  useEffect(() => {
    if (debounceTimer.current) clearTimeout(debounceTimer.current);
    if (!title.trim() || !desc.trim()) return;
    debounceTimer.current = setTimeout(() => {
      analyzeQuery();
    }, 800);
    return () => clearTimeout(debounceTimer.current);
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [title, desc]);

  const analyzeQuery = async () => {
    if (!title && !desc) return;
    setIsAnalyzing(true);
    setError(null);
    try {
      const response = await authFetch('/queries/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title, description: desc }),
      }, user?.token);
      
      if (!response.ok) {
        throw new Error(`Server error: ${response.status}`);
      }
      
      const data = await response.json();
      
      // Validate response structure
      if (!data || typeof data !== 'object') {
        throw new Error('Invalid response from server');
      }
      
      setAiAnalysis(data);
    } catch (e) {
      console.error(e);
      setError(e.message || 'Failed to analyze query');
    }
    setIsAnalyzing(false);
  };

  const handleFileChange = (e) => {
    const files = Array.from(e.target.files);
    if (files.length > 3) {
      alert('Maximum 3 files allowed');
      return;
    }
    setAttachments(files);
  };

  const submitQuery = async () => {
    // Guard against double-submission
    if (isSubmitting) return;
    if (!title.trim() || !desc.trim()) {
      alert('Please fill in both Title and Description before submitting.');
      return;
    }
    setIsSubmitting(true);
    try {
      // Fix #5  — emp_id is derived server-side from the session token, not sent by client
      // Fix #18 — authFetch resolves against VITE_API_BASE_URL
      const response = await authFetch('/queries', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          title,
          description: desc,
          priority,
          anonymous: false,
        }),
      }, user?.token);
      const data = await response.json();
      
      // Upload attachments if any
      if (attachments.length > 0 && data.id) {
        for (const file of attachments) {
          const formData = new FormData();
          formData.append('file', file);
          await authFetch(`/queries/${data.id}/attachments`, {
            method: 'POST',
            body: formData,
          }, user?.token);
        }
      }
      
      // Capture ai_analysis BEFORE clearing the form so the panel stays visible
      const finalAnalysis = data.ai_analysis || aiAnalysis;

      let assignedText = 'AI Auto-Resolved via Tier-1 RAG';
      if (data.assigned_to) {
        assignedText = `Routed to Expert (${data.assigned_to})`;
      } else if (data.status === 'ESCALATED_TIER3') {
        assignedText = 'Escalated to Tier-3 Support';
      }

      alert(`Query Submitted Successfully!\nStatus: ${data.status}\nAssigned To: ${assignedText}${attachments.length > 0 ? '\nAttachments: ' + attachments.length + ' file(s)' : ''}`);
      setTitle('');
      setDesc('');
      setAttachments([]);
      // Keep the analysis visible after reset so user can see how their query was classified
      if (finalAnalysis) setAiAnalysis(finalAnalysis);
    } catch (e) {
      alert('Error submitting query: ' + e.message);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="page active" id="page-raise-query">
      <div className="page-header">
        <div className="page-title">Raise a Query</div>
        <div className="page-sub">AI agent will intelligently match you with the best bench expert</div>
      </div>

      <div className="two-col">
        <div className="card">
          <div className="card-title">Query Details</div>
          
          <div style={{marginBottom:'1rem'}}>
            <div className="form-label">PRIORITY</div>
            <div className="priority-selector" style={{display: 'flex', gap: '8px', marginTop: '8px'}}>
              <button 
                className={`priority-btn ${priority === 'low' ? 'active-low' : ''}`} 
                onClick={() => setPriority('low')}
                style={{
                  flex: 1, padding: '10px', borderRadius: '8px', 
                  border: priority === 'low' ? 'none' : '1px solid #ddd', 
                  background: priority === 'low' ? 'linear-gradient(135deg, #10b981, #059669)' : 'transparent', 
                  color: priority === 'low' ? '#fff' : 'inherit', 
                  cursor:'pointer', transition: 'all 0.2s', 
                  fontWeight: priority === 'low' ? 'bold' : 'normal', 
                  boxShadow: priority === 'low' ? '0 4px 12px rgba(16, 185, 129, 0.3)' : 'none'
                }}
              >Low</button>
              <button 
                className={`priority-btn ${priority === 'med' ? 'active-med' : ''}`} 
                onClick={() => setPriority('med')}
                style={{
                  flex: 1, padding: '10px', borderRadius: '8px', 
                  border: priority === 'med' ? 'none' : '1px solid #ddd', 
                  background: priority === 'med' ? 'linear-gradient(135deg, #f59e0b, #d97706)' : 'transparent', 
                  color: priority === 'med' ? '#fff' : 'inherit', 
                  cursor:'pointer', transition: 'all 0.2s', 
                  fontWeight: priority === 'med' ? 'bold' : 'normal', 
                  boxShadow: priority === 'med' ? '0 4px 12px rgba(245, 158, 11, 0.3)' : 'none'
                }}
              >Medium</button>
              <button 
                className={`priority-btn ${priority === 'high' ? 'active-high' : ''}`} 
                onClick={() => setPriority('high')}
                style={{
                  flex: 1, padding: '10px', borderRadius: '8px', 
                  border: priority === 'high' ? 'none' : '1px solid #ddd', 
                  background: priority === 'high' ? 'linear-gradient(135deg, #ef4444, #dc2626)' : 'transparent', 
                  color: priority === 'high' ? '#fff' : 'inherit', 
                  cursor:'pointer', transition: 'all 0.2s', 
                  fontWeight: priority === 'high' ? 'bold' : 'normal', 
                  boxShadow: priority === 'high' ? '0 4px 12px rgba(239, 68, 68, 0.3)' : 'none'
                }}
              >High</button>
            </div>
          </div>

          <div className="form-group">
            <label className="form-label">QUERY TITLE</label>
            <input className="form-input" placeholder="Brief title of your issue..." value={title} onChange={(e) => setTitle(e.target.value)} />
          </div>

          <div className="form-group">
            <label className="form-label">DESCRIPTION</label>
            <textarea className="form-input" placeholder="Describe your issue in detail..." value={desc} onChange={(e) => setDesc(e.target.value)}></textarea>
          </div>

          {/* File Attachments */}
          <div className="form-group">
            <label className="form-label">ATTACHMENTS (Optional)</label>
            <div style={{border:'2px dashed #cbd5e1', borderRadius:'8px', padding:'1rem', textAlign:'center', background:'#f8fafc'}}>
              <input
                type="file"
                multiple
                accept=".jpg,.jpeg,.png,.pdf,.txt,.py,.js,.java,.cpp,.c,.md"
                onChange={handleFileChange}
                style={{display:'none'}}
                id="file-input"
              />
              <label htmlFor="file-input" style={{cursor:'pointer', display:'block'}}>
                <div style={{fontSize:'1.5rem', marginBottom:'0.5rem'}}>📎</div>
                <div style={{fontSize:'0.9rem', color:'#64748b'}}>
                  {attachments.length === 0 ? (
                    <>Click to upload screenshots, code files, or documents<br/><span style={{fontSize:'0.8rem'}}>(Max 3 files: images, PDF, code files)</span></>
                  ) : (
                    <><strong>{attachments.length} file(s) selected:</strong><br/>
                    {attachments.map(f => f.name).join(', ')}</>
                  )}
                </div>
              </label>
            </div>
          </div>

          <div className="enc-notice">
            🔐 <span>Queries are automatically classified by AI and securely routed. Mental wellness queries are automatically anonymized.</span>
          </div>

          <div style={{marginTop:'1rem'}}>
            <button
              className="btn-submit"
              onClick={submitQuery}
              disabled={isSubmitting}
              style={{ opacity: isSubmitting ? 0.65 : 1, cursor: isSubmitting ? 'not-allowed' : 'pointer' }}
            >
              {isSubmitting ? 'Submitting...' : 'Submit Query →'}
            </button>
          </div>
        </div>

        <div>
          <div className="card mb-1">
            <div className="card-title" style={{display:'flex', justifyContent:'space-between', alignItems:'center'}}>
              <span>🤖 AI Pre-Analysis</span>
              <button 
                onClick={analyzeQuery} 
                disabled={isAnalyzing || (!title && !desc)}
                style={{padding:'4px 12px', fontSize:'0.85rem', cursor: (isAnalyzing || (!title && !desc)) ? 'not-allowed' : 'pointer', borderRadius:'6px', border:'1px solid #e2e8f0', background:'#f8fafc', color:'#334155', fontWeight:'500', transition:'all 0.2s', opacity: (isAnalyzing || (!title && !desc)) ? 0.6 : 1}}
              >
                {isAnalyzing ? '⏳ Analyzing...' : '🔍 Analyze Now'}
              </button>
            </div>
            {error && (
              <div style={{padding:'1rem', fontSize:'0.9rem', background:'#fef2f2', borderRadius:'8px', marginTop:'8px', border:'1px solid #fecaca', color:'#dc2626'}}>
                <strong>Error:</strong> {error}
                <div style={{fontSize:'0.8rem', marginTop:'0.5rem', opacity:0.8}}>
                  Make sure the backend server is running on http://localhost:8000
                </div>
              </div>
            )}
            {aiAnalysis ? (
              <div style={{padding:'1.5rem', background:'linear-gradient(135deg, #1e293b 0%, #0f172a 100%)', borderRadius:'16px', marginTop:'12px', border:'1px solid #334155', boxShadow:'0 10px 40px rgba(0,0,0,0.3)', color:'#f8fafc'}}>
                {/* Header */}
                <div style={{display:'flex', alignItems:'center', gap:'12px', marginBottom:'1.25rem', paddingBottom:'1rem', borderBottom:'1px solid #334155'}}>
                  <div style={{width:'48px', height:'48px', borderRadius:'12px', background:'linear-gradient(135deg, #6366f1, #8b5cf6)', display:'flex', alignItems:'center', justifyContent:'center', fontSize:'1.5rem'}}>
                    🤖
                  </div>
                  <div>
                    <div style={{fontSize:'1rem', fontWeight:'700', color:'#f8fafc'}}>AI Intelligence Report</div>
                    <div style={{fontSize:'0.8rem', color:'#94a3b8'}}>Generated by BenchAI Engine</div>
                  </div>
                  <div style={{marginLeft:'auto', padding:'6px 14px', borderRadius:'20px', background: aiAnalysis.priority === 'high' ? 'linear-gradient(135deg, #ef4444, #dc2626)' : aiAnalysis.priority === 'med' ? 'linear-gradient(135deg, #f59e0b, #d97706)' : 'linear-gradient(135deg, #10b981, #059669)', color:'#fff', fontSize:'0.75rem', fontWeight:'700', textTransform:'uppercase'}}>
                    {aiAnalysis.priority} Priority
                  </div>
                </div>

                {/* Analysis Grid */}
                <div style={{display:'grid', gap:'1rem'}}>
                  {/* Classification */}
                  <div style={{display:'flex', alignItems:'center', gap:'12px', padding:'0.875rem 1rem', background:'rgba(255,255,255,0.05)', borderRadius:'12px', borderLeft:'4px solid #6366f1'}}>
                    <div style={{fontSize:'1.25rem'}}>📊</div>
                    <div style={{flex:1}}>
                      <div style={{fontSize:'0.75rem', color:'#94a3b8', textTransform:'uppercase', letterSpacing:'0.5px', fontWeight:'600'}}>Classification</div>
                      <div style={{fontSize:'1rem', fontWeight:'600', color:'#f8fafc', textTransform:'capitalize'}}>{aiAnalysis.type}</div>
                    </div>
                    <span style={{padding:'4px 12px', background:'rgba(99,102,241,0.2)', color:'#818cf8', borderRadius:'8px', fontSize:'0.75rem', fontWeight:'600'}}>{aiAnalysis.type === 'tech' ? 'Technical' : aiAnalysis.type === 'mental' ? 'Wellness' : 'Training'}</span>
                  </div>

                  {/* Sentiment */}
                  <div style={{display:'flex', alignItems:'center', gap:'12px', padding:'0.875rem 1rem', background:'rgba(255,255,255,0.05)', borderRadius:'12px', borderLeft:'4px solid #f59e0b'}}>
                    <div style={{fontSize:'1.25rem'}}>💭</div>
                    <div style={{flex:1}}>
                      <div style={{fontSize:'0.75rem', color:'#94a3b8', textTransform:'uppercase', letterSpacing:'0.5px', fontWeight:'600'}}>Sentiment Detection</div>
                      <div style={{fontSize:'1rem', fontWeight:'600', color:'#f8fafc', textTransform:'capitalize'}}>{aiAnalysis.sentiment}</div>
                    </div>
                    <span style={{padding:'4px 12px', background:'rgba(245,158,11,0.2)', color:'#fbbf24', borderRadius:'8px', fontSize:'0.75rem', fontWeight:'600'}}>AI Detected</span>
                  </div>

                  {/* Required Skills */}
                  <div style={{padding:'0.875rem 1rem', background:'rgba(255,255,255,0.05)', borderRadius:'12px', borderLeft:'4px solid #10b981'}}>
                    <div style={{display:'flex', alignItems:'center', gap:'12px', marginBottom:'0.5rem'}}>
                      <div style={{fontSize:'1.25rem'}}>🎯</div>
                      <div>
                        <div style={{fontSize:'0.75rem', color:'#94a3b8', textTransform:'uppercase', letterSpacing:'0.5px', fontWeight:'600'}}>Required Skills for Expert</div>
                      </div>
                    </div>
                    <div style={{display:'flex', gap:'8px', flexWrap:'wrap', marginLeft:'2.25rem'}}>
                      {aiAnalysis.suggested_skills && aiAnalysis.suggested_skills.length > 0 ? aiAnalysis.suggested_skills.map((s, idx) => (
                        <span key={idx} style={{background:'linear-gradient(135deg, #059669, #10b981)', color:'#fff', padding:'6px 14px', borderRadius:'20px', fontSize:'0.8rem', fontWeight:'600', boxShadow:'0 2px 8px rgba(16,185,129,0.3)'}}>{s}</span>
                      )) : (
                        <span style={{color:'#94a3b8', fontSize:'0.85rem'}}>No specific skills detected - General support needed</span>
                      )}
                    </div>
                  </div>

                  {/* Description/Summary */}
                  <div style={{padding:'0.875rem 1rem', background:'rgba(255,255,255,0.05)', borderRadius:'12px', borderLeft:'4px solid #ec4899'}}>
                    <div style={{display:'flex', alignItems:'center', gap:'12px', marginBottom:'0.5rem'}}>
                      <div style={{fontSize:'1.25rem'}}>📝</div>
                      <div>
                        <div style={{fontSize:'0.75rem', color:'#94a3b8', textTransform:'uppercase', letterSpacing:'0.5px', fontWeight:'600'}}>Query Analysis Summary</div>
                      </div>
                    </div>
                    <div style={{marginLeft:'2.25rem', fontSize:'0.9rem', color:'#cbd5e1', lineHeight:'1.5'}}>
                      {aiAnalysis.type === 'tech' ? `This is a technical query requiring expertise in ${aiAnalysis.suggested_skills?.join(', ') || 'relevant technologies'}. The system will route this to a bench expert with matching technical skills.` : 
                       aiAnalysis.type === 'mental' ? 'This query has been flagged as wellness-related. It will be handled with anonymity and routed to a certified wellness/HR expert for compassionate support.' :
                       'This is a training and development query. The system will match this with an expert skilled in mentorship and knowledge transfer.'}
                    </div>
                  </div>

                  {/* Routing Info */}
                  <div style={{marginTop:'0.5rem', padding:'0.75rem 1rem', background:'linear-gradient(90deg, rgba(99,102,241,0.1), rgba(139,92,246,0.1))', borderRadius:'10px', border:'1px dashed rgba(99,102,241,0.3)', display:'flex', alignItems:'center', gap:'10px'}}>
                    <span style={{fontSize:'1rem'}}>🚀</span>
                    <span style={{fontSize:'0.85rem', color:'#a5b4fc'}}>Based on this analysis, the query will be intelligently matched to the best available bench expert with {aiAnalysis.suggested_skills?.[0] || 'relevant'} expertise.</span>
                  </div>
                </div>
              </div>
            ) : (
              <div className="small muted" style={{textAlign:'center',padding:'2rem 1rem', background:'#f8fafc', borderRadius:'8px', marginTop:'8px', border:'1px dashed #cbd5e1'}}>Fill in your query details on the left and click "Analyze Now" to see how the AI routes your request.</div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default RaiseQuery;
