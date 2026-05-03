from flask import Flask, request, jsonify
import imaplib
import email
import re
from email.header import decode_header

app = Flask(__name__)

# ==================== 配置您的 Outlook 邮箱 ====================
EMAIL = "vknnlat20732@outlook.com"      # 您的邮箱
PASSWORD = "fc302792"                    # 您的密码（如果开了双重验证，用应用专用密码）
# ===========================================================

@app.route('/api/html')
def read_mail():
    """
    Manus.im 调用格式：
    http://您的服务器地址/api/html?type=text&mail=vknnlat20732@outlook.com
    """
    mail_addr = request.args.get('mail', '')
    req_type = request.args.get('type', 'text')

    try:
        # 1. 连接 Outlook IMAP 服务器
        print("正在连接 Outlook IMAP...")
        imap = imaplib.IMAP4_SSL("outlook.office365.com", 993)
        imap.login(EMAIL, PASSWORD)
        imap.select("inbox")  # 选择收件箱
        print("登录成功！")

        # 2. 搜索未读邮件（只获取最新的）
        _, messages = imap.search(None, "UNSEEN")
        mail_ids = messages[0].split()

        if not mail_ids:
            print("没有新邮件")
            return "No new emails", 200

        # 3. 获取最新一封邮件
        latest_id = mail_ids[-1]
        print(f"找到邮件，ID: {latest_id}")
        _, msg_data = imap.fetch(latest_id, "(RFC822)")
        msg = email.message_from_bytes(msg_data[0][1])

        # 4. 提取邮件主题和正文
        subject = decode_header(msg["Subject"])[0][0]
        if isinstance(subject, bytes):
            subject = subject.decode()

        # 提取正文
        body = ""
        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                if content_type in ["text/plain", "text/html"]:
                    try:
                        body = part.get_payload(decode=True).decode('utf-8', errors='ignore')
                        break
                    except:
                        pass
        else:
            body = msg.get_payload(decode=True).decode('utf-8', errors='ignore')

        print(f"邮件主题: {subject}")
        print(f"邮件正文前200字: {body[:200]}")

        # 5. 提取验证码（6位数字）
        code_match = re.search(r'\b\d{6}\b', body)
        verification_code = code_match.group(0) if code_match else ""

        # 标记邮件为已读（可选）
        imap.store(latest_id, '+FLAGS', '\\Seen')

        # 关闭连接
        imap.logout()

        # 6. 返回结果给 Manus.im
        if req_type == 'text':
            # 返回纯文本格式（Manus.im 需要的格式）
            if verification_code:
                return verification_code, 200
            else:
                return "No code found", 200
        else:
            # 返回 JSON 格式
            return jsonify({
                "email": mail_addr,
                "code": verification_code,
                "subject": subject,
                "from": str(msg["From"]),
                "body": body[:500]
            })

    except Exception as e:
        print(f"错误: {str(e)}")
        return f"Error: {str(e)}", 500

@app.route('/')
def home():
    return "Outlook 收信 API 服务运行中！<br>调用格式: /api/html?type=text&mail=您的邮箱"

if __name__ == '__main__':
    # 生产环境不要用 debug=True
    app.run(host='0.0.0.0', port=8888)
