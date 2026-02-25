import { FaRobot, FaCode, FaNetworkWired, FaCogs, FaBolt, FaSignOutAlt } from 'react-icons/fa'

interface NodeType {
  type: string
  label: string
  icon: React.ReactNode
  color: string
}

const nodeTypes: NodeType[] = [
  { type: 'trigger', label: '触发器', icon: <FaBolt />, color: 'bg-yellow-500' },
  { type: 'ai_agent', label: 'AI Agent', icon: <FaRobot />, color: 'bg-purple-500' },
  { type: 'http', label: 'HTTP请求', icon: <FaNetworkWired />, color: 'bg-blue-500' },
  { type: 'condition', label: '条件判断', icon: <FaCogs />, color: 'bg-orange-500' },
  { type: 'code', label: '代码执行', icon: <FaCode />, color: 'bg-gray-500' },
  { type: 'data', label: '数据处理', icon: <FaCogs />, color: 'bg-green-500' },
  { type: 'output', label: '输出', icon: <FaSignOutAlt />, color: 'bg-red-500' },
]

interface WorkflowSidebarProps {
  onAddNode: (type: string) => void
}

export default function WorkflowSidebar({ onAddNode }: WorkflowSidebarProps) {
  return (
    <div className="w-48 bg-white border-r overflow-y-auto">
      <div className="p-3 border-b">
        <h3 className="font-semibold text-gray-700">节点</h3>
      </div>
      <div className="p-2">
        {nodeTypes.map((node) => (
          <button
            key={node.type}
            onClick={() => onAddNode(node.type)}
            className="w-full flex items-center gap-2 p-2 mb-1 rounded hover:bg-gray-100 transition text-left"
          >
            <span className={`w-8 h-8 ${node.color} rounded flex items-center justify-center text-white`}>
              {node.icon}
            </span>
            <span className="text-sm text-gray-700">{node.label}</span>
          </button>
        ))}
      </div>
    </div>
  )
}
