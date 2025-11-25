import { NextResponse } from 'next/server';

export async function GET() {
  try {
    // This route now acts as a proxy to our Python backend.
    const backendResponse = await fetch('http://localhost:8000/api/caravans', {
      cache: 'no-store',
    });

    if (!backendResponse.ok) {
      throw new Error(`Failed to fetch from Python backend: ${backendResponse.statusText}`);
    }

    const caravans = await backendResponse.json();
    return NextResponse.json(caravans);

  } catch (error) {
    console.error(error);
    // Return an error response if the backend is unreachable
    return new NextResponse(
      JSON.stringify({ message: 'Failed to connect to backend API' }),
      { status: 502 } // Bad Gateway
    );
  }
}
