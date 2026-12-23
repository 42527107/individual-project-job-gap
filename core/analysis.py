# -*- coding: utf-8 -*-
"""
核心分析逻辑：数据加载、市场画像、技能需求、简历差距诊断、薪资估计。
与 Streamlit 解耦，方便单独测试与写进项目报告。
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "jobs_sample.csv"

EXPERIENCE_ORDER = ["应届/在校", "1-3年", "3-5年", "5年以上"]
EDUCATION_ORDER = ["大专", "本科", "硕士"]

SKILL_GUIDE = {
    "SQL": ("《SQL 必知必会》+ 牛客 SQL 专项 30 题", 2, "能独立完成多表关联与窗口函数查询"),
    "Python": ("Pandas 数据清洗 + Matplotlib 可视化小项目", 3, "用 Python 完成一份完整的岗位数据分析"),
    "Excel": ("函数 / 数据透视表 / 图表实战，做一份个人财务看板", 1, "30 分钟内完成数据透视与可视化"),
    "数据可视化": ("学习图表选择与叙事，用 Plotly 复刻 3 张优秀作品", 2, "产出 3 张能回答业务问题的图"),
    "Power BI": ("微软官方免费课程 + 复刻销售看板", 2, "发布一个可交互的 Power BI 看板"),
    "Tableau": ("Tableau Public 入门 + 复刻 2 个公开作品", 2, "在 Tableau Public 发布 1 个作品"),
    "统计分析": ("描述统计、假设检验、回归分析基础", 3, "能解释 p 值与置信区间并写进报告"),
    "机器学习": ("吴恩达入门课 + sklearn 鸢尾花/房价实战", 3, "完成一次训练-评估-解释全流程"),
    "Hive": ("Hive SQL 基础 + 分区表与常用函数", 2, "能读懂并改写数仓查询"),
    "业务分析": ("拆解一个业务的指标体系（AARRR/漏斗）", 2, "产出一份业务指标拆解文档"),
    "商业分析": ("案例拆解：市场规模测算 + 竞品分析", 2, "完成一份 10 页商业分析报告"),
    "沟通表达": ("结构化表达（金字塔原理）+ 3 次模拟面试", 1, "能用 2 分钟讲清一个项目"),
    "R": ("R 语言数据处理与 ggplot2 入门", 3, "用 R 完成一次探索性分析"),
    "PPT": ("学习咨询风幻灯片排版，重做课程汇报 PPT", 1, "产出一份可直接汇报的 PPT"),
    "行业研究": ("套用券商研报框架，完成一个行业的深度梳理", 3, "产出一份行业研究摘要"),
    "财务分析": ("三张报表勾稽关系 + 杜邦分析", 2, "独立完成一家公司的财务分析"),
    "运营分析": ("用户分层、留存与转化漏斗分析", 2, "产出一份运营诊断报告"),
    "财务报表分析": ("读懂三大报表 + 财务舞弊识别案例", 3, "完成一家上市公司报表分析"),
    "财务建模": ("三表联动建模 + DCF 估值练习", 4, "搭建一个可复用的估值模型"),
    "CPA": ("按科目制定备考计划（会计/财管优先）", 12, "通过 1 门 CPA 科目"),
    "预算管理": ("全面预算编制流程 + Excel 模板搭建", 2, "产出一份部门预算表"),
    "税务": ("增值税/企业所得税基础与实务", 3, "能完成基础税务测算"),
    "审计": ("审计流程与底稿入门", 3, "理解审计证据与风险评估逻辑"),
    "市场调研": ("问卷设计 + 抽样 + 数据分析全流程", 2, "完成一份 200 份样本的调研报告"),
    "文案写作": ("拆解 10 篇高转化文案并仿写", 2, "产出 5 篇不同场景文案"),
    "社交媒体运营": ("平台算法与内容日历，运营一个账号 4 周", 4, "账号发布 8 条内容并复盘数据"),
    "用户增长": ("AARRR 模型 + 一次增长实验设计", 3, "设计并复盘一次拉新实验"),
    "品牌管理": ("品牌定位与传播案例分析", 2, "产出一份品牌诊断报告"),
    "活动策划": ("策划一场校园活动并落地", 3, "完成活动方案 + 复盘"),
    "用户运营": ("用户分层与生命周期运营", 2, "产出一份用户运营策略"),
    "项目管理": ("甘特图 + 风险管理 + 复盘方法", 2, "用项目管理工具推进一个小项目"),
    "内容运营": ("内容选题、生产与分发流程", 2, "产出 4 周内容排期并执行"),
    "供应链": ("供应链基础流程与库存管理", 3, "理解采购-生产-履约全链路"),
    "估值": ("相对估值与绝对估值方法", 3, "完成一家公司的估值报告"),
    "CFA": ("按 CFA Level I 考纲系统备考", 16, "完成 Level I 核心科目学习"),
    "Wind": ("Wind 终端数据检索与提取", 1, "能独立导出研究所需数据"),
    "尽职调查": ("财务/法律/业务尽调清单与案例", 3, "产出一份尽调清单与摘要"),
}

DEFAULT_GUIDE = ("系统学习核心知识 + 完成一个可展示的小作品", 2, "产出一个可写进简历的成果")


def load_jobs(path=None):
    """加载岗位数据，并把技能字符串转为列表。"""
    path = Path(path) if path else DATA_PATH
    df = pd.read_csv(path, encoding="utf-8-sig")
    required = {"job_id", "title", "role", "city", "salary_avg", "skills"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"数据缺少字段：{', '.join(sorted(missing))}")
    df["skills"] = (
        df["skills"].fillna("").astype(str)
        .apply(lambda s: [x.strip() for x in s.split("、") if x.strip()])
    )
    df["skill_count"] = df["skills"].apply(len)
    return df


def explode_skills(df):
    out = df.explode("skills").rename(columns={"skills": "skill"})
    return out[out["skill"].notna() & out["skill"].astype(bool)]


def filter_jobs(df, roles=None, cities=None, experiences=None, educations=None):
    out = df
    if roles:
        out = out[out["role"].isin(roles)]
    if cities:
        out = out[out["city"].isin(cities)]
    if experiences:
        out = out[out["experience"].isin(experiences)]
    if educations:
        out = out[out["education"].isin(educations)]
    return out


def skill_demand(df, top_n=None):
    """各技能被多少岗位要求，以及要求该技能的岗位占比。"""
    if df.empty:
        return pd.DataFrame(columns=["skill", "岗位数", "需求占比"])
    e = explode_skills(df)
    stats = (
        e.groupby("skill")
        .agg(岗位数=("job_id", "nunique"))
        .sort_values("岗位数", ascending=False)
    )
    stats["需求占比"] = stats["岗位数"] / df["job_id"].nunique() * 100
    if top_n:
        stats = stats.head(top_n)
    return stats.reset_index()


def role_stats(df):
    if df.empty:
        return pd.DataFrame(columns=["role", "岗位数", "月薪中位数"])
    return (
        df.groupby("role")
        .agg(岗位数=("job_id", "nunique"), 月薪中位数=("salary_avg", "median"))
        .sort_values("岗位数", ascending=False)
        .reset_index()
    )


def city_stats(df):
    if df.empty:
        return pd.DataFrame(columns=["city", "岗位数", "月薪中位数"])
    return (
        df.groupby("city")
        .agg(岗位数=("job_id", "nunique"), 月薪中位数=("salary_avg", "median"))
        .sort_values("月薪中位数", ascending=True)
        .reset_index()
    )


def skill_role_matrix(df, top_n=12):
    """岗位方向 × 技能的需求占比矩阵（%）。"""
    top = skill_demand(df, top_n)["skill"].tolist()
    if not top:
        return pd.DataFrame()
    roles = role_stats(df)["role"].tolist()
    matrix = pd.DataFrame(0.0, index=roles, columns=top)
    for role in roles:
        sub = df[df["role"] == role]
        n = len(sub)
        if n == 0:
            continue
        e = explode_skills(sub)
        share = e.groupby("skill")["job_id"].nunique() / n * 100
        for skill in top:
            matrix.loc[role, skill] = round(float(share.get(skill, 0.0)), 1)
    return matrix


def skill_salary_premium(df, min_support=20):
    """
    技能薪资溢价：在控制岗位方向后，比较「要求该技能」与「不要求该技能」
    岗位的月薪中位数之差，再按岗位数量加权平均（单位：千元/月）。
    """
    top = skill_demand(df, 20)["skill"].tolist()
    rows = []
    for skill in top:
        diffs, weights = [], []
        for role in df["role"].unique():
            sub = df[df["role"] == role]
            has = sub[sub["skills"].apply(lambda xs: skill in xs)]
            no = sub[sub["skills"].apply(lambda xs: skill not in xs)]
            if len(has) >= 8 and len(no) >= 8:
                diff = has["salary_avg"].median() - no["salary_avg"].median()
                diffs.append(diff)
                weights.append(len(has))
        if not diffs:
            continue
        premium = float(np.average(diffs, weights=weights))
        base = float(df["salary_avg"].median())
        rows.append({
            "skill": skill,
            "岗位数": int(df["skills"].apply(lambda xs: skill in xs).sum()),
            "月薪溢价(千元)": round(premium, 2),
            "溢价幅度(%)": round(premium / base * 100, 1) if base else 0.0,
        })
    return pd.DataFrame(rows).sort_values("月薪溢价(千元)", ascending=False).reset_index(drop=True)


def get_benchmark(df, role, city, min_n=30):
    """
    取目标岗位的市场基准：优先「岗位方向 + 城市」；
    样本不足时退化为「岗位方向 × 全国」，并在 note 中说明。
    """
    bench = df[(df["role"] == role) & (df["city"] == city)]
    note = f"基准样本：{role} · {city}（n={len(bench)}）"
    if len(bench) < min_n:
        bench = df[df["role"] == role]
        note = (f"{city}的{role}样本不足（n={len(df[(df['role'] == role) & (df['city'] == city)])}），"
                f"已自动切换为全国口径（n={len(bench)}）")
    return bench, note


def _ordinal(series, order, default):
    mapping = {v: i for i, v in enumerate(order)}
    return series.map(mapping).fillna(default).astype(float)


def estimate_salary(bench, user_skills, education, experience, universe, n_neighbors=25):
    """
    用 KNN 找相似岗位估计月薪（千元）：经验、学历 + 技能二元向量为特征。
    返回 dict：预测值、市场 P25/P75、在基准样本中的分位。
    """
    if len(bench) < 5 or "salary_avg" not in bench:
        return None
    skills_present = set(user_skills.keys())
    # 经验与学历加大权重：技能维度有 15 个，若等权会被技能数量淹没
    exp_scale, edu_scale = 3.0, 2.0
    feats = pd.DataFrame({
        "exp": _ordinal(bench["experience"], EXPERIENCE_ORDER, 1) * exp_scale,
        "edu": _ordinal(bench["education"], EDUCATION_ORDER, 1) * edu_scale,
    })
    for s in universe:
        feats[s] = bench["skills"].apply(lambda xs, s=s: 1.0 if s in xs else 0.0)
    y = bench["salary_avg"].astype(float)

    user_row = {
        "exp": (float(EXPERIENCE_ORDER.index(experience)) if experience in EXPERIENCE_ORDER else 1.0) * exp_scale,
        "edu": (float(EDUCATION_ORDER.index(education)) if education in EDUCATION_ORDER else 1.0) * edu_scale,
    }
    for s in universe:
        user_row[s] = 1.0 if s in skills_present else 0.0
    user_X = pd.DataFrame([user_row])[feats.columns]

    from sklearn.neighbors import KNeighborsRegressor
    k = int(min(n_neighbors, len(bench)))
    model = KNeighborsRegressor(n_neighbors=k, weights="distance")
    model.fit(feats.values, y.values)
    pred = float(model.predict(user_X.values)[0])

    q25, q75 = float(y.quantile(0.25)), float(y.quantile(0.75))
    percentile = float((y <= pred).mean() * 100)
    return {
        "预测月薪": round(pred, 1),
        "市场P25": round(q25, 1),
        "市场P75": round(q75, 1),
        "竞争力分位": round(percentile, 0),
        "近邻数": k,
    }


def diagnose(bench, user_skills, education, experience, universe=None):
    """
    简历差距诊断。
    user_skills: {技能: 掌握度}，掌握度 1.0=熟练，0.5=了解。
    返回 score、明细表、缺失技能、薪资估计。
    """
    if bench.empty:
        return None
    demand = skill_demand(bench)
    if demand.empty:
        return None

    top = demand.head(12).copy()
    total_posts = int(bench["job_id"].nunique())
    top["权重"] = top["岗位数"] / total_posts

    def level_of(skill):
        return float(user_skills.get(skill, 0.0))

    # 匹配度 = 加权技能覆盖率（市场要求的权重 × 我的掌握度）
    weight_sum = float(top["权重"].sum())
    covered = float(sum(row["权重"] * level_of(row["skill"]) for _, row in top.iterrows()))
    score = int(round(covered / weight_sum * 100)) if weight_sum else 0

    detail = top[["skill", "岗位数", "需求占比"]].copy()
    detail["市场需求度"] = detail["需求占比"].round(1)
    detail["我的掌握度"] = detail["skill"].map(lambda s: level_of(s) * 100)
    detail["差距"] = detail["我的掌握度"] - detail["市场需求度"]
    detail = detail.drop(columns=["需求占比"])

    if universe is None:
        universe = demand["skill"].tolist()
    premium_df = skill_salary_premium(bench)
    premium_map = dict(zip(premium_df["skill"], premium_df["溢价幅度(%)"])) if not premium_df.empty else {}

    missing = []
    for _, row in demand.iterrows():
        skill = row["skill"]
        if skill in user_skills:
            continue
        freq = float(row["需求占比"])
        if freq < 12:
            continue
        premium_pct = float(premium_map.get(skill, 0.0))
        priority = freq * (1 + max(premium_pct, 0) / 100)
        missing.append({
            "技能": skill,
            "市场需求占比(%)": round(freq, 1),
            "薪资溢价(%)": round(premium_pct, 1),
            "优先级得分": round(priority, 1),
        })
    missing = pd.DataFrame(missing)
    if not missing.empty:
        missing = missing.sort_values("优先级得分", ascending=False).reset_index(drop=True)
        missing["优先级"] = ["高" if i < 3 else "中" for i in range(len(missing))]
        missing = missing.drop(columns=["优先级得分"])

    salary = estimate_salary(bench, user_skills, education, experience, list(universe)[:15])

    if score >= 70:
        level, status = "匹配度较高", "good"
    elif score >= 50:
        level, status = "存在一定差距", "warning"
    else:
        level, status = "差距较大", "critical"

    return {
        "score": score,
        "level": level,
        "status": status,
        "detail": detail,
        "missing": missing,
        "salary": salary,
        "bench_n": len(bench),
        "top_skills": top["skill"].tolist(),
    }


def build_learning_plan(missing_df, max_skills=4):
    """根据缺失技能生成 4 周学习计划。"""
    if missing_df is None or missing_df.empty:
        return pd.DataFrame()
    rows, week = [], 1
    for _, row in missing_df.head(max_skills).iterrows():
        action, weeks, deliverable = SKILL_GUIDE.get(row["技能"], DEFAULT_GUIDE)
        rows.append({
            "阶段": f"第 {week}-{week + weeks - 1} 周",
            "技能": row["技能"],
            "建议动作": action,
            "建议周期": f"{weeks} 周",
            "验收产出": deliverable,
        })
        week += weeks
    return pd.DataFrame(rows)


def ai_diagnosis(api_key, profile, missing_skills, score, model="deepseek-chat"):
    """
    调用 DeepSeek API 生成个性化解读。未配置 Key 时不调用，由 app 层兜底。
    """
    import requests

    prompt = f"""你是一位面向大学生的求职教练。请根据以下简历诊断结果，给出具体、可执行的建议。

求职者情况：
- 目标岗位：{profile['role']}（{profile['city']}）
- 学历：{profile['education']}；经验：{profile['experience']}
- 已掌握技能：{profile['skills']}
- 技能匹配度：{score}/100
- 市场最看重的技能：{profile['top_skills']}
- 主要缺口：{missing_skills}

请输出 4 部分，总字数 500 字以内：
1. 总体判断（2-3 句，直接、不客套）
2. 最该先补的 2 项技能及理由
3. 一个 4 周行动方案（按周列出）
4. 简历修改建议（1-2 条）"""

    resp = requests.post(
        "https://api.deepseek.com/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": model,
            "messages": [
                {"role": "system", "content": "你是务实、具体、不灌鸡汤的求职教练。"},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.7,
            "max_tokens": 900,
        },
        timeout=60,
    )
    if resp.status_code != 200:
        raise RuntimeError(f"DeepSeek API 返回 {resp.status_code}：{resp.text[:200]}")
    data = resp.json()
    return data["choices"][0]["message"]["content"].strip()
