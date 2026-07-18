import React, { useEffect } from 'react';
import { BrowserRouter as Router } from 'react-router-dom';
import AppRoutes from './routes';

export default function App() {
  // Proactively set a mock token in localStorage for easy testing during Phase 1
  useEffect(() => {
    if (!localStorage.getItem('token')) {
      localStorage.setItem('token', 'mock_token');
    }
  }, []);

  return (
    <Router>
      <AppRoutes />
    </Router>
  );
}
