// frontend/src/app/my-page/page.tsx
"use client";

import { useState, useEffect } from 'react';
import styles from '../Home.module.css'; // Reusing styles
import Link from 'next/link';

type Reservation = {
  id: string;
  caravan_id: string;
  start_date: string;
  end_date: string;
  price: number;
  status: string;
};

export default function MyPage() {
  const [reservations, setReservations] = useState<Reservation[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [userId, setUserId] = useState<string | null>(null);

  useEffect(() => {
    // Get userId from localStorage
    const storedUserId = localStorage.getItem('userId');
    if (storedUserId) {
      setUserId(storedUserId);
    } else {
      setError('User not logged in.');
      setLoading(false);
      return;
    }

    async function fetchReservations() {
      if (!storedUserId) return;

      try {
        const res = await fetch(`http://127.0.0.1:8001/api/users/${storedUserId}/reservations`, {
          cache: 'no-store',
        });

        if (!res.ok) {
          throw new Error('Failed to fetch reservations');
        }

        const data = await res.json();
        setReservations(data);
      } catch (err: any) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }
    fetchReservations();
  }, [userId]);

  if (loading) return <p className={styles.container}>Loading reservations...</p>;
  if (error) return <p className={styles.container}>Error: {error}</p>;
  if (!userId) return <p className={styles.container}>Please log in to view your reservations.</p>;

  return (
    <main className={styles.container}>
      <h1 className={styles.title}>My Reservations</h1>
      {reservations.length === 0 ? (
        <p>You have no reservations yet. <Link href="/" className={styles.backLink}>Browse caravans</Link></p>
      ) : (
        <ul className={styles.caravanList}> {/* Reusing caravanList style */}
          {reservations.map((reservation) => (
            <li key={reservation.id} className={styles.caravanItem}> {/* Reusing caravanItem style */}
              <h2>Reservation ID: {reservation.id}</h2>
              <p>Caravan ID: {reservation.caravan_id}</p>
              <p>Dates: {reservation.start_date} to {reservation.end_date}</p>
              <p>Price: ${reservation.price}</p>
              <p>Status: {reservation.status}</p>
            </li>
          ))}
        </ul>
      )}
    </main>
  );
}
