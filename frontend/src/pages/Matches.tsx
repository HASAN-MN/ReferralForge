import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '../lib/api';
import { useState } from 'react';
import { CheckCircle2, AlertCircle, Building2, MapPin, ExternalLink, Sparkles, Send } from 'lucide-react';

export default function Matches() {
  const { data: matches = [], isLoading: isLoadingMatches } = useQuery({ queryKey: ['matches'], queryFn: () => api.listMatches() });
  const { data: contacts = [] } = useQuery({ queryKey: ['contacts'], queryFn: () => api.listContacts() });
  const qc = useQueryClient();
  const [selected, setSelected] = useState<Record<string, string>>({});

  const generate = useMutation({ mutationFn: ({ match_id, contact_id }: { match_id: string; contact_id: string }) => api.generateDraft(match_id, contact_id), onSuccess: () => qc.invalidateQueries({ queryKey: ['queue'] }) });

  const getScoreColor = (score: number) => score >= 0.8 ? 'emerald' : score >= 0.6 ? 'amber' : 'red';
  const getScoreBadgeClasses = (color: string) => { const classes: any = { emerald: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30', amber: 'bg-amber-500/15 text-amber-400 border-amber-500/30', red: 'bg-red-500/15 text-red-400 border-red-500/30' }; return classes[color] || classes.amber; };

  if (isLoadingMatches) return <div className="flex items-center justify-center h-64"><div className="animate-spin rounded-full h-8 w-8 border-b-2 border-emerald-500"></div></div>;

  return (
    <div className="space-y-6 max-w-5xl mx-auto p-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-white flex items-center gap-2"><Sparkles className="w-6 h-6 text-emerald-400" /> Ranked Matches</h2>
          <p className="text-slate-400 text-sm mt-1">AI-scored roles based on your CV. Top matches first.</p>
        </div>
        <div className="text-sm text-slate-500">{matches.length} {matches.length === 1 ? 'match' : 'matches'} found</div>
      </div>

      {matches.length === 0 && (
        <div className="bg-slate-900/50 border border-slate-800 rounded-xl p-12 text-center">
          <Sparkles className="w-12 h-12 text-slate-600 mx-auto mb-4" />
          <h3 className="text-lg font-semibold text-slate-300 mb-2">No matches yet</h3>
          <p className="text-slate-500">Run scoring from the Dashboard to see your ranked AI/ML roles.</p>
        </div>
      )}

      <div className="space-y-4">
        {matches.map((m: any) => {
          const scorePercentage = Math.round(m.score * 100);
          const scoreColor = getScoreColor(m.score);
          return (
            <div key={m.id} className="bg-slate-900 border border-slate-800 rounded-xl p-6 hover:border-slate-700 transition-all shadow-sm">
              <div className="flex items-start justify-between mb-4">
                <div className="flex-1 pr-4">
                  <h3 className="text-xl font-semibold text-white mb-2">{m.job_title}</h3>
                  <div className="flex flex-wrap items-center gap-4 text-sm text-slate-400">
                    <div className="flex items-center gap-1.5"><Building2 className="w-4 h-4 text-slate-500" />{m.job_company || 'Company not specified'}</div>
                    {m.job_url && <a href={m.job_url} target="_blank" rel="noopener noreferrer" className="flex items-center gap-1 text-emerald-400 hover:text-emerald-300">View Posting <ExternalLink className="w-3 h-3" /></a>}
                  </div>
                </div>
                <div className={`px-4 py-2 rounded-lg border text-sm font-bold flex items-center gap-2 ${getScoreBadgeClasses(scoreColor)}`}>
                  <span className="text-lg">{scorePercentage}%</span><span className="text-xs font-medium uppercase tracking-wide">Match</span>
                </div>
              </div>

              {m.evidence && <div className="mb-5 p-3 bg-slate-800/50 rounded-lg border border-slate-700/50"><p className="text-sm text-slate-300 italic leading-relaxed">"{m.evidence}"</p></div>}

              <div className="grid grid-cols-1 md:grid-cols-2 gap-5 mb-5">
                <div>
                  <h4 className="text-sm font-semibold text-emerald-400 mb-2.5 flex items-center gap-2"><CheckCircle2 className="w-4 h-4" /> Key Strengths</h4>
                  <div className="flex flex-wrap gap-2">
                    {m.strengths && m.strengths.length > 0 ? m.strengths.map((s: string, i: number) => <span key={i} className="text-xs bg-emerald-900/30 text-emerald-300 px-3 py-1.5 rounded-md border border-emerald-500/20">{s}</span>) : <span className="text-xs text-slate-500">No specific strengths flagged</span>}
                  </div>
                </div>
                <div>
                  <h4 className="text-sm font-semibold text-amber-400 mb-2.5 flex items-center gap-2"><AlertCircle className="w-4 h-4" /> Potential Gaps</h4>
                  <div className="flex flex-wrap gap-2">
                    {m.gaps && m.gaps.length > 0 ? m.gaps.map((s: string, i: number) => <span key={i} className="text-xs bg-amber-900/30 text-amber-300 px-3 py-1.5 rounded-md border border-amber-500/20">{s}</span>) : <span className="text-xs text-slate-500">No significant gaps detected</span>}
                  </div>
                </div>
              </div>

              <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-3 pt-4 border-t border-slate-800">
                <div className="flex-1 w-full">
                  <select value={selected[m.id] || ''} onChange={(e) => setSelected({ ...selected, [m.id]: e.target.value })} className="w-full bg-slate-800 border border-slate-700 rounded-lg px-4 py-2.5 text-sm text-white focus:outline-none focus:ring-2 focus:ring-emerald-500/50 focus:border-emerald-500 transition-all">
                    <option value="">Select a contact to generate draft...</option>
                    {contacts.map((c: any) => <option key={c.id} value={c.id}>{c.name || 'Unknown'} ({c.channel}) — {c.company || 'No company'}</option>)}
                  </select>
                </div>
                <button disabled={!selected[m.id] || generate.isPending} onClick={() => generate.mutate({ match_id: m.id, contact_id: selected[m.id] })} className="w-full sm:w-auto px-6 py-2.5 bg-gradient-to-r from-emerald-600 to-emerald-500 rounded-lg text-sm font-semibold text-white hover:from-emerald-500 hover:to-emerald-400 disabled:opacity-50 disabled:cursor-not-allowed transition-all flex items-center justify-center gap-2 shadow-lg shadow-emerald-900/20">
                  {generate.isPending ? <><div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>Generating...</> : <><Send className="w-4 h-4" />Generate Draft</>}
                </button>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}