
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Amy老师外教 - 记忆系统
使用LangChain实现对话记忆和向量存储
"""

import os
import json
import re
from datetime import datetime
from typing import List, Dict, Optional

from langchain_core.messages import HumanMessage, AIMessage
from langchain_community.chat_message_histories import ChatMessageHistory

# 简单的对话记忆管理（替代ConversationBufferMemory）
class SimpleConversationMemory:
    """简单的对话记忆管理"""
    def __init__(self, human_prefix="妍妍", ai_prefix="Amy老师"):
        self.messages = []
        self.human_prefix = human_prefix
        self.ai_prefix = ai_prefix

    def add_user_message(self, content):
        self.messages.append(HumanMessage(content=content))

    def add_ai_message(self, content):
        self.messages.append(AIMessage(content=content))

    def get_messages(self):
        return self.messages

    def clear(self):
        self.messages = []

# 向量存储
try:
    from langchain_community.vectorstores import Chroma
    from langchain_community.embeddings import HuggingFaceEmbeddings
    VECTOR_STORE_AVAILABLE = True
except ImportError:
    VECTOR_STORE_AVAILABLE = False
    print("⚠️ 向量存储组件未安装，将使用简单存储")


class AmyMemorySystem:
    """Amy老师的记忆管理系统（基于LangChain）"""

    def __init__(self, student_name: str = "妍妍", db_path: str = "/Users/h12/ai_teacher/memory_db"):
        """
        初始化记忆系统

        Args:
            student_name: 学生名字
            db_path: 数据库存储路径
        """
        self.student_name = student_name
        self.db_path = db_path
        self.memory_file = os.path.join(db_path, "memories.json")

        # 创建对话记忆（基于LangChain组件）
        self.chat_memory = SimpleConversationMemory(
            human_prefix="妍妍",
            ai_prefix="Amy老师"
        )

        # 长期记忆存储
        self.long_term_memories = []

        # 学生档案
        self.student_profile = {
            "name": student_name,
            "age": 5.5,
            "gender": "女",
            "personality": "活泼可爱，有点贪玩",
            "family": {},
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        # 学习进度
        self.learning_progress = {
            "topics_completed": [],
            "words_learned": [],
            "current_level": 1,
            "last_session": None,
            "total_sessions": 0
        }

        # 向量存储（用于语义搜索）
        self.vector_store = None
        if VECTOR_STORE_AVAILABLE:
            self._init_vector_store()

        # 确保目录存在
        os.makedirs(db_path, exist_ok=True)

        # 加载已有记忆
        self._load_memories()

        # 初始化学生信息
        self._initialize_student_info()

    def _init_vector_store(self):
        """初始化向量存储"""
        try:
            # 使用轻量级嵌入模型
            embeddings = HuggingFaceEmbeddings(
                model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
            )

            self.vector_store = Chroma(
                collection_name="amy_memories",
                embedding_function=embeddings,
                persist_directory=os.path.join(self.db_path, "chroma_db")
            )
            print("✅ 向量存储已初始化")
        except Exception as e:
            print(f"⚠️ 向量存储初始化失败: {e}")
            self.vector_store = None

    def _load_memories(self):
        """从文件加载记忆"""
        try:
            if os.path.exists(self.memory_file):
                with open(self.memory_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.long_term_memories = data.get('memories', [])
                    self.student_profile = data.get('profile', self.student_profile)
                    self.learning_progress = data.get('progress', self.learning_progress)
                print(f"✅ 已加载 {len(self.long_term_memories)} 条记忆")
            else:
                print("🆕 创建新的记忆数据库")
        except Exception as e:
            print(f"⚠️ 加载记忆失败: {e}")
            self.long_term_memories = []

    def _save_memories(self):
        """保存记忆到文件"""
        try:
            data = {
                'memories': self.long_term_memories,
                'profile': self.student_profile,
                'progress': self.learning_progress,
                'last_saved': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"⚠️ 保存记忆失败: {e}")

    def _initialize_student_info(self):
        """初始化学生信息"""
        initial_memories = [
            ("妍妍是一个5岁半的小女孩", "fact", 1.0, ["student_info", "age"]),
            ("妍妍喜欢艾莎公主，非常崇拜艾莎", "preference", 0.95, ["interest", "elsa"]),
            ("妍妍有点贪玩，注意力集中时间较短", "personality", 0.9, ["personality"]),
            ("妍妍5岁半，适合用游戏化方式教学", "learning", 0.85, ["teaching_style"]),
            ("Amy老师是妍妍的英语外教，有着艾莎公主般的优雅气质", "fact", 0.9, ["teacher"]),
        ]

        existing = [m.get('content', '') for m in self.long_term_memories]
        for content, category, importance, tags in initial_memories:
            if content not in existing:
                self.add_memory(content, category, importance, tags)

    def add_memory(self, content: str, category: str,
                   importance: float = 0.5, tags: List[str] = None):
        """
        添加记忆

        Args:
            content: 记忆内容
            category: 记忆类别 (fact/preference/learning/event)
            importance: 重要性 (0-1)
            tags: 标签列表
        """
        if tags is None:
            tags = []

        memory_item = {
            'content': content,
            'category': category,
            'importance': importance,
            'tags': tags,
            'created_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        # 添加到长期记忆
        self.long_term_memories.append(memory_item)

        # 添加到向量存储
        if self.vector_store:
            try:
                from langchain.docstore.document import Document
                doc = Document(
                    page_content=content,
                    metadata={
                        "category": category,
                        "importance": importance,
                        "tags": json.dumps(tags)
                    }
                )
                self.vector_store.add_documents([doc])
            except Exception as e:
                print(f"⚠️ 向量存储添加失败: {e}")

        # 保存到文件
        self._save_memories()

        print(f"📝 记忆 [{category}]: {content}")

    def search_memories(self, query: str, top_k: int = 5,
                       min_importance: float = 0.3) -> List[Dict]:
        """
        搜索相关记忆

        Args:
            query: 查询语句
            top_k: 返回结果数量
            min_importance: 最小重要性阈值

        Returns:
            相关记忆列表
        """
        if not self.long_term_memories:
            return []

        # 使用向量存储进行语义搜索
        if self.vector_store:
            try:
                results = self.vector_store.similarity_search_with_score(query, k=top_k * 2)
                formatted = []
                for doc, score in results:
                    importance = doc.metadata.get('importance', 0.5)
                    if importance >= min_importance:
                        formatted.append({
                            'content': doc.page_content,
                            'category': doc.metadata.get('category', 'unknown'),
                            'importance': importance,
                            'tags': json.loads(doc.metadata.get('tags', '[]')),
                            'similarity_score': float(score)
                        })
                formatted.sort(key=lambda x: x['importance'] * (1 - x['similarity_score']), reverse=True)
                return formatted[:top_k]
            except Exception as e:
                print(f"⚠️ 向量搜索失败: {e}")

        # 降级到关键词搜索
        return self._keyword_search(query, top_k, min_importance)

    def _keyword_search(self, query: str, top_k: int,
                       min_imp: float) -> List[Dict]:
        """关键词搜索（备用）"""
        results = []
        q_words = query.lower().split()

        for mem in self.long_term_memories:
            if mem['importance'] < min_imp:
                continue

            c_text = mem['content'].lower()
            matches = sum(1 for w in q_words if w in c_text)
            if matches > 0:
                score = matches / len(q_words)
                results.append({**mem, 'similarity_score': score})

        results.sort(key=lambda x: x['importance'] * x['similarity_score'], reverse=True)
        return results[:top_k]

    def add_chat_message(self, role: str, content: str):
        """
        添加对话消息到LangChain记忆

        Args:
            role: 角色 (user/assistant)
            content: 消息内容
        """
        if role == "user":
            self.chat_memory.add_user_message(content)
        elif role == "assistant":
            self.chat_memory.add_ai_message(content)

    def get_chat_history(self, max_messages: int = 10) -> List[Dict]:
        """
        获取对话历史

        Args:
            max_messages: 最大消息数量

        Returns:
            对话历史列表
        """
        messages = self.chat_memory.get_messages()[-max_messages:]
        result = []
        for msg in messages:
            if isinstance(msg, HumanMessage):
                result.append({"role": "user", "content": msg.content})
            elif isinstance(msg, AIMessage):
                result.append({"role": "assistant", "content": msg.content})
        return result

    def get_chat_history_string(self, max_messages: int = 5) -> str:
        """
        获取对话历史的字符串格式

        Args:
            max_messages: 最大消息数量

        Returns:
            对话历史字符串
        """
        messages = self.get_chat_history(max_messages)
        if not messages:
            return ""

        history_str = "\n【最近对话】\n"
        for msg in messages:
            role = "妍妍" if msg['role'] == 'user' else "Amy老师"
            history_str += f"{role}: {msg['content'][:100]}...\n" if len(msg['content']) > 100 else f"{role}: {msg['content']}\n"
        return history_str

    def update_learning_progress(self, topic: str, words: List[str] = None):
        """
        更新学习进度

        Args:
            topic: 学习主题
            words: 学到的单词
        """
        if topic not in self.learning_progress["topics_completed"]:
            self.learning_progress["topics_completed"].append(topic)

        if words:
            for w in words:
                if w not in self.learning_progress["words_learned"]:
                    self.learning_progress["words_learned"].append(w)

        self.learning_progress["last_session"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.learning_progress["total_sessions"] += 1
        self._save_memories()

        # 添加记忆
        word_info = f"（{', '.join(words)}）" if words else ""
        self.add_memory(f"学习了{topic}主题{word_info}", "learning", 0.8, ["learning", topic])

    def get_context_for_ai(self, current_msg: str = "") -> str:
        """
        为AI构建上下文提示

        Args:
            current_msg: 当前用户消息

        Returns:
            上下文字符串
        """
        # 搜索相关记忆
        mems = []
        if current_msg:
            mems = self.search_memories(current_msg, top_k=5, min_importance=0.4)

        mem_text = ""
        if mems:
            mem_text = "\n【相关记忆】\n"
            for m in mems[:4]:
                mem_text += f"  - {m['content']}\n"

        # 获取对话历史
        chat_history = self.get_chat_history_string(max_messages=3)

        # 学习进度
        prog = self.learning_progress

        context = f"""学生信息：
