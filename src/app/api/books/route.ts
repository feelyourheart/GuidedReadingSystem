
import { NextResponse } from 'next/server'

const BACKEND_URL = 'http://localhost:3030'

export async function GET(request: Request) {
  try {
    const { searchParams } = new URL(request.url)
    const xTransformPort = searchParams.get('XTransformPort')

    // 转发请求到后端服务
    const response = await fetch(`${BACKEND_URL}/api/books`, {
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
    console.error('Error fetching books:', error)
    return NextResponse.json(
      { error: 'Failed to fetch books' },
      { status: 500 }
    )
  }
}

export async function POST(request: Request) {
  try {
    const formData = await request.formData()
    const file = formData.get('file') as File
    const title = formData.get('title') as string
    const author = formData.get('author') as string

    if (!file) {
      return NextResponse.json(
        { error: 'No file provided' },
        { status: 400 }
      )
    }

    // 创建新的 FormData 转发到后端
    const backendFormData = new FormData()
    backendFormData.append('file', file)
    // 始终发送title参数，使用文件名作为默认值
    backendFormData.append('title', title || file.name.replace('.pdf', ''))
    if (author) {
      backendFormData.append('author', author)
    }

    // 转发请求到后端服务
    const response = await fetch(`${BACKEND_URL}/api/books/upload`, {
      method: 'POST',
      body: backendFormData,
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
    console.error('Error uploading book:', error)
    return NextResponse.json(
      { error: 'Failed to upload book' },
      { status: 500 }
    )
  }
}
