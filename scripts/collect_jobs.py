# -*- coding: utf-8 -*-
"""
招聘数据采集 / 规范化脚本。

本脚本提供两条路径：

1. 真实数据（推荐最终交付使用）：
   从招聘平台官方导出、公开数据集或学校就业中心获取 CSV 后，运行
       python scripts/collect_jobs.py --input raw_jobs.csv
   脚本会把常见中文列名映射为标准字段，解析 "8-12K·13薪" 一类薪资文本，
   去重后输出 data/jobs.csv。请确保数据获取符合平台 robots 协议、服务条款
   与个人信息保护要求，不要采集个人联系方式。

2. 演示数据：
       python scripts/collect_jobs.py --demo
   生成模拟数据 data/jobs_sample.csv，仅用于产品演示与流程验证。

标准字段（与 app.py 对应）：
    job_id, title, role, company, industry, city,
    salary_min, salary_max, salary_avg, experience, education,
    skills, company_size, posted_month
薪资单位统一为「千元/月」。
"""
import argparse
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

COLUMN_ALIASES = {
    "job_id": ["job_id", "岗位id", "职位id"],
    "title": ["title", "岗位名称", "职位名称", "职位", "岗位"],
    "role": ["role", "岗位方向", "岗位类别", "职位类别"],
    "company": ["company", "公司名称", "公司", "企业名称"],
    "industry": ["industry", "行业", "所属行业"],
    "city": ["city", "城市", "工作城市", "工作地点", "地点"],
    "salary_text": ["salary_text", "薪资", "薪资范围", "月薪", "工资"],
    "salary_min": ["salary_min", "最低薪资", "薪资下限"],
    "salary_max": ["salary_max", "最高薪资", "薪资上限"],
    "experience": ["experience", "经验", "工作经验", "经验要求"],
    "education": ["education", "学历", "学历要求"],
    "skills": ["skills", "技能", "技能要求", "关键词", "岗位关键词"],
    "company_size": ["company_size", "公司规模", "企业规模"],
    "posted_month": ["posted_month", "发布时间", "发布日期", "月份"],
}

ROLE_KEYWORDS = {
    "数据分析": ["数据分析", "数据运营", "BI", "商业智能", "数据专员"],
    "商业分析": ["商业分析", "业务分析", "经营分析", "战略分析"],
    "财务分析": ["财务分析", "财务", "会计", "审计", "税务", "预算"],
    "市场营销": ["市场", "营销", "品牌", "推广", "广告", "文案"],
    "运营管理": ["运营", "用户运营", "内容运营", "活动运营", "项目管理"],
    "金融分析": ["金融", "投资", "证券", "基金", "行研", "研究", "估值", "风控"],
}

SKILL_VOCAB = [
    "SQL", "Python", "Excel", "数据可视化", "Power BI", "Tableau", "统计分析",
    "机器学习", "Hive", "业务分析", "商业分析", "沟通表达", "R", "PPT",
    "行业研究", "财务分析", "运营分析", "财务报表分析", "财务建模", "CPA",
    "预算管理", "税务", "审计", "市场调研", "文案写作", "社交媒体运营",
    "用户增长", "品牌管理", "活动策划", "用户运营", "项目管理", "内容运营",
    "供应链", "估值", "CFA", "Wind", "尽职调查",
]

SALARY_RE = re.compile(
    r"(?P<low>\d+(?:\.\d+)?)\s*[-~—至]\s*(?P<high>\d+(?:\.\d+)?)\s*(?P<unit>k|K|千|万|元)?",
)


def _find_column(df, key):
    for alias in COLUMN_ALIASES.get(key, []):
        if alias in df.columns:
            return alias
    return None


