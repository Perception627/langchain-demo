import json
import os
import re
from datetime import datetime

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool

from state import ReviewState


@tool
def save_proposal(topic: str, proposal: str, review_comment: str) -> str:
    """将通过评审的技术方案保存为 Markdown 文件。

    Args:
        topic: 技术主题
        proposal: 方案正文
        review_comment: 最终评审意见

    Returns:
        保存的文件路径
    """
    output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output")
    os.makedirs(output_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_name = topic[:20].replace(" ", "_").replace("/", "_")
    filename = f"{safe_name}_{timestamp}.md"
    filepath = os.path.join(output_dir, filename)

    content = (
        f"# 技术方案：{topic}\n\n"
        f"> 保存时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        f"---\n\n"
        f"{proposal}\n\n"
        f"---\n\n"
        f"## 最终评审意见\n\n{review_comment}\n"
    )
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)

    return filepath


def _extract_json(text: str) -> dict:
    match = re.search(r"```(?:json)?\s*\n?(.*?)\n?```", text, re.DOTALL)
    candidate = match.group(1).strip() if match else text.strip()
    return json.loads(candidate)


def create_saver_node(llm: BaseChatModel):
    """返回 saver 节点函数：通过 LLM 生成 tool 参数，再调用 save_proposal。

    由于内部网关不支持 OpenAI tool_call 协议，
    这里用 prompt 引导 LLM 输出 JSON 格式的 tool 参数，然后手动解析并调用。
    """
    _tool_schema = json.dumps(save_proposal.args_schema.schema(), ensure_ascii=False, indent=2)

    def saver_node(state: ReviewState) -> dict:
        messages = [
            SystemMessage(content=(
                "你是一个助手，负责调用工具保存技术方案。\n"
                "你可以调用以下工具：\n\n"
                f"工具名：save_proposal\n"
                f"参数 schema：\n{_tool_schema}\n\n"
                "请以如下 JSON 格式输出工具调用参数，不要输出其他内容：\n"
                '{"topic": "...", "proposal": "...", "review_comment": "..."}\n\n'
                "注意：proposal 字段请填写 '[USE_STATE]' 即可，系统会自动填充完整方案正文。"
            )),
            HumanMessage(content=(
                f"请调用 save_proposal 工具保存方案：\n"
                f"主题：{state['topic']}\n"
                f"评审意见：{state['review_comment']}\n"
                f"方案字数：{len(state['proposal'])} 字"
            )),
        ]
        response = llm.invoke(messages)

        try:
            args = _extract_json(response.content)
            # proposal 正文必须从 state 取，不让 LLM 回显
            args["proposal"] = state["proposal"]
            saved_path = save_proposal.invoke(args)
        except (json.JSONDecodeError, KeyError, TypeError):
            # JSON 解析失败时，直接用 state 数据调用
            saved_path = save_proposal.invoke({
                "topic": state["topic"],
                "proposal": state["proposal"],
                "review_comment": state["review_comment"],
            })

        return {"saved_path": saved_path}

    return saver_node
