import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '../lib/api';
import { useState } from 'react';

export default function Contacts() {
  const { data: contacts = [] } = useQuery({ queryKey: ['contacts'], queryFn: () => api.listContacts() });
  const qc = useQueryClient();
  const [form, setForm] = useState({ company: '', name: '', role: '', channel: 'email', email: '', linkedin_handle: '' });

  const add = useMutation({ mutationFn: (c: any) => api.addContact(c), onSuccess: () => qc.invalidateQueries({ queryKey: ['contacts'] }) });
  const del = useMutation({ mutationFn: (id: string) => api.deleteContact(id), onSuccess: () => qc.invalidateQueries({ queryKey: ['contacts'] }) });

  return (
    <div className="space-y-4 max-w-5xl mx-auto p-6">
      <h2 className="text-2xl font-bold text-white">Contacts CRM</h2>
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 grid grid-cols-2 md:grid-cols-6 gap-2">
        <input placeholder="Company" value={form.company} onChange={(e) => setForm({ ...form, company: e.target.value })} className="bg-slate-800 border border-slate-700 rounded px-2 py-1 text-sm text-white" />
        <input placeholder="Name" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} className="bg-slate-800 border border-slate-700 rounded px-2 py-1 text-sm text-white" />
        <input placeholder="Role" value={form.role} onChange={(e) => setForm({ ...form, role: e.target.value })} className="bg-slate-800 border border-slate-700 rounded px-2 py-1 text-sm text-white" />
        <select value={form.channel} onChange={(e) => setForm({ ...form, channel: e.target.value })} className="bg-slate-800 border border-slate-700 rounded px-2 py-1 text-sm text-white">
          <option value="email">Email</option><option value="linkedin">LinkedIn</option>
        </select>
        <input placeholder="Email / Handle" value={form.email || form.linkedin_handle} onChange={(e) => setForm({ ...form, email: e.target.value, linkedin_handle: e.target.value })} className="bg-slate-800 border border-slate-700 rounded px-2 py-1 text-sm text-white" />
        <button onClick={() => add.mutate(form)} className="bg-emerald-600 rounded px-3 py-1 text-sm hover:bg-emerald-500 text-white">Add</button>
      </div>
      <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-slate-800"><tr><th className="text-left p-3 text-white">Company</th><th className="text-left p-3 text-white">Name</th><th className="text-left p-3 text-white">Role</th><th className="text-left p-3 text-white">Channel</th><th className="text-left p-3 text-white">Consent</th><th></th></tr></thead>
          <tbody>
            {contacts.map((c: any) => (
              <tr key={c.id} className="border-t border-slate-800">
                <td className="p-3 text-slate-300">{c.company}</td><td className="p-3 text-slate-300">{c.name}</td><td className="p-3 text-slate-300">{c.role}</td>
                <td className="p-3 text-slate-300">{c.channel}</td><td className="p-3 text-xs text-slate-500">{c.consent_basis}</td>
                <td className="p-3"><button onClick={() => del.mutate(c.id)} className="text-red-400 hover:text-red-300 text-xs">Delete (GDPR)</button></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}