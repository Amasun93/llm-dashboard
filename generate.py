"""
LLM Dashboard Generator
Reads data from models.json and the template HTML, generates the final index.html.

The template uses <!-- GEN:SECTION_NAME --> markers to identify replaceable sections.
Run: python generate.py
"""
import json
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data", "models.json")
TEMPLATE_FILE = os.path.join(BASE_DIR, "template.html")
OUTPUT_FILE = os.path.join(BASE_DIR, "index.html")


def load_data():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def load_template():
    with open(TEMPLATE_FILE, "r", encoding="utf-8") as f:
        return f.read()


def score_class(score):
    if score >= 90: return "high"
    if score >= 80: return "high"
    if score >= 70: return "mid"
    return "low"


def generate_ranking_items(models):
    sorted_models = sorted(models, key=lambda x: x["composite_score"], reverse=True)
    html_parts = []

    for i, m in enumerate(sorted_models):
        rank = i + 1
        is_top3 = rank <= 3
        is_free = m["free"]
        origin_type = "domestic" if m["origin"] == "国产" else "foreign"
        origin_label = "国产" if m["origin"] == "国产" else "海外"
        gradient = "var(--accent-blue),var(--accent-cyan)" if m["origin"] == "海外" else "var(--accent-gold),var(--accent-orange)"

        tags_html = f'<span class="tag tag-{origin_type}">{origin_label}</span>'
        for tag in m["tags"]:
            tag_class = "tag-premium" if tag in ("综合最强", "旗舰", "性价比之王", "甜点模型") else "tag-cheap"
            tags_html += f'<span class="tag {tag_class}">{tag}</span>'

        desc_parts = [m["provider"]]
        if m["origin"] == "国产":
            desc_parts.append("中国")
        else:
            desc_parts.append("美国")
        if rank == 1:
            desc_parts.append("2026.4 最新")
        elif "免费" in m["tags"]:
            desc_parts.append("免费方案")
        elif "性价比" in " ".join(m["tags"]):
            desc_parts.append("性价比王")

        desc = " · ".join(desc_parts)
        rank_num_class = " top3" if is_top3 else ""
        data_free_attr = 'data-free="true" ' if is_free else ""
        logo_fallback = m['name'][0]
        onerror_js = "this.style.display='none';this.parentNode.innerHTML='<span class=\\'logo-fallback\\'>" + logo_fallback + "</span>'"

        html_parts.append(                """                <!-- Row %d -->
                <div class="ranking-item %s" data-type="%s" %s>
                    <div class="rank-num%s">%d</div>
                    <div class="rank-model">
                        <div class="model-logo %s"><img src="%s" alt="%s" onerror="%s"></div>
                        <div class="model-info">
                            <h3>%s</h3>
                            <p>%s</p>
                        </div>
                    </div>
                    <div class="rank-tags">
                        %s
                    </div>
                    <div class="rank-score">
                        <div class="rank-score-value %s">%d</div>
                        <div class="rank-score-bar"><div class="rank-score-bar-fill" style="width:%d%%;background:linear-gradient(90deg,%s);"></div></div>
                    </div>
                </div>""" % (
            rank, origin_type, origin_type, data_free_attr,
            rank_num_class, rank,
            m['logo_class'], m['logo_url'], m['provider'], onerror_js,
            m['name'], desc,
            tags_html,
            score_class(m['composite_score']), m['composite_score'],
            m['composite_score'], gradient
        ))

    return "\n".join(html_parts)


def generate_dimension_cards(models):
    dims = [
        ("reasoning", "🧠", "逻辑推理", "解决数学题、科学推理、逻辑谜题、复杂分析问题的能力。"),
        ("chinese", "🇨🇳", "中文能力", "理解中文语境、成语、古文、写作风格的能力。"),
        ("coding", "💻", "编程能力", "写代码、修Bug、做Code Review、理解复杂代码库的能力。"),
        ("multimodal", "🖼️", "多模态", "识别图片、图表、截图，以及看图回答问题的能力。"),
        ("agent", "🤖", "Agent能力", "自主操作工具、写代码、调试、完成任务链的能力。"),
        ("language", "📖", "语言写作", "写文章、翻译、改写、总结、生成结构化文本的能力。"),
    ]

    html_parts = []
    for dim_key, emoji, title, desc in dims:
        sorted_models = sorted(models, key=lambda x: x["scores"][dim_key], reverse=True)
        top3 = sorted_models[:3]
        bottom = sorted_models[-1]

        rows = ""
        for m in top3:
            s = m["scores"][dim_key]
            rows += f"""                <tr>
                    <td><strong>{m['name']}</strong></td>
                    <td class="score-best">{s}</td>
                </tr>
"""
        rows += f"""                <tr>
                    <td style="color:var(--text-muted)">{bottom['name']}</td>
                    <td class="score-weak">{bottom['scores'][dim_key]}</td>
                </tr>
"""

        html_parts.append(f"""            <div class="card">
                <h4 style="color:var(--accent-blue);margin-bottom:12px;font-size:16px;">{emoji} {title}</h4>
                <p style="font-size:13px;color:var(--text-secondary);line-height:1.7;margin-bottom:10px;"><strong style="color:var(--text-primary)">这是什么：</strong>{desc}</p>
                <p style="font-size:13px;color:var(--text-secondary);line-height:1.7;margin-bottom:10px;"><strong style="color:var(--text-primary)">对你有什么用：</strong>根据你的实际需求，不同分数的模型适合不同的使用场景。</p>
                <table class="mini-table" style="margin-bottom:10px;">
                    <thead><tr><th>模型</th><th>分数</th></tr></thead>
                    <tbody>
{rows}                    </tbody>
                </table>
            </div>""")

    return "\n".join(html_parts)


