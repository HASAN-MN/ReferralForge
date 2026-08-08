import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';

export default function Settings() {
  const { data } = useQuery({ queryKey: ['gmail'], queryFn: () => api.gmailAuth() });
  return (
    <div className="space-y-4 max-w-2xl mx-auto p-6">
      <h2 className="text-2xl font-bold text-white">Settings</h2>
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5">
        <h3 className="font-semibold text-white mb-2">Gmail OAuth</h3>
        <p className="text-sm text-slate-400 mb-3">Connect your Gmail to send from your own account. Daily cap: 30.</p>
        <a href={data?.auth_url} target="_blank" className="px-4 py-2 bg-blue-600 rounded text-sm hover:bg-blue-500 inline-block text-white">Connect Gmail</a>
      </div>
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5">
        <h3 className="font-semibold text-white mb-2">GDPR & Safety</h3>
        <ul className="text-sm text-slate-400 space-y-1 list-disc list-inside">
          <li>Max 30 emails/day (sender reputation protection)</li>
          <li>Every contact has a <code>consent_basis</code> field</li>
          <li>Every email auto-appends unsubscribe line</li>
          <li>One-click deletion for any contact</li>
          <li>No LinkedIn scraping — manual paste workflow</li>
        </ul>
      </div>
    </div>
  );
}