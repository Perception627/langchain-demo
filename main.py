import os
import sys

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from graph import build_graph

load_dotenv()


def create_llm() -> ChatOpenAI:
    base_url = os.environ["ANTHROPIC_BASE_URL"].rstrip("/")
    api_key = os.environ["ANTHROPIC_AUTH_TOKEN"].split(",")[0].strip()
    return ChatOpenAI(
        model="glm-5-turbo",
        base_url=f"{base_url}/v1",
        api_key=api_key,
        temperature=0.7,
    )


def print_round(round_num: int, state: dict) -> None:
    print(f"\n{'=' * 50}")
    print(f"=== Round {round_num} ===")
    print(f"{'=' * 50}")

    print(f"\n[Writer] {'正在撰写方案...' if round_num == 1 else '根据评审意见修改方案...'}")
    print(f"--- 方案内容 ---")
    print(state["proposal"])

    print(f"\n[Reviewer] 正在评审...")
    print(f"--- 评审结果 ---")
    print(f"通过: {state['approved']}")
    print(f"意见: {state['review_comment']}")


def main() -> None:
    if len(sys.argv) < 2:
        print("用法: python main.py <技术主题>")
        print('示例: python main.py "设计一个高并发秒杀系统"')
        sys.exit(1)

    topic = sys.argv[1]
    llm = create_llm()
    graph = build_graph(llm)

    init_state = {
        "topic": topic,
        "proposal": "",
        "review_comment": "",
        "approved": False,
        "round": 1,
        "saved_path": "",
    }

    # 逐步执行并打印每轮结果
    current_state = init_state.copy()
    for output in graph.stream(init_state):
        # output 形如 {"writer": {...}} 或 {"reviewer": {...}}
        for node_name, node_output in output.items():
            current_state.update(node_output)

            if node_name == "reviewer":
                round_num = current_state["round"] - 1
                print_round(round_num, current_state)

            if node_name == "saver":
                print(f"\n[Saver] 正在保存方案...")
                if current_state.get("saved_path"):
                    print(f"方案已保存至: {current_state['saved_path']}")
                else:
                    print(f"保存失败，未获取到文件路径。")

    # 最终结果
    print(f"\n{'=' * 50}")
    print(f"=== 最终结果 ===")
    print(f"{'=' * 50}")
    status = "通过" if current_state["approved"] else f"未通过（已达到最大轮次 {current_state['round'] - 1}）"
    print(f"状态: {status}")
    print(f"总轮次: {current_state['round'] - 1}")
    if current_state.get("saved_path"):
        print(f"文件: {current_state['saved_path']}")


if __name__ == "__main__":
    main()