def generate_scenario_cards(scenarios):
    html_parts = []
    for s in scenarios:
        wf_steps = ""
        for step in s["workflow"]:
            wf_steps += f"""                            <div class="workflow-step"><span class="workflow-step-num">{step['step']}</span><span class="workflow-step-text"><strong>{step['title']}：</strong>{step['desc']}</span></div>
"""

        combos = s["combos"]
        is_complex = s["cost_max"] > 50

        extra_style = ' style="border-color:rgba(245,200,66,0.25);background:rgba(245,200,66,0.02);"' if is_complex else ""

        html_parts.append(f"""            <div class="scenario-card"{extra_style}>
                <div class="scenario-header" onclick="toggleCard(this)">
                    <span class="scenario-arrow">▶</span>
                    <span class="scenario-emoji">{s['emoji']}</span>
                    <div class="scenario-title-wrap">
                        <span class="scenario-title">{s['title']}</span>
                        <span class="scenario-subtitle">{s['subtitle']}</span>
                    </div>
                    <div class="scenario-cost">
                        <span class="scenario-cost-range">¥{s['cost_min']} ~ ¥{s['cost_max']}</span>
                        <span class="scenario-cost-hint">{s['cost_hint']}</span>
                    </div>
                </div>
                <div class="scenario-body">
                    <div class="scenario-content">
                        <div class="workflow">
                            <h5>典型工作流</h5>
{wf_steps}                        </div>
                        <div class="combo-grid">
                            <div class="combo-card best">
                                <div class="combo-card-label best">{combos['best']['label']}</div>
                                <div class="combo-card-model">{combos['best']['model']}</div>
                                <div class="combo-card-price best">{combos['best']['price']}<span class="cny-small">{combos['best']['cny']}</span></div>
                                <div class="combo-card-effect">效果：<strong>{combos['best']['score']}分</strong></div>
                            </div>
                            <div class="combo-card value">
                                <div class="combo-card-label value">{combos['value']['label']}</div>
                                <div class="combo-card-model">{combos['value']['model']}</div>
                                <div class="combo-card-price value">{combos['value']['price']}<span class="cny-small">{combos['value']['cny']}</span></div>
                                <div class="combo-card-effect">效果：<strong>{combos['value']['score']}分</strong></div>
                            </div>
                            <div class="combo-card free">
                                <div class="combo-card-label free">{combos['free']['label']}</div>
                                <div class="combo-card-model">{combos['free']['model']}</div>
                                <div class="combo-card-price free">{combos['free']['price']}<span class="cny-small">{combos['free']['cny']}</span></div>
                                <div class="combo-card-effect">效果：<strong>{combos['free']['score']}分</strong></div>
                            </div>
                        </div>
                        <div class="combo-note"><strong>💡 结论：</strong>{s['note']}</div>
                    </div>
                </div>
            </div>""")
    return "\n".join(html_parts)


def replace_section(html, start_marker, end_marker, replacement):
    start = html.find(start_marker)
    if start == -1:
        print(f"WARNING: Start marker not found: {start_marker[:50]}")
        return html
    end = html.find(end_marker, start + len(start_marker))
    if end == -1:
        print(f"WARNING: End marker not found: {end_marker[:50]}")
        return html
    return html[:start + len(start_marker)] + replacement + html[end:]


def generate():
    data = load_data()
    html = load_template()

    now = datetime.now().strftime("%Y年%m月%d日")
    html = html.replace("{{ GENERATED_AT }}", now)

    print("Generating ranking items...")
    ranking_html = generate_ranking_items(data["models"])
    html = replace_section(
        html,
        "<!-- DYNAMIC:RANKING_START -->\n",
        "<!-- DYNAMIC:RANKING_END -->",
        ranking_html
    )

    print("Generating dimension cards...")
    dim_html = generate_dimension_cards(data["models"])
    html = replace_section(
        html,
        "<!-- DYNAMIC:DIMENSION_START -->\n",
        "<!-- DYNAMIC:DIMENSION_END -->",
        dim_html
    )

    print("Generating scenario cards...")
    scenario_html = generate_scenario_cards(data["scenarios"])
    html = replace_section(
        html,
        "<!-- DYNAMIC:SCENARIO_START -->\n",
        "<!-- DYNAMIC:SCENARIO_END -->",
        scenario_html
    )

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(html)

    size_kb = os.path.getsize(OUTPUT_FILE) / 1024
    print(f"Done! Output: {OUTPUT_FILE} ({size_kb:.0f}KB)")
    print(f"Generated at: {now}")


if __name__ == "__main__":
    generate()
