// frontend/src/app/components/Navbar.tsx
"use client";

import { useState, useEffect } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';

const navStyle: React.CSSProperties = {
  padding: '1rem 2rem',
  backgroundColor: '#f8f9fa',
  borderBottom: '1px solid #dee2e6',
  display: 'flex',
  gap: '1rem',
  alignItems: 'center',
};

const linkStyle: React.CSSProperties = {
  textDecoration: 'none',
  color: '#0070f3',
  fontWeight: 'bold',
};

const logoutButtonStyle: React.CSSProperties = {
  ...linkStyle, // Inherit link styles
  background: 'none',
  border: 'none',
  cursor: 'pointer',
  marginLeft: 'auto', // Push to the right
};

export default function Navbar() {
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [userName, setUserName] = useState('');
  const router = useRouter();

  useEffect(() => {
    // Check login status from localStorage
    const loggedInStatus = localStorage.getItem('isLoggedIn');
    const storedUserName = localStorage.getItem('userName');
    if (loggedInStatus === 'true' && storedUserName) {
      setIsLoggedIn(true);
      setUserName(storedUserName);
    }
  }, []);

  const handleLogout = () => {
    localStorage.removeItem('isLoggedIn');
    localStorage.removeItem('userId');
    localStorage.removeItem('userName');
    setIsLoggedIn(false);
    setUserName('');
    router.push('/login'); // Redirect to login page after logout
  };

  return (
    <nav style={navStyle}>
      <Link href="/" style={linkStyle}>Home</Link>
      {!isLoggedIn ? (
        <>
          <Link href="/register" style={linkStyle}>Register</Link>
          <Link href="/login" style={linkStyle}>Login</Link>
        </>
      ) : (
        <>
          <Link href="/my-page" style={linkStyle}>My Page</Link>
          <span style={{ marginLeft: 'auto', marginRight: '1rem' }}>Welcome, {userName}!</span>
          <button onClick={handleLogout} style={logoutButtonStyle}>Logout</button>
        </>
      )}
    </nav>
  );
}
