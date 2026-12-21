import { FormEvent, useState } from 'react';
type Message = { role: 'user' | 'assistant'; content: string };
const API = import.meta.env.VITE_AGENT_URL || 'http://127.0.0.1:8000';
export default function App() {
 const [messages,setMessages]=useState<Message[]>([{role:'assistant',content:'LocalOpenBot is ready. Configure your local model endpoint in .env and ask a question.'}]);
 const [draft,setDraft]=useState(''); const [busy,setBusy]=useState(false); const [error,setError]=useState('');
 async function send(e:FormEvent) {
  e.preventDefault(); const prompt=draft.trim(); if(!prompt||busy)return;
  const history=[...messages,{role:'user' as const,content:prompt}]; setMessages([...history,{role:'assistant',content:''}]); setDraft('');setBusy(true);setError('');
  try {
   const res=await fetch(API+'/agui',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({messages:history})});
   if(!res.ok||!res.body)throw new Error('Agent API HTTP '+res.status);
   const reader=res.body.getReader(),decoder=new TextDecoder();let buffer='';
   while(true){const {value,done}=await reader.read();if(done)break;buffer+=decoder.decode(value,{stream:true});const frames=buffer.split('\n\n');buffer=frames.pop()||'';
    for(const frame of frames){const line=frame.split('\n').find(x=>x.startsWith('data: '));if(!line)continue;const ev=JSON.parse(line.slice(6));
     if(ev.type==='TEXT_MESSAGE_CONTENT')setMessages(cur=>cur.map((m,i)=>i===cur.length-1?{...m,content:m.content+ev.delta}:m));
     if(ev.type==='RUN_ERROR')setError(ev.message||'Model request failed.');
    }
   }
  }catch(err){setError(err instanceof Error?err.message:'Unable to contact backend.');}finally{setBusy(false);}
 }
 return <div className="shell"><aside className="sidebar"><div className="brand">◈ LocalOpenBot</div><button className="new" onClick={()=>{setMessages([{role:'assistant',content:'New conversation. How can I help?'}]);setError('');}}>＋ New chat</button><p className="section">WORKSPACE</p><div className="nav active">◉ Chat</div><div className="nav">⌘ Agents · coming next</div><div className="nav">▤ Knowledge · coming next</div><div className="nav">⚙ Integrations · coming next</div><div className="foot">● Local runtime</div></aside><main><header><div><small>PRIVATE WORKSPACE</small><h1>Chat</h1></div><span className="pill">● Local model</span></header><section className="chat"><div className="messages">{messages.map((m,i)=><article className="message" key={i}><div className="avatar">{m.role==='assistant'?'◈':'YOU'}</div><div><small>{m.role==='assistant'?'LOCALOPENBOT':'YOU'}</small><p>{m.content||(busy&&i===messages.length-1?'Thinking…':'')}</p></div></article>)}</div>{error&&<div className="error">{error} Check backend and model server.</div>}<form onSubmit={send}><textarea rows={2} value={draft} onChange={e=>setDraft(e.target.value)} onKeyDown={e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();void send(e);}}} placeholder="Message your local assistant…"/><div className="formfoot"><small>Local inference · Enter to send · Shift+Enter for newline</small><button disabled={busy||!draft.trim()}>{busy?'Working…':'Send ↑'}</button></div></form><p className="disclaimer">LocalOpenBot can make mistakes. Verify important information.</p></section></main></div>;
}
