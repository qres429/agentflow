from typing import Dict, List, Any, Optional
import json
import re


class NL2WorkflowService:
    """自然语言转工作流服务"""
    
    # 预定义节点模板
    NODE_TEMPLATES = {
        "trigger": {
            "type": "trigger",
            "data": {
                "triggerType": "manual",
                "label": "触发器"
            }
        },
        "ai_agent": {
            "type": "ai_agent",
            "data": {
                "model": "gpt-4",
                "prompt": "",
                "label": "AI Agent"
            }
        },
        "http": {
            "type": "http",
            "data": {
                "method": "GET",
                "url": "",
                "label": "HTTP请求"
            }
        },
        "condition": {
            "type": "condition",
            "data": {
                "condition": "",
                "label": "条件判断"
            }
        },
        "output": {
            "type": "output",
            "data": {
                "label": "输出"
            }
        }
    }
    
    def __init__(self):
        # 关键词到节点类型的映射
        self.keyword_map = {
            "ai": "ai_agent",
            "gpt": "ai_agent",
            "chatgpt": "ai_agent",
            "openai": "ai_agent",
            "claude": "ai_agent",
            "请求": "http",
            "http": "http",
            "api": "http",
            "调用": "http",
            "如果": "condition",
            "条件": "condition",
            "判断": "condition",
            "发送": "output",
            "输出": "output",
            "返回": "output",
            "结果": "output"
        }
    
    def parse(self, natural_language: str) -> Dict:
        """将自然语言解析为工作流图"""
        sentences = self._split_sentences(natural_language)
        
        nodes = []
        edges = []
        node_counter = 0
        
        # 添加触发器节点
        trigger_id = f"node_{node_counter}"
        nodes.append({
            "id": trigger_id,
            "type": "trigger",
            "position": {"x": 100, "y": 250},
            "data": {"label": "开始", "triggerType": "manual"}
        })
        last_node_id = trigger_id
        node_counter += 1
        
        for sentence in sentences:
            # 分析句子意图
            intent = self._analyze_intent(sentence)
            
            if intent:
                node_type = intent["type"]
                node_id = f"node_{node_counter}"
                
                # 创建节点
                node = self._create_node(node_type, intent, node_id, node_counter)
                nodes.append(node)
                
                # 创建边
                edges.append({
                    "id": f"edge_{node_counter-1}_{node_counter}",
                    "source": last_node_id,
                    "target": node_id,
                    "type": "smoothstep"
                })
                
                last_node_id = node_id
                node_counter += 1
        
        # 添加输出节点
        output_id = f"node_{node_counter}"
        nodes.append({
            "id": output_id,
            "type": "output",
            "position": {"x": 100 + node_counter * 250, "y": 250},
            "data": {"label": "完成"}
        })
        edges.append({
            "id": f"edge_{node_counter-1}_{node_counter}",
            "source": last_node_id,
            "target": output_id,
            "type": "smoothstep"
        })
        
        return {
            "nodes": nodes,
            "edges": edges
        }
    
    def _split_sentences(self, text: str) -> List[str]:
        """将文本分割成句子"""
        # 按标点分割
        sentences = re.split(r'[，。；\n]+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def _analyze_intent(self, sentence: str) -> Optional[Dict]:
        """分析句子意图"""
        sentence_lower = sentence.lower()
        
        for keyword, node_type in self.keyword_map.items():
            if keyword in sentence_lower:
                return {
                    "type": node_type,
                    "raw": sentence,
                    "params": self._extract_params(sentence, node_type)
                }
        
        # 默认创建AI Agent节点
        return {
            "type": "ai_agent",
            "raw": sentence,
            "params": {"prompt": sentence}
        }
    
    def _extract_params(self, sentence: str, node_type: str) -> Dict:
        """提取参数"""
        params = {}
        
        if node_type == "ai_agent":
            # 提取模型
            if "gpt-4" in sentence.lower():
                params["model"] = "gpt-4"
            elif "gpt-3.5" in sentence.lower():
                params["model"] = "gpt-3.5-turbo"
            elif "claude" in sentence.lower():
                params["model"] = "claude-3"
            
            params["prompt"] = sentence
        
        elif node_type == "http":
            # 提取URL
            url_match = re.search(r'https?://[^\s]+', sentence)
            if url_match:
                params["url"] = url_match.group()
            
            # 提取方法
            if "GET" in sentence.upper():
                params["method"] = "GET"
            elif "POST" in sentence.upper():
                params["method"] = "POST"
            elif "PUT" in sentence.upper():
                params["method"] = "PUT"
            elif "DELETE" in sentence.upper():
                params["method"] = "DELETE"
        
        elif node_type == "condition":
            # 提取条件
            if "如果" in sentence:
                condition = sentence.split("如果")[1].strip("则则")
                params["condition"] = condition
        
        return params
    
    def _create_node(self, node_type: str, intent: Dict, node_id: str, index: int) -> Dict:
        """创建节点"""
        base_node = {
            "id": node_id,
            "type": node_type,
            "position": {"x": 100 + index * 250, "y": 250},
            "data": {}
        }
        
        # 设置节点数据和标签
        params = intent.get("params", {})
        
        if node_type == "ai_agent":
            model = params.get("model", "gpt-4")
            base_node["data"] = {
                "label": f"AI: {model}",
                "model": model,
                "prompt": params.get("prompt", intent.get("raw", ""))
            }
        elif node_type == "http":
            base_node["data"] = {
                "label": f"HTTP {params.get('method', 'GET')}",
                "method": params.get("method", "GET"),
                "url": params.get("url", "")
            }
        elif node_type == "condition":
            base_node["data"] = {
                "label": f"如果: {params.get('condition', '')}",
                "condition": params.get("condition", "")
            }
        else:
            base_node["data"] = {"label": intent.get("raw", node_type)[:20]}
        
        return base_node


# 实例化服务
nl2workflow_service = NL2WorkflowService()
