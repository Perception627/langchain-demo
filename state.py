from typing import TypedDict


class ReviewState(TypedDict):
    topic: str            # 用户输入的技术主题
    proposal: str         # 当前方案内容
    review_comment: str   # 评审意见
    approved: bool        # 是否通过
    round: int            # 当前轮次（从 1 开始）
    saved_path: str       # 保存文件的路径（空表示未保存）
