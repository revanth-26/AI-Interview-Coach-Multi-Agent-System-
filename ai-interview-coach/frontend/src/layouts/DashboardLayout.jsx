import React from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { 
  LayoutDashboard, 
  User, 
  LogOut, 
  Sparkles, 
  HelpCircle,
  Code2,
  Users
} from 'lucide-react';

import { logOut } from '../services/firebase';

export default function DashboardLayout({ children, user }) {
  const navigate = useNavigate();
  const location = useLocation();

  const handleLogout = async () => {
    try {
      await logOut();
      navigate('/login');
    } catch (error) {
      console.error("Logout failed:", error);
    }
  };


  const navItems = [
    { name: 'Dashboard', path: '/', icon: LayoutDashboard },
  ];

  return (
    <div className="flex h-screen overflow-hidden bg-background">
      {/* Sidebar Navigation */}
      <aside className="hidden md:flex md:flex-col md:w-64 bg-background-card border-r border-slate-800">
        {/* Brand Header */}
        <div className="flex items-center gap-3 px-6 h-20 border-b border-slate-800">
          <div className="p-2 bg-primary-500/10 rounded-xl text-primary-400">
            <Sparkles className="w-6 h-6 animate-pulse" />
          </div>
          <span className="font-display font-bold text-lg text-white tracking-wide">Coach AI</span>
        </div>

        {/* Navigation Items */}
        <nav className="flex-1 py-6 px-4 space-y-1.5 overflow-y-auto">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = location.pathname === item.path;
            return (
              <Link
                key={item.name}
                to={item.path}
                className={`flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-medium transition-all duration-200 ${
                  isActive 
                    ? 'bg-primary-500/10 text-primary-400 border border-primary-500/20' 
                    : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900/50'
                }`}
              >
                <Icon className="w-5 h-5" />
                <span>{item.name}</span>
              </Link>
            );
          })}
        </nav>

        {/* Sidebar Footer with LogOut */}
        <div className="p-4 border-t border-slate-800">
          <button 
            onClick={handleLogout}
            className="flex w-full items-center gap-3 px-4 py-3 text-slate-400 hover:text-accent-rose hover:bg-rose-500/5 rounded-xl text-sm font-medium transition-all duration-200"
          >
            <LogOut className="w-5 h-5" />
            <span>Sign Out</span>
          </button>
        </div>
      </aside>

      {/* Main Panel Frame */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Top Header Panel */}
        <header className="h-20 border-b border-slate-800 flex items-center justify-between px-6 md:px-8 bg-background-card/50 backdrop-blur-md z-10">
          <div className="flex items-center gap-3 md:hidden">
            <Sparkles className="w-6 h-6 text-primary-400" />
            <span className="font-display font-bold text-lg text-white">Coach AI</span>
          </div>
          <div></div> {/* Empty spacer for alignment */}

          {/* User profile details */}
          <div className="flex items-center gap-4">
            <div className="flex items-center gap-2.5 bg-slate-900 border border-slate-800 px-3 py-1.5 rounded-lg">
              <User className="w-4 h-4 text-slate-400" />
              <span className="text-xs text-slate-300 font-medium font-mono">
                {user?.email || "guest@example.com"}
              </span>
            </div>
          </div>
        </header>

        {/* Main Content Area */}
        <main className="flex-1 overflow-y-auto px-6 py-8 md:px-8 relative grid-bg">
          <div className="max-w-7xl mx-auto">
            {children}
          </div>
        </main>
      </div>
    </div>
  );
}
