from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

# 【关键配置】填入你飞书机器人的 Webhook 地址
FEISHU_URL = "https://open.feishu.cn/open-apis/bot/v2/hook/1c4ef1d6-8422-435d-848b-6d0b6b9480d2"


@app.route('/webhook', methods=['POST'])
def handle_gitlab():
    data = request.json
    event_type = data.get("object_kind")

    # 初始化消息内容
    msg_text = ""

    # 1. 处理 Merge Request 事件
    if event_type == "merge_request":
        obj = data.get("object_attributes", {})
        msg_text = (
            f"💠 **新合并请求**\n"
            f"项目: {data['project']['name']}\n"
            f"标题: {obj.get('title')}\n"
            f"作者: {data['user']['name']}\n"
            f"链接: [点击查看]({obj.get('url')})"
        )

    # 2. 处理 Pipeline 事件 (针对你看到的 Pending/Stuck)
    elif event_type == "pipeline":
        obj = data.get("object_attributes", {})
        status = obj.get("status")
        # 只有在失败、卡住或成功时通知，避免 Pending 刷屏
        if status in ["failed", "success", "stuck"]:
            msg_text = (
                f"🚀 **Pipeline 状态更新**\n"
                f"项目: {data['project']['name']}\n"
                f"分支: {obj.get('ref')}\n"
                f"状态: **{status.upper()}**\n"
                f"详情: [查看流水线]({data['project']['web_url']}/-/pipelines/{obj.get('id')})"
            )

    # 发送给飞书 (必须包含 msg_type)
    if msg_text:
        payload = {
            "msg_type": "markdown",
            "content": {
                "child_config": {},
                "text": msg_text
            }
        }
        requests.post(FEISHU_URL, json=payload)

    return jsonify({"status": "success"}), 200


if __name__ == '__main__':
    # 允许公网访问，端口 5000
    app.run(host='0.0.0.0', port=5000)