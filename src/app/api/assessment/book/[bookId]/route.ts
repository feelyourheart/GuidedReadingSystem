import { NextRequest, NextResponse } from 'next/server'

const BACKEND_URL = 'http://localhost:3030'

export async function GET(
  request: NextRequest,
  { params }: { params: { bookId: string } }
) {
  try {
    const searchParams = request.nextUrl.searchParams
    const userId = searchParams.get('user_id')

    if (!userId) {
      return NextResponse.json(
        { error: 'user_id is required' },
        { status: 400 }
      )
    }

    const response = await fetch(
      `${BACKEND_URL}/api/assessment/book/${params.bookId}?user_id=${userId}`,
      {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      }
    )

    if (!response.ok) {
      const errorText = await response.text()
      console.error('Backend error:', errorText)

      try {
        const errorData = JSON.parse(errorText)
        return NextResponse.json(
          { error: errorData.detail || 'Backend request failed' },
          { status: response.status }
        )
      } catch {
        return NextResponse.json(
          { error: errorText || 'Backend request failed' },
          { status: response.status }
        )
      }
    }

    const data = await response.json()
    return NextResponse.json(data)
  } catch (error) {
    console.error('Error getting book assessment:', error)
    return NextResponse.json(
      { error: 'Failed to get book assessment' },
      { status: 500 }
    )
  }
}
