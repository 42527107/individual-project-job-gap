# AGENTS.md

## 项目

职镜 JobLens —— 就业市场画像与简历差距分析（Streamlit 单页应用）。

## 常用命令

```bash
# 安装依赖
pip install -r requirements.txt

# 生成模拟数据
python scripts/generate_sample_data.py

# 本地运行
streamlit run app.py

# 真实数据导入
python scripts/collect_jobs.py --input raw_jobs.csv
```

## 代码约定

- 分析逻辑放在 `core/analysis.py`，不要写进 UI 层；`app.py` 只负责页面与交互。
- 图表统一使用 `core/ui.py` 的配色与 `style_fig()`，不要再引入新色板。
- 数据字段以 `docs/数据说明.md` 为准；薪资单位统一为千元/月。
- 不提交 `.venv/`、`.streamlit/secrets.toml`、真实采集的 `data/jobs.csv`。
- 所有结论都要能追溯到具体筛选条件；演示数据必须标注"模拟"。

## 检查

```bash
python -m py_compile app.py core/analysis.py core/ui.py scripts/*.py
```
