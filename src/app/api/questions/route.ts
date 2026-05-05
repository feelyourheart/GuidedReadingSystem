import { NextRequest, NextResponse } from 'next/server'

const BACKEND_URL = 'http://localhost:3030'

export async function GET(request: NextRequest) {
  try {
    const searchParams = request.nextUrl.searchParams
    const chapterId = searchParams.get('chapter_id')
    const questionType = searchParams.get('question_type')

    // 构建后端URL
    const backendUrl = new URL(`${BACKEND_URL}/api/questions/`)
    if (chapterId) {
      backendUrl.searchParams.append('chapter_id', chapterId)
    }
    if (questionType) {
      backendUrl.searchParams.append('question_type', questionType)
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
    console.error('Error fetching questions:', error)
    return NextResponse.json(
      { error: 'Failed to fetch questions' },
      { status: 500 }
    )
  }
}
