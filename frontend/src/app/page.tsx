import styles from './Home.module.css';
import Link from 'next/link';

type Caravan = {
  id: string;
  name: string;
  location: string;
  price: number;
  rating: number;
};

async function getCaravans(): Promise<Caravan[]> {
  // In a real app, the base URL would come from an environment variable.
  // Since this is a server component, we need the full URL.
  const res = await fetch('http://localhost:3000/api/caravans', {
    cache: 'no-store', // Don't cache for now to see changes
  });

  if (!res.ok) {
    throw new Error('Failed to fetch caravans');
  }

  return res.json();
}

export default async function Home() {
  const caravans = await getCaravans();

  return (
    <main className={styles.container}>
      <h1 className={styles.title}>Available Caravans</h1>
      <ul className={styles.caravanList}>
        {caravans.map((caravan) => (
          <li key={caravan.id} className={styles.caravanItem}>
            <Link href={`/caravans/${caravan.id}`} className={styles.caravanLink}>
              <h2 className={styles.caravanName}>{caravan.name}</h2>
              <p className={styles.caravanDetails}>
                Location: {caravan.location} | Price: ${caravan.price}/day | Rating: {caravan.rating} ★
              </p>
            </Link>
          </li>
        ))}
      </ul>
    </main>
  );
}