- 姓名：{self.student_profile['name']}
- 年龄：{self.student_profile['age']}岁
- 性格：{self.student_profile['personality']}
- 喜好：喜欢艾莎公主

学习进度：
- 已完成主题：{', '.join(prog['topics_completed']) if prog['topics_completed'] else '无'}
- 已学单词：{', '.join(prog['words_learned'][-10:]) if prog['words_learned'] else '无'}
- 学习次数：{prog['total_sessions']}次

{mem_text}
{chat_history}
教学建议：使用游戏化方式，结合艾莎主题，耐心引导。
"""
        return context

    def extract_and_save_facts(self, text: str):
        """
        从文本中提取关键事实并保存

        Args:
            text: 对话文本
        """
        facts = []

        # 名字（排除常见的称呼词）
        m = re.search(r'(?:我叫|我是|名字是)(\w{2,4})', text)
        if m:
            name = m.group(1)
            exclude_names = ['老师', '公主', '女王', '妈妈', '爸爸', '姐姐', '哥哥', '爷爷', '奶奶', 'Amy']
            if name not in exclude_names and not name.endswith('老师'):
                facts.append(("fact", f"{name}是孩子名字", 0.9, ["name"]))

        # 年龄
        m = re.search(r'(\d+)岁', text)
        if m:
            facts.append(("fact", f"孩子{m.group(1)}岁", 0.9, ["age"]))

        # 喜好
        for kw in ["喜欢", "最爱"]:
            ms = re.findall(kw + r'(\w+?)[,.。!！?？]', text)
            for item in ms:
                if len(item) <= 4:
                    facts.append(("preference", f"孩子喜欢{item}", 0.8, ["preference"]))

        # 家庭成员
        family_keywords = ["妈妈", "爸爸", "爷爷", "奶奶", "哥哥", "姐姐"]
        for kw in family_keywords:
            if kw in text:
                facts.append(("fact", f"孩子提到了{kw}", 0.6, ["family"]))
                break  # 只记录一次

        for cat, cont, imp, tags in facts:
            self.add_memory(cont, cat, imp, tags)

    def clear_chat_memory(self):
        """清空对话记忆"""
        self.chat_memory.clear()

    def get_memory_stats(self) -> Dict:
        """获取记忆统计信息"""
        return {
            "total_memories": len(self.long_term_memories),
            "total_sessions": self.learning_progress["total_sessions"],
            "words_learned": len(self.learning_progress["words_learned"]),
            "topics_completed": len(self.learning_progress["topics_completed"]),
            "last_session": self.learning_progress["last_session"]
        }


if __name__ == "__main__":
    print("🧊 Amy老师记忆系统测试")
    print("=" * 60)

    mem = AmyMemorySystem("妍妍")

    print("\n📊 记忆统计:")
    stats = mem.get_memory_stats()
    for k, v in stats.items():
        print(f"  {k}: {v}")

    print("\n🔍 搜索'艾莎':")
    for m in mem.search_memories("艾莎", top_k=3):
        print(f"  {m['content']}")

    print("\n✅ 完成！")
