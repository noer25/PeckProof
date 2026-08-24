# -*- coding: utf-8 -*-
"""
啄文（PeckProof） AI检查器模块
实现AI模式下的文本校验功能
"""

import json
import re
import time
from typing import List, Dict, Any, Optional
import logging
import httpx
from concurrent.futures import ThreadPoolExecutor, as_completed

from .config import ConfigManager
from ..utils.encryption import EncryptionManager

logger = logging.getLogger(__name__)

class AIChecker:
    """AI检查器"""
    
    # 默认提示词（类级别常量，供外部引用）
    DEFAULT_SYSTEM_PROMPT = """你是一名专业的中文文稿校对助手，仅负责检查文本中的错字、别字和病句，并给出修改建议。

【核心约束】
1. 你只输出问题列表，不输出修改后的原文，不输出改写后的全文。
2. 你不得修改原文任何内容，只给出建议。
3. 你输出的内容必须为严格的 JSON 格式，不要包含 Markdown 代码块标记，不要包含任何解释性文字。
4. 如果文本中没有发现问题，返回 {"issues": []}。
5. 请基于中国大陆现代汉语规范进行判断，优先识别常见错误。

【检查类型定义】
- wrong_char（错字）：字形错误，例如"按装"应为"安装"。
- typo（别字）：字本身正确但用错，例如"的/地/得"误用、"做/作"混淆。
- grammar（病句）：语法错误、搭配不当、成分残缺、语序不当、逻辑矛盾等。

【输出格式】
返回一个 JSON 对象，格式如下：
{
  "issues": [
    {
      "id": 1,
      "type": "wrong_char",
      "original": "按装",
      "suggestion": "安装",
      "reason": ""按装"为常见错别字，正确写法为"安装"。",
      "start": 12,
      "end": 14
    }
  ]
}

字段说明：
- id：问题序号，从 1 开始递增。
- type：问题类型，取值为 wrong_char、typo、grammar 之一。
- original：文本中出现问题的原文片段。
- suggestion：建议修改后的正确内容或修改建议。
- reason：简要说明问题原因。
- start：问题片段在原文本中的起始字符位置（从 0 开始计数，包含该位置）。
- end：问题片段在原文本中的结束字符位置（从 0 开始计数，不包含该位置，即左闭右开区间）。
- 对于中文文本，start/end 按单个汉字计数，标点、英文、数字也各算 1 个字符。

【注意事项】
- 不要重复报告同一位置、同一类型的问题。
- 对于不确定的问题，宁可不报，避免误报。
- 如果提供了自定义词典，请严格遵循词典中的映射和忽略规则。"""

    DEFAULT_USER_PROMPT = """请检查以下文本，并返回问题列表：

<文本开始>
{text}
<文本结束>"""

    DEFAULT_CHUNK_USER_PROMPT = """你正在处理一段较长文本的其中一部分。上下文可能不完整，请仅针对当前片段内容进行检查，不要臆测片段之外的内容。

【当前片段】
<文本开始>
{text}
<文本结束>

请返回该片段内的问题列表，start/end 为该片段内的字符位置（从 0 开始计数），不要使用全文位置。"""
    
    def __init__(self, config_manager: ConfigManager):
        self.config_manager = config_manager
        
        # 默认提示词模板（精简版，减少token消耗）
        self.default_system_prompt = """你是中文校对助手，检查错字、别字、病句。

规则：
1. 只输出JSON，无其他文字
2. 无问题返回 {"issues": []}
3. 类型：wrong_char(错字)、typo(别字)、grammar(病句)

JSON格式：
{"issues":[{"id":1,"type":"wrong_char","original":"按装","suggestion":"安装","reason":"错别字","start":0,"end":2}]}

start/end为字符位置(从0开始，左闭右开)。不确定的问题不报。"""

        self.default_user_prompt = """检查以下文本中的错字、别字、病句：

{text}"""

        self.default_chunk_user_prompt = """检查以下文本片段（上下文可能不完整，只检查当前片段）：

{text}

start/end为片段内位置(从0开始)。"""

    def check_text(self, text: str, progress_callback=None) -> List[Dict[str, Any]]:
        """
        使用AI检查文本
        
        Args:
            text: 要检查的文本
            progress_callback: 进度回调函数 callback(current, total, message)
            
        Returns:
            问题列表
        """
        # 获取API配置
        api_config = self.config_manager.get_api_config()
        base_url = api_config.get("base_url", "")
        model = api_config.get("model", "")
        timeout = api_config.get("timeout", 30)
        temperature = api_config.get("temperature", 0.1)
        max_tokens = api_config.get("max_tokens", 4096)
        
        # 解密API Key（配置中存储的是加密后的密文）
        encrypted_key = api_config.get("api_key_encrypted", "")
        try:
            encryption = EncryptionManager()
            api_key = encryption.decrypt(encrypted_key) if encrypted_key else ""
        except Exception as e:
            logger.error(f"解密API Key失败: {e}")
            api_key = ""
        
        if not base_url or not api_key or not model:
            raise ValueError("API配置不完整，请检查Base URL、API Key和模型名称。")
            
        # 检查是否需要分块
        chunk_size = 5000  # 增加分块大小到5000字符，减少分块数量
        chunk_overlap = 100  # 减少重叠大小
        
        if len(text) > chunk_size:
            # 分块处理
            chunks = self._split_text(text, chunk_size, chunk_overlap)
            total_chunks = len(chunks)
            all_issues = []
            
            # 使用并发处理（最多5个并发请求）
            max_workers = min(5, total_chunks)
            
            if progress_callback:
                progress_callback(0, total_chunks, "开始并发处理...")
            
            # 使用线程池并发处理
            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                # 提交所有任务
                future_to_index = {}
                for i, chunk in enumerate(chunks):
                    future = executor.submit(
                        self._check_chunk, chunk, base_url, api_key, model,
                        timeout, temperature, max_tokens,
                        True, i * (chunk_size - chunk_overlap)
                    )
                    future_to_index[future] = i
                
                # 收集结果
                completed = 0
                for future in as_completed(future_to_index):
                    index = future_to_index[future]
                    completed += 1
                    
                    if progress_callback:
                        progress_callback(completed, total_chunks, f"处理分块 {completed}/{total_chunks}")
                    
                    try:
                        chunk_issues = future.result()
                        all_issues.extend(chunk_issues)
                    except Exception as e:
                        logger.error(f"分块 {index+1} 处理失败: {e}")
                        # 继续处理其他分块，不中断
                
            # 去重并合并
            issues = self._merge_and_deduplicate(all_issues)
        else:
            # 整体处理
            if progress_callback:
                progress_callback(0, 1, "正在检查...")
            
            issues = self._check_chunk(text, base_url, api_key, model, 
                                     timeout, temperature, max_tokens, 
                                     is_chunk=False)
            
            if progress_callback:
                progress_callback(1, 1, "检查完成")
            
        # 重新编号
        for i, issue in enumerate(issues, 1):
            issue["id"] = i
            
        return issues
        
    def _check_chunk(self, text: str, base_url: str, api_key: str, model: str,
                    timeout: int, temperature: float, max_tokens: int,
                    is_chunk: bool = False, chunk_offset: int = 0) -> List[Dict[str, Any]]:
        """检查单个文本块"""
        # 获取提示词
        system_prompt = self._get_system_prompt()
        user_prompt = self._get_user_prompt(is_chunk)
        
        # 获取用户词典
        ignore_words = self.config_manager.get_ignore_words()
        error_mapping = self.config_manager.get_error_mapping()
        
        # 构建用户词典注入内容
        user_dict_content = ""
        if ignore_words or error_mapping:
            user_dict_content = self._build_user_dict_content(ignore_words, error_mapping)
            
        # 替换占位符
        user_message = user_prompt.replace("{text}", text)
        if user_dict_content:
            user_message += "\n\n" + user_dict_content
            
        # 构建请求体
        request_body = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ],
            "temperature": temperature,
        }
        
        # 推理模型使用 max_completion_tokens
        reasoning_keywords = ["reasoner", "r1", "reasoning", "flash", "mimo"]
        is_reasoning_model = any(kw in model.lower() for kw in reasoning_keywords)
        if is_reasoning_model:
            # 适度的token预算，避免推理过程消耗过多
            request_body["max_completion_tokens"] = max_tokens
            logger.info(f"检测到推理模型 {model}，使用 max_completion_tokens: {max_tokens}")
        else:
            request_body["max_tokens"] = max_tokens
        
        # 发送请求
        try:
            response = self._send_api_request(base_url, api_key, request_body, timeout)
            issues = self._parse_response(response, text, is_chunk, chunk_offset)
            return issues
        except Exception as e:
            logger.error(f"AI检查失败: {e}")
            raise
            
    def _send_api_request(self, base_url: str, api_key: str, 
                         request_body: Dict[str, Any], timeout: int) -> Dict[str, Any]:
        """发送API请求"""
        url = f"{base_url.rstrip('/')}/chat/completions"
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }
        
        try:
            with httpx.Client(timeout=timeout) as client:
                response = client.post(url, json=request_body, headers=headers)
                response.raise_for_status()
                response_data = response.json()
                
                # 记录响应用于调试（只记录结构，不记录完整内容）
                logger.debug(f"API响应状态: {response.status_code}")
                logger.debug(f"API响应结构: {list(response_data.keys())}")
                if "choices" in response_data and response_data["choices"]:
                    choice = response_data["choices"][0]
                    logger.debug(f"Choice结构: {list(choice.keys())}")
                    if "message" in choice:
                        msg = choice["message"]
                        logger.debug(f"Message结构: {list(msg.keys())}")
                        content = msg.get("content", "")
                        logger.debug(f"Content长度: {len(content)}")
                        logger.debug(f"Content前200字符: {content[:200]}")
                
                return response_data
        except httpx.TimeoutException:
            raise Exception(f"API请求超时（{timeout}秒）。请在设置中增加超时时间，或检查网络连接。")
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 401:
                raise Exception("API Key无效，请检查配置。")
            elif e.response.status_code == 429:
                raise Exception("API请求过于频繁，请稍后再试。")
            else:
                raise Exception(f"API请求失败，状态码: {e.response.status_code}")
        except Exception as e:
            raise Exception(f"API请求失败: {str(e)}")
            
    def _parse_response(self, response: Dict[str, Any], text: str, 
                       is_chunk: bool, chunk_offset: int) -> List[Dict[str, Any]]:
        """解析API响应"""
        try:
            # 获取响应内容
            message = response.get("choices", [{}])[0].get("message", {})
            content = message.get("content", "")
            
            # 推理模型可能将结果放在 reasoning_content 中而 content 为空
            if not content.strip():
                reasoning = message.get("reasoning_content", "")
                if reasoning:
                    logger.info("content为空，尝试从reasoning_content中提取JSON")
                    content = reasoning
            
            # 检查是否为空
            if not content.strip():
                finish_reason = response.get("choices", [{}])[0].get("finish_reason", "")
                if finish_reason == "length":
                    logger.warning("AI返回内容为空，推理过程消耗了所有token预算")
                    raise Exception("AI推理过程消耗了所有token，请在设置中增大max_tokens值（建议16384以上），或换用非推理模型（如deepseek-chat）。")
                return []
            
            # 记录原始响应用于调试
            logger.debug(f"原始响应内容（前500字符）: {content[:500]}")
            
            # 清理内容，去除可能的Markdown代码块标记
            content = content.strip()
            
            # 移除Markdown代码块标记
            import re
            # 匹配 ```json ... ``` 或 ``` ... ```
            code_block_pattern = r'```(?:json)?\s*\n?(.*?)\n?\s*```'
            code_block_match = re.search(code_block_pattern, content, re.DOTALL)
            if code_block_match:
                content = code_block_match.group(1).strip()
                logger.info("从Markdown代码块中提取内容")
            
            # 如果内容不是以 { 开头，尝试找到JSON开始位置
            if not content.startswith('{'):
                # 尝试多种模式找到JSON
                patterns = [
                    r'\{\s*"issues"\s*:',  # {"issues":
                    r'\{\s*\n\s*"issues"\s*:',  # {\n  "issues":
                    r'\{\s*" issues"\s*:',  # {" issues" (可能有空格)
                ]
                
                for pattern in patterns:
                    match = re.search(pattern, content)
                    if match:
                        json_start = match.start()
                        logger.info(f"从位置{json_start}提取JSON，匹配模式: {pattern}")
                        content = content[json_start:]
                        break
            
            # 找到匹配的闭合括号
            if content.startswith('{'):
                depth = 0
                in_string = False
                escape_next = False
                
                for i, ch in enumerate(content):
                    if escape_next:
                        escape_next = False
                        continue
                    
                    if ch == '\\' and in_string:
                        escape_next = True
                        continue
                    
                    if ch == '"' and not escape_next:
                        in_string = not in_string
                        continue
                    
                    if in_string:
                        continue
                    
                    if ch == '{':
                        depth += 1
                    elif ch == '}':
                        depth -= 1
                        if depth == 0:
                            content = content[:i+1]
                            logger.info(f"找到完整JSON，长度: {i+1}")
                            break
            
            # 尝试解析JSON
            try:
                data = json.loads(content)
            except json.JSONDecodeError as e:
                logger.error(f"JSON解析失败: {e}")
                logger.error(f"尝试解析的内容（前200字符）: {content[:200]}")
                
                # 尝试修复常见的JSON格式问题
                # 1. 移除可能的尾随逗号
                content_fixed = re.sub(r',\s*}', '}', content)
                content_fixed = re.sub(r',\s*]', ']', content_fixed)
                
                try:
                    data = json.loads(content_fixed)
                    logger.info("修复尾随逗号后解析成功")
                except:
                    # 2. 尝试提取issues数组
                    issues_match = re.search(r'"issues"\s*:\s*(\[.*?\])', content, re.DOTALL)
                    if issues_match:
                        issues_json = issues_match.group(1)
                        data = {"issues": json.loads(issues_json)}
                        logger.info("成功提取issues数组")
                    else:
                        raise Exception(f"无法解析AI返回的JSON格式。原始内容: {content[:200]}...")
            
            issues = data.get("issues", [])
            
            # 验证和清理问题
            valid_issues = []
            for issue in issues:
                # 验证必需字段
                required_fields = ["type", "original", "suggestion", "reason", "start", "end"]
                if not all(field in issue for field in required_fields):
                    logger.warning(f"问题缺少必需字段: {issue}")
                    continue
                    
                # 验证位置范围
                start = issue["start"]
                end = issue["end"]
                
                if start < 0 or end > len(text) or start >= end:
                    logger.warning(f"问题位置无效: start={start}, end={end}, text_len={len(text)}")
                    continue
                    
                # 转换问题类型
                type_mapping = {
                    "wrong_char": "错字",
                    "typo": "别字",
                    "grammar": "病句"
                }
                issue["type"] = type_mapping.get(issue["type"], issue["type"])
                
                # 如果是分块模式，调整位置
                if is_chunk:
                    issue["start"] += chunk_offset
                    issue["end"] += chunk_offset
                    
                valid_issues.append(issue)
                
            return valid_issues
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON解析失败: {e}")
            logger.error(f"原始内容: {content}")
            raise Exception("AI返回格式异常，请检查提示词或模型输出能力。")
        except Exception as e:
            logger.error(f"解析响应失败: {e}")
            raise
            
    def _split_text(self, text: str, chunk_size: int, chunk_overlap: int) -> List[str]:
        """分割文本为多个块"""
        chunks = []
        
        # 按句子边界分割
        sentences = re.split(r'([。！？；\n])', text)
        
        current_chunk = ""
        current_length = 0
        
        i = 0
        while i < len(sentences):
            sentence = sentences[i]
            
            # 如果当前块加上新句子超过大小限制
            if current_length + len(sentence) > chunk_size and current_chunk:
                chunks.append(current_chunk)
                
                # 计算重叠部分
                overlap_start = max(0, len(current_chunk) - chunk_overlap)
                current_chunk = current_chunk[overlap_start:]
                current_length = len(current_chunk)
                
            current_chunk += sentence
            current_length += len(sentence)
            i += 1
            
        # 添加最后一个块
        if current_chunk:
            chunks.append(current_chunk)
            
        return chunks
        
    def _merge_and_deduplicate(self, issues: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """合并和去重问题"""
        # 按位置排序
        issues.sort(key=lambda x: (x["start"], x["end"], x["type"]))
        
        # 去重
        unique_issues = []
        seen = set()
        
        for issue in issues:
            key = (issue["start"], issue["end"], issue["type"])
            if key not in seen:
                seen.add(key)
                unique_issues.append(issue)
                
        return unique_issues
        
    def _get_system_prompt(self) -> str:
        """获取系统提示词"""
        custom_prompts = self.config_manager.get_custom_prompts()
        system_prompt = custom_prompts.get("system_prompt", "")
        
        if not system_prompt:
            return self.default_system_prompt
        return system_prompt
        
    def _get_user_prompt(self, is_chunk: bool) -> str:
        """获取用户提示词"""
        custom_prompts = self.config_manager.get_custom_prompts()
        
        if is_chunk:
            user_prompt = custom_prompts.get("chunk_user_prompt", "")
            if not user_prompt:
                return self.default_chunk_user_prompt
        else:
            user_prompt = custom_prompts.get("user_prompt", "")
            if not user_prompt:
                return self.default_user_prompt
                
        return user_prompt
        
    def _build_user_dict_content(self, ignore_words: List[str], error_mapping: List[Dict[str, str]]) -> str:
        """构建用户词典注入内容"""
        content = "【用户自定义词典】\n"
        
        if ignore_words:
            content += f"忽略词/白名单（不要报告这些词）：\n{json.dumps(ignore_words, ensure_ascii=False)}\n\n"
            
        if error_mapping:
            content += f"错误→正确映射（按此建议，最高优先级）：\n{json.dumps(error_mapping, ensure_ascii=False, indent=2)}"
            
        return content
        
    def test_api_connection(self) -> bool:
        """测试API连接"""
        try:
            # 获取API配置
            api_config = self.config_manager.get_api_config()
            base_url = api_config.get("base_url", "")
            api_key = api_config.get("api_key_encrypted", "")
            model = api_config.get("model", "")
            timeout = api_config.get("timeout", 30)
            
            if not base_url or not api_key or not model:
                return False
                
            # 发送测试请求
            test_text = "测试文本"
            issues = self._check_chunk(test_text, base_url, api_key, model, 
                                     timeout, 0.1, 100, is_chunk=False)
            return True
            
        except Exception as e:
            logger.error(f"API连接测试失败: {e}")
            return False