'use client'

import { useState, useEffect } from 'react'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Upload, BookOpen, FileText, Trash2, ChevronRight, Loader2 } from 'lucide-react'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle, DialogTrigger } from '@/components/ui/dialog'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { toast } from 'sonner'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"

interface Book {
  id: string
  title: string
  author: string | null
  file_name: string
  total_pages: number
  uploaded_at: string
  chapters?: Chapter[]
}

interface Chapter {
  id: string
  title: string
  chapter_num: number
  start_page: number
  end_page: number
  content?: string
  summary?: string | null
  book_id: string
}

export default function Home() {
  const [books, setBooks] = useState<Book[]>([])
  const [loading, setLoading] = useState(true)
  const [uploading, setUploading] = useState(false)
  const [uploadProgress, setUploadProgress] = useState(0)
  const [uploadDialogOpen, setUploadDialogOpen] = useState(false)
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [bookTitle, setBookTitle] = useState('')
  const [bookAuthor, setBookAuthor] = useState('')

  // 加载书籍列表
  const loadBooks = async () => {
    try {
      setLoading(true)
      const response = await fetch('/api/books/?XTransformPort=3030')
      if (!response.ok) throw new Error('Failed to fetch books')
      const data = await response.json()
      setBooks(data)
    } catch (error) {
      console.error('Error loading books:', error)
      toast.error('加载书籍列表失败')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadBooks()
  }, [])

  // 处理文件选择
  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) {
      if (!file.name.endsWith('.pdf')) {
        toast.error('只支持PDF文件')
        return
      }
      setSelectedFile(file)
      // 使用文件名作为默认标题
      setBookTitle(file.name.replace('.pdf', ''))
    }
  }

  // 上传书籍
  const handleUpload = async () => {
    if (!selectedFile) {
      toast.error('请选择PDF文件')
      return
    }

    try {
      setUploading(true)
      setUploadProgress(0)

      const formData = new FormData()
      formData.append('file', selectedFile)
      // 始终发送title参数，使用文件名作为默认值
      formData.append('title', bookTitle || selectedFile.name.replace('.pdf', ''))
      if (bookAuthor) {
        formData.append('author', bookAuthor)
      }

      const response = await fetch('/api/books?XTransformPort=3030', {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        let errorMessage = '上传失败'
        try {
          const error = await response.json()
          errorMessage = error.detail || error.message || errorMessage
        } catch (e) {
          const errorText = await response.text()
          errorMessage = errorText || errorMessage
        }
        throw new Error(errorMessage)
      }

      const result = await response.json()
      toast.success(`书籍上传成功！共检测到${result.total_pages}页，${result.message}`)
      
      // 重置表单
      setSelectedFile(null)
      setBookTitle('')
      setBookAuthor('')
      setUploadDialogOpen(false)
      setUploadProgress(100)

      // 重新加载书籍列表
      await loadBooks()
    } catch (error: any) {
      console.error('Upload error:', error)
      toast.error(error.message || '上传失败，请重试')
    } finally {
      setUploading(false)
      setUploadProgress(0)
    }
  }

  // 删除书籍
  const handleDelete = async (bookId: string, bookTitle: string) => {
    if (!confirm(`确定要删除《${bookTitle}》吗？`)) return

    try {
      const response = await fetch(`/api/books/${bookId}/?XTransformPort=3030`, {
        method: 'DELETE',
      })

      if (!response.ok) throw new Error('删除失败')

      toast.success('书籍删除成功')
      await loadBooks()
    } catch (error) {
      console.error('Delete error:', error)
      toast.error('删除失败，请重试')
    }
  }

  // 跳转到阅读界面
  const handleRead = (bookId: string) => {
    window.location.href = `/read/${bookId}`
  }

  return (
    <div className="min-h-screen flex flex-col">
      {/* Header */}
      <header className="border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <BookOpen className="h-8 w-8 text-primary" />
              <div>
                <h1 className="text-2xl font-bold">引导式阅读</h1>
                <p className="text-sm text-muted-foreground">AI阅读教练</p>
              </div>
            </div>

            <Dialog open={uploadDialogOpen} onOpenChange={setUploadDialogOpen}>
              <DialogTrigger asChild>
                <Button size="lg" className="gap-2">
                  <Upload className="h-5 w-5" />
                  上传书籍
                </Button>
              </DialogTrigger>
              <DialogContent>
                <DialogHeader>
                  <DialogTitle>上传PDF书籍</DialogTitle>
                  <DialogDescription>
                    上传PDF文件，系统将自动解析章节结构
                  </DialogDescription>
                </DialogHeader>
                <div className="space-y-4 py-4">
                  <div className="space-y-2">
                    <Label htmlFor="file">PDF文件</Label>
                    <Input
                      id="file"
                      type="file"
                      accept=".pdf"
                      onChange={handleFileSelect}
                      disabled={uploading}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="title">书名</Label>
                    <Input
                      id="title"
                      placeholder="书籍标题"
                      value={bookTitle}
                      onChange={(e) => setBookTitle(e.target.value)}
                      disabled={uploading}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="author">作者（可选）</Label>
                    <Input
                      id="author"
                      placeholder="作者姓名"
                      value={bookAuthor}
                      onChange={(e) => setBookAuthor(e.target.value)}
                      disabled={uploading}
                    />
                  </div>
                  {uploading && (
                    <div className="space-y-2">
                      <div className="flex justify-between text-sm">
                        <span>上传中...</span>
                        <span>{uploadProgress}%</span>
                      </div>
                      <div className="h-2 bg-secondary rounded-full overflow-hidden">
                        <div 
                          className="h-full bg-primary transition-all duration-300"
                          style={{ width: `${uploadProgress}%` }}
                        />
                      </div>
                    </div>
                  )}
                </div>
                <DialogFooter>
                  <Button variant="outline" onClick={() => setUploadDialogOpen(false)} disabled={uploading}>
                    取消
                  </Button>
                  <Button onClick={handleUpload} disabled={!selectedFile || uploading}>
                    {uploading ? (
                      <>
                        <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                        上传中...
                      </>
                    ) : (
                      '开始上传'
                    )}
                  </Button>
                </DialogFooter>
              </DialogContent>
            </Dialog>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 container mx-auto px-4 py-8">
        <div className="space-y-6">
          {/* Welcome Section */}
          <Card>
            <CardHeader>
              <CardTitle>欢迎来到引导式阅读</CardTitle>
              <CardDescription>
                上传PDF书籍，AI将自动为您生成引导性问题，帮助您更高效地阅读和理解
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="flex items-start gap-3">
                  <div className="p-2 bg-primary/10 rounded-lg">
                    <BookOpen className="h-5 w-5 text-primary" />
                  </div>
                  <div>
                    <h3 className="font-semibold">智能问题生成</h3>
                    <p className="text-sm text-muted-foreground">AI自动生成事实性、理解性和思辨性问题</p>
                  </div>
                </div>
                <div className="flex items-start gap-3">
                  <div className="p-2 bg-primary/10 rounded-lg">
                    <FileText className="h-5 w-5 text-primary" />
                  </div>
                  <div>
                    <h3 className="font-semibold">知识卡片</h3>
                    <p className="text-sm text-muted-foreground">点击关键词即可查看详细解释</p>
                  </div>
                </div>
                <div className="flex items-start gap-3">
                  <div className="p-2 bg-primary/10 rounded-lg">
                    <Upload className="h-5 w-5 text-primary" />
                  </div>
                  <div>
                    <h3 className="font-semibold">成效检验</h3>
                    <p className="text-sm text-muted-foreground">完成阅读后进行测验，检验学习成果</p>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Books List */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <BookOpen className="h-5 w-5" />
                我的书架
              </CardTitle>
              <CardDescription>
                {loading ? '加载中...' : `共 ${books.length} 本书`}
              </CardDescription>
            </CardHeader>
            <CardContent>
              {loading ? (
                <div className="flex items-center justify-center py-12">
                  <Loader2 className="h-8 w-8 animate-spin text-muted-foreground" />
                </div>
              ) : books.length === 0 ? (
                <div className="text-center py-12">
                  <FileText className="h-12 w-12 mx-auto text-muted-foreground mb-4" />
                  <p className="text-muted-foreground mb-4">还没有书籍，上传一本开始阅读吧</p>
                  <Button onClick={() => setUploadDialogOpen(true)}>
                    <Upload className="mr-2 h-4 w-4" />
                    上传第一本书
                  </Button>
                </div>
              ) : (
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>书名</TableHead>
                      <TableHead>作者</TableHead>
                      <TableHead>页数</TableHead>
                      <TableHead>章节</TableHead>
                      <TableHead>上传时间</TableHead>
                      <TableHead className="text-right">操作</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {books.map((book) => (
                      <TableRow key={book.id}>
                        <TableCell className="font-medium">{book.title}</TableCell>
                        <TableCell>{book.author || '-'}</TableCell>
                        <TableCell>{book.total_pages}页</TableCell>
                        <TableCell>
                          <Badge variant="secondary">
                            {book.chapters?.length || 0}个章节
                          </Badge>
                        </TableCell>
                        <TableCell>
                          {new Date(book.uploaded_at).toLocaleDateString('zh-CN')}
                        </TableCell>
                        <TableCell className="text-right">
                          <div className="flex justify-end gap-2">
                            <Button
                              variant="outline"
                              size="sm"
                              onClick={() => handleRead(book.id)}
                            >
                              阅读
                              <ChevronRight className="ml-1 h-4 w-4" />
                            </Button>
                            <Button
                              variant="ghost"
                              size="sm"
                              onClick={() => handleDelete(book.id, book.title)}
                            >
                              <Trash2 className="h-4 w-4" />
                            </Button>
                          </div>
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              )}
            </CardContent>
          </Card>
        </div>
      </main>

      {/* Footer */}
      <footer className="border-t py-6 mt-auto">
        <div className="container mx-auto px-4 text-center text-sm text-muted-foreground">
          <p>© 引导式阅读 - AI阅读教练</p>
        </div>
      </footer>
    </div>
  )
}
