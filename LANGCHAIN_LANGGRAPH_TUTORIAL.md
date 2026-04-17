# LangChain + LangGraph 简易教程（基于本项目）

本教程用这个仓库做例子，帮助你快速理解：
- LangChain 负责什么
- LangGraph 负责什么
- 如何把二者拼成一个可循环执行的 Agent 工作流

---

## 1. 先用一句话理解两者

- LangChain：负责和大模型交互（消息、提示词、工具、结构化输出等）。
- LangGraph：负责把多个步骤编排成“有状态的流程图”（节点、边、条件跳转、循环）。

在本项目里：
- LangChain 主要出现在每个节点内部（writer/reviewer/saver 和 LLM 的交互）。
- LangGraph 主要出现在流程编排层（writer -> reviewer -> 条件分支 -> saver/结束）。

---

## 2. 本项目解决的问题

输入一个技术主题，系统自动执行：
1) Writer 写方案
2) Reviewer 评审
3) 不通过就回到 Writer 修改
4) 通过就保存到 output 目录

这是一个典型的“多 Agent + 状态机 + 反馈循环”模式。

---

## 3. 核心状态（State）

状态定义在 state.py。所有节点都读写同一个状态对象。

关键字段：
- topic：用户输入主题
- proposal：当前方案正文
- review_comment：评审意见
- approved：是否通过
- round：当前轮次
- saved_path：保存路径

为什么重要：
- 在 LangGraph 里，流程跳转是基于状态做判断。
- 节点之间通信也通过状态完成。

---

## 4. 节点设计（LangChain 部分）

### 4.1 writer 节点

位置：agents/writer.py

逻辑：
- round=1：根据 topic 首次生成方案
- round>1：把旧方案 + 评审意见喂给模型，生成修订版

本质上是一个“带上下文的文本生成器”。

### 4.2 reviewer 节点

位置：agents/reviewer.py

逻辑：
- 读取 proposal
- 按四个维度评审（完整性、可行性、选型合理性、风险）
- 强制要求模型输出 JSON：
  - approved: true/false
  - comment: 评审意见

实践技巧：
- 代码里做了 JSON 提取和异常兜底。
- 这一步很关键，避免模型输出不可解析内容导致流程中断。

### 4.3 saver 节点

位置：agents/saver.py

逻辑：
- 通过 prompt 让模型先生成工具参数 JSON
- 再手动调用 save_proposal 工具落盘

这个实现展示了一个实战点：
- 当网关不支持原生 tool_call 协议时，可以退化为“模型输出 JSON + 本地手动调用工具”。

---

## 5. 流程编排（LangGraph 部分）

位置：graph.py

图结构可概括为：
- START -> writer -> reviewer
- reviewer 根据状态决定：
  - approved=true -> saver -> END
  - round 超过最大轮次 -> END
  - 其他情况 -> writer（继续循环）

这就是 LangGraph 的价值：
- 你不用把流程控制散落在 if/while 里。
- 节点职责清晰，条件跳转统一管理。

---

## 6. 入口如何驱动执行

位置：main.py

流程：
1) 读取环境变量，创建 ChatOpenAI 客户端
2) build_graph 得到已编译图
3) 初始化状态
4) 用 graph.stream 逐步执行并打印每轮结果

为何用 stream：
- 可以看到每个节点的中间输出，便于调试和教学。

---

## 7. 你可以直接运行

前置：
- 安装依赖（至少需要 langchain、langgraph、langchain-openai、python-dotenv）
- 配置 .env：
  - ANTHROPIC_BASE_URL
  - ANTHROPIC_AUTH_TOKEN

运行示例：

python main.py "设计一个分布式任务调度系统"

预期结果：
- 终端打印每轮 Writer/Reviewer 的结果
- 通过后在 output 目录生成一个 markdown 文件

---

## 8. 最小学习路径（建议）

如果你第一次接触，按这个顺序读代码：
1) state.py（先看状态）
2) graph.py（再看流程）
3) agents/writer.py（生成）
4) agents/reviewer.py（结构化评审）
5) agents/saver.py（工具调用与保存）
6) main.py（整体串联）

---

## 9. 常见坑与改进建议

1) 结构化输出不稳定
- 现状：reviewer/saver 已做 JSON 兜底。
- 建议：后续可升级为更严格的 schema 校验。

2) 状态字段增长后难维护
- 建议：给状态拆层（例如输入层、工作层、结果层），并为每层定义清晰更新规则。

3) 可观测性不足
- 建议：记录每轮 prompt、token、耗时，方便分析质量和成本。

4) 终止条件较简单
- 现状：只按 approved 或最大轮次退出。
- 建议：加入“质量分数阈值”或“连续无改进退出”。

---

## 10. 一句话总结

这个仓库是一个很好的 LangChain + LangGraph 入门样板：
- LangChain 负责每个节点里的模型能力
- LangGraph 负责全局流程和状态流转
- 两者组合后，就能用很少代码搭建一个可迭代的多 Agent 系统
