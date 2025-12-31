import streamlit as st
import plotly.graph_objects as go

st.set_page_config(page_title="介護認定一次判定シミュレーター完全版", layout="wide")

st.markdown("""
    <head>
        <meta name="google" content="notranslate">
    </head>
    <style>
    .main { background-color: #fcfcfc; }
    .stRadio > label, .stCheckbox > label, p, li {
        font-family: sans-serif !important;
    }
    .stRadio > label { font-weight: bold; font-size: 1.0rem; color: #1e3a8a; }
    .stTabs [data-baseweb="tab-list"] { gap: 4px; }
    .stTabs [data-baseweb="tab"] {
        background-color: #f1f5f9;
        border: 1px solid #e2e8f0;
        border-radius: 4px 4px 0px 0px;
        padding: 6px 10px;
        font-size: 0.85rem;
        color: #64748b;
    }
    .stTabs [data-baseweb="tab"][aria-selected="true"] {
        background-color: #1e3a8a !important;
        color: white !important;
        border: 1px solid #1e3a8a;
    }
    div.stButton > button:first-child {
        background-color: #1e3a8a !important;
        color: white !important;
        font-weight: bold !important;
        font-size: 1.1rem !important;
        padding: 0.8rem 3rem !important;
        border-radius: 10px !important;
        border: 2px solid #1e3a8a !important;
        width: 100% !important;
        box-shadow: 0 4px 10px rgba(0,0,0,0.2) !important;
        cursor: pointer !important;
    }
    div.stButton > button:hover {
        background-color: #2563eb !important;
        border: 2px solid #2563eb !important;
        color: white !important;
    }
    </style>
    <script>
        window.parent.document.documentElement.lang = 'ja';
        window.parent.document.setAttribute('translate', 'no');
    </script>
    """, unsafe_allow_html=True)

st.title("⚖️ 介護認定 一次判定シミュレーター")
st.caption("厚生労働省 認定調査 調査員テキスト 2009改訂版 準拠")

with st.container():
    st.markdown("### 🌟 はじめる前に：介護認定の仕組み")
    st.info("""
    介護認定は、病状の重さだけでなく、**「1日に合計何分間の介護が必要か（基準時間）」**を基準に判定されます。
    
    1. **一次判定**：入力された74項目から時間を推計します。
    2. **二次判定**：主治医意見書や特記事項を専門家が読み込み最終決定します。
    3. **回答基準**：身体能力は『能力（やればできるか）』、生活動作は『実際の状況（手伝いの有無）』を選んでください。
    """)

