import { useState, useEffect } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '../lib/api';
import { 
  TrendingUp, Briefcase, Mail, CheckCircle2, Clock, Target, BarChart3, 
  ArrowUpRight, Send, Upload, RefreshCw, Sparkles, AlertCircle, Loader2
} from 'lucide-react';

export default function Dashboard() {
  const qc = useQueryClient();
  const [cvStatus, setCvStatus] = useState<string>('idle'); // idle, loading, done, error
  const [syncStatus, setSyncStatus] = useState<string>('idle');
  const [hasCV, setHasCV] = useState(false);

  // Fetch data (Defaults to 0/empty)
  const { data: matches, refetch: refetchMatches } = useQuery({ queryKey: ['matches'], queryFn: () => api.listMatches(), staleTime: 0 });
  const { data: queue, refetch: refetchQueue } = useQuery({ queryKey: ['queue'], queryFn: () => api.queue(), staleTime: 0 });
  const { data: jobs, refetch: refetchJobs } = useQuery({ queryKey: ['jobs'], queryFn: () => api.listJobs(), staleTime: 0 });
  const { data: analytics } = useQuery({ queryKey: ['analytics'], queryFn: () => api.analytics() });

  useEffect(() => { if (matches && matches.length > 0) setHasCV(true); }, [matches]);

  // 1. Import CV Mutation
  const importCV = useMutation({
    mutationFn: (file: File) => api.importCV(file),
    onMutate: () => setCvStatus('loading'),
    onSuccess: () => { 
      setCvStatus('done'); 
      setHasCV(true);
      qc.invalidateQueries({ queryKey: ['matches'] });
      qc.invalidateQueries({ queryKey: ['jobs'] });
      qc.invalidateQueries({ queryKey: ['queue'] });
      refetchMatches(); refetchJobs();
      // AUTO-TRIGGER JOB SYNC AFTER CV UPLOAD
      sync.mutate();
    },
    onError: () => setCvStatus('error'),
  });

  // 2. Sync Jobs Mutation
  const sync = useMutation({
    mutationFn: () => api.syncJobs(),
    onMutate: () => setSyncStatus('loading'),
    onSuccess: (r) => { 
      setSyncStatus(`done`);
      qc.invalidateQueries({ queryKey: ['jobs'] });
      qc.invalidateQueries({ queryKey: ['matches'] });
      refetchJobs(); refetchMatches();
    },
    onError: () => setSyncStatus('error'),
  });

  // 3. Run Matching Mutation
  const runMatches = useMutation({
    mutationFn: () => api.runMatches(),
    onSuccess: () => { 
      qc.invalidateQueries({ queryKey: ['matches'] }); 
      qc.invalidateQueries({ queryKey: ['queue'] });
      refetchMatches(); refetchQueue();
    },
  });

  const totalJobs = jobs?.length || 0;
  const totalMatches = matches?.length || 0;
  const highMatches = matches?.filter((m: any) => m.score >= 0.8).length || 0;
  const sentCount = queue?.filter((q: any) => q.status === 'sent').length || 0;
  const replyRate = analytics?.reply_rate || 0;

  const currentStep = !hasCV ? 1 : totalJobs === 0 ? 2 : totalMatches === 0 ? 3 : 4;

  return (
    <div className="space-y-8 p-6 max-w-7xl mx-auto animate-fade-in">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-white mb-2">ReferralForge Command Center</h1>
          <p className="text-slate-400">AI-powered job search tailored to YOUR career field & industry</p>
        </div>
        <div className="flex items-center gap-2 px-4 py-2 bg-emerald-500/10 border border-emerald-500/20 rounded-lg">
          <div className="w-2 h-2 bg-emerald-500 rounded-full animate-pulse"></div>
          <span className="text-emerald-400 text-sm font-medium">System Active</span>
        </div>
      </div>

      {/* Progress Steps */}
      <div className="bg-slate-900/50 border border-slate-800 rounded-xl p-6">
        <h2 className="text-lg font-semibold text-white mb-4">Setup Progress</h2>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <StepCard step={1} title="Upload CV" description="Import your resume" status={hasCV ? 'completed' : currentStep === 1 ? 'active' : 'pending'} icon={Upload} />
          <StepCard step={2} title="Fetch Jobs" description="Pull relevant openings" status={hasCV && totalJobs > 0 ? 'completed' : currentStep === 2 ? 'active' : 'pending'} icon={RefreshCw} disabled={!hasCV} />
          <StepCard step={3} title="AI Matching" description="Score your fit" status={totalMatches > 0 ? 'completed' : currentStep === 3 ? 'active' : 'pending'} icon={Sparkles} disabled={totalJobs === 0} />
          <StepCard step={4} title="Outreach" description="Send messages" status={currentStep === 4 ? 'active' : 'pending'} icon={Mail} disabled={totalMatches === 0} />
        </div>
      </div>

      {/* Analytics Cards (Defaults to 0) */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <MetricCard icon={Briefcase} title="Jobs Fetched" value={totalJobs} trend={syncStatus === 'done' ? 'Synced' : 'Pending'} trendUp={true} color="blue" />
        <MetricCard icon={Target} title="AI Matches" value={totalMatches} trend={`${highMatches} high-fit`} trendUp={true} color="emerald" />
        <MetricCard icon={Mail} title="Outreach Sent" value={sentCount} trend="+0%" trendUp={true} color="purple" />
        <MetricCard icon={TrendingUp} title="Reply Rate" value={`${(replyRate * 100).toFixed(1)}%`} trend="+0%" trendUp={true} color="amber" />
      </div>

      {/* Quick Actions - Guided Workflow */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Step 1: Import CV */}
        <ActionCard title="1. Import Your CV" description="Upload resume to extract your roles & skills" status={cvStatus === 'done' ? 'completed' : cvStatus === 'loading' ? 'loading' : cvStatus === 'error' ? 'error' : currentStep === 1 ? 'active' : 'completed'} icon={Upload}>
          {cvStatus === 'done' ? (
            <div className="flex items-center gap-2 text-emerald-400 text-sm"><CheckCircle2 className="w-4 h-4" /> CV processed successfully</div>
          ) : cvStatus === 'loading' ? (
            <div className="flex items-center gap-2 text-blue-400 text-sm"><Loader2 className="w-4 h-4 animate-spin" /> Extracting roles & skills...</div>
          ) : (
            <input type="file" accept=".pdf" onChange={(e) => e.target.files && importCV.mutate(e.target.files[0])} disabled={importCV.isPending} className="w-full text-sm text-slate-400 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-semibold file:bg-emerald-500/10 file:text-emerald-400 hover:file:bg-emerald-500/20 disabled:opacity-50" />
          )}
        </ActionCard>

        {/* Step 2: Sync Jobs */}
        <ActionCard title="2. Fetch Job Openings" description="Auto-pulls jobs matching your CV" status={totalJobs > 0 ? 'completed' : syncStatus === 'loading' ? 'loading' : currentStep === 2 ? 'active' : 'pending'} icon={RefreshCw} disabled={!hasCV}>
          {totalJobs > 0 ? (
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2 text-emerald-400 text-sm"><CheckCircle2 className="w-4 h-4" /> {totalJobs} relevant jobs found</div>
              <button onClick={() => sync.mutate()} disabled={sync.isPending} className="text-xs text-slate-400 hover:text-emerald-400 flex items-center gap-1"><RefreshCw className={`w-3 h-3 ${sync.isPending ? 'animate-spin' : ''}`} /> Refresh</button>
            </div>
          ) : syncStatus === 'loading' ? (
            <div className="flex items-center gap-2 text-blue-400 text-sm"><Loader2 className="w-4 h-4 animate-spin" /> Searching job boards...</div>
          ) : (
            <button onClick={() => sync.mutate()} disabled={!hasCV || sync.isPending} className="w-full px-4 py-2 bg-gradient-to-r from-blue-600 to-blue-500 rounded-lg hover:from-blue-500 hover:to-blue-400 disabled:opacity-50 text-white font-medium transition-all">
              {!hasCV ? 'Upload CV first' : 'Pull Jobs Manually'}
            </button>
          )}
        </ActionCard>

        {/* Step 3: Run Matching */}
        <ActionCard title="3. Run AI Matching" description="Score your fit for each role" status={totalMatches > 0 ? 'completed' : currentStep === 3 ? 'active' : 'pending'} icon={Sparkles} disabled={totalJobs === 0}>
          {totalMatches > 0 ? (
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2 text-emerald-400 text-sm"><CheckCircle2 className="w-4 h-4" /> {totalMatches} matches scored</div>
              <button onClick={() => runMatches.mutate()} disabled={runMatches.isPending} className="text-xs text-slate-400 hover:text-emerald-400 flex items-center gap-1"><RefreshCw className={`w-3 h-3 ${runMatches.isPending ? 'animate-spin' : ''}`} /> Re-score</button>
            </div>
          ) : (
            <button onClick={() => runMatches.mutate()} disabled={totalJobs === 0 || runMatches.isPending} className="w-full px-4 py-2 bg-gradient-to-r from-emerald-600 to-emerald-500 rounded-lg hover:from-emerald-500 hover:to-emerald-400 disabled:opacity-50 text-white font-medium transition-all">
              {totalJobs === 0 ? 'Fetch jobs first' : 'Run AI Matching'}
            </button>
          )}
        </ActionCard>
      </div>

      {/* Funnel Visualization */}
      <div className="bg-slate-900/50 border border-slate-800 rounded-xl p-6">
        <h2 className="text-xl font-semibold text-white mb-6 flex items-center gap-2"><BarChart3 className="w-5 h-5 text-emerald-400" /> Outreach Funnel</h2>
        <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
          <FunnelStep icon={Briefcase} label="Jobs Fetched" value={totalJobs} color="blue" percentage={100} />
          <FunnelStep icon={Target} label="AI Matches" value={totalMatches} color="indigo" percentage={totalJobs > 0 ? Math.min((totalMatches / totalJobs) * 100, 100) : 0} />
          <FunnelStep icon={Clock} label="In Review" value={queue?.filter((q: any) => q.status === 'draft').length || 0} color="amber" percentage={totalMatches > 0 ? Math.min(((queue?.filter((q: any) => q.status === 'draft').length || 0) / totalMatches) * 100, 100) : 0} />
          <FunnelStep icon={CheckCircle2} label="Approved" value={queue?.filter((q: any) => q.status === 'approved').length || 0} color="purple" percentage={totalMatches > 0 ? Math.min(((queue?.filter((q: any) => q.status === 'approved').length || 0) / totalMatches) * 100, 100) : 0} />
          <FunnelStep icon={Send} label="Sent" value={sentCount} color="emerald" percentage={totalMatches > 0 ? Math.min((sentCount / totalMatches) * 100, 100) : 0} />
        </div>
      </div>

      {/* Contextual Alerts */}
      {!hasCV && (
        <div className="bg-amber-500/10 border border-amber-500/20 rounded-xl p-4 flex items-start gap-3">
          <AlertCircle className="w-5 h-5 text-amber-400 flex-shrink-0 mt-0.5" />
          <div><h3 className="text-sm font-semibold text-amber-400 mb-1">Upload your CV to get started</h3><p className="text-sm text-amber-300/80">We'll extract your target roles and skills to find relevant openings across all industries.</p></div>
        </div>
      )}
      {hasCV && totalJobs === 0 && syncStatus !== 'loading' && (
        <div className="bg-blue-500/10 border border-blue-500/20 rounded-xl p-4 flex items-start gap-3">
          <AlertCircle className="w-5 h-5 text-blue-400 flex-shrink-0 mt-0.5" />
          <div><h3 className="text-sm font-semibold text-blue-400 mb-1">Ready to fetch jobs</h3><p className="text-sm text-blue-300/80">Click "Pull Jobs Manually" if the auto-sync didn't trigger.</p></div>
        </div>
      )}
    </div>
  );
}

// Keep the StepCard, MetricCard, FunnelStep, and ActionCard components exactly as they were in the previous response.
function StepCard({ step, title, description, status, icon: Icon, disabled = false }: any) {
  const statusConfig: any = { pending: { color: 'border-slate-700 bg-slate-800/30', icon: 'bg-slate-700', text: 'text-slate-500' }, active: { color: 'border-blue-500/50 bg-blue-500/10', icon: 'bg-blue-500', text: 'text-blue-400' }, completed: { color: 'border-emerald-500/50 bg-emerald-500/10', icon: 'bg-emerald-500', text: 'text-emerald-400' } };
  const config = statusConfig[status as keyof typeof statusConfig];
  return (<div className={`p-4 rounded-lg border ${config.color} ${disabled ? 'opacity-50' : ''}`}><div className="flex items-center gap-3 mb-2"><div className={`w-8 h-8 rounded-full ${config.icon} flex items-center justify-center text-white font-bold text-sm`}>{status === 'completed' ? <CheckCircle2 className="w-5 h-5" /> : step}</div><div><h3 className={`font-semibold ${config.text}`}>{title}</h3><p className="text-xs text-slate-400">{description}</p></div></div></div>);
}
function MetricCard({ icon: Icon, title, value, trend, trendUp, color }: any) {
  const colorClasses: any = { blue: 'bg-blue-500/10 border-blue-500/20 text-blue-400', emerald: 'bg-emerald-500/10 border-emerald-500/20 text-emerald-400', purple: 'bg-purple-500/10 border-purple-500/20 text-purple-400', amber: 'bg-amber-500/10 border-amber-500/20 text-amber-400' };
  return (<div className={`p-6 rounded-xl border ${colorClasses[color]} bg-slate-900/50`}><div className="flex items-center justify-between mb-4"><Icon className="w-6 h-6" /><div className={`flex items-center gap-1 text-xs font-medium ${trendUp ? 'text-emerald-400' : 'text-red-400'}`}><ArrowUpRight className="w-3 h-3" />{trend}</div></div><div className="text-3xl font-bold text-white mb-1">{value}</div><div className="text-sm text-slate-400">{title}</div></div>);
}
function FunnelStep({ icon: Icon, label, value, color, percentage }: any) {
  const colorClasses: any = { blue: 'bg-blue-500', indigo: 'bg-indigo-500', amber: 'bg-amber-500', purple: 'bg-purple-500', emerald: 'bg-emerald-500' };
  const textClasses: any = { blue: 'text-blue-400', indigo: 'text-indigo-400', amber: 'text-amber-400', purple: 'text-purple-400', emerald: 'text-emerald-400' };
  return (<div className="bg-slate-800/50 rounded-lg p-4 text-center border border-slate-700"><Icon className={`w-6 h-6 mx-auto mb-2 ${textClasses[color]}`} /><div className="text-2xl font-bold text-white mb-1">{value}</div><div className="text-xs text-slate-400 mb-2">{label}</div><div className="w-full bg-slate-700 rounded-full h-1.5"><div className={`h-1.5 rounded-full transition-all ${colorClasses[color]}`} style={{ width: `${percentage}%` }}></div></div></div>);
}
function ActionCard({ title, description, status, icon: Icon, disabled = false, children }: any) {
  const statusConfig: any = { pending: { color: 'border-slate-700', badge: 'bg-slate-500', text: 'Pending' }, active: { color: 'border-blue-500/50', badge: 'bg-blue-500', text: 'Active' }, loading: { color: 'border-blue-500/50', badge: 'bg-blue-500', text: 'Processing' }, completed: { color: 'border-emerald-500/50', badge: 'bg-emerald-500', text: 'Done' }, error: { color: 'border-red-500/50', badge: 'bg-red-500', text: 'Error' } };
  const config = statusConfig[status as keyof typeof statusConfig];
  return (<div className={`bg-slate-900/50 border ${config.color} rounded-xl p-6 transition-all ${disabled ? 'opacity-50' : ''}`}><div className="flex items-center justify-between mb-3"><div className="flex items-center gap-2">{Icon && <Icon className="w-5 h-5 text-slate-400" />}<h3 className="text-lg font-semibold text-white">{title}</h3></div><div className={`px-2 py-1 rounded text-xs font-medium text-white ${config.badge}`}>{config.text}</div></div><p className="text-sm text-slate-400 mb-4">{description}</p>{children}</div>);
}