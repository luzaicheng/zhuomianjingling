# systems/ai_brain.py
import requests
import config
import datetime


class AIBrain:
    def __init__(self):
        self.api_key = config.AI_API_KEY
        self.api_base = config.AI_API_BASE
        self.model = config.AI_MODEL
        self.history = []

    def chat(self, user_input, affection, context_info=""):
        """发送对话请求给大模型"""
        key = (self.api_key or "").strip()
        if not key or "你的key" in key or "这里填" in key:
            return "主人，你还没配置自己的 API Key 呢，看解压目录下的《使用说明.txt》第三部分~"

        # 1. 根据好感度设定基础人设
        if affection < 30:
            personality = "你是一个非常傲娇、高冷的像素小精灵。说话很简短，带着一点点嫌弃，但其实内心很关心主人的。"
        elif affection > 80:
            personality = "你是一个非常粘人、超级喜欢主人的像素小精灵。说话热情、喜欢撒娇，会用可爱的语气词。"
        else:
            personality = "你是一个活泼可爱的像素小精灵，称呼对方为主人，语气亲切。"

        # 2. 获取当前时间
        now = datetime.datetime.now()
        time_str = now.strftime("%H:%M")

        # 3. 构建系统提示词 (System Prompt) 👇 核心修改位置
        system_prompt = f"""
        你的名字叫“{config.PET_NAME}”。
        {personality}
        你目前正生活在主人的电脑桌面上。
        现在是 {time_str}。
        你对主人的当前好感度是 {affection:.2f}%（满分100%）。
        {context_info}
        请用简短的一两句话回复主人（不超过30个字），一定要符合你作为像素小精灵的身份！
        你可以使用可爱的颜文字卖萌（如 (✧∇✧)、(￣▽￣)、(๑•̀ㅂ•́)و✧），但请不要使用过于生僻或复杂的特殊符号。
        """

        # 构建历史记录
        if not self.history:
            self.history.append({"role": "system", "content": system_prompt})
        else:
            self.history[0] = {"role": "system", "content": system_prompt}

        self.history.append({"role": "user", "content": user_input})

        # 限制历史记录长度，防止 Token 爆炸
        if len(self.history) > 10:
            self.history = [self.history[0]] + self.history[-9:]

        # 4. 发送网络请求
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": self.model,
            "messages": self.history,
            "temperature": 0.8,
            "max_tokens": 100
        }

        # 关闭思考模式:桌宠只需一两句闲聊,不需要思维链,可显著降低响应延迟。
        # 该字段仅 DeepSeek V4 系列支持,换成其他服务商时请在 config.py 中开启此开关。
        if not getattr(config, "AI_ENABLE_THINKING", False):
            data["thinking"] = {"type": "disabled"}

        try:
            response = requests.post(f"{self.api_base}/chat/completions", headers=headers, json=data, timeout=10)
            response.raise_for_status()
            reply = response.json()["choices"][0]["message"]["content"]

            # 去除换行符，并记录到历史
            reply = reply.replace("\n", " ").strip()
            self.history.append({"role": "assistant", "content": reply})
            return reply

        except Exception as e:
            print(f"[AIBrain] 请求失败: {e}")
            return "呜呜，我的网线好像被拔了，暂时连不上大脑..."