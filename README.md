# 🧊 Amy老师AI外教系统

专为5岁半妍妍设计的AI语音外教系统

## ✨ 特性

- 🎤 **语音交互** - 孩子说话，Amy老师听懂并语音回复
- 🧠 **记忆系统** - 记住孩子的名字、喜好、学习进度（基于LangChain）
- 👑 **艾莎主题** - 冰雪魔法风格，孩子喜欢
- 💰 **低成本** - 月成本约30元（仅API费用）
- 🗣️ **双语教学** - 中英文结合

## 🚀 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 运行系统

```bash
# 语音交互版（推荐，适合5岁半不识字的小朋友）
python voice_teacher.py

# 文本演示版
python teacher_queen.py --mode demo
```

## 📁 项目结构

```
amy-teacher/
├── voice_teacher.py      # 语音交互主程序
├── teacher_queen.py      # 文本演示版
├── memory_system.py      # LangChain记忆系统
├── requirements.txt      # 依赖列表
├── start.sh             # 启动脚本
├── README.md            # 说明文档
└── USAGE.md             # 详细使用指南
```

## 🎯 适用场景

- 5-7岁小朋友英语启蒙
- 不识字、不会写字的孩子
- 家庭英语辅导

## 💰 成本

| 项目 | 费用 |
|------|------|
| DeepSeek API | ~0.28元/百万token |
| Edge TTS | 免费 |
| **月成本** | **约30元** |

## 📊 测试效果

```
输入: 你好Amy老师
Amy: Hello, 妍妍! ❄️✨ 
    我是Amy老师，你像艾莎公主一样漂亮呢！

输入: 我喜欢艾莎公主  
Amy: Wow! Elsa! ❄️✨ 
    妍妍也喜欢艾莎，太棒啦！
    我们来学"Snow" ❄️ —— 雪花

输入: 再见
Amy: 好的！妍妍今天表现真棒！👑 
    下次再陪你玩！拜拜！❄️✨
```

## 🧠 记忆系统

系统会记住：
- 孩子的名字、年龄
- 喜欢的事物
- 学习进度
- 每次对话的细节

## 📖 详细文档

查看 [USAGE.md](USAGE.md) 获取完整使用指南

## 📄 许可证

MIT License

---

**让Amy老师用冰雪魔法，点亮妍妍的英语学习之旅！** ✨❄️👑
