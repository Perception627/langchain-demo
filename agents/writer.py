from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage

from prompts import WRITER_SYSTEM_PROMPT
from state import ReviewState


def create_writer_node(llm: BaseChatModel):
    """返回 writer 节点函数：首轮撰写方案，后续根据评审意见修改。"""

    def writer_node(state: ReviewState) -> dict:
        current_round = state["round"]

        if current_round == 1:
            user_content = f"请为以下主题撰写技术方案：{state['topic']}"
        else:
            user_content = (
                f"根据评审意见修改方案。\n"
                f"当前方案：\n{state['proposal']}\n\n"
                f"评审意见：\n{state['review_comment']}"
            )

        messages = [
            SystemMessage(content=WRITER_SYSTEM_PROMPT),
            HumanMessage(content=user_content),
        ]
        response = llm.invoke(messages)

        return {
            "proposal": response.content,
            "round": current_round + 1,
        }

    return writer_node
