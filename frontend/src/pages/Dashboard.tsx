import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { workflowAPI } from '../services/api'
import { useAuthStore } from '../stores/authStore'

interface Workflow {
  id: string
  name: string
  description?: string
  updated_at: string
}

export default function Dashboard() {
  const [workflows, setWorkflows] = useState<Workflow[]>([])
  const [loading, setLoading] = useState(true)
  const navigate = useNavigate()
  const { user, logout } = useAuthStore()

  useEffect(() => {
    loadWorkflows()
  }, [])

  const loadWorkflows = async () => {
    try {
      const { data } = await workflowAPI.list()
      setWorkflows(data)
    } catch (err) {
      console.error('Failed to load workflows', err)
    } finally {
      setLoading(false)
    }
  }

  const handleDelete = async (id: string) => {
    if (!confirm('确定要删除这个工作流吗？')) return
    
    try {
      await workflowAPI.delete(id)
      setWorkflows(workflows.filter(w => w.id !== id))
    } catch (err) {
      alert('删除失败')
    }
  }

  const handleNL2Workflow = async () => {
    const prompt = promptai('用自然语言描述你想要的工作流：')
    if (!prompt) return
    
    try {
      const { data } = await workflowAPI.nl2workflow(prompt)
      navigate(`/editor/${data.workflow_id}`)
    } catch (err) {
      alert('创建失败')
    }
  }

  return (
    <div className="min-h-screen bg-gray-100">
      {/* Header */}
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 py-4 flex justify-between items-center">
          <h1 className="text-2xl font-bold text-gray-800">AgentFlow</h1>
          <div className="flex items-center gap-4">
            <span className="text-gray-600">{user?.username}</span>
            <button
              onClick={logout}
              className="text-gray-600 hover:text-gray-800"
            >
              退出
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-8">
        {/* Actions */}
        <div className="flex gap-4 mb-8">
          <Link
            to="/editor"
            className="bg-blue-500 text-white px-6 py-3 rounded-lg hover:bg-blue-600 transition flex items-center gap-2"
          >
            <span>+</span> 新建工作流
          </Link>
          <button
            onClick={handleNL2Workflow}
            className="bg-purple-500 text-white px-6 py-3 rounded-lg hover:bg-purple-600 transition flex items-center gap-2"
          >
            <span>✨</span> AI创建
          </button>
        </div>

        {/* Workflow List */}
        {loading ? (
          <div className="text-center py-12 text-gray-500">加载中...</div>
        ) : workflows.length === 0 ? (
          <div className="text-center py-12 text-gray-500">
            暂无工作流，点击上方按钮创建
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {workflows.map((workflow) => (
              <div
                key={workflow.id}
                className="bg-white rounded-lg shadow p-6 hover:shadow-lg transition"
              >
                <h3 className="text-lg font-semibold mb-2">{workflow.name}</h3>
                <p className="text-gray-500 text-sm mb-4">
                  {workflow.description || '暂无描述'}
                </p>
                <div className="flex justify-between items-center">
                  <span className="text-gray-400 text-xs">
                    更新于 {new Date(workflow.updated_at).toLocaleDateString()}
                  </span>
                  <div className="flex gap-2">
                    <button
                      onClick={() => navigate(`/editor/${workflow.id}`)}
                      className="text-blue-500 hover:text-blue-700"
                    >
                      编辑
                    </button>
                    <button
                      onClick={() => handleDelete(workflow.id)}
                      className="text-red-500 hover:text-red-700"
                    >
                      删除
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </main>
    </div>
  )
}
