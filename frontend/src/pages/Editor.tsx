import { useCallback, useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import {
  ReactFlow,
  Background,
  Controls,
  MiniMap,
  addEdge,
  useNodesState,
  useEdgesState,
  Connection,
  Node,
  Edge,
} from '@xyflow/react'
import '@xyflow/react/dist/style.css'

import { workflowAPI } from '../services/api'
import { useAuthStore } from '../stores/authStore'
import WorkflowSidebar from '../components/WorkflowSidebar'
import NodeConfigPanel from '../components/NodeConfigPanel'

// 初始节点
const initialNodes: Node[] = [
  {
    id: '1',
    type: 'trigger',
    position: { x: 100, y: 250 },
    data: { label: '开始', triggerType: 'manual' },
  },
  {
    id: '2',
    type: 'output',
    position: { x: 500, y: 250 },
    data: { label: '结束' },
  },
]

const initialEdges: Edge[] = [
  { id: 'e1-2', source: '1', target: '2', type: 'smoothstep' },
]

export default function Editor() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const [nodes, setNodes, onNodesChange] = useNodesState(initialNodes)
  const [edges, setEdges, onEdgesChange] = useEdgesState(initialEdges)
  const [workflowName, setWorkflowName] = useState('新工作流')
  const [workflowId, setWorkflowId] = useState<string | null>(id || null)
  const [selectedNode, setSelectedNode] = useState<Node | null>(null)
  const [saving, setSaving] = useState(false)
  const { token } = useAuthStore()

  useEffect(() => {
    if (id) {
      loadWorkflow(id)
    }
  }, [id])

  const loadWorkflow = async (workflowId: string) => {
    try {
      const { data } = await workflowAPI.get(workflowId)
      if (data.graph_data?.nodes) {
        setNodes(data.graph_data.nodes)
        setEdges(data.graph_data.edges || [])
      }
      setWorkflowName(data.name)
    } catch (err) {
      console.error('Failed to load workflow', err)
    }
  }

  const onConnect = useCallback(
    (params: Connection) => setEdges((eds) => addEdge(params, eds)),
    [setEdges]
  )

  const onNodeClick = useCallback((event: React.MouseEvent, node: Node) => {
    setSelectedNode(node)
  }, [])

  const onPaneClick = useCallback(() => {
    setSelectedNode(null)
  }, [])

  const handleSave = async () => {
    if (!workflowName.trim()) {
      alert('请输入工作流名称')
      return
    }

    setSaving(true)
    try {
      const graph_data = { nodes, edges }
      
      if (workflowId) {
        await workflowAPI.update(workflowId, { name: workflowName, graph_data })
      } else {
        const { data } = await workflowAPI.create({
          name: workflowName,
          graph_data
        })
        setWorkflowId(data.id)
        navigate(`/editor/${data.id}`, { replace: true })
      }
      alert('保存成功')
    } catch (err) {
      alert('保存失败')
    } finally {
      setSaving(false)
    }
  }

  const handleExecute = async () => {
    if (!workflowId) {
      alert('请先保存工作流')
      return
    }

    try {
      const { data } = await workflowAPI.execute(workflowId)
      if (data.status === 'success') {
        alert('执行成功！\n' + JSON.stringify(data.output_data, null, 2))
      } else {
        alert('执行失败: ' + data.error_message)
      }
    } catch (err) {
      alert('执行失败')
    }
  }

  const onNodesDelete = useCallback((deleted: Node[]) => {
    setNodes((nds) => nds.filter((node) => !deleted.includes(node)))
  }, [setNodes])

  return (
    <div className="h-screen flex flex-col">
      {/* Header */}
      <header className="bg-white border-b px-4 py-3 flex items-center justify-between">
        <div className="flex items-center gap-4">
          <button
            onClick={() => navigate('/')}
            className="text-gray-600 hover:text-gray-800"
          >
            ← 返回
          </button>
          <input
            type="text"
            value={workflowName}
            onChange={(e) => setWorkflowName(e.target.value)}
            className="text-lg font-semibold border-b border-transparent hover:border-gray-300 focus:border-blue-500 focus:outline-none px-2 py-1"
            placeholder="工作流名称"
          />
        </div>
        <div className="flex gap-2">
          <button
            onClick={handleExecute}
            disabled={!workflowId}
            className="bg-green-500 text-white px-4 py-2 rounded hover:bg-green-600 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            执行
          </button>
          <button
            onClick={handleSave}
            disabled={saving}
            className="bg-blue-500 text-white px-4 py-2 rounded hover:bg-blue-600 disabled:opacity-50"
          >
            {saving ? '保存中...' : '保存'}
          </button>
        </div>
      </header>

      {/* Main */}
      <div className="flex-1 flex">
        {/* Sidebar */}
        <WorkflowSidebar
          onAddNode={(type) => {
            const newNode: Node = {
              id: `${Date.now()}`,
              type,
              position: { x: 300, y: 300 },
              data: { label: type },
            }
            setNodes((nds) => [...nds, newNode])
          }}
        />

        {/* Canvas */}
        <div className="flex-1">
          <ReactFlow
            nodes={nodes}
            edges={edges}
            onNodesChange={onNodesChange}
            onEdgesChange={onEdgesChange}
            onConnect={onConnect}
            onNodeClick={onNodeClick}
            onPaneClick={onPaneClick}
            onNodesDelete={onNodesDelete}
            fitView
          >
            <Background />
            <Controls />
            <MiniMap />
          </ReactFlow>
        </div>

        {/* Config Panel */}
        {selectedNode && (
          <NodeConfigPanel
            node={selectedNode}
            onUpdate={(newData) => {
              setNodes((nds) =>
                nds.map((n) =>
                  n.id === selectedNode.id
                    ? { ...n, data: { ...n.data, ...newData } }
                    : n
                )
              )
            }}
            onClose={() => setSelectedNode(null)}
          />
        )}
      </div>
    </div>
  )
}
