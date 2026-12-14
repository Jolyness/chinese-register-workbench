# 英语语体工作台

一个给英语专业用的语体工作台：判断一段英语更接近口语、书面语还是学术语体，给出 Flesch 可读性，并在三种语体之间改写。页面标题和按钮是中文，改写对象是英语。

和英语文本分析助手互补：那边做分词、关键词、情感和词云；这边做语体差异和改写。

## 功能

- 语体诊断：口语 / 书面 / 学术标记
- 可读性：平均句长、词汇多样性、功能词比例、Flesch 难度
- 规则改写：口语、书面、学术互转，并列出替换
- 可选 DeepSeek 按目标语体再润一版

## 本地运行

```bash
cd 中文语体工作台
pip install -r requirements.txt
streamlit run app.py
```

浏览器打开 `http://localhost:8501`。若端口被占用：

```bash
streamlit run app.py --server.port 8502
```

## 部署

仓库：[Jolyness/chinese-register-workbench](https://github.com/Jolyness/chinese-register-workbench)

在 [Streamlit Community Cloud](https://share.streamlit.io) 选择该仓库，分支 `main`，主文件填 `app.py`。规则改写不需要密钥。若要 AI 润色，在 Secrets 中加入：

```toml
DEEPSEEK_API_KEY = "sk-你的密钥"
```

线上地址：<https://chinese-register-workbench.streamlit.app/>

## 文件

| 文件 | 作用 |
|------|------|
| `app.py` | 网页界面 |
| `register.py` | 诊断、可读性、语体转换 |
| `requirements.txt` | 依赖 |
