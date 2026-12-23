# -*- coding: utf-8 -*-
"""
生成演示用招聘岗位样本数据（模拟数据，非真实招聘信息）。

用途：在产品未接入真实采集数据前，用于演示完整分析流程。
真实数据接入方式见 scripts/collect_jobs.py 与 docs/数据说明.md。

运行：
    python scripts/generate_sample_data.py
输出：
    data/jobs_sample.csv
"""
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
N_POSTINGS = 1800
YEAR = 2026

ROLE_SKILLS = {
    "数据分析": {
        "SQL": 0.82, "Excel": 0.78, "Python": 0.66, "数据可视化": 0.55,
        "Power BI": 0.35, "Tableau": 0.28, "统计分析": 0.45,
        "机器学习": 0.22, "Hive": 0.18, "业务分析": 0.40,
        "沟通表达": 0.50, "R": 0.10,
    },
    "商业分析": {
        "SQL": 0.65, "Excel": 0.80, "商业分析": 0.70, "PPT": 0.55,
        "数据可视化": 0.45, "Python": 0.40, "沟通表达": 0.62,
        "行业研究": 0.50, "财务分析": 0.28, "运营分析": 0.35,
    },
    "财务分析": {
        "Excel": 0.88, "财务报表分析": 0.78, "财务建模": 0.52,
        "CPA": 0.30, "预算管理": 0.45, "SQL": 0.28, "Power BI": 0.30,
        "沟通表达": 0.40, "税务": 0.25, "审计": 0.22,
    },
    "市场营销": {
        "市场调研": 0.70, "文案写作": 0.55, "社交媒体运营": 0.50,
        "Excel": 0.55, "数据分析": 0.45, "用户增长": 0.40,
        "品牌管理": 0.32, "PPT": 0.45, "沟通表达": 0.60, "活动策划": 0.38,
    },
    "运营管理": {
        "Excel": 0.62, "数据分析": 0.55, "用户运营": 0.58,
        "活动策划": 0.42, "SQL": 0.35, "沟通表达": 0.55,
        "项目管理": 0.45, "内容运营": 0.40, "供应链": 0.25,
        "数据可视化": 0.30,
    },
    "金融分析": {
        "财务建模": 0.68, "估值": 0.52, "Excel": 0.80, "行业研究": 0.60,
        "CFA": 0.30, "财务报表分析": 0.65, "Wind": 0.45,
        "Python": 0.35, "尽职调查": 0.38, "沟通表达": 0.42,
    },
}

ROLE_BASE_SALARY = {  # 月薪中位基准（千元），叠加城市/经验/学历系数后使用
    "数据分析": 11.5, "商业分析": 10.5, "财务分析": 9.0,
    "市场营销": 8.5, "运营管理": 8.0, "金融分析": 12.0,
}
ROLE_WEIGHTS = [0.24, 0.16, 0.17, 0.15, 0.16, 0.12]
ROLE_EDU = {  # 各岗位学历分布：大专 / 本科 / 硕士
    "数据分析": [0.08, 0.70, 0.22],
    "商业分析": [0.10, 0.70, 0.20],
    "财务分析": [0.12, 0.72, 0.16],
    "市场营销": [0.18, 0.74, 0.08],
    "运营管理": [0.20, 0.74, 0.06],
    "金融分析": [0.05, 0.60, 0.35],
}

SKILL_PREMIUM = {  # 技能月薪溢价（千元），近似取值，用于模拟
    "机器学习": 2.5, "CFA": 2.0, "财务建模": 1.8, "Python": 1.8,
    "Hive": 1.5, "CPA": 1.5, "SQL": 1.2, "Tableau": 1.0, "R": 1.0,
    "用户增长": 1.0, "Power BI": 0.8, "数据可视化": 0.8, "Wind": 0.8,
    "项目管理": 0.8, "估值": 0.9, "统计分析": 0.7, "行业研究": 0.6,
}

CITY_MULT = {
    "北京": 1.35, "上海": 1.32, "深圳": 1.30, "杭州": 1.18, "广州": 1.10,
    "南京": 1.05, "成都": 1.00, "武汉": 0.95, "重庆": 0.92, "西安": 0.90,
}
CITY_WEIGHTS = [0.16, 0.16, 0.14, 0.12, 0.11, 0.07, 0.10, 0.06, 0.05, 0.03]

EXPERIENCES = ["应届/在校", "1-3年", "3-5年", "5年以上"]
EXP_WEIGHTS = [0.33, 0.42, 0.17, 0.08]
EXP_MULT = {"应届/在校": 0.80, "1-3年": 1.00, "3-5年": 1.25, "5年以上": 1.50}

EDU_LEVELS = ["大专", "本科", "硕士"]
EDU_MULT = {"大专": 0.85, "本科": 1.00, "硕士": 1.15}

