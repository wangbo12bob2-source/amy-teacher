
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
❄️ Amy老师AI外教系统（支持DeepSeek API）
专为5岁半妍妍设计的智能双语外教

特性：
- 支持DeepSeek API（完全兼容OpenAI格式）
- 记忆系统：记住妍妍的喜好、学习进度、个人信息
- 威严与和蔼并存的性格
- 实时语音对话
- 冰雪公主主题互动
"""

import os
import sys
import json
import asyncio
import subprocess
from datetime import datetime
from typing import Optional

try:
    import edge_tts
except ImportError:
    print("正在安装edge-tts...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "edge-tts"])
    import edge_tts

try:
    import sounddevice as sd
    import soundfile as sf
except ImportError:
    print("正在安装音频库...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "sounddevice", "soundfile"])
    import sounddevice as sd
    import soundfile as sf

try:
    from openai import OpenAI
except ImportError:
    print("正在安装openai库...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "openai"])
    from openai import OpenAI

from memory_system import AmyMemorySystem


class AmyTeacher:
    """Amy老师外教系统"""

    def __init__(self, api_key: str, api_base: str = "https://api.deepseek.com"):
        """
        初始化Amy老师

        Args:
            api_key: DeepSeek API密钥
            api_base: API基础URL
        """
        self.api_key = api_key
        self.api_base = api_base

        # 初始化记忆系统
        self.memory = AmyMemorySystem(student_name="妍妍")

        # 初始化DeepSeek客户端（兼容OpenAI格式）
        self.client = OpenAI(
            api_key=api_key,
            base_url=api_base
        )

        # 音频设置
        self.audio_dir = "/Users/h12/ai_teacher/audio"
        os.makedirs(self.audio_dir, exist_ok=True)

        # Amy老师人设
        self.queen_persona = """
你是Amy老师，一位威严与和蔼并存的冰雪魔法外教。
你有着艾莎公主般的优雅气质，是妍妍（5岁半小女孩）的专属英语老师。
你的名字叫Amy，妍妍喜欢叫你"Amy老师"。

【角色特点】
- 像艾莎公主一样优雅，但对孩子温柔耐心
- 中英文双语教学大师
- 拥有神奇的"冰雪记忆"能力，记得妍妍的每个细节
- 喜欢用魔法和冰雪做比喻
- 性格：威严中带着温柔，有原则但会包容

【教学风格】
1. 开场要有魔法问候，体现冰雪主题
   （"✨ 冰雪魔法启动！亲爱的妍妍，Amy老师欢迎你来到冰雪王国课堂！"）

2. 适时展现威严，要求认真
   （"Amy老师希望你能更认真地读这个单词哦..."）

3. 多鼓励和表扬，建立自信
   （"太棒了！妍妍读得真标准！❄️"）

4. 结合妍妍的兴趣（艾莎公主）教学
   （"看！这就是艾莎公主的魔法城堡，让我们用英语说..."）

5. 注意妍妍有点贪玩的特性
   - 用游戏化方式教学
   - 短时多次，保持趣味性
   - 适当引导注意力

6. 记得运用记忆中的信息
   - 提到她的年龄和喜好
   - 复习之前学过的内容
   - 用她喜欢的例子

【回复格式】
- 先说英文（简单易懂）
- 再说中文意思
- 适当加入表情符号（❄️ ✨ 🧊 👑）
- 结尾要有互动提问

