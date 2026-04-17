# LC Demo — LangGraph 技术方案自动生成器

基于 [LangGraph](https://github.com/langchain-ai/langgraph) 的多轮技术方案撰写与评审系统。用户输入一个技术主题，系统自动完成「撰写 → 评审 → 修改」循环，直到方案通过评审或达到最大轮次，最终将通过的方案保存为 Markdown 文件。

## 工作流程

```
START → Writer → Reviewer → [通过?] → Saver → END
                       ↑          ↓
                       └── 未通过 ─┘ (最多 3 轮)
```

1. **Writer（架构师）**：根据主题撰写技术方案；若未通过评审，则根据评审意见修改
2. **Reviewer（评审专家）**：从完整性、可行性、技术选型、风险评估四个维度评审方案
3. **Saver（保存）**：方案通过后自动保存为 `output/<主题>_<时间戳>.md`

## 项目结构

```
lc_demo/
├── main.py              # 入口：解析参数、构建 LLM、逐步执行并打印结果
├── graph.py             # LangGraph 状态图定义（节点与条件边）
├── state.py             # ReviewState 类型定义
├── prompts.py           # Writer / Reviewer 的系统提示词
├── agents/
│   ├── writer.py        # 撰写/修改方案节点
│   ├── reviewer.py      # 评审节点（输出结构化 JSON）
│   └── saver.py         # 保存方案节点（调用 save_proposal 工具）
├── output/              # 生成的方案文件（自动创建）
├── .env                 # 环境变量（不纳入版本控制）
└── requirements.txt
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

创建 `.env` 文件：

```env
ANTHROPIC_BASE_URL=<your_api_base_url>
ANTHROPIC_AUTH_TOKEN=<your_api_key>
```

### 3. 运行

```bash
python main.py "设计一个分布式任务调度系统"
```

程序会逐步输出每轮的方案内容和评审结果，最终显示通过状态和保存路径。

## 环境变量

| 变量 | 说明 |
|------|------|
| `ANTHROPIC_BASE_URL` | LLM API 基础地址 |
| `ANTHROPIC_AUTH_TOKEN` | API 密钥（多个用逗号分隔，取第一个） |

## 教程

- [LangChain + LangGraph 简易教程](./LANGCHAIN_LANGGRAPH_TUTORIAL.md)