INDUSTRIES = [
    "互联网/科技", "金融/银行", "咨询/专业服务", "快消/零售", "制造/汽车",
    "医药/健康", "教育/培训", "房地产/建筑", "能源/环保", "传媒/文娱",
]
INDUSTRY_WEIGHTS = [0.25, 0.18, 0.12, 0.10, 0.09, 0.07, 0.05, 0.05, 0.04, 0.05]

COMPANY_PREFIX = [
    "云启", "数联", "恒信", "新程", "博远", "明德", "汇智", "远景", "中科",
    "海纳", "聚源", "天成", "睿见", "德胜", "华创", "锦城", "西南", "星图",
]
COMPANY_SUFFIX = ["科技", "数据科技", "咨询", "金融服务", "商贸", "信息技术", "实业", "传媒"]
COMPANY_SIZE = ["20-99人", "100-499人", "500-999人", "1000-9999人", "10000人以上"]
SIZE_WEIGHTS = [0.22, 0.30, 0.20, 0.18, 0.10]

MONTH_WEIGHTS = [0.06, 0.11, 0.14, 0.10, 0.07, 0.06, 0.06, 0.07, 0.12, 0.11, 0.10]
MONTHS = list(range(1, 12))

TITLE_SUFFIX = {
    "应届/在校": ["（应届生）", "（校招）", "助理", "专员"],
    "1-3年": ["", "专员", "分析师", "主管"],
    "3-5年": ["高级", "主管", "经理", "资深"],
    "5年以上": ["高级", "经理", "总监", "负责人"],
}


def _sample_skills(rng, probs, k):
    """按概率无放回抽取 k 个技能。"""
    names = list(probs.keys())
    weights = np.array([probs[n] for n in names], dtype=float)
    weights = weights / weights.sum()
    k = min(k, len(names))
    chosen = rng.choice(names, size=k, replace=False, p=weights)
    return sorted(chosen.tolist())


def build_dataset(n=N_POSTINGS, seed=SEED):
    rng = np.random.default_rng(seed)
    roles = list(ROLE_SKILLS.keys())

    rows = []
    for i in range(1, n + 1):
        role = rng.choice(roles, p=ROLE_WEIGHTS)
        city = rng.choice(list(CITY_MULT.keys()), p=CITY_WEIGHTS)
        exp = rng.choice(EXPERIENCES, p=EXP_WEIGHTS)
        edu = rng.choice(EDU_LEVELS, p=ROLE_EDU[role])
        industry = rng.choice(INDUSTRIES, p=INDUSTRY_WEIGHTS)
        month = int(rng.choice(MONTHS, p=MONTH_WEIGHTS))

        n_skills = int(rng.choice([3, 4, 5, 6, 7], p=[0.18, 0.28, 0.26, 0.18, 0.10]))
        skills = _sample_skills(rng, ROLE_SKILLS[role], n_skills)

        base = ROLE_BASE_SALARY[role] * CITY_MULT[city] * EXP_MULT[exp] * EDU_MULT[edu]
        premium = sum(SKILL_PREMIUM.get(s, 0.3) for s in skills)
        salary_avg = base + premium * 0.75
        salary_avg *= float(rng.lognormal(mean=0.0, sigma=0.10))
        salary_avg = max(3.0, round(salary_avg, 1))
        salary_min = round(salary_avg * rng.uniform(0.85, 0.95), 1)
        salary_max = round(salary_avg * rng.uniform(1.05, 1.20), 1)

        title = role if exp == "应届/在校" else role + "师"
        if rng.random() < 0.5:
            title = role
        suffix = rng.choice(TITLE_SUFFIX[exp])
        title = f"{title}{suffix}"

        company = (
            rng.choice(COMPANY_PREFIX)
            + rng.choice(COMPANY_SUFFIX)
            + rng.choice(["有限公司", "股份有限公司", "有限责任公司"])
        )

        rows.append({
            "job_id": f"J{i:05d}",
            "title": title,
            "role": role,
            "company": company,
            "industry": industry,
            "city": city,
            "salary_min": salary_min,
            "salary_max": salary_max,
            "salary_avg": salary_avg,
            "experience": exp,
            "education": edu,
            "skills": "、".join(skills),
            "company_size": rng.choice(COMPANY_SIZE, p=SIZE_WEIGHTS),
            "posted_month": f"{YEAR}-{month:02d}",
        })

    return pd.DataFrame(rows)


def main():
    root = Path(__file__).resolve().parent.parent
    out_dir = root / "data"
    out_dir.mkdir(exist_ok=True)
    df = build_dataset()
    out_path = out_dir / "jobs_sample.csv"
    df.to_csv(out_path, index=False, encoding="utf-8-sig")
    print(f"已生成 {len(df)} 条模拟岗位数据 -> {out_path}")
    print(df[["role", "city", "salary_avg", "skills"]].head(3).to_string(index=False))


if __name__ == "__main__":
    main()
