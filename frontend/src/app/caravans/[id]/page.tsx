"use client";

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation'; // Import useRouter
import Link from 'next/link'; // Import Link
import styles from '../../Home.module.css';

type Caravan = {
  id: string;
  name: string;
  location: string;
  price: number;
  rating: number;
};

export default function CaravanDetails({ params }: { params: { id: string } }) {
  const router = useRouter(); // Initialize useRouter
  const [caravan, setCaravan] = useState<Caravan | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  
  // Reservation form state
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  const [reservationError, setReservationError] = useState('');
  const [reservationSuccess, setReservationSuccess] = useState('');

  useEffect(() => {
    async function fetchCaravanDetails() {
      try {
        const res = await fetch(`http://127.0.0.1:8001/api/caravans/${params.id}`, {
          cache: 'no-store',
        });
        if (!res.ok) {
          throw new Error('Failed to fetch caravan details');
        }
        const data = await res.json();
        setCaravan(data);
      } catch (err: any) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }
    fetchCaravanDetails();
  }, [params.id]);

  const handleReservation = async (e: React.FormEvent) => {
    e.preventDefault();
    setReservationError('');
    setReservationSuccess('');

    if (!startDate || !endDate) {
      setReservationError('Please select a start and end date.');
      return;
    }
    
    // In a real app, this user ID would come from an auth context
    const userId = "9643e659-f95c-4ed0-8d9f-bc9f595d95f8"; // This is the guest_user from api_server.py

    try {
      const res = await fetch('http://127.0.0.1:8001/api/reservations', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          user_id: userId,
          caravan_id: params.id,
          start_date: startDate,
          end_date: endDate,
        }),
      });

      const data = await res.json();

      if (!res.ok) {
        throw new Error(data.error || 'Failed to create reservation.');
      }
      
      setReservationSuccess(`Reservation created successfully! ID: ${data.id}`);
      // Redirect to home page after successful reservation
      setTimeout(() => {
        router.push('/');
      }, 1500);

    } catch (err: any) {
      setReservationError(err.message);
    }
  };

  if (loading) return <p className={styles.container}>Loading...</p>;
  if (error) return <p className={styles.container}>Error: {error}</p>;
  if (!caravan) return <p className={styles.container}>Caravan not found.</p>;

  return (
    <main className={styles.container}>
      <h1 className={styles.title}>{caravan.name}</h1>
      <div className={styles.detailsCard}>
        <p><strong>Location:</strong> {caravan.location}</p>
        <p><strong>Price:</strong> ${caravan.price}/day</p>
        <p><strong>Rating:</strong> {caravan.rating} ★</p>
      </div>

      <div className={styles.reservationSection}>
        <h2 className={styles.reservationTitle}>Make a Reservation</h2>
        <form onSubmit={handleReservation} className={styles.reservationForm}>
          {reservationError && <p className={styles.error}>{reservationError}</p>}
          {reservationSuccess && <p className={styles.success}>{reservationSuccess}</p>}
          
          <div className={styles.formGroup}>
            <label htmlFor="start-date">Start Date</label>
            <input
              type="date"
              id="start-date"
              value={startDate}
              onChange={(e) => setStartDate(e.target.value)}
              required
            />
          </div>
          
          <div className={styles.formGroup}>
            <label htmlFor="end-date">End Date</label>
            <input
              type="date"
              id="end-date"
              value={endDate}
              onChange={(e) => setEndDate(e.target.value)}
              required
            />
          </div>

          <button type="submit" className={styles.submitButton}>Book Now</button>
        </form>
      </div>

      <Link href="/" className={styles.backLink}>Back to List</Link>
    </main>
  );
}


