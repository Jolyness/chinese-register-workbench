# 中文语体工作台

面向写作课、语体教学和稿件修改：判断一段中文更像口语、书面语还是学术语体，给出可读性，并在三种语体之间转换。

和「中文文本分析助手」互补：那边做分词、关键词、情感和词云；这边做语体。

## 功能

- 语体诊断：口语 / 书面 / 学术标记与倾向
- 可读性：平均句长、词汇多样性、虚词比例、难度
- 规则改写：口语 ↔ 书面 ↔ 学术，并列出替换对照
- 可选 DeepSeek 按目标语体再精修一版

## 本地运行

```bash
cd 中文语体工作台
pip install -r requirements.txt
streamlit run app.py
```

浏览器打开 `http://localhost:8501`。若 8501 已被占用，可改用：

```bash
streamlit run app.py --server.port 8502
```

## 部署

仓库：[Jolyness/chinese-register-workbench](https://github.com/Jolyness/chinese-register-workbench)

在 [Streamlit Community Cloud](https://share.streamlit.io) 选择该仓库，分支 `main`，主文件填 `app.py`。规则诊断和改写不需要密钥；若要启用 AI 精修，在 Cloud 的 Secrets 里配置：

```toml
DEEPSEEK_API_KEY = "sk-你的密钥"
```

## 文件

| 文件 | 作用 |
|------|------|
| `app.py` | 网页界面 |
| `register.py` | 诊断、可读性、语体转换 |
| `requirements.txt` | 依赖 |
