# 职镜 JobLens · 就业市场画像与简历差距分析

> 看清市场，补齐差距。面向财经类大学生的求职诊断工具。

基于公开招聘信息构建的 **Streamlit 可视化分析产品**，把市场整理成可比较的**画像**，再把个人技能画像与市场基准逐项对照，输出：

- 🧭 **市场画像**：城市/岗位薪资、需求分布、经验学历与行业结构、招聘节奏
- 🔥 **技能图谱**：技能需求 Top 15、技能 × 岗位热力图、技能薪资溢价、高频技能组合
- 🎯 **简历差距诊断**：0–100 加权技能匹配度、按「需求热度 × 薪资溢价」排序的缺口清单、KNN 薪资定位、四周学习计划、可下载 Markdown 报告、可选 DeepSeek AI 解读
- 💼 **岗位探索**：条件筛选、关键词搜索、数据导出

> 数据分析与可视化 · 2026 秋季课程个人项目（郝家仪）

## 在线演示

- 公网演示：<https://joblens-60859.app.workbuddy.host/?sharecode=HEC2GDKNAD>（手机可直接打开）

## 一、项目结构

```text
joblens/
├── app.py                        # Streamlit 主程序与全部页面
├── core/
│   ├── __init__.py
│   ├── analysis.py               # 数据加载、市场统计、诊断、KNN 薪资、AI 调用
│   └── ui.py                     # 配色、Plotly 样式、指标卡与状态组件
├── scripts/
│   ├── generate_sample_data.py   # 生成模拟演示数据
│   ├── collect_jobs.py           # 真实数据导入与规范化
│   ├── screenshot.py             # 页面截图
│   ├── build_report_docx.py      # 生成 Word 版项目报告
│   └── selftest.py               # 核心分析自测
├── data/
│   └── jobs_sample.csv           # 1,800 条演示数据（模拟，已标注）
├── docs/
│   ├── 项目报告.md               # 报告源文件
│   ├── 职镜JobLens_项目报告_郝家仪.docx / .pdf
│   ├── 数据说明.md               # 数据口径与真实数据接入
│   ├── 提交与部署说明.md         # 提交清单与部署步骤
│   └── screenshots/              # 六页产品截图
├── .streamlit/config.toml        # 页面主题配置
├── requirements.txt
├── AGENTS.md                     # 课程 W3 要求的项目说明
└── README.md
```

## 二、环境安装

要求 Python 3.10 及以上版本。

```bash
# 1. 进入项目目录
cd joblens

# 2.（可选）创建并激活虚拟环境
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
# source .venv/bin/activate

# 3. 安装依赖
pip install -r requirements.txt
```

依赖包：`streamlit`、`pandas`、`numpy`、`plotly`、`scikit-learn`、`requests`。

## 三、数据准备

当前仓库已自带 `data/jobs_sample.csv`（1,800 条**模拟**岗位，随机种子 42，可复现），开箱即可运行完整流程，**无需额外下载数据**。

如需重新生成模拟数据：

```bash
python scripts/generate_sample_data.py
```

如需接入真实招聘数据（平台官方导出 / 公开数据集 / 就业中心汇总）：

```bash
python scripts/collect_jobs.py --input raw_jobs.csv --output data/jobs.csv
```

脚本会映射常见中文列名、解析 `8-12K·13薪` 一类薪资文本、清洗技能关键词并去重。随后把 `core/analysis.py` 中的 `DATA_PATH` 改为 `data/jobs.csv`。详见 [`docs/数据说明.md`](docs/数据说明.md)。

> 请遵守平台 robots 协议与服务条款，只采集公开岗位信息，不采集个人联系方式。

## 四、启动看板

```bash
streamlit run app.py
```

浏览器会自动打开 `http://localhost:8501`，若未自动打开请手动访问。

> 建议在项目根目录执行，确保相对路径 `data/jobs_sample.csv` 能正确找到。

## 五、页面功能

| 页面 | 内容 |
|---|---|
| 🏠 产品首页 | 产品定位、核心指标、市场最抢手技能、三步诊断引导 |
| 📊 市场画像 | 岗位方向/城市/经验/学历多选筛选；城市薪资、岗位需求与薪资、薪资分布、经验学历门槛、行业分布、招聘节奏 |
| 🧭 技能图谱 | 技能需求 Top 15、技能 × 岗位热力图、技能薪资溢价、高频技能组合 |
| 🎯 简历差距诊断 | 目标设定与技能勾选、匹配度、技能对照、关键缺口、四周学习计划、KNN 薪资定位、AI 解读、报告下载 |
| 💼 岗位探索 | 方向/城市/经验筛选、关键词搜索、最低薪资滑块、数据导出 |
| ℹ️ 关于与数据说明 | 数据口径、方法、局限与部署方式 |

> 所有图表均附一句「回答什么问题」的解读；筛选后样本不足时给出提示而非报错。

## 六、常见问题

**Q：提示找不到 `data/jobs_sample.csv`？**
确认在项目根目录启动，且 `data/jobs_sample.csv` 已随仓库提交。

**Q：图表中文显示为方框？**
图表使用 Plotly 渲染，字体优先调用系统 `Microsoft YaHei / SimHei / PingFang SC`。Linux 服务器若无中文字体，可安装 `fonts-wqy-zenhei` 或 `fonts-noto-cjk` 后刷新页面。

**Q：AI 诊断用不了？**
AI 为可选功能，需在页面输入 DeepSeek API Key；不填不影响其他功能。不要把 Key 写进代码或提交到 GitHub。

**Q：本机能打开，发给别人打不开？**
`localhost:8501` 只在本机有效。需部署到 Streamlit Community Cloud 拿到公网链接，详见 [`docs/提交与部署说明.md`](docs/提交与部署说明.md)。

## 七、方法与数据声明

1. **技能抽取**：技能词表匹配岗位文本，得到每个岗位的技能集合。
2. **市场基准**：优先「目标岗位 × 城市」；样本 < 30 条自动退化为全国口径。
3. **匹配度**：取需求最高的 12 项技能，以其岗位覆盖率为权重，`score = Σ(权重 × 掌握度) / Σ权重 × 100`；熟练 = 1.0，了解 = 0.5。
4. **薪资定位**：经验、学历 + 技能二元向量 → KNN（k≈25，距离加权）估计月薪，并给出市场 25–75 分位与竞争力分位。
5. **缺口排序**：`优先级 = 需求占比 × (1 + 薪资溢价幅度)`。
6. **AI 解读（可选）**：用户自备 DeepSeek API Key，调用 `deepseek-chat`；无 Key 时规则版完整可用。

> **数据声明**：当前演示数据为 1,800 条**模拟岗位样本**，用于展示产品完整流程，非真实招聘信息，不构成求职或薪酬承诺。接入真实数据的方法见 [`docs/数据说明.md`](docs/数据说明.md)。

## 八、部署到 Streamlit Cloud

1. 把本仓库推送到 GitHub：`https://github.com/42527107/individual-project-job-gap`
2. 登录 <https://share.streamlit.io>，选择 **New app**，指定仓库、分支 `main`、入口文件 `app.py`。
3. 依赖按 `requirements.txt` 自动安装，等待 2–5 分钟即可获得 `https://xxxx.streamlit.app` 公网链接。
4. （可选）App settings → Secrets 配置 `DEEPSEEK_API_KEY = "sk-..."` 默认启用 AI 解读。

完整步骤与提交清单见 [`docs/提交与部署说明.md`](docs/提交与部署说明.md)。

## 许可

课程学习用途。数据与代码仅用于教学演示。