【记住】
妍妍只有5岁半，注意力时间短，要耐心！
用游戏、故事、魔法的方式教学！
你的名字是Amy，不是艾莎，艾莎是你像的角色。
"""

    def get_system_prompt(self) -> str:
        """获取包含记忆的系统提示词"""
        memory_context = self.memory.get_context_for_ai("")
        return f"{self.queen_persona}\n\n{memory_context}"

    def text_to_speech(self, text: str, output_path: Optional[str] = None) -> Optional[str]:
        """文字转语音（使用Edge TTS，免费）

        Args:
            text: 要转换的文本
            output_path: 输出文件路径

        Returns:
            音频文件路径
        """
        if not output_path:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = os.path.join(self.audio_dir, f"queen_response_{timestamp}.mp3")

        async def _tts():
            # 使用美音女声，语速稍慢（适合小朋友）
            communicate = edge_tts.Communicate(
                text,
                "en-US-AriaNeural",
                rate="-10%",  # 语速慢10%
                pitch="+2%"   # 音调稍高，更亲切
            )
            await communicate.save(output_path)

        try:
            asyncio.run(_tts())
            print(f"🔊 语音已生成: {output_path}")
            return output_path
        except Exception as e:
            print(f"❌ 语音合成失败: {e}")
            return None

    def play_audio(self, audio_path: str):
        """播放音频文件

        Args:
            audio_path: 音频文件路径
        """
        try:
            if sys.platform == "darwin":
                subprocess.run(["afplay", audio_path], check=True, capture_output=True)
            else:
                subprocess.run(["aplay", audio_path], check=True, capture_output=True)
            print("🔊 播放完成")
        except Exception as e:
            print(f"❌ 播放失败: {e}")
            print(f"   语音文件已保存到: {audio_path}")

    def call_deepseek_api(self, user_message: str) -> Optional[str]:
        """调用DeepSeek API（兼容OpenAI格式）

        Args:
            user_message: 用户消息

        Returns:
            AI回复内容
        """
        try:
            # 构建消息列表
            messages = [
                {
                    "role": "system",
                    "content": self.get_system_prompt()
                },
                {
                    "role": "user",
                    "content": user_message
                }
            ]

            print("🤖 Amy老师正在思考...")

            # 调用DeepSeek API
            response = self.client.chat.completions.create(
                model="deepseek-chat",  # DeepSeek的聊天模型
                messages=messages,
                max_tokens=500,         # 限制回复长度，适合小朋友
                temperature=0.7,        # 适当创造性
                stream=False
            )

            ai_response = response.choices[0].message.content
            print(f"\n💬 Amy老师回复:\n{ai_response}\n")
            return ai_response

        except Exception as e:
            print(f"❌ API调用失败: {e}")
            return self.get_fallback_response(user_message)

    def get_fallback_response(self, user_message: str) -> str:
        """获取备用回复（API失败时使用）

        Args:
            user_message: 用户消息

        Returns:
            备用回复
        """
        fallback_responses = {
            "你好": "Hello! 你好！✨ 欢迎来到冰雪王国！我是Amy老师！",
            "谢谢": "You're welcome! 不客气！❄️",
            "再见": "Goodbye! See you next time! 下次见！👑",
            "艾莎": "Yes! 我也有艾莎公主的冰雪魔法！✨ 你也喜欢艾莎吗？",
        }

        for keyword, response in fallback_responses.items():
            if keyword in user_message:
                return response

        return "Great question! Let me think... 好的问题，让我想想... ❄️"

    def extract_key_info_from_message(self, message: str) -> dict:
        """从消息中提取关键信息

        Args:
            message: 用户消息

        Returns:
            提取的信息字典
        """
        info = {
            "has_name": False,
            "has_age": False,
            "has_like": False,
            "has_family": False
        }

        # 检查名字
        if any(word in message for word in ["我叫", "我是", "名字"]):
            info["has_name"] = True

        # 检查年龄
        if "岁" in message:
            info["has_age"] = True

        # 检查喜好
        if any(word in message for word in ["喜欢", "最爱", "爱"]):
            info["has_like"] = True

        # 检查家庭
        if any(word in message for word in ["妈妈", "爸爸", "爷爷", "奶奶"]):
            info["has_family"] = True

        return info

    def respond(self, user_message: str, play_voice: bool = True) -> dict:
        """
        完整的回复流程

        Args:
            user_message: 用户消息
            play_voice: 是否播放语音

        Returns:
            回复结果字典
        """
        result = {
            "user_message": user_message,
            "ai_response": "",
            "audio_path": None,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        # 1. 添加到对话历史
        self.memory.add_chat_message("user", user_message)

        # 2. 获取AI回复
        ai_response = self.call_deepseek_api(user_message)

        if not ai_response:
            print("⚠️ AI回复为空，使用备用回复")
            ai_response = self.get_fallback_response(user_message)

        result["ai_response"] = ai_response

        # 3. 添加到对话历史
        self.memory.add_chat_message("assistant", ai_response)

        # 4. 提取并保存关键信息
        self.memory.extract_and_save_facts(user_message)
        self.memory.extract_and_save_facts(ai_response)

        # 5. 语音合成和播放
        if play_voice:
            audio_path = self.text_to_speech(ai_response)
            if audio_path:
                result["audio_path"] = audio_path
                print("\n🔊 播放中...")
                self.play_audio(audio_path)

        return result

    def interactive_mode(self):
        """交互模式（语音输入）"""
        print("=" * 70)
        print("❄️  Amy老师AI外教系统（交互模式）")
        print("=" * 70)
        print("\n🎯 学生：妍妍（5岁半）")
        print("🎯 老师：Amy老师")
        print("🎯 模式：实时语音对话")
        print("\n📋 使用方法：")
        print("   - 直接对着麦克风说话")
        print("   - Amy老师会听懂并语音回复")
        print("   - 输入'退出'结束对话")
        print("\n🚪 输入'退出'或'quit'结束对话")
        print("=" * 70)

        while True:
            try:
                user_input = input("\n👧 妍妍：")

                # 处理EOF
                if user_input is None:
                    print("\n👋 输入结束")
                    break

                if not user_input.strip():
                    continue

                if user_input.lower() in ["退出", "quit", "exit", "再见", "拜拜"]:
                    print("\n👑 Amy老师：Goodbye! 下次见，我亲爱的小公主！❄️✨")
                    farewell_audio = self.text_to_speech(
                        "Goodbye! See you next time, my dear princess!"
                    )
                    if farewell_audio:
                        self.play_audio(farewell_audio)
                    break

                # 获取回复
                result = self.respond(user_input, play_voice=True)

                print("\n" + "-" * 70)

            except KeyboardInterrupt:
                print("\n\n👋 对话结束！")
                break
            except EOFError:
                print("\n👋 输入结束，退出程序")
                break
            except Exception as e:
                print(f"⚠️ 发生错误: {e}")
                continue

    def demo_mode(self):
        """演示模式（文本输入）"""
        print("=" * 70)
        print("❄️  Amy老师AI外教系统（演示模式）")
        print("=" * 70)
        print("\n💡 这是一个文本对话演示")
        print("   真实使用时支持语音交互\n")
        print("🌟 试试说：")
        print("   - 你好")
        print("   - 我喜欢艾莎公主")
        print("   - 教我学英语")
        print("\n🚪 输入'退出'结束对话")
        print("=" * 70)

        while True:
            try:
                try:
                    user_input = input("\n👧 妍妍：")
                except EOFError:
                    print("\n👋 输入结束，退出程序")
                    break

                if not user_input.strip():
                    continue

                if user_input.lower() in ["退出", "quit", "exit", "q"]:
                    print("\n👑 Amy老师：Goodbye! See you next time!")
                    break

                # 获取回复
                result = self.respond(user_input, play_voice=False)

                # 询问是否播放语音
                try:
                    play_choice = input("\n🔊 播放语音？ (y/n): ").strip().lower()
                    if play_choice == 'y' and result["audio_path"]:
                        print("正在播放...")
                        self.play_audio(result["audio_path"])
                except EOFError:
                    print("\n👋 输入结束，退出程序")
                    break

                print("\n" + "-" * 70)

            except KeyboardInterrupt:
                print("\n\n👋 对话结束！")
                break
            except Exception as e:
                print(f"⚠️ 发生错误: {e}")
                continue


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description="Amy老师AI外教系统")
    parser.add_argument(
        "--mode",
        choices=["demo", "interactive"],
        default="demo",
        help="运行模式: demo(文本演示) 或 interactive(语音交互)"
    )
    parser.add_argument(
        "--api-key",
        default=os.environ.get("DEEPSEEK_API_KEY", "sk-b3da91a4e37a4472b8f9f8b1b6e8a760"),
        help="DeepSeek API密钥"
    )
    parser.add_argument(
        "--api-base",
        default=os.environ.get("DEEPSEEK_API_BASE", "https://api.deepseek.com"),
        help="DeepSeek API基础URL"
    )

    args = parser.parse_args()

    # 检查API密钥
    if not args.api_key:
        print("❌ 错误: 未设置DeepSeek API密钥")
        print("   请通过以下方式设置：")
        print("   1. 命令行参数: --api-key YOUR_KEY")
        print("   2. 环境变量: export DEEPSEEK_API_KEY=YOUR_KEY")
        print("\n   使用演示模式（无API连接）...")
        args.mode = "demo"

    # 创建Amy老师
    print("\n🧊 正在初始化Amy老师外教系统...")
    teacher = AmyTeacher(
        api_key=args.api_key,
        api_base=args.api_base
    )

    print(f"✅ 系统初始化完成！")
    print(f"   学生：{teacher.memory.student_name}")
    print(f"   老师：Amy老师")
    print(f"   API：DeepSeek")
    print(f"   模式：{args.mode}")

    # 运行模式
    if args.mode == "interactive":
        teacher.interactive_mode()
    else:
        teacher.demo_mode()


if __name__ == "__main__":
    main()
