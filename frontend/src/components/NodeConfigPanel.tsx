import { useState, useEffect } from 'react'
import { Node } from '@xyflow/react'

interface NodeConfigPanelProps {
  node: Node
  onUpdate: (data: Record<string, unknown>) => void
  onClose: () => void
}

export default function NodeConfigPanel({ node, onUpdate, onClose }: NodeConfigPanelProps) {
  const [config, setConfig] = useState<Record<string, unknown>>({})

  useEffect(() => {
    setConfig(node.data as Record<string, unknown>)
  }, [node])

  const handleChange = (key: string, value: unknown) => {
    const newConfig = { ...config, [key]: value }
    setConfig(newConfig)
    onUpdate(newConfig)
  }

  const renderFields = () => {
    switch (node.type) {
      case 'trigger':
        return (
          <>
            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-700 mb-1">触发类型</label>
              <select
                value={config.triggerType as string || 'manual'}
                onChange={(e) => handleChange('triggerType', e.target.value)}
                className="w-full border rounded px-3 py-2"
              >
                <option value="manual">手动触发</option>
                <option value="webhook">Webhook</option>
                <option value="schedule">定时任务</option>
              </select>
            </div>
          </>
        )

      case 'ai_agent':
        return (
          <>
            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-700 mb-1">模型</label>
              <select
                value={config.model as string || 'gpt-4'}
                onChange={(e) => handleChange('model', e.target.value)}
                className="w-full border rounded px-3 py-2"
              >
                <option value="gpt-4">GPT-4</option>
                <option value="gpt-3.5-turbo">GPT-3.5</option>
                <option value="claude-3">Claude-3</option>
              </select>
            </div>
            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-700 mb-1">Prompt</label>
              <textarea
                value={config.prompt as string || ''}
                onChange={(e) => handleChange('prompt', e.target.value)}
                className="w-full border rounded px-3 py-2 h-32"
                placeholder="输入AI提示词..."
              />
            </div>
          </>
        )

      case 'http':
        return (
          <>
            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-700 mb-1">方法</label>
              <select
                value={config.method as string || 'GET'}
                onChange={(e) => handleChange('method', e.target.value)}
                className="w-full border rounded px-3 py-2"
              >
                <option value="GET">GET</option>
                <option value="POST">POST</option>
                <option value="PUT">PUT</option>
                <option value="DELETE">DELETE</option>
              </select>
            </div>
            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-700 mb-1">URL</label>
              <input
                type="text"
                value={config.url as string || ''}
                onChange={(e) => handleChange('url', e.target.value)}
                className="w-full border rounded px-3 py-2"
                placeholder="https://api.example.com..."
              />
            </div>
            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-700 mb-1">请求体 (JSON)</label>
              <textarea
                value={config.body as string || ''}
                onChange={(e) => handleChange('body', e.target.value)}
                className="w-full border rounded px-3 py-2 h-32 font-mono text-sm"
                placeholder='{"key": "value"}'
              />
            </div>
          </>
        )

      case 'condition':
        return (
          <div className="mb-4">
            <label className="block text-sm font-medium text-gray-700 mb-1">条件表达式</label>
            <input
              type="text"
              value={config.condition as string || ''}
              onChange={(e) => handleChange('condition', e.target.value)}
              className="w-full border rounded px-3 py-2"
              placeholder="data.value > 10"
            />
            <p className="text-xs text-gray-500 mt-1">支持Python语法</p>
          </div>
        )

      case 'code':
        return (
          <div className="mb-4">
            <label className="block text-sm font-medium text-gray-700 mb-1">代码</label>
            <textarea
              value={config.code as string || ''}
              onChange={(e) => handleChange('code', e.target.value)}
              className="w-full border rounded px-3 py-2 h-48 font-mono text-sm"
              placeholder="# Python代码\ndata['result'] = data['value'] * 2"
            />
          </div>
        )

      case 'output':
        return (
          <div className="text-sm text-gray-500">
            输出节点用于返回工作流结果
          </div>
        )

      default:
        return (
          <div className="text-sm text-gray-500">
            暂无配置项
          </div>
        )
    }
  }

  return (
    <div className="w-72 bg-white border-l overflow-y-auto">
      <div className="p-3 border-b flex justify-between items-center">
        <h3 className="font-semibold text-gray-700">节点配置</h3>
        <button
          onClick={onClose}
          className="text-gray-500 hover:text-gray-700"
        >
          ✕
        </button>
      </div>
      <div className="p-4">
        <div className="mb-4">
          <label className="block text-sm font-medium text-gray-700 mb-1">节点名称</label>
          <input
            type="text"
            value={config.label as string || ''}
            onChange={(e) => handleChange('label', e.target.value)}
            className="w-full border rounded px-3 py-2"
          />
        </div>
        {renderFields()}
      </div>
    </div>
  )
}
