# -*- coding: utf-8 -*-
from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

# 替换为你飞书机器人的 Webhook 地址
FEISHU_URL = "https://open.feishu.cn/open-apis/bot/v2/hook/1c4ef1d6-8422-435d-848b-6d0b6b9480d2"


@app.route('/webhook', methods=['POST'])
def handle_gitlab():
    data = request.json
    event_type = data.get("object_kind")

    if event_type == "merge_request":
        # 提取关键信息
        attr = data.get("object_attributes", {})
        proj = data.get("project", {})
        user = data.get("user", {}).get("name")

        # 构造飞书富文本内容
        payload = {
            "msg_type": "post",
            "content": {
                "post": {
                    "zh_cn": {
                        "title": f"GitLab MR 通知: {proj.get('name')}",
                        "content": [
                            [
                                {"tag": "text", "text": "📌 标题: "},
                                {"tag": "text", "text": attr.get('title')}
                            ],
                            [
                                {"tag": "text", "text": "👤 操作者: "},
                                {"tag": "text", "text": user}
                            ],
                            [
                                {"tag": "text", "text": "🌿 分支: "},
                                {"tag": "text", "text": f"{attr.get('source_branch')} -> {attr.get('target_branch')}"}
                            ],
                            [
                                {"tag": "text", "text": "📊 状态: "},
                                {"tag": "text", "text": f"[{attr.get('state').upper()}]"}
                            ],
                            [
                                {"tag": "text", "text": "📝 描述: "},
                                {"tag": "text", "text": attr.get('description', '无')}
                            ],
                            [
                                {"tag": "a", "text": "🚀 查看 Merge Request 详情", "href": attr.get('url')}
                            ],
                            [
                                {"tag": "text", "text": "🔔 提醒谁: "},
                                # 如果要 @ 所有人，user_id 填 "all"
                                {"tag": "at", "user_id": "3447c4e2", "user_name": "胡欢"},
                                # 如果要 @ 特定人，填入对方的 open_id (例如 ou_xxx)
                                # {"tag": "at", "user_id": "ou_123456", "user_name": "张三"}
                            ]
                        ]
                    }
                }
            }
        }
        requests.post(FEISHU_URL, json=payload)

    return jsonify({"status": "success"}), 200


if __name__ == '__main__':
    # 确保在服务器上运行时，host设置为 0.0.0.0
    app.run(host='0.0.0.0', port=5000)