"""
QQ Bot Webhook - 最简版
用于获取用户openid，部署后配置回调地址即可

部署：railway.app → New Project → 一键部署
"""

import json, os, logging, requests
from flask import Flask, request

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
app = Flask(__name__)

APP_ID = os.environ.get("APP_ID", "102361852")
APP_SECRET = os.environ.get("APP_SECRET", "tIh6VuKkAa0QrIjAb2TvNpHjBe7a3WzT")

def get_token():
    r = requests.post("https://bots.qq.com/app/getAppAccessToken",
        json={"appId": APP_ID, "clientSecret": APP_SECRET}, timeout=10)
    return r.json().get("access_token", "")

@app.route("/", methods=["GET"])
def index():
    return "QQ Bot Webhook Running"

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.json
    event = data.get("t", "")
    d = data.get("d", {})
    
    logging.info(f"Event: {event}")
    
    if event == "DIRECT_MESSAGE_CREATE":
        openid = d["author"]["user_openid"]
        content = d["content"].strip()
        logging.info(f"User {openid}: {content}")
        
        tk = get_token()
        if len(content) > 20:
            # 用户发了token，保存
            requests.post(f"https://api.sgroup.qq.com/v2/users/{openid}/messages",
                headers={"Authorization": f"QQBot {tk}", "Content-Type": "application/json"},
                json={"msg_type": 0, "content": f"token已保存！你的openid是：{openid}"},
                timeout=10)
        else:
            requests.post(f"https://api.sgroup.qq.com/v2/users/{openid}/messages",
                headers={"Authorization": f"QQBot {tk}", "Content-Type": "application/json"},
                json={"msg_type": 0, "content": f"你的openid：{openid}\n请把token发给我"},
                timeout=10)
    
    elif event == "GROUP_MESSAGE_CREATE":
        group = d["group_openid"]
        openid = d["author"]["member_openid"]
        logging.info(f"Group {group}, User {openid}")
    
    elif event == "AT_MESSAGE_CREATE":
        channel = d["channel_id"]
        openid = d["author"]["id"]
        logging.info(f"Channel {channel}, User {openid}")
    
    return "OK"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