def parse_salary(text):
    """把 '8-12K·13薪' / '8000-12000元/月' / '1.5-2万' 解析为 (min, max, avg)，单位千元/月。"""
    if pd.isna(text):
        return np.nan, np.nan, np.nan
    s = str(text).replace(",", "").replace("，", "")
    if any(w in s for w in ["面议", "不限", "保密"]):
        return np.nan, np.nan, np.nan
    m = SALARY_RE.search(s)
    if not m:
        return np.nan, np.nan, np.nan
    low, high = float(m.group("low")), float(m.group("high"))
    unit = (m.group("unit") or "").lower()
    if unit == "万":
        low, high = low * 10, high * 10
    elif unit == "元":
        low, high = low / 1000, high / 1000
    elif unit in ("k", "千"):
        pass
    elif low >= 1000 and high >= 1000:
        low, high = low / 1000, high / 1000
    low, high = min(low, high), max(low, high)
    return round(low, 1), round(high, 1), round((low + high) / 2, 1)


def infer_role(title):
    title = str(title)
    for role, words in ROLE_KEYWORDS.items():
        if any(w.lower() in title.lower() for w in words):
            return role
    return "其他"


def normalize(raw_path):
    df = pd.read_csv(raw_path, dtype=str)
    out = pd.DataFrame(index=df.index)

    for std_key in ["title", "company", "industry", "city", "experience",
                    "education", "company_size", "posted_month"]:
        col = _find_column(df, std_key)
        out[std_key] = df[col].fillna("") if col else ""

    role_col = _find_column(df, "role")
    out["role"] = df[role_col].fillna("") if role_col else ""
    missing_role = out["role"].eq("")
    out.loc[missing_role, "role"] = out.loc[missing_role, "title"].map(infer_role)

    # 薪资解析：优先使用已结构化的上下限，否则解析文本
    s_text = _find_column(df, "salary_text")
    parsed = pd.DataFrame(
        [parse_salary(v) for v in (df[s_text] if s_text else pd.Series([None] * len(df)))],
        columns=["salary_min", "salary_max", "salary_avg"],
        index=df.index,
    )
    for col in ["salary_min", "salary_max"]:
        src = _find_column(df, col)
        if src:
            parsed[col] = pd.to_numeric(df[src], errors="coerce").fillna(parsed[col])
    out[["salary_min", "salary_max", "salary_avg"]] = parsed
    out["salary_avg"] = out["salary_avg"].fillna((out["salary_min"] + out["salary_max"]) / 2)

    # 技能：统一分隔符，并抽取词表内技能
    s_col = _find_column(df, "skills")
    def clean_skills(v):
        if pd.isna(v):
            return ""
        text = str(v)
        found = [s for s in SKILL_VOCAB if s.lower() in text.lower()]
        if not found:
            found = [p.strip() for p in re.split(r"[,，、/|;；\s]+", text) if p.strip()]
        return "、".join(dict.fromkeys(found))

    out["skills"] = df[s_col].map(clean_skills) if s_col else ""

    out = out[out["title"].astype(bool) & out["city"].astype(bool)]
    out["job_id"] = [f"R{i:05d}" for i in range(1, len(out) + 1)]
    out = out.drop_duplicates(subset=["title", "company", "city"])
    out = out.dropna(subset=["salary_avg"])
    return out.reset_index(drop=True)


def main():
    parser = argparse.ArgumentParser(description="招聘数据采集与规范化")
    parser.add_argument("--input", help="原始 CSV 路径（平台导出/公开数据）")
    parser.add_argument("--demo", action="store_true", help="生成模拟演示数据")
    parser.add_argument("--output", default=str(DATA_DIR / "jobs.csv"))
    args = parser.parse_args()

    DATA_DIR.mkdir(exist_ok=True)

    if args.demo:
        from generate_sample_data import build_dataset
        df = build_dataset()
        out_path = DATA_DIR / "jobs_sample.csv"
        df.to_csv(out_path, index=False, encoding="utf-8-sig")
        print(f"[demo] 已生成 {len(df)} 条模拟数据 -> {out_path}")
        return

    if not args.input:
        parser.error("请提供 --input 原始 CSV，或使用 --demo 生成演示数据")

    print("提示：请确认数据来源符合平台条款与个人信息保护要求，仅采集公开岗位信息。")
    df = normalize(args.input)
    out_path = Path(args.output)
    df.to_csv(out_path, index=False, encoding="utf-8-sig")
    print(f"已规范化 {len(df)} 条岗位数据 -> {out_path}")
    print(df.head(3).to_string(index=False))


if __name__ == "__main__":
    sys.exit(main())
