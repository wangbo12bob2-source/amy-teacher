
#!/bin/bash
# 艾莎女王AI外教系统启动脚本

echo "🧊 艾莎女王AI外教系统"
echo "===================="
echo ""

# 检查Python
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到Python3"
    exit 1
fi

echo "✅ Python版本: $(python3 --version)"

# 检查依赖
echo ""
echo "🔍 检查依赖..."

python3 -c "import openai" 2>/dev/null || {
    echo "⚠️  缺少openai库，正在安装..."
    pip install openai
}

python3 -c "import edge_tts" 2>/dev/null || {
    echo "⚠️  缺少edge-tts库，正在安装..."
    pip install edge-tts
}

python3 -c "import sklearn" 2>/dev/null || {
    echo "⚠️  缺少scikit-learn库，正在安装..."
    pip install scikit-learn
}

echo "✅ 依赖检查完成"
echo ""

# 选择模式
echo "请选择运行模式:"
echo "  1) 演示模式 (文本对话，推荐测试)"
echo "  2) 交互模式 (语音对话)"
echo ""
read -p "请输入选择 (1或2): " choice

case $choice in
    1)
        echo ""
        echo "启动演示模式..."
        python3 teacher_queen.py --mode demo
        ;;
    2)
        echo ""
        echo "启动交互模式..."
        python3 teacher_queen.py --mode interactive
        ;;
    *)
        echo "❌ 无效选择，启动演示模式..."
        python3 teacher_queen.py --mode demo
        ;;
esac
