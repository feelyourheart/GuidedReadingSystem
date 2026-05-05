
import { NextResponse } from 'next/server'

const BACKEND_URL = 'http://localhost:3030'

export async function GET(
  request: Request,
  { params }: { params: { chapterId: string } }
) {
  try {
    const response = await fetch(`${BACKEND_URL}/api/knowledge/chapter/${params.chapterId}`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
      },
    })

    if (!response.ok) {
      throw new Error('Backend request failed')
    }

    const data = await response.json()
    return NextResponse.json(data)
  } catch (error) {
    console.error('Error fetching knowledge cards:', error)
    return NextResponse.json(
      { error: 'Failed to fetch knowledge cards' },
      { status: 500 }
    )
  }
}
