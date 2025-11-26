import type { Metadata } from "next";
import { Inter } from "next/font/google";
import Navbar from "./components/Navbar"; // Import the new Navbar component

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "CaravanShare",
  description: "Share and rent caravans",
};

const mainStyle: React.CSSProperties = {
  padding: '2rem',
};


export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className={inter.className} style={{ margin: 0 }}>
        <Navbar /> {/* Use the Navbar component */}
        <main style={mainStyle}>
          {children}
        </main>
      </body>
    </html>
  );
}
