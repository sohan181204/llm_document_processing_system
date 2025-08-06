import React, { useState } from 'react';
import { Link, Outlet, useLocation } from 'react-router-dom';
import {
  HomeIcon,
  UploadIcon,
  SearchIcon,
  ClockIcon,
  CogIcon,
  MenuIcon,
  XIcon,
} from '@heroicons/react/outline';

const navItems = [
  { name: 'Dashboard', path: '/', icon: <HomeIcon className="h-5 w-5 inline mr-2" /> },
  { name: 'Upload', path: '/upload', icon: <UploadIcon className="h-5 w-5 inline mr-2" /> },
  { name: 'Query', path: '/query', icon: <SearchIcon className="h-5 w-5 inline mr-2" /> },
  { name: 'History', path: '/history', icon: <ClockIcon className="h-5 w-5 inline mr-2" /> },
  { name: 'Settings', path: '/settings', icon: <CogIcon className="h-5 w-5 inline mr-2" /> },
];

function Layout() {
  const location = useLocation();
  const [sidebarOpen, setSidebarOpen] = useState(false);

  return (
    <div className="flex min-h-screen bg-gray-100">
      {/* Mobile sidebar toggle */}
      <div className="md:hidden flex items-center justify-between bg-white p-4 shadow">
        <div className="text-xl font-bold text-blue-600">LLM Document Processing</div>
        <button
          onClick={() => setSidebarOpen(!sidebarOpen)}
          className="text-gray-700 focus:outline-none"
          aria-label="Toggle sidebar"
        >
          {sidebarOpen ? <XIcon className="h-6 w-6" /> : <MenuIcon className="h-6 w-6" />}
        </button>
      </div>

      {/* Sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 bg-white shadow-md w-64 transform md:relative md:translate-x-0 transition-transform duration-200 ease-in-out z-30 ${
          sidebarOpen ? 'translate-x-0' : '-translate-x-full'
        } md:translate-x-0`}
      >
        <div className="p-6 text-xl font-bold text-blue-600 border-b border-gray-200">
          LLM Document Processing
        </div>
        <nav className="mt-6">
          {navItems.map((item) => (
            <Link
              key={item.name}
              to={item.path}
              className={`block px-6 py-3 text-gray-700 hover:bg-blue-100 flex items-center ${
                location.pathname === item.path ? 'bg-blue-200 font-semibold' : ''
              }`}
              onClick={() => setSidebarOpen(false)}
            >
              {item.icon}
              {item.name}
            </Link>
          ))}
        </nav>
      </aside>

      {/* Main content */}
      <main className="flex-1 p-6 md:ml-64">
        <Outlet />
      </main>
    </div>
  );
}

export default Layout;
