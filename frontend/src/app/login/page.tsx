// frontend/src/app/login/page.tsx
"use client";

import { useState, useEffect } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import styles from '../register/Register.module.css'; // Reusing styles

export default function Login() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const [contact, setContact] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  useEffect(() => {
    const message = searchParams.get('message');
    if (message) {
      setSuccess(message);
    }
  }, [searchParams]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setSuccess('');

    if (!contact || !password) {
      setError('Contact and password are required.');
      return;
    }

    try {
      const res = await fetch('http://127.0.0.1:8001/api/login', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ contact, password }),
      });

      const data = await res.json();

      if (!res.ok) {
        throw new Error(data.error || 'Login failed');
      }

      setSuccess(`Login successful! User ID: ${data.user_id}`);
      
      // Store login status and user info in localStorage
      localStorage.setItem('isLoggedIn', 'true');
      localStorage.setItem('userId', data.user_id);
      localStorage.setItem('userName', contact); // Store contact as userName for display

      setTimeout(() => {
        router.push('/');
      }, 1500);

    } catch (err: any) {
      setError(err.message);
    }
  };

  return (
    <div className={styles.container}>
      <h1 className={styles.title}>Login</h1>
      <form onSubmit={handleSubmit} className={styles.form}>
        {error && <p className={styles.error}>{error}</p>}
        {success && <p className={styles.success}>{success}</p>}
        
        <div className={styles.formGroup}>
          <label htmlFor="contact">Contact (Email)</label>
          <input
            type="email"
            id="contact"
            value={contact}
            onChange={(e) => setContact(e.target.value)}
            required
          />
        </div>
        
        <div className={styles.formGroup}>
          <label htmlFor="password">Password</label>
          <input
            type="password"
            id="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
        </div>

        <button type="submit" className={styles.submitButton}>Login</button>
      </form>
    </div>
  );
}

