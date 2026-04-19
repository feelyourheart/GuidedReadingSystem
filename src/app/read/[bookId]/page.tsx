'use client'

import { useState, useEffect } from 'react'
import { useParams, useRouter } from 'next/navigation'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { ScrollArea } from '@/components/ui/scroll-area'
import { 
  BookOpen, 
  FileText, 
  ArrowLeft, 
  Loader2, 
  MessageCircle, 
  Lightbulb,
  Play,
  RefreshCw
} from 'lucide-react'
import { toast } from 'sonner'
import {
  Accordion,
  AccordionContent,
  AccordionItem,
  AccordionTrigger,
} from "@/components/ui/accordion"

interface Book {
  id: string
  title: string
  author: string | null
  total_pages: number
  uploaded_at: string
}

interface Chapter {
  id: string
  title: string
  chapter_num: number
  start_page: number
  end_page: number
  content: string
}

interface Question {
  id: string
  type: string
  difficulty: number
  question: string
  correct_answer: string
  explanation: string
}

interface KnowledgeCard {
  id: string
  keyword: string
  title: string
  content: string
  type: string
}

export default function ReadBookPage() {
  const params = useParams()
  const router = useRouter()
  const bookId = params.bookId as string

  const [book, setBook] = useState<Book | null>(null)
  const [chapters, setChapters] = useState<Chapter[]>([])
  const [questions, setQuestions] = useState<Question[]>([])
  const [knowledgeCards, setKnowledgeCards] = useState<KnowledgeCard[]>([])
  const [selectedChapter, setSelectedChapter] = useState<Chapter | null>(null)
  const [loading, setLoading] = useState(true)
  const [generatingQuestions, setGeneratingQuestions] = useState(false)
  const [generatingCards, setGeneratingCards] = useState(false)

  // 加载书籍和章节信息
  useEffect(() => {
    loadBookData()
  }, [bookId])

  const loadBookData = async () => {
    try {
      setLoading(true)

      // 加载书籍详情
      const bookResponse = await fetch(`/api/books/${bookId}/?XTransformPort=3030`)
      if (!bookResponse.ok) throw new Error('Failed to fetch book')
      const bookData = await bookResponse.json()
      setBook(bookData)
      setChapters(bookData.chapters || [])

    } catch (error) {
      console.error('Error loading book data:', error)
      toast.error('加载书籍信息失败')
      router.push('/')
    } finally {
      setLoading(false)
    }
  }

  const loadQuestions = async (chapterId: string) => {
    try {
      const response = await fetch(`/api/questions/chapter/${chapterId}/?XTransformPort=3030`)
      if (response.ok) {
        const data = await response.json()
        setQuestions(data)
      }
    } catch (error) {
      console.error('Error loading questions:', error)
    }
  }

  const loadKnowledgeCards = async (chapterId: string) => {
    try {
      const response = await fetch(`/api/knowledge/chapter/${chapterId}/?XTransformPort=3030`)
      if (response.ok) {
        const data = await response.json()
        setKnowledgeCards(data)
      }
    } catch (error) {
      console.error('Error loading knowledge cards:', error)
    }
  }

  // 生成问题
  const handleGenerateQuestions = async () => {
    if (!selectedChapter) return

    try {
      setGeneratingQuestions(true)
      const response = await fetch('/api/questions/generate?XTransformPort=3030', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          chapter_id: selectedChapter.id,
          types: ['factual', 'comprehension', 'critical'],
          count_per_type: 2,
          difficulty: 3
        })
      })

      if (!response.ok) throw new Error('Failed to generate questions')

      const result = await response.json()
      toast.success(result.message || '问题生成成功')
      await loadQuestions(selectedChapter.id)
    } catch (error: any) {
      console.error('Error generating questions:', error)
      toast.error(error.message || '问题生成失败')
    } finally {
      setGeneratingQuestions(false)
    }
  }

  // 生成知识卡片
  const handleGenerateCards = async () => {
    if (!selectedChapter) return

    try {
      setGeneratingCards(true)
      const response = await fetch('/api/knowledge/generate?XTransformPort=3030', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          chapter_id: selectedChapter.id,
          user_level: 3,
          card_type: 'definition'
        })
      })

      if (!response.ok) throw new Error('Failed to generate knowledge cards')

      const result = await response.json()
      toast.success(result.message || '知识卡片生成成功')
      await loadKnowledgeCards(selectedChapter.id)
    } catch (error: any) {
      console.error('Error generating cards:', error)
      toast.error(error.message || '知识卡片生成失败')
    } finally {
      setGeneratingCards(false)
    }
  }

  // 获取问题类型标签
  const getQuestionTypeBadge = (type: string) => {
    const types: Record<string, { label: string; variant: "default" | "secondary" | "destructive" | "outline" }> = {
      factual: { label: '事实性', variant: 'default' as const },
      comprehension: { label: '理解性', variant: 'secondary' as const },
      critical: { label: '思辨性', variant: 'destructive' as const }
    }
    return types[type] || { label: type, variant: 'default' as const }
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <Loader2 className="h-8 w-8 animate-spin text-muted-foreground" />
      </div>
    )
  }

  if (!book) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <p>书籍不存在</p>
      </div>
    )
  }

  return (
    <div className="min-h-screen flex flex-col">
      {/* Header */}
      <header className="border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center gap-4">
            <Button variant="ghost" size="icon" onClick={() => router.push('/')}>
              <ArrowLeft className="h-5 w-5" />
            </Button>
            <div className="flex-1">
              <h1 className="text-xl font-bold">{book.title}</h1>
              <p className="text-sm text-muted-foreground">
                {book.author && `${book.author} · `}{book.total_pages}页
              </p>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 container mx-auto px-4 py-6">
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          {/* Left Sidebar - Chapters */}
          <div className="lg:col-span-1">
            <Card>
              <CardHeader>
                <CardTitle className="text-lg">章节目录</CardTitle>
              </CardHeader>
              <CardContent>
                <ScrollArea className="h-[calc(100vh-300px)]">
                  <div className="space-y-1">
                    {chapters.map((chapter) => (
                      <button
                        key={chapter.id}
                        onClick={() => {
                          setSelectedChapter(chapter)
                          setQuestions([])
                          setKnowledgeCards([])
                          loadQuestions(chapter.id)
                          loadKnowledgeCards(chapter.id)
                        }}
                        className={`w-full text-left p-3 rounded-lg transition-colors ${
                          selectedChapter?.id === chapter.id
                            ? 'bg-primary text-primary-foreground'
                            : 'hover:bg-accent'
                        }`}
                      >
                        <div className="flex items-start gap-2">
                          <span className="text-xs opacity-70 mt-0.5">
                            {chapter.chapter_num}
                          </span>
                          <span className="flex-1 text-sm font-medium">
                            {chapter.title}
                          </span>
                        </div>
                        <div className="text-xs opacity-70 mt-1">
                          第{chapter.start_page + 1}-{chapter.end_page + 1}页
                        </div>
                      </button>
                    ))}
                  </div>
                </ScrollArea>
              </CardContent>
            </Card>
          </div>

          {/* Right Content - Chapter Detail */}
          <div className="lg:col-span-3">
            {selectedChapter ? (
              <div className="space-y-6">
                {/* Chapter Header */}
                <Card>
                  <CardHeader>
                    <div className="flex items-start justify-between">
                      <div>
                        <CardTitle className="flex items-center gap-2">
                          <FileText className="h-5 w-5" />
                          {selectedChapter.title}
                        </CardTitle>
                        <CardDescription>
                          第 {selectedChapter.chapter_num} 章 · 
                          第 {selectedChapter.start_page + 1}-{selectedChapter.end_page + 1} 页
                        </CardDescription>
                      </div>
                    </div>
                  </CardHeader>
                  <CardContent>
                    <ScrollArea className="h-[300px]">
                      <div className="prose prose-sm max-w-none">
                        <p className="whitespace-pre-wrap">{selectedChapter.content}</p>
                      </div>
                    </ScrollArea>
                  </CardContent>
                </Card>

                {/* Tabs for Questions and Knowledge Cards */}
                <Tabs defaultValue="questions" className="w-full">
                  <TabsList className="grid w-full grid-cols-2">
                    <TabsTrigger value="questions" className="gap-2">
                      <MessageCircle className="h-4 w-4" />
                      引导问题
                    </TabsTrigger>
                    <TabsTrigger value="knowledge" className="gap-2">
                      <Lightbulb className="h-4 w-4" />
                      知识卡片
                    </TabsTrigger>
                  </TabsList>

                  {/* Questions Tab */}
                  <TabsContent value="questions" className="space-y-4">
                    <div className="flex items-center justify-between">
                      <p className="text-sm text-muted-foreground">
                        {questions.length} 个问题
                      </p>
                      <Button 
                        size="sm" 
                        onClick={handleGenerateQuestions}
                        disabled={generatingQuestions}
                      >
                        {generatingQuestions ? (
                          <>
                            <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                            生成中...
                          </>
                        ) : (
                          <>
                            <RefreshCw className="mr-2 h-4 w-4" />
                            生成问题
                          </>
                        )}
                      </Button>
                    </div>

                    {questions.length === 0 ? (
                      <Card>
                        <CardContent className="py-8 text-center text-muted-foreground">
                          <MessageCircle className="h-12 w-12 mx-auto mb-4 opacity-50" />
                          <p>还没有生成问题</p>
                          <p className="text-sm mt-1">点击上方按钮生成引导性问题</p>
                        </CardContent>
                      </Card>
                    ) : (
                      <div className="space-y-3">
                        {questions.map((question) => {
                          const badge = getQuestionTypeBadge(question.type)
                          return (
                            <Card key={question.id}>
                              <CardContent className="pt-6">
                                <div className="flex items-start gap-3">
                                  <Badge variant={badge.variant}>
                                    {badge.label}
                                  </Badge>
                                  <div className="flex-1">
                                    <p className="font-medium mb-2">{question.question}</p>
                                    <details className="text-sm text-muted-foreground">
                                      <summary className="cursor-pointer hover:text-foreground">
                                        查看答案和解析
                                      </summary>
                                      <div className="mt-2 space-y-2">
                                        <div>
                                          <span className="font-medium">答案：</span>
                                          <p>{question.correct_answer}</p>
                                        </div>
                                        {question.explanation && (
                                          <div>
                                            <span className="font-medium">解析：</span>
                                            <p>{question.explanation}</p>
                                          </div>
                                        )}
                                      </div>
                                    </details>
                                  </div>
                                </div>
                              </CardContent>
                            </Card>
                          )
                        })}
                      </div>
                    )}
                  </TabsContent>

                  {/* Knowledge Cards Tab */}
                  <TabsContent value="knowledge" className="space-y-4">
                    <div className="flex items-center justify-between">
                      <p className="text-sm text-muted-foreground">
                        {knowledgeCards.length} 个知识卡片
                      </p>
                      <Button 
                        size="sm" 
                        onClick={handleGenerateCards}
                        disabled={generatingCards}
                      >
                        {generatingCards ? (
                          <>
                            <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                            生成中...
                          </>
                        ) : (
                          <>
                            <RefreshCw className="mr-2 h-4 w-4" />
                            生成知识卡片
                          </>
                        )}
                      </Button>
                    </div>

                    {knowledgeCards.length === 0 ? (
                      <Card>
                        <CardContent className="py-8 text-center text-muted-foreground">
                          <Lightbulb className="h-12 w-12 mx-auto mb-4 opacity-50" />
                          <p>还没有生成知识卡片</p>
                          <p className="text-sm mt-1">点击上方按钮生成本章节的关键概念解释</p>
                        </CardContent>
                      </Card>
                    ) : (
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        {knowledgeCards.map((card) => (
                          <Card key={card.id}>
                            <CardHeader>
                              <CardTitle className="text-base flex items-center gap-2">
                                <Lightbulb className="h-4 w-4" />
                                {card.title}
                              </CardTitle>
                            </CardHeader>
                            <CardContent>
                              <ScrollArea className="h-[200px]">
                                <p className="text-sm text-muted-foreground whitespace-pre-wrap">
                                  {card.content}
                                </p>
                              </ScrollArea>
                            </CardContent>
                          </Card>
                        ))}
                      </div>
                    )}
                  </TabsContent>
                </Tabs>
              </div>
            ) : (
              <Card>
                <CardContent className="py-12 text-center text-muted-foreground">
                  <BookOpen className="h-12 w-12 mx-auto mb-4 opacity-50" />
                  <p>请从左侧选择一个章节开始阅读</p>
                </CardContent>
              </Card>
            )}
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="border-t py-4 mt-auto">
        <div className="container mx-auto px-4 text-center text-sm text-muted-foreground">
          {book.title} · 引导式阅读
        </div>
      </footer>
    </div>
  )
}
