# -*- coding: utf-8 -*-
"""
职镜 JobLens —— 就业市场画像与简历差距分析
数据分析与可视化 · 2026 秋季个人项目（郝家仪）
"""
import datetime as dt
from collections import Counter

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from core.analysis import (
    EDUCATION_ORDER,
    EXPERIENCE_ORDER,
    build_learning_plan,
    city_stats,
    diagnose,
    explode_skills,
    filter_jobs,
    get_benchmark,
    load_jobs,
    role_stats,
    skill_demand,
    skill_role_matrix,
    skill_salary_premium,
    ai_diagnosis,
)
from core.ui import (
    AQUA,
    AXIS,
    BLUE,
    BLUE_SCALE,
    BLUE_SCALE_TEXT,
    INK,
    MUTED,
    ORANGE,
    RED,
    SURFACE,
    chart_note,
    plot,
    result_banner,
    section,
    stat_grid,
    style_fig,
)

st.set_page_config(
    page_title="职镜 JobLens · 就业市场画像与简历差距分析",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

CSS = """
<style>
html, body, [class*="css"] { font-family: system-ui, -apple-system, "Segoe UI", "Microsoft YaHei", sans-serif; }
.block-container { padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1180px; }
[data-testid="stSidebar"] { background: linear-gradient(180deg, #f7f5ff 0%, #f4f1ff 100%); border-right: 1px solid #e9e4fa; }
[data-testid="stSidebar"] .block-container { padding-top: 1.6rem; }
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] { visibility: hidden; }
.hero { background: linear-gradient(125deg, #2e1a6b 0%, #5b3fd6 50%, #8b5cf6 100%);
  color: #fff; border-radius: 22px; padding: 36px 42px; position: relative; overflow: hidden;
  margin-bottom: 8px; box-shadow: 0 14px 32px rgba(91,63,214,.22); }
.hero::after { content: ""; position: absolute; right: -70px; top: -80px; width: 300px; height: 300px;
  border-radius: 50%; background: radial-gradient(circle, rgba(255,122,107,.65), rgba(255,122,107,0) 70%); }
.hero::before { content: ""; position: absolute; right: 130px; bottom: -110px; width: 220px; height: 220px;
  border-radius: 50%; background: radial-gradient(circle, rgba(255,255,255,.22), rgba(255,255,255,0) 70%); }
.hero .tag { display: inline-block; background: rgba(255,255,255,.16); border: 1px solid rgba(255,255,255,.32);
  padding: 5px 14px; border-radius: 999px; font-size: .78rem; margin-bottom: 16px; letter-spacing: .6px;
  backdrop-filter: blur(6px); }
.hero h1 { font-size: 2.35rem; margin: 0 0 10px 0; letter-spacing: .5px; text-shadow: 0 2px 12px rgba(0,0,0,.12); }
.hero h1 .en { font-weight: 400; opacity: .82; font-size: 1.2rem; margin-left: 10px; }
.hero p { color: rgba(255,255,255,.92); font-size: 1rem; max-width: 760px; margin: 0; line-height: 1.75; }
.stat-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin: 18px 0 6px; }
.stat-card { background: #fff; border: 1px solid #eae6f8; border-radius: 15px; padding: 18px 20px;
  box-shadow: 0 3px 12px rgba(76,51,152,.05); transition: transform .2s ease, box-shadow .2s ease, border-color .2s ease; }
.stat-card:hover { transform: translateY(-3px); box-shadow: 0 10px 22px rgba(76,51,152,.12); border-color: #d6cdf7; }
.stat-label { color: #6b6880; font-size: .82rem; margin-bottom: 6px; }
.stat-value { font-size: 1.75rem; font-weight: 780; line-height: 1.2;
  background: linear-gradient(120deg, #3b2a9c, #6c5ce7 65%, #8b5cf6);
  -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; }
.stat-sub { font-size: .78rem; color: #9a96b0; margin-top: 4px; }
.page-head h1 { font-size: 1.7rem; margin: 0 0 2px 0; color: #1e1b3a; }
.page-head p { color: #6b6880; font-size: .9rem; margin: 0 0 16px 0; }
.section-title { font-size: 1.12rem; font-weight: 700; color: #1e1b3a; margin: 26px 0 4px 0;
  padding-left: 12px; border-left: 4px solid #6c5ce7; line-height: 1.35; }
.section-desc { color: #6b6880; font-size: .86rem; margin-bottom: 10px; padding-left: 16px; }
.chart-note { color: #9a96b0; font-size: .78rem; margin: -8px 0 18px 0; }
.feature-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }
.feature-card { background: #fff; border: 1px solid #eae6f8; border-radius: 15px; padding: 20px;
  box-shadow: 0 3px 12px rgba(76,51,152,.05); transition: transform .2s ease, box-shadow .2s ease, border-color .2s ease; }
.feature-card:hover { transform: translateY(-4px); box-shadow: 0 12px 26px rgba(76,51,152,.13); border-color: #d6cdf7; }
.feature-num { display: inline-flex; align-items: center; justify-content: center; width: 30px; height: 30px;
  border-radius: 9px; background: linear-gradient(135deg, #6c5ce7, #8b5cf6); color: #fff;
  font-weight: 700; font-size: .9rem; margin-bottom: 10px; box-shadow: 0 3px 8px rgba(108,92,231,.28); }
.feature-card h3 { font-size: 1rem; margin: 0 0 6px 0; color: #1e1b3a; }
.feature-card p { font-size: .85rem; color: #6b6880; margin: 0; line-height: 1.65; }
.result-banner { display: flex; align-items: center; gap: 24px; background: #fff; border: 1px solid #eae6f8;
  border-radius: 16px; padding: 18px 24px; margin: 14px 0 20px 0; box-shadow: 0 3px 12px rgba(76,51,152,.05); }
.result-score { font-size: 2.55rem; font-weight: 820; line-height: 1; }
.result-score span { font-size: 1rem; color: #9a96b0; font-weight: 500; }
.result-title { font-size: 1.05rem; font-weight: 700; color: #1e1b3a; }
.result-sub { color: #6b6880; font-size: .86rem; margin-top: 3px; }
.brand { display: flex; align-items: center; gap: 10px; margin-bottom: 4px; }
.brand-logo { width: 38px; height: 38px; border-radius: 11px; background: linear-gradient(135deg, #5b3fd6, #8b5cf6);
  display: flex; align-items: center; justify-content: center; color: #fff; font-weight: 800; font-size: 1.05rem;
  box-shadow: 0 4px 10px rgba(108,92,231,.30); }
.brand-name { font-size: 1.05rem; font-weight: 750; color: #1e1b3a; line-height: 1.2; }
.brand-sub { font-size: .72rem; color: #9a96b0; }
div[data-testid="stMetric"] { background: #fff; border: 1px solid #eae6f8; border-radius: 12px; padding: 10px 14px; }
div[data-testid="stMetric"] label { color: #6b6880; }
@media (max-width: 900px) {
  .stat-grid { grid-template-columns: repeat(2, 1fr); }
  .feature-grid { grid-template-columns: 1fr; }
  .hero { padding: 26px 24px; }
  .hero h1 { font-size: 1.7rem; }
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def get_data():
    return load_jobs()


df = get_data()

PAGES = {
    "首页": "🏠 产品首页",
    "市场画像": "📊 市场画像",
    "技能图谱": "🧭 技能图谱",
    "简历诊断": "🎯 简历差距诊断",
    "岗位探索": "💼 岗位探索",
    "关于": "ℹ️ 关于与数据说明",
}

_qp = st.query_params.get("page", "首页")
if isinstance(_qp, list):
    _qp = _qp[0] if _qp else "首页"
_default_idx = list(PAGES.keys()).index(_qp) if _qp in PAGES else 0

st.sidebar.markdown(
    '<div class="brand"><div class="brand-logo">职</div>'
    '<div><div class="brand-name">职镜 JobLens</div>'
    '<div class="brand-sub">就业市场画像 × 简历差距诊断</div></div></div>',
    unsafe_allow_html=True,
)
st.sidebar.markdown("")
page_label = st.sidebar.radio(
    "页面导航", list(PAGES.values()), index=_default_idx, label_visibility="collapsed"
)
page = [k for k, v in PAGES.items() if v == page_label][0]
st.sidebar.markdown("---")
st.sidebar.caption(
    f"样本数据：{len(df):,} 条岗位（模拟演示）\n\n"
    f"覆盖 {df['city'].nunique()} 座城市 · {df['role'].nunique()} 个岗位方向\n\n"
    "真实数据接入见「关于与数据说明」"
)


def page_head(title, subtitle):
    st.markdown(
        f'<div class="page-head"><h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True,
    )


def salary_range_text(sub):
    q25, q75 = sub["salary_avg"].quantile(0.25), sub["salary_avg"].quantile(0.75)
    return f"{q25:.1f}k – {q75:.1f}k"


# ============================ 首页 ============================
def page_home():
    st.markdown(
        '<div class="hero">'
        '<div class="tag">数据分析与可视化 · 2026 秋季个人项目</div>'
        '<h1>职镜 JobLens<span class="en">看清市场，补齐差距</span></h1>'
        '<p>面向求职季的财经类大学生：用公开招聘数据看清目标岗位到底要什么，'
        '再把你的简历放进去，量化技能差距、定位薪资水平，并生成一份可执行的学习计划。</p>'
        '</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        stat_grid([
            ("样本岗位", f"{len(df):,}", "覆盖 2026 年 1–11 月"),
            ("覆盖城市", f"{df['city'].nunique()}", "一线到新一线"),
            ("岗位方向", f"{df['role'].nunique()}", "财经类主流去向"),
            ("技能关键词", f"{len(set(s for xs in df['skills'] for s in xs))}", "从岗位描述中抽取"),
        ]),
        unsafe_allow_html=True,
    )

    section(st, "它能帮你回答三个问题", "从「市场要什么」到「我缺什么」，再到「下一步学什么」")
    st.markdown(
        '<div class="feature-grid">'
        '<div class="feature-card"><div class="feature-num">1</div>'
        '<h3>这个岗位在市场上值多少钱？</h3>'
        '<p>按城市、行业、经验与学历拆解薪资分布，看到中位数和真实的 25–75 分位区间，而不是一个模糊的「平均薪资」。</p></div>'
        '<div class="feature-card"><div class="feature-num">2</div>'
        '<h3>我的简历离目标岗位差多远？</h3>'
        '<p>把岗位技能要求与你的掌握程度逐项对照，得到 0–100 的加权匹配度和一份按优先级排序的缺口清单。</p></div>'
        '<div class="feature-card"><div class="feature-num">3</div>'
        '<h3>接下来该先补什么？</h3>'
        '<p>结合技能需求热度与薪资溢价，生成可执行的学习路径与验收产出，并支持下载完整诊断报告。</p></div>'
        '</div>',
        unsafe_allow_html=True,
    )

    section(st, "市场最抢手的 10 项技能", "全体样本中被岗位提及最多的技能关键词")
    top = skill_demand(df, 10)
    fig = px.bar(
        top.sort_values("岗位数"),
        x="岗位数",
        y="skill",
        orientation="h",
        text="需求占比",
        color_discrete_sequence=[BLUE],
    )
    fig.update_traces(
        texttemplate="%{text:.0f}%",
        textposition="outside",
        cliponaxis=False,
        marker_line_width=0,
        hovertemplate="%{y}<br>要求岗位：%{x} 个<br>占比：%{text:.1f}%<extra></extra>",
    )
    fig.update_layout(xaxis_title="要求该技能的岗位数", yaxis_title="")
    style_fig(fig, height=380, show_legend=False)
    plot(st, fig, key="home_top_skills")
    chart_note(st, "回答：如果只能先学几项技能，学什么最能覆盖更多岗位？")

    section(st, "三步完成一次简历诊断", "大约 1 分钟，无需注册")
    st.markdown(
        '<div class="feature-grid">'
        '<div class="feature-card"><div class="feature-num">①</div><h3>选择目标</h3>'
        '<p>岗位方向、城市、学历与经验，系统自动匹配市场基准样本。</p></div>'
        '<div class="feature-card"><div class="feature-num">②</div><h3>勾选技能</h3>'
        '<p>把已熟练和仅了解的技能分别勾选，得到技能画像。</p></div>'
        '<div class="feature-card"><div class="feature-num">③</div><h3>拿到报告</h3>'
        '<p>查看匹配度、缺口、薪资定位与学习计划，可下载 Markdown 报告。</p></div>'
        '</div>',
        unsafe_allow_html=True,
    )
    st.info("演示数据为模拟岗位样本，用于展示产品流程；接入真实招聘数据的方法见「关于与数据说明」。", icon="ℹ️")


# ============================ 市场画像 ============================
def page_market():
    page_head("市场画像", "按岗位方向、城市、经验与学历拆解就业市场的需求与薪资结构")

    roles = role_stats(df)["role"].tolist()
    cities = df.groupby("city")["job_id"].count().sort_values(ascending=False).index.tolist()
    sel_roles = st.pills("岗位方向（不选 = 全部）", roles, default=roles,
                         selection_mode="multi", key="m_roles")
    sel_cities = st.pills("城市（不选 = 全部）", cities, default=cities,
                          selection_mode="multi", key="m_cities")
    c3, c4 = st.columns(2)
    sel_exp = c3.pills("经验要求（不选 = 全部）", EXPERIENCE_ORDER, default=EXPERIENCE_ORDER,
                       selection_mode="multi", key="m_exp")
    sel_edu = c4.pills("学历要求（不选 = 全部）", EDUCATION_ORDER, default=EDUCATION_ORDER,
                       selection_mode="multi", key="m_edu")

    f = filter_jobs(df, sel_roles, sel_cities, sel_exp, sel_edu)
    if f.empty:
        st.warning("当前筛选条件下没有岗位，请放宽条件。")
        return

    st.markdown(
        stat_grid([
            ("岗位数", f"{len(f):,}", "当前筛选范围"),
            ("月薪中位数", f"{f['salary_avg'].median():.1f}k", "税前 · 千元/月"),
            ("月薪 25–75 分位", salary_range_text(f), "一半岗位落在该区间"),
            ("平均技能要求", f"{f['skill_count'].mean():.1f} 项", "每个岗位列出的技能数"),
        ]),
        unsafe_allow_html=True,
    )

    section(st, "城市薪资对比", "同一筛选范围内，各城市岗位的月薪中位数")
    cs = city_stats(f)
    fig = px.bar(
        cs.sort_values("月薪中位数"),
        x="月薪中位数",
        y="city",
        orientation="h",
        text="月薪中位数",
        color_discrete_sequence=[BLUE],
        hover_data={"岗位数": True},
    )
    fig.update_traces(
        texttemplate="%{text:.1f}k",
        textposition="outside",
        cliponaxis=False,
        hovertemplate="%{y}<br>月薪中位数：%{x:.1f}k<br>岗位数：%{customdata[0]}<extra></extra>",
    )
    fig.update_layout(xaxis_title="月薪中位数（千元/月）", yaxis_title="")
    style_fig(fig, height=360, show_legend=False)
    plot(st, fig, key="m_city_salary")
    chart_note(st, "回答：同样的岗位方向，在哪些城市更值钱？")

    section(st, "岗位方向：需求与薪资", "左边看机会多少，右边看起薪高低")
    rs = role_stats(f)
    col1, col2 = st.columns(2)
    with col1:
        fig = px.bar(
            rs.sort_values("岗位数"),
            x="岗位数",
            y="role",
            orientation="h",
            text="岗位数",
            color_discrete_sequence=[BLUE],
        )
        fig.update_traces(
            texttemplate="%{text}",
            textposition="outside",
            cliponaxis=False,
            hovertemplate="%{y}<br>岗位数：%{x}<extra></extra>",
        )
        fig.update_layout(xaxis_title="岗位数", yaxis_title="")
        style_fig(fig, height=340, show_legend=False)
        plot(st, fig, key="m_role_count")
    with col2:
        fig = px.bar(
            rs.sort_values("月薪中位数"),
            x="月薪中位数",
            y="role",
            orientation="h",
            text="月薪中位数",
            color_discrete_sequence=[ORANGE],
        )
        fig.update_traces(
            texttemplate="%{text:.1f}k",
            textposition="outside",
            cliponaxis=False,
            hovertemplate="%{y}<br>月薪中位数：%{x:.1f}k<extra></extra>",
        )
        fig.update_layout(xaxis_title="月薪中位数（千元/月）", yaxis_title="")
        style_fig(fig, height=340, show_legend=False)
        plot(st, fig, key="m_role_salary")
    chart_note(st, "回答：机会最多的方向是否也最赚钱？哪些方向属于「少而贵」？")

    section(st, "薪资分布", "筛选范围内所有岗位月薪的直方图")
    med = f["salary_avg"].median()
    fig = px.histogram(f, x="salary_avg", nbins=30, color_discrete_sequence=[BLUE])
    fig.update_traces(
        marker_line_width=1.4,
        marker_line_color=SURFACE,
        hovertemplate="月薪 %{x:.1f}k 附近<br>岗位数：%{y}<extra></extra>",
    )
    fig.add_vline(
        x=med,
        line_dash="dash",
        line_color=INK,
        line_width=1.5,
        annotation_text=f"中位数 {med:.1f}k",
        annotation_position="top",
        annotation_font=dict(size=12, color=INK),
    )
    fig.update_layout(xaxis_title="月薪（千元/月）", yaxis_title="岗位数")
    style_fig(fig, height=360, show_legend=False)
    plot(st, fig, key="m_salary_hist")
    chart_note(st, "回答：大多数岗位的薪资落在什么区间？薪资是不是被少数高薪岗位拉高了？")

    section(st, "经验与学历门槛", "市场愿意招应届生吗？学历要求有多高？")
    col1, col2 = st.columns(2)
    with col1:
        exp_counts = (
            f["experience"].value_counts().reindex(EXPERIENCE_ORDER).fillna(0).astype(int).reset_index()
        )
        exp_counts.columns = ["experience", "岗位数"]
        fig = px.bar(
            exp_counts,
            x="experience",
            y="岗位数",
            text="岗位数",
            color_discrete_sequence=[BLUE],
        )
        fig.update_traces(textposition="outside", cliponaxis=False)
        fig.update_layout(xaxis_title="", yaxis_title="岗位数")
        style_fig(fig, height=320, show_legend=False)
        plot(st, fig, key="m_exp_chart")
    with col2:
        edu_counts = (
            f["education"].value_counts().reindex(EDUCATION_ORDER).fillna(0).astype(int).reset_index()
        )
        edu_counts.columns = ["education", "岗位数"]
        fig = px.bar(
            edu_counts,
            x="education",
            y="岗位数",
            text="岗位数",
            color_discrete_sequence=[AQUA],
        )
        fig.update_traces(textposition="outside", cliponaxis=False)
        fig.update_layout(xaxis_title="", yaxis_title="岗位数")
        style_fig(fig, height=320, show_legend=False)
        plot(st, fig, key="m_edu_chart")
    chart_note(st, "回答：应届生能投的岗位占多少？哪些方向对学历更敏感？")

    section(st, "行业分布", "岗位数量最多的行业")
    ind = f["industry"].value_counts().head(10).rename_axis("industry").reset_index(name="岗位数")
    fig = px.bar(
        ind.sort_values("岗位数"),
        x="岗位数",
        y="industry",
        orientation="h",
        text="岗位数",
        color_discrete_sequence=[BLUE],
    )
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_layout(xaxis_title="岗位数", yaxis_title="")
    style_fig(fig, height=360, show_legend=False)
    plot(st, fig, key="m_industry")
    chart_note(st, "回答：招聘需求主要集中在哪些行业？")

    section(st, "招聘需求的时间节奏", "不同月份的岗位发布量")
    month = (
        f.groupby("posted_month")["job_id"].count().sort_index()
        .rename_axis("月份").reset_index(name="岗位数")
    )
    month["月份"] = month["月份"].str[5:7].astype(int).astype(str) + "月"
    fig = px.line(month, x="月份", y="岗位数", markers=True, color_discrete_sequence=[BLUE])
    fig.update_traces(
        line_width=3,
        marker_size=8,
        fill="tozeroy",
        fillcolor="rgba(108,92,231,0.10)",
        hovertemplate="%{x}<br>岗位数：%{y}<extra></extra>",
    )
    fig.update_layout(xaxis_title="", yaxis_title="岗位数")
    fig.update_xaxes(type="category")
    style_fig(fig, height=340, show_legend=False)
    plot(st, fig, key="m_month")
    chart_note(st, "回答：校招与社招需求是否存在「金三银四」「金九银十」的季节性？")

    with st.expander("查看筛选后的岗位明细"):
        show = f[["title", "company", "industry", "city", "salary_avg",
                  "experience", "education", "skills"]].copy()
        show["skills"] = show["skills"].apply(lambda xs: "、".join(xs))
        show.columns = ["岗位", "公司", "行业", "城市", "月薪(千元)", "经验", "学历", "技能"]
        st.dataframe(show, height=360, width="stretch", hide_index=True)
        st.download_button(
            "⬇️ 下载筛选结果 CSV",
            f.to_csv(index=False).encode("utf-8-sig"),
            file_name="joblens_market_filtered.csv",
            mime="text/csv",
        )


# ============================ 技能图谱 ============================
def page_skills():
    page_head("技能图谱", "从岗位描述中抽取技能关键词，看需求热度、岗位差异与薪资溢价")

    roles = role_stats(df)["role"].tolist()
    sel_roles = st.multiselect(
        "岗位方向（不选等于全部）", roles, default=[], key="s_roles", placeholder="全部岗位方向"
    )
    f = filter_jobs(df, roles=sel_roles) if sel_roles else df

    demand = skill_demand(f, 15)
    if demand.empty:
        st.warning("当前范围内没有技能数据。")
        return

    section(st, "技能需求 Top 15", "要求该技能的岗位占比越高，说明它越「通用」")
    fig = px.bar(
        demand.sort_values("岗位数"),
        x="需求占比",
        y="skill",
        orientation="h",
        text="需求占比",
        color_discrete_sequence=[BLUE],
        custom_data=["岗位数"],
    )
    fig.update_traces(
        texttemplate="%{text:.0f}%",
        textposition="outside",
        cliponaxis=False,
        hovertemplate="%{y}<br>要求岗位：%{customdata[0]} 个<br>占比：%{x:.1f}%<extra></extra>",
    )
    fig.update_layout(xaxis_title="要求该技能的岗位占比（%）", yaxis_title="")
    style_fig(fig, height=500, show_legend=False)
    plot(st, fig, key="s_top15")
    chart_note(st, "回答：哪些技能是大多数岗位的「入场券」，哪些只是加分项？")

    section(st, "技能 × 岗位方向热力图", "每个岗位方向的岗位中，要求该技能的比例（%）")
    matrix = skill_role_matrix(f, 10)
    if not matrix.empty:
        fig = go.Figure(
            data=go.Heatmap(
                z=matrix.values,
                x=matrix.columns.tolist(),
                y=matrix.index.tolist(),
                colorscale=BLUE_SCALE_TEXT,
                xgap=3,
                ygap=3,
                colorbar=dict(title=dict(text="占比 %", side="right"), thickness=12),
                hovertemplate="%{y} · %{x}<br>岗位占比：%{z:.1f}%<extra></extra>",
                text=[[f"{v:.0f}%" if v > 0 else "—" for v in row] for row in matrix.values],
                texttemplate="%{text}",
                textfont=dict(color="#1e1b3a", size=11),
            )
        )
        fig.update_layout(xaxis_title="", yaxis_title="", margin=dict(l=8, r=8, t=10, b=8))
        style_fig(fig, height=400, show_legend=False, margin_top=10)
        fig.update_yaxes(showgrid=False)
        fig.update_xaxes(showline=False)
        plot(st, fig, key="s_heatmap")
        with st.expander("查看热力图数据表"):
            st.dataframe(matrix.style.format("{:.1f}%"), width="stretch")
        chart_note(st, "回答：不同岗位方向的核心技能组合有什么差异？转方向要补哪些课？")

    section(st, "技能薪资溢价", "控制岗位方向后，「要求该技能」与「不要求」岗位的月薪中位数之差")
    premium = skill_salary_premium(f)
    if not premium.empty:
        premium = premium.sort_values("月薪溢价(千元)")
        colors = [BLUE if v >= 0 else RED for v in premium["月薪溢价(千元)"]]
        fig = go.Figure(
            go.Bar(
                x=premium["月薪溢价(千元)"],
                y=premium["skill"],
                orientation="h",
                marker_color=colors,
                marker_line_width=0,
                text=[f"{v:+.1f}k" for v in premium["月薪溢价(千元)"]],
                textposition="outside",
                cliponaxis=False,
                customdata=premium[["岗位数", "溢价幅度(%)", "月薪溢价(千元)"]].values,
                hovertemplate=(
                    "%{y}<br>溢价：%{customdata[2]:+.2f}k/月<br>"
                    "幅度：%{customdata[1]:+.1f}%<br>要求岗位：%{customdata[0]} 个<extra></extra>"
                ),
            )
        )
        fig.add_vline(x=0, line_color=AXIS, line_width=1)
        fig.update_layout(
            xaxis_title="相对同方向其他岗位的月薪溢价（千元/月）",
            yaxis_title="",
            margin=dict(l=8, r=30, t=20, b=8),
        )
        style_fig(fig, height=620, show_legend=False, margin_top=20)
        plot(st, fig, key="s_premium")
        chart_note(st, "回答：哪些技能真正能带来薪资提升？蓝色为正溢价，红色为负溢价（样本波动）。")

    section(st, "技能组合", "经常在同一类岗位中同时出现的技能对")
    pairs = Counter()
    for _, row in f.iterrows():
        xs = sorted(set(row["skills"]))
        for i in range(len(xs)):
            for j in range(i + 1, len(xs)):
                pairs[(xs[i], xs[j])] += 1
    if pairs:
        top_pairs = pd.DataFrame(
            [(a, b, c) for (a, b), c in pairs.most_common(10)],
            columns=["技能 A", "技能 B", "共同出现岗位数"],
        )
        st.dataframe(top_pairs, hide_index=True, width="stretch")
        chart_note(st, "回答：哪些技能适合打包学习，组合起来更有竞争力？")


# ============================ 简历差距诊断 ============================
def page_diagnosis():
    page_head("简历差距诊断", "选择目标岗位并勾选技能，量化你与市场要求之间的距离")

    all_skills = (
        explode_skills(df).groupby("skill")["job_id"].nunique()
        .sort_values(ascending=False).index.tolist()
    )
    roles = role_stats(df)["role"].tolist()
    cities = df.groupby("city")["job_id"].count().sort_values(ascending=False).index.tolist()
    default_city = "成都" if "成都" in cities else cities[0]

    with st.container(border=True):
        c1, c2, c3, c4 = st.columns(4)
        role = c1.selectbox("目标岗位", roles, index=roles.index("数据分析") if "数据分析" in roles else 0)
        city = c2.selectbox("目标城市", cities, index=cities.index(default_city))
        edu = c3.selectbox("最高学历", EDUCATION_ORDER,
                           index=EDUCATION_ORDER.index("本科"))
        exp = c4.selectbox("工作经验", EXPERIENCE_ORDER, index=0)

        c5, c6 = st.columns(2)
        skilled = c5.multiselect(
            "已熟练的技能（能独立完成工作）",
            all_skills,
            default=[s for s in ["Excel", "沟通表达", "数据可视化"] if s in all_skills],
            key="d_skilled",
        )
        familiar = c6.multiselect(
            "仅了解的技能（学过但没实战）",
            [s for s in all_skills if s not in skilled],
            default=[s for s in ["SQL", "Python", "统计分析"]
                     if s in all_skills and s not in skilled],
            key="d_familiar",
        )

    user_skills = {s: 1.0 for s in skilled}
    user_skills.update({s: 0.5 for s in familiar})

    bench, note = get_benchmark(df, role, city)
    st.caption(note)

    result = diagnose(bench, user_skills, edu, exp, universe=all_skills[:15])
    if result is None:
        st.warning("该岗位的市场样本不足，暂时无法诊断。请换一个岗位或城市。")
        return

    salary = result["salary"]
    st.markdown(
        stat_grid([
            ("技能匹配度", f"{result['score']}/100", "加权技能覆盖率"),
            ("预估月薪", f"{salary['预测月薪']:.1f}k" if salary else "—", "KNN 近邻估计"),
            ("薪资竞争力分位", f"{salary['竞争力分位']:.0f}%" if salary else "—", "在基准样本中的位置"),
            ("对标样本", f"{result['bench_n']} 个", "同岗位同城市（不足时全国）"),
        ]),
        unsafe_allow_html=True,
    )

    extra = f"在「{role}·{city}」的市场要求中，你覆盖了约 {result['score']}% 的核心技能权重。"
    st.markdown(result_banner(result["level"], result["status"], result["score"], extra),
                unsafe_allow_html=True)

    section(st, "技能对照", "市场需求度 vs 你的掌握度（熟练=100，了解=50，未掌握=0）")
    detail = result["detail"].sort_values("市场需求度")
    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=detail["skill"], x=detail["市场需求度"], orientation="h", name="市场需求度",
        marker_color=BLUE, marker_line=dict(color=SURFACE, width=1.5),
        hovertemplate="%{y}<br>市场需求度：%{x:.0f}%<extra></extra>",
    ))
    fig.add_trace(go.Bar(
        y=detail["skill"], x=detail["我的掌握度"], orientation="h", name="我的掌握度",
        marker_color=ORANGE, marker_line=dict(color=SURFACE, width=1.5),
        hovertemplate="%{y}<br>我的掌握度：%{x:.0f}%<extra></extra>",
    ))
    fig.update_layout(
        barmode="group", bargap=0.28, bargroupgap=0.08,
        xaxis_title="百分比（%）", yaxis_title="",
        xaxis_range=[0, 105],
    )
    style_fig(fig, height=440, show_legend=True, margin_top=40)
    plot(st, fig, key="d_compare")
    chart_note(st, "回答：哪些技能市场很看重、而你现在是空白？哪些只是「了解」但市场要求熟练？")

    missing = result["missing"]
    tab_missing, tab_plan = st.tabs(["🎯 关键缺口", "🗓️ 学习计划"])
    with tab_missing:
        st.caption("按需求热度与薪资溢价排序，优先补前 3 项。")
        if missing is None or missing.empty:
            st.success("核心技能已基本覆盖，建议把「了解」升级为「熟练」，并补充项目经历。")
        else:
            show_missing = missing.rename(columns={
                "市场需求占比(%)": "市场需求占比",
                "薪资溢价(%)": "薪资溢价",
            })
            st.dataframe(
                show_missing,
                hide_index=True,
                width="stretch",
                column_config={
                    "市场需求占比": st.column_config.ProgressColumn(
                        "市场需求占比", min_value=0, max_value=100, format="%.0f%%"
                    ),
                    "薪资溢价": st.column_config.NumberColumn("薪资溢价", format="%.1f%%"),
                },
            )
    with tab_plan:
        st.caption("从缺口清单自动生成，按技能需求优先级排序；周期可按个人节奏调整。")
        plan = build_learning_plan(missing, max_skills=3)
        if plan.empty:
            st.info("暂无待补技能，建议进入「岗位探索」寻找匹配岗位并准备面试。")
        else:
            st.dataframe(plan, hide_index=True, width="stretch")

    if salary:
        section(st, "薪资定位", "基于经验、学历与技能组合的 KNN 近邻估计")
        c1, c2, c3 = st.columns(3)
        c1.metric("预测月薪", f"{salary['预测月薪']:.1f}k")
        c2.metric("市场 25–75 分位", f"{salary['市场P25']:.1f}k – {salary['市场P75']:.1f}k")
        c3.metric("你的竞争力分位", f"{salary['竞争力分位']:.0f}%")
        chart_note(
            st,
            f"方法：在 {result['bench_n']} 个基准岗位中，取经验、学历与技能向量最接近的 "
            f"{salary['近邻数']} 个岗位，按距离加权估计月薪。结果仅作参考，不构成薪酬承诺。",
        )

    section(st, "AI 深度解读（可选）", "已配置 DeepSeek API 时，可生成更具体的个性化建议")
    with st.expander("配置 DeepSeek API Key 并生成"):
        st.caption("Key 仅用于本次请求，不会写入仓库或日志。课程 W7 已学习 DeepSeek API 接入。")
        api_key = st.text_input("DeepSeek API Key", type="password", key="d_api_key")
        if st.button("生成 AI 诊断", type="primary"):
            if not api_key.strip():
                st.warning("请先填写 API Key。没有 Key 也可以使用上面的规则版诊断与学习计划。")
            else:
                profile = {
                    "role": role,
                    "city": city,
                    "education": edu,
                    "experience": exp,
                    "skills": "、".join(f"{k}({('熟练' if v >= 1 else '了解')})"
                                      for k, v in user_skills.items()) or "未填写",
                    "top_skills": "、".join(result["top_skills"]),
                }
                miss_text = "、".join(result["missing"]["技能"].tolist()[:5]) if not result["missing"].empty else "无明显缺口"
                try:
                    with st.spinner("正在生成诊断建议…"):
                        text = ai_diagnosis(api_key.strip(), profile, miss_text, result["score"])
                    st.markdown(text)
                except Exception as e:
                    st.error(f"AI 诊断失败：{e}")

    report = build_report(role, city, edu, exp, user_skills, result)
    st.download_button(
        "⬇️ 下载完整诊断报告（Markdown）",
        report.encode("utf-8"),
        file_name=f"职镜诊断报告_{role}_{city}.md",
        mime="text/markdown",
    )


def build_report(role, city, edu, exp, user_skills, result):
    now = dt.date.today().strftime("%Y-%m-%d")
    lines = [
        "# 职镜 JobLens · 简历差距诊断报告",
        "",
        f"- 生成日期：{now}",
        f"- 目标岗位：{role} · {city}",
        f"- 学历 / 经验：{edu} / {exp}",
        f"- 技能匹配度：**{result['score']}/100**（{result['level']}）",
        f"- 对标样本：{result['bench_n']} 个岗位",
        "",
        "## 一、技能对照（市场需求度 vs 我的掌握度）",
        "",
        "| 技能 | 市场需求度 | 我的掌握度 |",
        "|---|---|---|",
    ]
    for _, r in result["detail"].iterrows():
        lines.append(f"| {r['skill']} | {r['市场需求度']:.0f}% | {r['我的掌握度']:.0f}% |")

    lines += ["", "## 二、关键缺口（按优先级）", ""]
    if result["missing"].empty:
        lines.append("核心技能已基本覆盖。")
    else:
        lines += ["| 技能 | 市场需求占比 | 薪资溢价 | 优先级 |", "|---|---|---|---|"]
        for _, r in result["missing"].head(8).iterrows():
            lines.append(
                f"| {r['技能']} | {r['市场需求占比(%)']:.0f}% | {r['薪资溢价(%)']:+.1f}% | {r['优先级']} |"
            )

    lines += ["", "## 三、四周学习计划", ""]
    plan = build_learning_plan(result["missing"], max_skills=3)
    if plan.empty:
        lines.append("暂无待补技能。")
    else:
        lines += ["| 阶段 | 技能 | 建议动作 | 周期 | 验收产出 |", "|---|---|---|---|---|"]
        for _, r in plan.iterrows():
            lines.append(
                f"| {r['阶段']} | {r['技能']} | {r['建议动作']} | {r['建议周期']} | {r['验收产出']} |"
            )

    if result["salary"]:
        s = result["salary"]
        lines += [
            "", "## 四、薪资定位（KNN 近邻估计）", "",
            f"- 预测月薪：{s['预测月薪']:.1f}k",
            f"- 市场 25–75 分位：{s['市场P25']:.1f}k – {s['市场P75']:.1f}k",
            f"- 在基准样本中的竞争力分位：{s['竞争力分位']:.0f}%",
        ]

    lines += [
        "", "---", "",
        "> 数据为演示用模拟样本，结论仅用于产品展示，不构成求职或薪酬承诺。",
        "> 由 职镜 JobLens（数据分析与可视化课程个人项目）生成。",
    ]
    return "\n".join(lines)


# ============================ 岗位探索 ============================
def page_jobs():
    page_head("岗位探索", "按条件筛选岗位，查看技能要求并导出数据")

    roles = role_stats(df)["role"].tolist()
    cities = df.groupby("city")["job_id"].count().sort_values(ascending=False).index.tolist()
    c1, c2, c3 = st.columns([1.2, 1.2, 1])
    sel_roles = c1.multiselect("岗位方向", roles, default=[], key="j_roles", placeholder="全部")
    sel_cities = c2.multiselect("城市", cities, default=[], key="j_cities", placeholder="全部")
    sel_exp = c3.multiselect("经验要求", EXPERIENCE_ORDER, default=[], key="j_exp", placeholder="全部")

    c4, c5 = st.columns([2, 1])
    keyword = c4.text_input("关键词搜索（岗位 / 公司 / 技能）", placeholder="例如：数据分析、SQL、成都")
    min_salary = c5.slider("最低月薪（千元）", 0, 30, 0, key="j_salary")

    f = filter_jobs(df, sel_roles, sel_cities, sel_exp)
    if keyword:
        kw = keyword.lower()
        mask = (
            f["title"].str.lower().str.contains(kw, na=False)
            | f["company"].str.lower().str.contains(kw, na=False)
            | f["skills"].apply(lambda xs: any(kw in s.lower() for s in xs))
        )
        f = f[mask]
    f = f[f["salary_avg"] >= min_salary]

    st.caption(f"共找到 {len(f):,} 个岗位")
    if f.empty:
        st.warning("没有符合条件的岗位，试试减少筛选条件。")
        return

    show = f.sort_values("salary_avg", ascending=False).copy()
    show["月薪区间"] = show.apply(
        lambda r: f"{r['salary_min']:.1f}k – {r['salary_max']:.1f}k", axis=1
    )
    show["技能要求"] = show["skills"].apply(
        lambda xs: "、".join(xs[:5]) + (" 等" if len(xs) > 5 else "")
    )
    show = show[["title", "company", "city", "月薪区间",
                 "experience", "education", "技能要求"]]
    show.columns = ["岗位", "公司", "城市", "月薪区间", "经验", "学历", "技能要求"]
    st.dataframe(show, hide_index=True, width="stretch", height=520)
    st.download_button(
        "⬇️ 下载岗位数据 CSV",
        f.to_csv(index=False).encode("utf-8-sig"),
        file_name="joblens_jobs_filtered.csv",
        mime="text/csv",
    )


# ============================ 关于 ============================
def page_about():
    page_head("关于与数据说明", "产品方法、数据口径、局限与部署方式")

    st.markdown(
        """
### 产品是什么

**职镜 JobLens** 是一个面向财经类大学生的求职诊断工具。它把公开招聘信息整理成可比较的市场画像，
再把用户填写的技能画像与市场基准逐项对照，输出 **0–100 的加权技能匹配度**、**缺口清单**、
**KNN 薪资定位** 与 **可执行学习计划**。

核心问题：*"我的简历离目标岗位到底差多少？下一步最该补什么？"*

### 数据来源与口径

- **当前演示数据**：`data/jobs_sample.csv`，1,800 条**模拟岗位**（随机生成，非真实招聘信息），
  用于展示完整流程。技能与薪资分布参考了财经类岗位的常见结构，但不代表真实市场。
- **接入真实数据**：运行 `python scripts/collect_jobs.py --input raw_jobs.csv`。
  支持平台官方导出、公开数据集或学校就业中心数据；脚本自动映射列名、解析 `8-12K·13薪`
  一类薪资文本、清洗技能关键词并去重。
- **合规**：只采集公开岗位信息，不采集个人联系方式；获取方式需符合平台 robots 协议与服务条款。
  正式版本建议在 README 中注明数据获取日期与样本量。
- **薪资单位**：千元/月（税前），取岗位薪资区间中值。

### 方法

1. **技能抽取**：从岗位技能文本中匹配技能词表，得到每个岗位的技能集合。
2. **市场基准**：优先取「目标岗位 × 目标城市」，样本少于 30 条时自动退化为全国口径。
3. **匹配度**：取基准中需求最高的 12 项技能，以其岗位覆盖率为权重，
   `score = Σ(权重 × 掌握度) / Σ权重 × 100`；熟练 = 1.0，了解 = 0.5。
4. **薪资定位**：以经验、学历与技能二元向量为特征，用 KNN（k≈25，距离加权）
   在相似岗位中估计月薪，并给出市场 25–75 分位与竞争力分位。
5. **缺口排序**：`优先级 = 技能需求占比 × (1 + 薪资溢价幅度)`，兼顾"常用"与"值钱"。
6. **AI 解读（可选）**：用户自行提供 DeepSeek API Key，调用 `deepseek-chat` 生成个性化建议；
   不填 Key 时，规则版诊断与学习计划完整可用。

### 局限

- 模拟数据的技能共现与薪资关系偏理想化，真实数据下结论会更有说服力。
- 岗位文本中的技能靠词表匹配，可能漏掉同义表达（如 "BI 工具" 与 "Power BI"）。
- 匹配度只反映技能覆盖，不含项目经历、实习质量、面试表现等维度。
- 薪资为岗位标称区间中值，不等于实际到手工资。

### 技术栈与部署

`Python · Streamlit · Pandas · NumPy · Plotly · scikit-learn · DeepSeek API（可选）`

本地运行：

```bash
pip install -r requirements.txt
streamlit run app.py
```

部署到 Streamlit Community Cloud：把仓库连接到 Streamlit Cloud，入口选择 `app.py`，
依赖由 `requirements.txt` 自动安装；如需 AI 功能，可在 Secrets 中配置 `DEEPSEEK_API_KEY`。

### 作者

郝家仪 · 数据分析与可视化 2026 秋季课程个人项目
"""
    )


# ============================ 路由 ============================
if page == "首页":
    page_home()
elif page == "市场画像":
    page_market()
elif page == "技能图谱":
    page_skills()
elif page == "简历诊断":
    page_diagnosis()
elif page == "岗位探索":
    page_jobs()
else:
    page_about()