GROUPS = {
    "身体": {
        "説明": "能力（やればできるか）で回答してください。杖や手すりが必要なら『自立』ではありません。",
        "items": {
            "1-1 麻痺(左上肢)": {"opt": ["なし", "あり"], "scr": [0.0, 6.5], "h": "麻痺があるか。"},
            "1-1 麻痺(右上肢)": {"opt": ["なし", "あり"], "scr": [0.0, 6.5], "h": "麻痺があるか。"},
            "1-1 麻痺(左下肢)": {"opt": ["なし", "あり"], "scr": [0.0, 6.5], "h": "麻痺があるか。"},
            "1-1 麻痺(右下肢)": {"opt": ["なし", "あり"], "scr": [0.0, 6.5], "h": "麻痺があるか。"},
            "1-1 麻痺(その他)": {"opt": ["なし", "あり"], "scr": [0.0, 6.5], "h": "その他部位。"},
            "1-2 拘縮(肩関節)": {"opt": ["なし", "あり"], "scr": [0.0, 2.3], "h": "関節の固まり。"},
            "1-2 拘縮(股関節)": {"opt": ["なし", "あり"], "scr": [0.0, 2.7], "h": "関節の固まり。"},
            "1-2 拘縮(膝関節)": {"opt": ["なし", "あり"], "scr": [0.0, 1.1], "h": "関節の固まり。"},
            "1-2 拘縮(その他)": {"opt": ["なし", "あり"], "scr": [0.0, 1.0], "h": "その他拘縮。"},
            "1-3 寝返り": {"opt": ["できる", "つかまれば可", "できない"], "scr": [0.0, 2.5, 9.0], "h": "手すり必要なら『可』。"},
            "1-4 起き上がり": {"opt": ["できる", "つかまれば可", "できない"], "scr": [0.0, 2.1, 8.8], "h": "上半身を起こせるか。"},
            "1-5 座位保持": {"opt": ["できる", "自分で支えれば可", "支えが必要", "できない"], "scr": [0.0, 1.6, 5.3, 10.0], "h": "10分座れるか。"},
            "1-6 両足立位保持": {"opt": ["できる", "支えが必要", "できない"], "scr": [0.0, 2.5, 8.7], "h": "10秒立っていられるか。"},
            "1-7 歩行": {"opt": ["できる", "つかまれば可", "できない"], "scr": [0.0, 2.1, 7.6], "h": "5m歩けるか。"},
            "1-8 立ち上がり": {"opt": ["できる", "つかまれば可", "できない"], "scr": [0.0, 2.6, 9.7], "h": "手をつかず立てるか。"},
            "1-9 片足立位保持": {"opt": ["できる", "支えが必要", "できない"], "scr": [0.0, 1.9, 7.3], "h": "数秒立てるか。"},
            "1-10 洗身": {"opt": ["介助されていない", "一部介助", "全介助"], "scr": [0.0, 1.8, 6.2], "h": "実際の手伝い。"},
            "1-11 つめ切り": {"opt": ["介助されていない", "一部介助", "全介助"], "scr": [0.0, 1.3, 4.1], "h": "切っている状況。"},
            "1-12 視力": {"opt": ["普通", "1m先が見える", "眼前で見える", "ほとんど見えず"], "scr": [0.0, 1.2, 2.3, 5.2], "h": "矯正後の能力。"},
            "1-13 聴力": {"opt": ["普通", "やっと聞こえる", "大声なら聞こえる", "ほとんど聞こえず"], "scr": [0.0, 0.2, 1.0, 1.8], "h": "補聴器後の能力。"},
        }
    },
    "生活": {
        "説明": "実際に行われている手伝いや声かけの状態（状況）を選んでください。",
        "items": {
            "2-1 移乗": {"opt": ["介助されていない", "見守り等", "一部介助", "全介助"], "scr": [0.0, 2.2, 5.6, 9.1], "h": "移乗の介助。"},
            "2-2 移動": {"opt": ["介助されていない", "見守り等", "一部介助", "全介助"], "scr": [0.0, 1.7, 4.4, 8.1], "h": "誘導や注視。"},
            "2-3 えん下": {"opt": ["問題なし", "見守り等", "できない"], "scr": [0.0, 3.0, 10.2], "h": "飲み込み。"},
            "2-4 食事摂取": {"opt": ["介助されていない", "見守り等", "一部介助", "全介助"], "scr": [0.0, 3.0, 5.2, 9.8], "h": "準備や片付け。"},
            "2-5 排尿": {"opt": ["介助されていない", "見守り等", "一部介助", "全介助"], "scr": [0.0, 1.3, 2.1, 7.2], "h": "後の掃除含む。"},
            "2-6 排便": {"opt": ["介助されていない", "見守り等", "一部介助", "全介助"], "scr": [0.0, 1.5, 2.3, 7.2], "h": "後の始末含む。"},
            "2-7 口腔清潔": {"opt": ["介助されていない", "一部介助", "全介助"], "scr": [0.0, 4.1, 9.3], "h": "歯磨き手伝い。"},
            "2-8 洗顔": {"opt": ["介助されていない", "一部介助", "全介助"], "scr": [0.0, 3.9, 9.0], "h": "誘導手助け。"},
            "2-9 整髪": {"opt": ["介助されていない", "一部介助", "全介助"], "scr": [0.0, 3.8, 7.9], "h": "髪の手入れ。"},
            "2-10 上衣着脱": {"opt": ["介助されていない", "見守り等", "一部介助", "全介助"], "scr": [0.0, 1.4, 3.7, 9.4], "h": "着替え手伝い。"},
            "2-11 ズボン着脱": {"opt": ["介助されていない", "見守り等", "一部介助", "全介助"], "scr": [0.0, 1.4, 3.3, 8.7], "h": "着替え手伝い。"},
            "2-12 外出頻度": {"opt": ["週1回以上", "月1回以上", "月1回未満"], "scr": [0.0, 0.7, 4.1], "h": "過去1ヶ月。"},
        }
    },
    "認知": {
        "説明": "頻度の目安：ときどき＝週1〜月1程度。ある＝ほぼ毎日。",
        "items": {
            "3-1 意思伝達": {"opt": ["できる", "ときどきできる", "ほとんど不可", "できない"], "scr": [0.0, 5.2, 13.5, 17.7], "h": "要求伝達。"},
            "3-2 日課の理解": {"opt": ["できる", "できない"], "scr": [0.0, 7.6], "h": "流れ。"},
            "3-3 生年月日": {"opt": ["できる", "できない"], "scr": [0.0, 11.3], "h": "年齢正答。"},
            "3-4 短期記憶": {"opt": ["問題なし", "問題あり"], "scr": [0.0, 7.0], "h": "直前の事。"},
            "3-5 自分の名前": {"opt": ["できる", "できない"], "scr": [0.0, 16.3], "h": "氏名。"},
            "3-6 季節の理解": {"opt": ["できる", "できない"], "scr": [0.0, 9.1], "h": "今の季節。"},
            "3-7 場所の理解": {"opt": ["できる", "できない"], "scr": [0.0, 11.6], "h": "場所。"},
            "3-8 徘徊": {"opt": ["なし", "ときどきある", "ある"], "scr": [0.0, 6.8, 9.5], "h": "目的なく歩く。"},
            "3-9 家に帰れない": {"opt": ["なし", "ときどきある", "ある"], "scr": [0.0, 5.2, 9.9], "h": "道に迷う。"},
        }
    },
    "精神": {
        "説明": "頻度に合わせて選択してください。",
        "items": {
            "4-1 被害的": {"opt": ["なし", "ときどきある", "ある"], "scr": [0.0, 3.8, 7.0], "h": "被害妄想等。"},
            "4-2 作話": {"opt": ["なし", "ときどきある", "ある"], "scr": [0.0, 4.8, 8.2], "h": "作り話。"},
            "4-3 感情不安定": {"opt": ["なし", "ときどきある", "ある"], "scr": [0.0, 2.5, 5.0], "h": "泣く怒る。"},
            "4-4 昼夜逆転": {"opt": ["なし", "ときどきある", "ある"], "scr": [0.0, 2.3, 4.2], "h": "夜間。"},
            "4-5 同じ話": {"opt": ["なし", "ときどきある", "ある"], "scr": [0.0, 1.9, 4.9], "h": "繰り返し。"},
            "4-6 大声を出す": {"opt": ["なし", "ときどきある", "ある"], "scr": [0.0, 4.2, 7.0], "h": "叫ぶ。"},
            "4-7 介護抵抗": {"opt": ["なし", "ときどきある", "ある"], "scr": [0.0, 3.7, 6.1], "h": "拒否。"},
            "4-8 落ち着きなし": {"opt": ["なし", "ときどきある", "ある"], "scr": [0.0, 5.7, 7.8], "h": "ソワソワ。"},
            "4-9 外に出たがる": {"opt": ["なし", "ときどきある", "ある"], "scr": [0.0, 6.4, 8.7], "h": "目が離せない。"},
            "4-10 収集癖": {"opt": ["なし", "ときどきある", "ある"], "scr": [0.0, 6.7, 8.3], "h": "ゴミ集め等。"},
            "4-11 物を壊す": {"opt": ["なし", "ときどきある", "ある"], "scr": [0.0, 8.4, 10.7], "h": "衣類破き等。"},
            "4-12 ひどい物忘れ": {"opt": ["なし", "ときどきある", "ある"], "scr": [0.0, 0.7, 4.0], "h": "紛失等。"},
            "4-13 独り言": {"opt": ["なし", "ときどきある", "ある"], "scr": [0.0, 4.2, 6.5], "h": "独り言。"},
            "4-14 勝手な行動": {"opt": ["なし", "ときどきある", "ある"], "scr": [0.0, 3.3, 6.3], "h": "危ない行動。"},
            "4-15 まとまらない": {"opt": ["なし", "ときどきある", "ある"], "scr": [0.0, 3.4, 5.3], "h": "支離滅裂。"},
        }
    },
    "社会": {
        "説明": "実際の手伝いの状況で回答してください。",
        "items": {
            "5-1 薬の内服": {"opt": ["介助されていない", "一部介助", "全介助"], "scr": [0.0, 11.3, 21.2], "h": "確認等。"},
            "5-2 金銭管理": {"opt": ["介助されていない", "一部介助", "全介助"], "scr": [0.0, 8.7, 18.2], "h": "支払い。"},
            "5-3 日常意思決定": {"opt": ["できる", "特別な場合除き可", "日常的に困難", "できない"], "scr": [0.0, 8.8, 17.0, 22.5], "h": "服選び等。"},
            "5-4 集団不適応": {"opt": ["なし", "ときどきある", "ある"], "scr": [0.0, 4.3, 6.1], "h": "交流。"},
            "5-5 買い物": {"opt": ["介助されていない", "見守り等", "一部介助", "全介助"], "scr": [0.0, 7.4, 9.2, 16.6], "h": "代行等。"},
            "5-6 簡単調理": {"opt": ["介助されていない", "見守り等", "一部介助", "全介助"], "scr": [0.0, 6.4, 6.8, 15.4], "h": "炊飯等。"},
        }
    }
}

