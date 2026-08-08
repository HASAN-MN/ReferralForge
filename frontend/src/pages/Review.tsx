import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '../lib/api';
import { useState } from 'react';

export default function Review() {
  const { data: queue = [] } = useQuery({ queryKey: ['queue'], queryFn: () => api.queue() });
  const qc = useQueryClient();
  const [edits, setEdits] = useState<Record<string, { subject?: string; body: string }>>({});

  const approve = useMutation({ mutationFn: ({ id, subject, body }: { id: string; subject?: string; body: string }) => api.approve(id, body, subject), onSuccess: () => qc.invalidateQueries({ queryKey: ['queue'] }) });
  const send = useMutation({ mutationFn: (id: string) => api.send(id), onSuccess: () => qc.invalidateQueries({ queryKey: ['queue'] }) });

  return (
    <div className="space-y-4 max-w-4xl mx-auto p-6">
      <h2 className="text-2xl font-bold text-white">Human Review Queue</h2>
      <p className="text-sm text-slate-400">Edit → Approve → Send. Nothing leaves without your click.</p>
      {queue.map((o: any) => {
        const edit = edits[o.id] || { subject: o.subject, body: o.body };
        return (
          <div key={o.id} className="bg-slate-900 border border-slate-800 rounded-xl p-5">
            <div className="flex items-center gap-2 mb-3">
              <span className={`text-xs px-2 py-1 rounded ${o.status === 'sent' ? 'bg-emerald-900/40 text-emerald-300' : o.status === 'approved' ? 'bg-blue-900/40 text-blue-300' : 'bg-amber-900/40 text-amber-300'}`}>{o.status}</span>
              <span className="text-xs text-slate-500">{o.channel}</span>
            </div>
            {o.channel === 'email' && <input value={edit.subject || ''} onChange={(e) => setEdits({ ...edits, [o.id]: { ...edit, subject: e.target.value } })} className="w-full bg-slate-800 border border-slate-700 rounded px-3 py-2 mb-2 text-sm text-white" placeholder="Subject" />}
            <textarea value={edit.body} onChange={(e) => setEdits({ ...edits, [o.id]: { ...edit, body: e.target.value } })} rows={10} className="w-full bg-slate-800 border border-slate-700 rounded px-3 py-2 text-sm font-mono text-white" />
            {o.critique_log?.length > 0 && <div className="mt-2 text-xs text-slate-500">Critique: {o.critique_log[o.critique_log.length - 1].passed ? '✓ passed' : `⚠ ${o.critique_log[o.critique_log.length - 1].errors.join(', ')}`}</div>}
            <div className="mt-3 flex gap-2">
              <button disabled={approve.isPending} onClick={() => approve.mutate({ id: o.id, subject: edit.subject, body: edit.body })} className="px-3 py-1 bg-blue-600 rounded text-sm hover:bg-blue-500 text-white">{o.status === 'approved' ? '✓ Approved' : 'Approve'}</button>
              <button disabled={o.status !== 'approved' || send.isPending} onClick={() => send.mutate(o.id)} className="px-3 py-1 bg-emerald-600 rounded text-sm hover:bg-emerald-500 text-white disabled:opacity-50">{o.channel === 'email' ? 'Send via Gmail' : 'Copy for LinkedIn'}</button>
            </div>
          </div>
        );
      })}
    </div>
  );
}