
import { NextResponse } from 'next/server'

const BACKEND_URL = 'http://localhost:3030'

export async function POST(request: Request) {
  try {
    const body = await request.json()

    const response = await fetch(`${BACKEND_URL}/api/knowledge/generate`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(body),
    })

    if (!response.ok) {
      const errorText = await response.text()
      console.error('Backend error:', errorText)
      throw new Error('Backend request failed')
    }

    const data = await response.json()
    return NextResponse.json(data)
  } catch (error) {
    console.error('Error generating knowledge cards:', error)
    return NextResponse.json(
      { error: 'Failed to generate knowledge cards' },
      { status: 500 }
    )
  }
}