MEDICAL_DATA = {
    "点滴の管理": 8.5, "中心静脈栄養": 8.5, "透析": 8.5, "ストーマ処置": 3.8,
    "酸素療法": 0.8, "レスピレーター": 4.5, "気管切開処置": 5.6, "経管栄養": 9.1,
    "モニター測定": 3.6, "じょくそう処置": 4.0, "喀痰吸引": 5.6, "カテーテル": 8.2
}

TOK_KI_DATA = {
    "二人介助": "移乗や入浴に常時、大人二人がかりでの介助が必要",
    "道迷い・徘徊": "近所で道に迷う、勝手に外に出て目が離せない",
    "金銭・買い物ミス": "何度も買う、お金の管理が全くできない",
    "強い介護抵抗": "入浴や更衣を激しく拒否し時間がかかる",
    "夜間頻回対応": "夜間に何度も起こされ介護者が寝不足",
    "状態の不安定": "入院後等で状態が急変している"
}

all_inputs = {}
tabs = st.tabs(list(GROUPS.keys()) + ["医療", "特記"])

for i, (group_name, content) in enumerate(GROUPS.items()):
    with tabs[i]:
        st.subheader(group_name)
        st.info(content["説明"])
        cols = st.columns(2)
        for idx, (item, data) in enumerate(content["items"].items()):
            with cols[idx % 2]:
                all_inputs[item] = st.radio(f"**{item}**", data["opt"], index=0, help=data["h"], key=f"r_{item}")

