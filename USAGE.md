
# 🧊 艾莎女王AI外教系统 - 使用指南

## 🎯 系统概述

专为5岁半妍妍设计的AI外教系统，具备以下特点：

- ✅ **DeepSeek AI驱动**：使用DeepSeek-chat模型，中文能力强
- ✅ **记忆系统**：记住妍妍的名字、喜好、学习进度
- ✅ **艾莎主题**：冰雪魔法女王老师形象
- ✅ **中英文双语**：纯正英文 + 中文解释
- ✅ **性格设定**：威严与和蔼并存，恩威并施
- ✅ **语音支持**：Edge TTS免费语音合成

## 📦 目录结构

```
ai_teacher/
├── teacher_queen.py       # 主程序（完整功能）
├── memory_system.py       # 记忆管理系统
├── requirements.txt       # 依赖列表
├── student_profile.json   # 学生档案（自动生成）
├── learning_progress.json # 学习进度（自动生成）
└── memory_db/
    └── memories.json      # 长期记忆数据库
```

## ⚡ 快速开始

### 1. 安装依赖

```bash
cd /Users/h12/ai_teacher
pip install openai edge-tts scikit-learn langchain langchain-community
```

### 2. 设置API密钥

```bash
# DeepSeek API密钥（已内置）
# 如果想用其他密钥，可以环境变量设置
export DEEPSEEK_API_KEY="your_key_here"
```

**当前配置**：
- API Key: `sk-b3da91a4e37a4472b8f9f8b1b6e8a760`
- API URL: `https://api.deepseek.com`
- Model: `deepseek-chat`

### 3. 运行系统

#### 演示模式（推荐开始）

```bash
python teacher_queen.py --mode demo
```

**特点**：
- 文本输入/输出
- 无需麦克风
- 适合测试
- 可以查看AI思考过程

**示例对话**：
```
👧 妍妍：老师好
🤖 艾莎老师正在思考...

💬 艾莎老师回复：
✨ Good morning, my little snowflake!
早上好，我的小雪花！❄️

Welcome to Arendelle English Class!
欢迎来到阿伦戴尔英语课堂！

🔊 播放语音？ (y/n): y
```

#### 交互模式（语音对话）

```bash
python teacher_queen.py --mode interactive
```

**特点**：
- 实时语音输入
- AI语音回复自动播放
- 完整对话体验
- 需要麦克风

## 🎭 艾莎女王人设

### 性格特点

```
✨ 优雅的女王风范
👑 威严但不高高在上
💕 对孩子温柔耐心
📚 中英文双语大师
🧊 拥有冰雪魔法
🎯 恩威并施，有原则性
```

### 教学风格

1. **魔法开场**
   ```
   ✨ 冰雪魔法启动！
   Dear little princess, welcome to our class!
   ```

2. **适时威严**
   ```
   As your queen teacher, I expect you to...
   作为女王老师，我希望你能...
   ```

3. **温柔鼓励**
   ```
   Wonderful! You're doing great! ❄️✨
   太棒了！你做得真好！
   ```

4. **个性化教学**
   - 提及之前的学习
   - 用孩子喜欢的例子
   - 结合艾莎主题

### 典型对话示例

```
孩子：老师好

艾莎：✨ Good morning, my little snowflake Yanyan!
     早上好，我的小雪花妍妍！❄️

     Do you remember what we learned yesterday?
     你还记得昨天学了什么吗？

     Let's review "apple" together! 🍎
     让我们一起复习"apple"！
```

## 🧠 记忆系统详解

### 记忆类型

#### 1. 事实记忆（Fact）
```
- 姓名：妍妍
- 年龄：5岁半
- 性别：女
```

#### 2. 喜好记忆（Preference）
```
- 喜欢艾莎公主
- 喜欢的颜色
- 喜欢的食物
```

#### 3. 学习记忆（Learning）
```
- 已学单词：apple, banana, red, blue
- 已完成主题：颜色、动物
- 学习等级：1级
```

#### 4. 个性记忆（Personality）
```
- 有点贪玩
- 注意力时间较短
- 适合游戏化教学
```

### 记忆检索

系统使用 **TF-IDF + 余弦相似度** 算法：

```
1. 提取查询关键词
2. 计算与记忆的相似度
3. 按重要性 × 相似度排序
4. 返回最相关的记忆
```

**示例**：
```
输入：老师好
检索到记忆：
  - 喜欢艾莎公主 (重要性: 0.95)
  - 5岁半小女孩 (重要性: 1.0)

AI回复时会用到这些信息！
```

## 📊 学习进度追踪

### 自动记录

每次对话后，系统自动记录：
- 学习的主题
- 新学的单词
- 对话时间
- 总学习时长

### 查看进度

```bash
# 查看JSON文件
cat learning_progress.json
```

**示例输出**：
```json
{
  "topics_completed": ["colors", "animals"],
  "words_learned": ["apple", "banana", "red", "blue"],
  "current_level": 1,
  "total_sessions": 15
}
```

## 🗣️ 语音功能

### 语音合成（Edge TTS）

