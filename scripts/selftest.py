# -*- coding: utf-8 -*-
"""不启动 UI，直接跑一遍核心分析，用于自测与提取报告数字。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.analysis import (  # noqa: E402
    diagnose,
    load_jobs,
    skill_demand,
    skill_salary_premium,
    role_stats,
    city_stats,
    get_benchmark,
    build_learning_plan,
)


def main():
    df = load_jobs()
    print(f"样本岗位：{len(df)}")
    print(f"城市数：{df['city'].nunique()}；岗位方向：{df['role'].nunique()}；"
          f"技能词数：{len(set(s for xs in df['skills'] for s in xs))}")
    print(f"月薪中位数：{df['salary_avg'].median():.2f}k；"
          f"P25-P75：{df['salary_avg'].quantile(.25):.2f}k-{df['salary_avg'].quantile(.75):.2f}k")
    print("\n岗位方向：")
    print(role_stats(df).to_string(index=False))
    print("\n城市薪资（降序）：")
    print(city_stats(df).sort_values("月薪中位数", ascending=False).to_string(index=False))
    print("\n技能需求 Top 10：")
    print(skill_demand(df, 10).to_string(index=False))
    print("\n技能溢价 Top 5：")
    print(skill_salary_premium(df).head(5).to_string(index=False))

    bench, note = get_benchmark(df, "数据分析", "成都")
    user = {"Excel": 1.0, "沟通表达": 1.0, "数据可视化": 1.0,
            "SQL": 0.5, "Python": 0.5, "统计分析": 0.5}
    result = diagnose(bench, user, "本科", "应届/在校")
    print("\n示例诊断：")
    print(note)
    print(f"匹配度={result['score']} 等级={result['level']}")
    print(f"薪资估计={result['salary']}")
    print("缺口：")
    print(result["missing"].head(5).to_string(index=False))
    print("\n学习计划：")
    print(build_learning_plan(result["missing"]).to_string(index=False))


if __name__ == "__main__":
    main()
