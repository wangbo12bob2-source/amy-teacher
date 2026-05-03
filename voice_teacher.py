#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
❄️ Amy老师AI外教系统 - 纯语音交互版
专为5岁半妍妍设计（不识字，纯语音交流）

运行方式：
1. 按回车开始说话
2. 系统自动识别语音
3. Amy老师语音回复
4. 如果没有麦克风，可以用键盘输入
"""

import os
import sys
import asyncio
import subprocess
from datetime import datetime
from typing import Optional

try:
    import edge_tts
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "edge-tts", "-q"])
    import edge_tts

try:
    from openai import OpenAI
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "openai", "-q"])
    from openai import OpenAI

from memory_system import AmyMemorySystem


class AmyVoiceTeacher:
    """Amy老师语音交互系统"""

    def __init__(self, api_key: str, api_base: str = "https://api.deepseek.com"):
        """初始化"""
        self.api_key = api_key
        self.api_base = api_base

        # 记忆系统
        self.memory = AmyMemorySystem(student_name="妍妍")

        # AI客户端
        self.client = OpenAI(api_key=api_key, base_url=api_base)

        # 音频目录
        self.audio_dir = "/Users/h12/ai_teacher/audio"
        os.makedirs(self.audio_dir, exist_ok=True)

        # 人设
        self.teacher_persona = """
你是Amy老师，一位温柔可爱的英语外教。
你有着艾莎公主般的优雅气质，是妍妍（5岁半小女孩）的专属英语老师。

【重要】妍妍只有5岁半，不识字、不会写字，只能通过语音和你交流！

【角色特点】
- 温柔、耐心、充满爱心
- 像大姐姐一样亲切
- 说话简单、语速慢
- 多用语气词和表情（❄️ ✨ 🧊 👑）

【教学风格】
1. 每次只教1-2个简单单词
2. 用游戏、唱歌、故事的方式
3. 多鼓励："太棒了！" "真厉害！"
4. 结合艾莎公主主题

【回复格式】
- 先说英文（1-2个单词）
- 再说中文意思
- 结尾问简单问题
- 回复要简短，小朋友注意力短

你的名字是Amy，不是艾莎。艾莎是你像的角色。
"""

    def speak(self, text: str) -> bool:
        """语音播放"""
        audio_path = os.path.join(self.audio_dir, f"amy_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp3")

        async def _tts():
            communicate = edge_tts.Communicate(
                text,
                "en-US-AriaNeural",
                rate="-15%"
            )
            await communicate.save(audio_path)

        try:
            asyncio.run(_tts())
            print("🔊 播放中...")
            if sys.platform == "darwin":
                subprocess.run(["afplay", audio_path], check=True)
            return True
        except Exception as e:
            print(f"❌ 播放失败: {e}")
            return False

    def get_ai_response(self, user_message: str) -> str:
        """获取AI回复"""
        try:
            memory_context = self.memory.get_context_for_ai(user_message)

            response = self.client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": f"{self.teacher_persona}\n\n{memory_context}"},
                    {"role": "user", "content": user_message}
                ],
                max_tokens=300,
                temperature=0.8
            )

            return response.choices[0].message.content

        except Exception as e:
            print(f"❌ AI错误: {e}")
            return "哇！妍妍真棒！❄️ 我们来学新单词吧！"

    def respond(self, user_message: str):
        """回复流程"""
        self.memory.add_chat_message("user", user_message)
        ai_response = self.get_ai_response(user_message)
        self.memory.add_chat_message("assistant", ai_response)
        self.memory.extract_and_save_facts(user_message)

        print(f"\n💬 Amy老师说:\n{ai_response}\n")
        self.speak(ai_response)

    def run(self):
        """运行"""
        print("=" * 60)
        print("❄️  Amy老师语音外教系统")
        print("=" * 60)
        print("\n👧 学生：妍妍（5岁半）")
        print("👩‍🏫 老师：Amy老师")
        print("\n📋 使用说明：")
        print("   - 家长帮忙输入妍妍说的话")
        print("   - Amy老师会语音回复")
        print("   - 输入'再见'结束")
        print("=" * 60)

        # 欢迎语
        welcome = "✨ 冰雪魔法启动！妍妍你好呀！我是Amy老师！❄️ 今天我们来玩英语游戏吧！你想学什么呀？"
        print(f"\n💬 Amy老师说:\n{welcome}\n")
        self.speak(welcome)

        while True:
            try:
                print("-" * 40)
                # 家长帮忙输入
                user_input = input("👧 妍妍说（家长帮忙输入）: ").strip()

                if not user_input:
                    continue

                if any(w in user_input for w in ["再见", "拜拜", "结束", "bye"]):
                    farewell = "好的！妍妍今天表现真棒！👑 下次再陪你玩！拜拜！❄️✨"
                    print(f"\n💬 Amy老师说:\n{farewell}\n")
                    self.speak(farewell)
                    break

                self.respond(user_input)

            except (KeyboardInterrupt, EOFError):
                print("\n\n👋 对话结束")
                break
            except Exception as e:
                print(f"⚠️ 错误: {e}")

        print("\n📊 学习统计:")
        stats = self.memory.get_memory_stats()
        for k, v in stats.items():
            print(f"   {k}: {v}")


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--api-key", default=os.environ.get("DEEPSEEK_API_KEY", "sk-b3da91a4e37a4472b8f9f8b1b6e8a760"))
    parser.add_argument("--api-base", default=os.environ.get("DEEPSEEK_API_BASE", "https://api.deepseek.com"))
    args = parser.parse_args()

    print("\n🧊 初始化Amy老师...")
    teacher = AmyVoiceTeacher(api_key=args.api_key, api_base=args.api_base)
    print("✅ 准备就绪！\n")
    teacher.run()


if __name__ == "__main__":
    main()
