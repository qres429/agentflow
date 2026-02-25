from typing import Dict, List, Any, Optional
import json
import asyncio
from datetime import datetime


class WorkflowEngine:
    """工作流执行引擎"""
    
    def __init__(self):
        self.node_handlers = {
            "trigger": self._handle_trigger,
            "ai_agent": self._handle_ai_agent,
            "condition": self._handle_condition,
            "loop": self._handle_loop,
            "http": self._handle_http,
            "code": self._handle_code,
            "data": self._handle_data,
            "output": self._handle_output,
        }
    
    async def execute(
        self,
        graph_data: Dict,
        input_data: Dict,
        context: Dict
    ) -> Dict:
        """执行工作流"""
        nodes = graph_data.get("nodes", [])
        edges = graph_data.get("edges", [])
        
        # 构建节点映射
        node_map = {node["id"]: node for node in nodes}
        
        # 找到起始节点（没有入边的节点）
        start_nodes = self._find_start_nodes(nodes, edges)
        
        # 执行
        results = {}
        current_data = input_data.copy()
        
        for start_node in start_nodes:
            current_data = await self._execute_node(
                start_node, node_map, edges, current_data, context
            )
            results[start_node["id"]] = current_data
        
        return results
    
    def _find_start_nodes(self, nodes: List[Dict], edges: List[Dict]) -> List[Dict]:
        """找到起始节点"""
        target_ids = {edge["target"] for edge in edges}
        return [node for node in nodes if node["id"] not in target_ids]
    
    async def _execute_node(
        self,
        node: Dict,
        node_map: Dict,
        edges: List[Dict],
        data: Dict,
        context: Dict
    ) -> Dict:
        """执行单个节点"""
        node_type = node.get("type", node.get("data", {}).get("type"))
        handler = self.node_handlers.get(node_type, self._handle_default)
        
        # 获取节点配置
        node_data = node.get("data", {})
        
        # 执行节点
        result = await handler(node_data, data, context)
        
        # 查找下一个节点
        next_edges = [e for e in edges if e["source"] == node["id"]]
        
        for edge in next_edges:
            target_node = node_map.get(edge["target"])
            if target_node:
                await self._execute_node(
                    target_node, node_map, edges, result, context
                )
        
        return result
    
    async def _handle_trigger(self, node_data: Dict, data: Dict, context: Dict) -> Dict:
        """处理触发器节点"""
        return data
    
    async def _handle_ai_agent(self, node_data: Dict, data: Dict, context: Dict) -> Dict:
        """处理AI Agent节点"""
        prompt = node_data.get("prompt", "")
        model = node_data.get("model", "openai")
        
        # 这里调用实际的AI API
        # 简化实现
        result = {
            "response": f"AI response to: {prompt}",
            "model": model
        }
        
        return {**data, "ai_result": result}
    
    async def _handle_condition(self, node_data: Dict, data: Dict, context: Dict) -> Dict:
        """处理条件节点"""
        condition = node_data.get("condition", "")
        
        # 简单条件评估
        try:
            # 替换变量
            eval_str = condition
            for key, value in data.items():
                eval_str = eval_str.replace(f"{{{key}}}", str(value))
            
            result = eval(eval_str, {"__builtins__": {}}, {})
            data["condition_result"] = result
        except:
            data["condition_result"] = False
        
        return data
    
    async def _handle_loop(self, node_data: Dict, data: Dict, context: Dict) -> Dict:
        """处理循环节点"""
        iterations = node_data.get("iterations", 1)
        data["loop_count"] = iterations
        return data
    
    async def _handle_http(self, node_data: Dict, data: Dict, context: Dict) -> Dict:
        """处理HTTP请求节点"""
        import httpx
        
        method = node_data.get("method", "GET")
        url = node_data.get("url", "")
        headers = node_data.get("headers", {})
        body = node_data.get("body", {})
        
        async with httpx.AsyncClient() as client:
            response = await client.request(
                method=method,
                url=url,
                headers=headers,
                json=body
            )
        
        return {**data, "http_response": response.json()}
    
    async def _handle_code(self, node_data: Dict, data: Dict, context: Dict) -> Dict:
        """处理代码执行节点"""
        code = node_data.get("code", "")
        
        # 安全起见，这里应该使用沙箱
        # 简化实现
        try:
            local_vars = {"data": data, "context": context}
            exec(code, {"__builtins__": {}}, local_vars)
            return local_vars.get("data", data)
        except Exception as e:
            return {**data, "code_error": str(e)}
    
    async def _handle_data(self, node_data: Dict, data: Dict, context: Dict) -> Dict:
        """处理数据转换节点"""
        mapping = node_data.get("mapping", {})
        
        result = data.copy()
        for target_key, source_path in mapping.items():
            # 简单实现：支持data.key格式
            if "." in source_path:
                parts = source_path.split(".")
                value = data
                for part in parts:
                    value = value.get(part, {})
                result[target_key] = value
            else:
                result[target_key] = data.get(source_path)
        
        return result
    
    async def _handle_output(self, node_data: Dict, data: Dict, context: Dict) -> Dict:
        """处理输出节点"""
        return data
    
    async def _handle_default(self, node_data: Dict, data: Dict, context: Dict) -> Dict:
        """默认处理器"""
        return data


# 实例化引擎
workflow_engine = WorkflowEngine()