使用微软免费的Edge TTS服务：
- 🇺🇸 美式英语发音
- 🎵 声音自然流畅
- 💰 完全免费
- ⚡ 实时合成

**配置**：
```python
voice = "en-US-AriaNeural"  # 美音女声
rate = "-10%"               # 语速稍慢（适合小朋友）
pitch = "+2%"               # 音调稍高（更亲切）
```

### 语音播放

```bash
# macOS
afplay audio.mp3

# Linux
aplay audio.wav
```

## 🎨 自定义配置

### 修改老师性格

编辑 `teacher_queen.py`：

```python
self.queen_persona = """
你是艾莎女王老师...

# 修改这些参数：
strictness: 调整威严程度（0-1）
kindness: 调整温柔程度（0-1）
encouragement: 调整鼓励频率
"""
```

### 调整记忆权重

编辑 `memory_system.py`：

```python
# 在添加记忆时调整重要性
self.add_memory(
    "妍妍喜欢艾莎公主",
    category="preference",
    importance=0.95,  # 调高此值（0-1）
    tags=["interest"]
)
```

### 更换语音

查看可用语音：
```bash
edge-tts --list-voices | grep "en-US"
```

修改代码：
```python
self.voice = "en-US-AriaNeural"  # 改为其他语音
```

## 🚀 进阶用法

### 1. 添加新知识点

```python
# 在对话中自然提及
孩子：我想学动物单词

艾莎：Great! Let's learn animals! 🐯
今天学了：tiger, lion, elephant

# 系统会自动记录到记忆
```

### 2. 复习功能

```python
# 老师会自动复习
艾莎：Do you remember "apple" from last week?
     我们上周学的"apple"还记得吗？
```

### 3. 成就系统

```python
# 完成任务获得奖励
if words_learned >= 10:
    print("🎉 Congratulations! 冰雪勋章已获得！")
```

## 🐛 故障排除

### 问题1：API调用失败

**原因**：API密钥无效或网络问题

**解决**：
```bash
# 测试API连接
python -c "from openai import OpenAI; \
client = OpenAI(api_key='xxx', base_url='https://api.deepseek.com'); \
print(client.models.list())"
```

### 问题2：语音播放失败

**原因**：音频驱动问题

**解决**：
```bash
# macOS 安装音频驱动
brew install portaudio

# Linux 安装音频驱动
sudo apt-get install alsa-utils
```

### 问题3：内存搜索慢

**原因**：记忆数据量大

**解决**：
```python
# 减少搜索数量
results = memory.search_memories(query, top_k=3)  # 改为3
```

### 问题4：导入错误

**原因**：缺少依赖

**解决**：
```bash
# 安装所有依赖
pip install -r requirements.txt
```

## 💡 教学建议

### 每日学习计划

```
⏰ 10分钟 - 复习旧单词
⏰ 15分钟 - 学习新内容
⏰ 5分钟  - 互动游戏
---------
⏰ 总计：30分钟
```

### 推荐话题顺序

1. 颜色（Colors）
2. 动物（Animals）
3. 食物（Food）
4. 家庭成员（Family）
5. 简单句型（Sentences）

### 互动技巧

- ✨ 多用鼓励性语言
- 🎮 结合游戏教学
- 📖 讲故事学英语
- 🎵 学唱英文儿歌
- 🎨 画画学颜色

## 📈 成本分析

### 费用构成

| 项目 | 价格 | 备注 |
|------|------|------|
| DeepSeek API | 0.28元/百万token | 每次对话约0.1-0.3元 |
| Edge TTS | 免费 | 微软免费服务 |
| 服务器 | 免费 | 本地运行 |
| **月成本** | **≈10-30元** | 每天1小时对话 |

### 对比真人外教

| 项目 | AI外教 | 真人外教 |
|------|--------|----------|
| 月费用 | 30元 | 3000-5000元 |
| 时间 | 随时可用 | 预约制 |
| 耐心 | ∞ | 有限 |
| 记忆 | 完美 | 可能遗忘 |
| 效果 | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |

## 🎁 特色功能

### 1. 魔法开场
每次对话都有独特的魔法特效开场

### 2. 记忆关联
自动关联之前的学习内容

### 3. 成就系统
完成任务获得"冰雪勋章"

### 4. 语音互动
自然语音对话，像真人一样

### 5. 进度报告
自动生成学习进度报告

## 📞 联系方式

遇到问题？查看文档或：
- 提交Issue
- 查看日志文件
- 检查错误信息

## 🎯 未来计划

- [ ] 集成Live2D角色显示
- [ ] 添加更多教学游戏
- [ ] 支持更多语言
- [ ] 家长监控面板
- [ ] 学习报告自动生成

## 🌟 结语

**让艾莎女王用冰雪魔法，点亮孩子的英语学习之旅！** ✨❄️👑

"With great ice powers come great English responsibilities!"
"拥有强大的冰雪魔法，也要承担学习英语的责任！"

---

**版本**：1.0.0
**作者**：AI Assistant
**日期**：2026年4月
**许可**：MIT

