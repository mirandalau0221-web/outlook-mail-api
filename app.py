import os
from flask import Flask, request, jsonify
import imaplib
import email
import re
from email.header import decode_header

app = Flask(__name__)

# 从环境变量读取（Railway 中设置）
EMAIL = os.environ.get("EMAIL", "vknnlat20732@outlook.com")
PASSWORD = os.environ.get("PASSWORD", "")

@app.route('/api/html')
def read_mail():
    mail_addr = request.args.get('mail', '')
    req_type = request.args.get('type', 'text')
    
    try:
        # 连接 Outlook IMAP 服务器
        print(f"正在连接 Outlook IMAP，邮箱: {EMAIL}")
        imap = imaplib.IMAP4_SSL("outlook.office365.com", 993)
        imap.login(EMAIL, PASSWORD)
        imap.select("inbox")
        print("登录成功！")
        
        # 搜索未读邮件
        _, messages = imap.search(None, "UNSEEN")
        mail_ids = messages[0].split()
        
        if not mail_ids:
            print("没有新邮件")
            return "No new emails", 200
            
        # 获取最新一封邮件
        latest_id = mail_ids[-1]
        print(f"找到邮件，ID: {latest_id}")
        _, msg_data = imap.fetch(latest_id, "(RFC822)")
        msg = email.message_from_bytes(msg_data[0][1])
        
        # 提取邮件主题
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
        
        # 提取验证码（6位数字）
        code_match = re.search(r'\b\d{6}\b', body)
        verification_code = code_match.group(0) if code_match else ""
        
        # 标记邮件为已读
        imap.store(latest_id, '+FLAGS', '\\Seen')
        imap.logout()
        
        # 返回结果
        if req_type == 'text':
            if verification_code:
                return verification_code, 200
            else:
                return "No code found", 200
        else:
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
    return f"Outlook 收信 API 运行中！<br>邮箱: {EMAIL}<br>调用格式: /api/html?type=text&mail=您的邮箱"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8888)
