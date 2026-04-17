import json
import re

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage

from prompts import REVIEWER_SYSTEM_PROMPT
from state import ReviewState


def _extract_json(text: str) -> dict:
    """从 LLM 回复中提取 JSON（兼容 markdown 代码块包裹的情况）。"""
    match = re.search(r"```(?:json)?\s*\n?(.*?)\n?```", text, re.DOTALL)
    candidate = match.group(1).strip() if match else text.strip()
    return json.loads(candidate)


def create_reviewer_node(llm: BaseChatModel):
    """返回 reviewer 节点函数：对方案进行评审并解析 JSON 结果。"""

    _json_instruction = (
        "\n\n请严格以如下 JSON 格式返回评审结果，不要输出其他内容：\n"
        '{"approved": true或false, "comment": "评审意见"}'
    )

    def reviewer_node(state: ReviewState) -> dict:
        user_content = f"请评审以下技术方案：\n\n{state['proposal']}"

        messages = [
            SystemMessage(content=REVIEWER_SYSTEM_PROMPT + _json_instruction),
            HumanMessage(content=user_content),
        ]
        response = llm.invoke(messages)

        try:
            result = _extract_json(response.content)
            approved = bool(result["approved"])
            comment = str(result["comment"])
        except (json.JSONDecodeError, KeyError) as e:
            # JSON 解析失败时，视为不通过，把原始回复作为意见
            approved = False
            comment = f"[评审结果解析失败: {e}]\n原始回复：{response.content}"

        return {
            "approved": approved,
            "review_comment": comment,
        }

    return reviewer_node
