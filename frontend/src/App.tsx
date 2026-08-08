import { BrowserRouter, Routes, Route, NavLink } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import Dashboard from './pages/Dashboard';
import Matches from './pages/Matches';
import Review from './pages/Review';
import Contacts from './pages/Contacts';
import Settings from './pages/Settings';

const qc = new QueryClient();

export default function App() {
  return (
    <QueryClientProvider client={qc}>
      <BrowserRouter>
        <div className="min-h-screen bg-slate-950 text-slate-100">
          <nav className="border-b border-slate-800 px-6 py-4 flex items-center gap-6">
            <h1 className="text-xl font-bold text-emerald-400">⚒ ReferralForge</h1>
            <div className="flex gap-4 text-sm">
              <NavLink to="/" className={({isActive}) => isActive ? 'text-emerald-400' : 'text-slate-400 hover:text-slate-200'}>Dashboard</NavLink>
              <NavLink to="/matches" className={({isActive}) => isActive ? 'text-emerald-400' : 'text-slate-400 hover:text-slate-200'}>Matches</NavLink>
              <NavLink to="/review" className={({isActive}) => isActive ? 'text-emerald-400' : 'text-slate-400 hover:text-slate-200'}>Review</NavLink>
              <NavLink to="/contacts" className={({isActive}) => isActive ? 'text-emerald-400' : 'text-slate-400 hover:text-slate-200'}>Contacts</NavLink>
              <NavLink to="/settings" className={({isActive}) => isActive ? 'text-emerald-400' : 'text-slate-400 hover:text-slate-200'}>Settings</NavLink>
            </div>
            <div className="ml-auto text-xs text-slate-500">Hasan Naqvi · Germany (All Cities) · DACH/EU</div>
          </nav>
          <main className="p-6 max-w-7xl mx-auto">
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/matches" element={<Matches />} />
              <Route path="/review" element={<Review />} />
              <Route path="/contacts" element={<Contacts />} />
              <Route path="/settings" element={<Settings />} />
            </Routes>
          </main>
        </div>
      </BrowserRouter>
    </QueryClientProvider>
  );
}