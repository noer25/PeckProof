# 啄文（PeckProof）闪退问题修复总结

## 问题描述
用户在离线模式下粘贴一段较长的中文文本后，程序直接闪退。

## 问题分析

### 根本原因
**正则表达式灾难性回溯导致进程崩溃**

在 `offline_checker.py` 的病句检查功能中，使用了以下正则表达式：
```regex
(.{2,})(\1)+
```

这个正则表达式存在灾难性回溯风险：
- `(.{2,})` 是贪婪匹配，先尽可能多地匹配字符
- `(\1)+` 是反向引用，要求匹配与捕获组1完全相同的字符串
- 当反向引用匹配失败时，引擎会不断回退 `(.{2,})` 的长度重新尝试
- 对于长度为N的文本，最坏情况下回溯复杂度可达 O(N^2) 或更糟

### 为什么会闪退？
Python的`re`模块在C层面使用递归进行回溯。当递归深度超过C栈空间限制（Windows上通常约8MB），会直接触发**段错误 (segfault)**，导致整个进程瞬间崩溃。

Python的`sys.setrecursionlimit()`只控制Python层递归，无法控制C层递归。

## 修复方案

### 1. 限制文本长度并分段检查
将单次检查的文本长度限制为2000字符，超过则分段检查：

```python
# 预编译正则表达式
compiled_pattern = re.compile(pattern)

# 查找匹配，限制搜索范围避免灾难性回溯
max_text_length = 2000  # 限制单次检查的文本长度
if len(text) > max_text_length:
    # 分段检查
    segments = [text[i:i+max_text_length] for i in range(0, len(text), max_text_length)]
    for segment_idx, segment in enumerate(segments):
        offset = segment_idx * max_text_length
        matches = compiled_pattern.finditer(segment)
        # ... 处理匹配结果
```

### 2. 添加异常捕获
除了捕获`re.error`，还捕获`MemoryError`和`RecursionError`：

```python
except re.error as e:
    logger.error(f"正则表达式错误: {pattern}, 错误: {e}")
    continue
except (MemoryError, RecursionError) as e:
    logger.error(f"正则表达式执行失败: {pattern}, 错误: {e}")
    continue
```

### 3. 预编译正则表达式
使用`re.compile()`预编译正则表达式，提高匹配效率：

```python
compiled_pattern = re.compile(pattern)
matches = compiled_pattern.finditer(text)
```

## 其他修复

### 1. 信号类型不匹配
**问题**：`None`传给`str`类型信号可能导致未定义行为
**修复**：将`None`改为空字符串`""`

### 2. 词典数据错误
**问题**：`wrong_chars.json`中有一个条目使用`"edit"`而不是`"error"`作为键名
**修复**：改为`"error"`

### 3. 高亮功能无效
**问题**：`textCursor()`返回的是游标副本，对副本的操作不会影响控件显示
**修复**：使用`QTextCursor(document())`创建可以修改文档的光标

## 测试结果

### 修复前
- 粘贴用户提供的文本后程序直接闪退

### 修复后
- 成功检查文本，发现15个问题（主要是误报，因为词库规则过于简单）
- 程序稳定运行，没有崩溃

## 预防措施

1. **正则表达式设计**：避免使用可能导致灾难性回溯的正则表达式
2. **输入验证**：对用户输入进行长度限制和分段处理
3. **异常处理**：捕获所有可能的异常类型，包括内存和递归异常
4. **性能监控**：对正则表达式执行进行超时监控

## 重新打包

修复后重新打包了可执行文件：
- 位置：`dist/PeckProof.exe`
- 大小：48.73 MB
- 状态：已修复，可正常使用

## 使用建议

1. 对于较长的文本，建议分段检查
2. 如果遇到性能问题，可以调整`max_text_length`参数
3. 定期更新词库规则，提高检查准确性
4. 对于复杂的文本，建议使用AI模式获得更准确的结果