with tabs[5]:
    st.subheader("第6群：特別な医療")
    if 'med_none' not in st.session_state: st.session_state.med_none = False
    def sync_med():
        if st.session_state.med_none:
            for k in MEDICAL_DATA: st.session_state[f"cb_med_{k}"] = False
    def reset_med_none():
        if any([st.session_state[f"cb_med_{k}"] for k in MEDICAL_DATA]): st.session_state.med_none = False
    st.checkbox("🚫 特になし", key="med_none", on_change=sync_med)
    m_cols = st.columns(2)
    selected_meds = []
    for idx, name in enumerate(MEDICAL_DATA):
        with m_cols[idx % 2]:
            if st.checkbox(f"{name}", key=f"cb_med_{name}", on_change=reset_med_none):
                selected_meds.append(name)

with tabs[6]:
    st.subheader("📝 特記事項・判定")
    if 'tokki_none' not in st.session_state: st.session_state.tokki_none = False
    def sync_tok():
        if st.session_state.tokki_none:
            for k in TOK_KI_DATA: st.session_state[f"cb_tok_{k}"] = False
    def reset_tok_none():
        if any([st.session_state[f"cb_tok_{k}"] for k in TOK_KI_DATA]): st.session_state.tokki_none = False
    st.checkbox("🚫 特になし", key="tokki_none", on_change=sync_tok)
    t_cols = st.columns(2)
    selected_tokki = []
    for idx, name in enumerate(TOK_KI_DATA):
        with t_cols[idx % 2]:
            if st.checkbox(f"**{name}**", key=f"cb_tok_{name}", help=TOK_KI_DATA[name], on_change=reset_tok_none):
                selected_tokki.append(name)
    
    st.divider()
    med_ready = st.session_state.med_none or len(selected_meds) > 0
    tokki_ready = st.session_state.tokki_none or len(selected_tokki) > 0

    if not med_ready or not tokki_ready:
        st.warning("🚨 医療と特記事項の選択を完了してください。")
    else:
        st.info("✅ 全ての入力が完了。ボタンを押すと結果が表示されます。")
        if st.button("🚀 一次判定を実行"):
            total_adl_burden = 0
            for group_name, content in GROUPS.items():
                for item, data in content["items"].items():
                    total_adl_burden += data["scr"][data["opt"].index(all_inputs[item])]
            
            medical_time = sum([MEDICAL_DATA[n] for n in selected_meds])
            adl_reflect = total_adl_burden * 0.12
            special_reflect = (15.0 if "二人介助" in selected_tokki else 0) + (10.0 if "夜間頻回対応" in selected_tokki else 0)
            total_minutes = 20.0 + adl_reflect + medical_time + special_reflect
            is_dem = any(["道に迷う・徘徊" in selected_tokki, "金銭・買い物ミス" in selected_tokki, all_inputs.get("3-4 短期記憶")=="問題あり"])
            
            if total_minutes < 25: level = "非該当"
            elif total_minutes < 32: level = "要支援1"
            elif total_minutes < 50:
                level = "要介護1" if (is_dem or "状態の不安定" in selected_tokki) else "要支援2"
            elif total_minutes < 70: level = "要介護2"
            elif total_minutes < 90: level = "要介護3"
            elif total_minutes < 110: level = "要介護4"
            else: level = "要介護5"

            st.markdown("<div id='result_anchor'></div>", unsafe_allow_html=True)
            st.success(f"判定予測：{level}")
            fig = go.Figure()
            comp_labels = ["基礎分", "負担分", "医療加算", "特記加算"]
            comp_vals = [20.0, adl_reflect, medical_time, special_reflect]
            colors = ['#cbd5e1', '#3b82f6', '#ef4444', '#10b981']
            for i in range(len(comp_labels)):
                if comp_vals[i] > 0:
                    fig.add_trace(go.Bar(name=comp_labels[i], y=["結果"], x=[comp_vals[i]], orientation='h', marker_color=colors[i], text=f"{comp_vals[i]:.1f}分", textposition='inside'))
            thresholds = [{"v": 25, "n": "支1", "c": "#10b981"}, {"v": 32, "n": "介1", "c": "#f59e0b"}, {"v": 50, "n": "介2", "c": "#ef4444"}, {"v": 70, "n": "介3", "c": "#b91c1c"}, {"v": 90, "n": "介4", "c": "#451a03"}, {"v": 110, "n": "介5", "c": "#701a75"}]
            for t in thresholds:
                fig.add_vline(x=t["v"], line_dash="dash", line_color=t["c"], opacity=0.6)
                fig.add_annotation(x=t["v"], y=1.2, text=f"<b>{t['n']}</b>", showarrow=False, font=dict(color=t["c"]))
            fig.update_layout(barmode='stack', height=400, xaxis=dict(title="推定時間（分）", range=[0, 135], tickmode='array', tickvals=[0, 25, 32, 50, 70, 90, 110, 130]), yaxis=dict(showticklabels=False), margin=dict(l=20, r=20, t=80, b=100))
            st.plotly_chart(fig, use_container_width=True)
            st.metric("合計推定基準時間", f"{total_minutes:.1f} 分")
            st.components.v1.html(f"""<script>window.parent.document.getElementById('result_anchor').scrollIntoView({{behavior: 'smooth'}});</script>""", height=0)