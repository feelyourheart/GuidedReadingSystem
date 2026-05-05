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

interface AnswerResult {
  success: boolean
  is_correct: boolean
  correct_answer: string
  explanation: string | null
  feedback: string | null
  score: number
}

interface ChapterAssessment {
  chapter_id: string
  total_questions: number
  answered_questions: number
  correct_count: number
  average_score: number
  type_breakdown: Record<string, any>
  weak_points: string[]
  suggestions: string[]
}

interface Interaction {
  id: string
  user_id: string
  book_id: string
  chapter_id: string
  interaction_type: string
  content: string
  position: number | null
  created_at: string
  updated_at: string
}

interface ChapterReport {
  chapter_id: string
  chapter_title: string
  time_spent: number
  questions_answered: number
  correct_rate: number
  interactions_count: number
  knowledge_points: string[]
  weak_points: string[]
}

interface BookReport {
  book_id: string
  book_title: string
  total_time_spent: number
  total_chapters: number
  completed_chapters: number
  overall_progress: number
  overall_score: number
  chapter_reports: ChapterReport[]
  strengths: string[]
  improvements: string[]
  recommendations: string[]
}

export default function ReadBookPage() {
  const userId = 'user_' + Math.random().toString(36).substr(2, 9) // 生成临时用户ID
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
  const [answers, setAnswers] = useState<Record<string, string>>({})
  const [answerResults, setAnswerResults] = useState<Record<string, AnswerResult>>({})
  const [assessment, setAssessment] = useState<ChapterAssessment | null>(null)
  const [submittingAnswer, setSubmittingAnswer] = useState<string | null>(null)
  const [interactions, setInteractions] = useState<Interaction[]>([])
  const [bookReport, setBookReport] = useState<BookReport | null>(null)
  const [showReport, setShowReport] = useState(false)
  const [generatingReport, setGeneratingReport] = useState(false)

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
      const response = await fetch(`/api/questions/?chapter_id=${chapterId}&XTransformPort=3030`)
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

      if (!response.ok) {
        const error = await response.json()
        throw new Error(error.error || error.detail || 'Failed to generate questions')
      }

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

  // 提交答案
  const handleSubmitAnswer = async (questionId: string) => {
    const answer = answers[questionId]
    if (!answer || !selectedChapter) return

    try {
      setSubmittingAnswer(questionId)
      const response = await fetch('/api/assessment/submit', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          question_id: questionId,
          user_id: userId,
          answer: answer
        })
      })

      if (!response.ok) throw new Error('Failed to submit answer')

      const result: AnswerResult = await response.json()
      setAnswerResults(prev => ({ ...prev, [questionId]: result }))

      if (result.is_correct) {
        toast.success('回答正确！')
      } else {
        toast.error('回答错误，请查看解析')
      }

      // 重新加载成效检验数据
      await loadAssessment(selectedChapter.id)
    } catch (error: any) {
      console.error('Error submitting answer:', error)
      toast.error(error.message || '提交答案失败')
    } finally {
      setSubmittingAnswer(null)
    }
  }

  // 加载成效检验数据
  const loadAssessment = async (chapterId: string) => {
    try {
      const response = await fetch(`/api/assessment/chapter/${chapterId}?user_id=${userId}`)
      if (response.ok) {
        const data: ChapterAssessment = await response.json()
        setAssessment(data)
      }
    } catch (error) {
      console.error('Error loading assessment:', error)
    }
  }

  // 创建交互记录
  const createInteraction = async (type: string, content: string, position?: number) => {
    if (!selectedChapter) return

    try {
      const response = await fetch('/api/interactions', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          user_id: userId,
          book_id: bookId,
          chapter_id: selectedChapter.id,
          interaction_type: type,
          content,
          position
        })
      })

      if (response.ok) {
        const data: Interaction = await response.json()
        setInteractions(prev => [data, ...prev])
      }
    } catch (error) {
      console.error('Error creating interaction:', error)
    }
  }

  // 加载交互记录
  const loadInteractions = async (chapterId: string) => {
    try {
      const response = await fetch(`/api/interactions?user_id=${userId}&chapter_id=${chapterId}`)
      if (response.ok) {
        const data: Interaction[] = await response.json()
        setInteractions(data)
      }
    } catch (error) {
      console.error('Error loading interactions:', error)
    }
  }

  // 生成学习报告
  const handleGenerateReport = async () => {
    if (!book) return

    try {
      setGeneratingReport(true)
      const response = await fetch('/api/reports/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          book_id: bookId,
          user_id: userId,
          include_chapters: true,
          include_interactions: true
        })
      })

      if (!response.ok) throw new Error('Failed to generate report')

      const result = await response.json()
      if (result.success && result.report) {
        setBookReport(result.report)
        setShowReport(true)
        toast.success('学习报告生成成功')
      }
    } catch (error: any) {
      console.error('Error generating report:', error)
      toast.error(error.message || '生成学习报告失败')
    } finally {
      setGeneratingReport(false)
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
                          setInteractions([])
                          setAssessment(null)
                          loadQuestions(chapter.id)
                          loadKnowledgeCards(chapter.id)
                          loadInteractions(chapter.id)
                          loadAssessment(chapter.id)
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
                  <TabsList className="grid w-full grid-cols-3">
                    <TabsTrigger value="questions" className="gap-2">
                      <MessageCircle className="h-4 w-4" />
                      引导问题
                    </TabsTrigger>
                    <TabsTrigger value="knowledge" className="gap-2">
                      <Lightbulb className="h-4 w-4" />
                      知识卡片
                    </TabsTrigger>
                    <TabsTrigger value="report" className="gap-2">
                      <BookOpen className="h-4 w-4" />
                      学习报告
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
                          const result = answerResults[question.id]
                          return (
                            <Card key={question.id} className={result?.is_correct ? 'border-green-500' : result?.is_correct === false ? 'border-red-500' : ''}>
                              <CardContent className="pt-6">
                                <div className="flex items-start gap-3">
                                  <Badge variant={badge.variant}>
                                    {badge.label}
                                  </Badge>
                                  <div className="flex-1">
                                    <p className="font-medium mb-2">{question.question}</p>

                                    {/* 答案输入框 */}
                                    {!result && (
                                      <div className="space-y-2">
                                        <textarea
                                          className="w-full min-h-[80px] px-3 py-2 text-sm border rounded-md focus:outline-none focus:ring-2 focus:ring-primary"
                                          placeholder="请输入你的答案..."
                                          value={answers[question.id] || ''}
                                          onChange={(e) => setAnswers(prev => ({ ...prev, [question.id]: e.target.value }))}
                                        />
                                        <Button
                                          size="sm"
                                          onClick={() => handleSubmitAnswer(question.id)}
                                          disabled={submittingAnswer === question.id || !answers[question.id]?.trim()}
                                        >
                                          {submittingAnswer === question.id ? (
                                            <>
                                              <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                                              提交中...
                                            </>
                                          ) : (
                                            '提交答案'
                                          )}
                                        </Button>
                                      </div>
                                    )}

                                    {/* 答案结果 */}
                                    {result && (
                                      <div className="mt-3 space-y-2">
                                        <div className={`p-3 rounded-md ${result.is_correct ? 'bg-green-50 border border-green-200' : 'bg-red-50 border border-red-200'}`}>
                                          <div className="flex items-center gap-2 mb-1">
                                            <span className="font-medium">
                                              {result.is_correct ? '✓ 回答正确' : '✗ 回答错误'}
                                            </span>
                                            <Badge variant={result.is_correct ? 'default' : 'destructive'}>
                                              得分: {Math.round(result.score * 100)}%
                                            </Badge>
                                          </div>
                                          {result.feedback && (
                                            <p className="text-sm text-muted-foreground">{result.feedback}</p>
                                          )}
                                        </div>

                                        <details className="text-sm text-muted-foreground">
                                          <summary className="cursor-pointer hover:text-foreground">
                                            查看答案和解析
                                          </summary>
                                          <div className="mt-2 space-y-2">
                                            <div>
                                              <span className="font-medium">正确答案：</span>
                                              <p>{result.correct_answer}</p>
                                            </div>
                                            {result.explanation && (
                                              <div>
                                                <span className="font-medium">解析：</span>
                                                <p>{result.explanation}</p>
                                              </div>
                                            )}
                                          </div>
                                        </details>
                                      </div>
                                    )}
                                  </div>
                                </div>
                              </CardContent>
                            </Card>
                          )
                        })}
                      </div>
                    )}

                    {/* 成效检验结果 */}
                    {assessment && assessment.answered_questions > 0 && (
                      <Card className="mt-4">
                        <CardHeader>
                          <CardTitle className="text-lg">学习成效检验</CardTitle>
                        </CardHeader>
                        <CardContent className="space-y-3">
                          <div className="grid grid-cols-2 gap-4">
                            <div>
                              <p className="text-sm text-muted-foreground">已答题数</p>
                              <p className="text-2xl font-bold">{assessment.answered_questions}/{assessment.total_questions}</p>
                            </div>
                            <div>
                              <p className="text-sm text-muted-foreground">正确率</p>
                              <p className="text-2xl font-bold">{Math.round(assessment.average_score * 100)}%</p>
                            </div>
                          </div>

                          {assessment.suggestions.length > 0 && (
                            <div>
                              <p className="font-medium mb-2">学习建议</p>
                              <ul className="space-y-1">
                                {assessment.suggestions.map((suggestion, index) => (
                                  <li key={index} className="text-sm text-muted-foreground">
                                    • {suggestion}
                                  </li>
                                ))}
                              </ul>
                            </div>
                          )}

                          {assessment.weak_points.length > 0 && (
                            <div>
                              <p className="font-medium mb-2">需要加强的方面</p>
                              <div className="flex flex-wrap gap-2">
                                {assessment.weak_points.map((point, index) => (
                                  <Badge key={index} variant="secondary">
                                    {point}
                                  </Badge>
                                ))}
                              </div>
                            </div>
                          )}
                        </CardContent>
                      </Card>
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

                  {/* Report Tab */}
                  <TabsContent value="report" className="space-y-4">
                    <div className="flex items-center justify-between">
                      <p className="text-sm text-muted-foreground">
                        查看您的学习进度和成效
                      </p>
                      <Button
                        size="sm"
                        onClick={handleGenerateReport}
                        disabled={generatingReport}
                      >
                        {generatingReport ? (
                          <>
                            <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                            生成中...
                          </>
                        ) : (
                          <>
                            <RefreshCw className="mr-2 h-4 w-4" />
                            生成学习报告
                          </>
                        )}
                      </Button>
                    </div>

                    {!bookReport ? (
                      <Card>
                        <CardContent className="py-8 text-center text-muted-foreground">
                          <BookOpen className="h-12 w-12 mx-auto mb-4 opacity-50" />
                          <p>还没有生成学习报告</p>
                          <p className="text-sm mt-1">点击上方按钮生成学习报告</p>
                        </CardContent>
                      </Card>
                    ) : (
                      <div className="space-y-4">
                        {/* 整体统计 */}
                        <Card>
                          <CardHeader>
                            <CardTitle className="text-lg">整体学习情况</CardTitle>
                          </CardHeader>
                          <CardContent>
                            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                              <div>
                                <p className="text-sm text-muted-foreground">学习进度</p>
                                <p className="text-2xl font-bold">{Math.round(bookReport.overall_progress * 100)}%</p>
                              </div>
                              <div>
                                <p className="text-sm text-muted-foreground">整体得分</p>
                                <p className="text-2xl font-bold">{Math.round(bookReport.overall_score * 100)}%</p>
                              </div>
                              <div>
                                <p className="text-sm text-muted-foreground">已完成章节</p>
                                <p className="text-2xl font-bold">{bookReport.completed_chapters}/{bookReport.total_chapters}</p>
                              </div>
                              <div>
                                <p className="text-sm text-muted-foreground">学习时长</p>
                                <p className="text-2xl font-bold">{Math.round(bookReport.total_time_spent / 60)}h</p>
                              </div>
                            </div>
                          </CardContent>
                        </Card>

                        {/* 优势和改进建议 */}
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                          <Card>
                            <CardHeader>
                              <CardTitle className="text-lg">优势</CardTitle>
                            </CardHeader>
                            <CardContent>
                              <ul className="space-y-2">
                                {bookReport.strengths.map((strength, index) => (
                                  <li key={index} className="flex items-start gap-2">
                                    <span className="text-green-500">✓</span>
                                    <span className="text-sm">{strength}</span>
                                  </li>
                                ))}
                              </ul>
                            </CardContent>
                          </Card>

                          <Card>
                            <CardHeader>
                              <CardTitle className="text-lg">需要改进</CardTitle>
                            </CardHeader>
                            <CardContent>
                              <ul className="space-y-2">
                                {bookReport.improvements.map((improvement, index) => (
                                  <li key={index} className="flex items-start gap-2">
                                    <span className="text-orange-500">!</span>
                                    <span className="text-sm">{improvement}</span>
                                  </li>
                                ))}
                              </ul>
                            </CardContent>
                          </Card>
                        </div>

                        {/* 学习建议 */}
                        <Card>
                          <CardHeader>
                            <CardTitle className="text-lg">学习建议</CardTitle>
                          </CardHeader>
                          <CardContent>
                            <ul className="space-y-2">
                              {bookReport.recommendations.map((recommendation, index) => (
                                <li key={index} className="flex items-start gap-2">
                                  <span className="text-blue-500">→</span>
                                  <span className="text-sm">{recommendation}</span>
                                </li>
                              ))}
                            </ul>
                          </CardContent>
                        </Card>

                        {/* 章节详情 */}
                        {bookReport.chapter_reports.length > 0 && (
                          <Card>
                            <CardHeader>
                              <CardTitle className="text-lg">章节详情</CardTitle>
                            </CardHeader>
                            <CardContent>
                              <div className="space-y-4">
                                {bookReport.chapter_reports.map((chapter, index) => (
                                  <div key={index} className="border-b pb-4 last:border-0 last:pb-0">
                                    <div className="flex items-center justify-between mb-2">
                                      <p className="font-medium">{chapter.chapter_title}</p>
                                      <Badge variant={chapter.correct_rate >= 0.8 ? 'default' : chapter.correct_rate >= 0.6 ? 'secondary' : 'destructive'}>
                                        正确率: {Math.round(chapter.correct_rate * 100)}%
                                      </Badge>
                                    </div>
                                    <div className="grid grid-cols-3 gap-4 text-sm">
                                      <div>
                                        <p className="text-muted-foreground">答题数</p>
                                        <p className="font-medium">{chapter.questions_answered}</p>
                                      </div>
                                      <div>
                                        <p className="text-muted-foreground">交互次数</p>
                                        <p className="font-medium">{chapter.interactions_count}</p>
                                      </div>
                                      <div>
                                        <p className="text-muted-foreground">学习时长</p>
                                        <p className="font-medium">{Math.round(chapter.time_spent / 60)}min</p>
                                      </div>
                                    </div>
                                    {chapter.knowledge_points.length > 0 && (
                                      <div className="mt-2">
                                        <p className="text-sm text-muted-foreground mb-1">掌握的知识点</p>
                                        <div className="flex flex-wrap gap-1">
                                          {chapter.knowledge_points.map((point, idx) => (
                                            <Badge key={idx} variant="outline" className="text-xs">
                                              {point}
                                            </Badge>
                                          ))}
                                        </div>
                                      </div>
                                    )}
                                  </div>
                                ))}
                              </div>
                            </CardContent>
                          </Card>
                        )}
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
