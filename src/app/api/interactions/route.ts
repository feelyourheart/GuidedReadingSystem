import { NextRequest, NextResponse } from 'next/server'

const BACKEND_URL = 'http://localhost:3030'

export async function POST(request: NextRequest) {
  try {
    const body = await request.json()

    const response = await fetch(`${BACKEND_URL}/api/interactions/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(body),
    })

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
    console.error('Error creating interaction:', error)
    return NextResponse.json(
      { error: 'Failed to create interaction' },
      { status: 500 }
    )
  }
}

export async function GET(request: NextRequest) {
  try {
    const searchParams = request.nextUrl.searchParams
    const userId = searchParams.get('user_id')
    const bookId = searchParams.get('book_id')
    const chapterId = searchParams.get('chapter_id')
    const interactionType = searchParams.get('interaction_type')

    if (!userId) {
      return NextResponse.json(
        { error: 'user_id is required' },
        { status: 400 }
      )
    }

    const backendUrl = new URL(`${BACKEND_URL}/api/interactions/`)
    backendUrl.searchParams.append('user_id', userId)

    if (bookId) {
      backendUrl.searchParams.append('book_id', bookId)
    }
    if (chapterId) {
      backendUrl.searchParams.append('chapter_id', chapterId)
    }
    if (interactionType) {
      backendUrl.searchParams.append('interaction_type', interactionType)
    }

    const response = await fetch(backendUrl.toString(), {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
      },
    })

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
    console.error('Error getting interactions:', error)
    return NextResponse.json(
      { error: 'Failed to get interactions' },
      { status: 500 }
    )
  }
}
