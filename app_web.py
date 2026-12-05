"""Application Web MIZAN v0.3 — Interface Streamlit bilingue (Arabe RTL / Français LTR)
pour la recherche et l'analyse des chaînes de transmission (isnād) en ligne."""

import json
import sqlite3
from datetime import datetime
from pathlib import Path
import streamlit as st

from mizan.database import Database, default_db_path
from mizan.isnad_engine import analyze_isnad


st.set_page_config(
    page_title="ميزان | MIZAN — دراسة وتحليل الأسانيد",
    page_icon="⚖️",
    layout="wide",
)

TEXTS = {
    "ar": {
        "title": "⚖️ ميزان (MIZAN) — منصة دراسة وتحليل الأسانيد",
        "subtitle": "منصة علمية لفحص الاتصال الإسنادي، وتراجم الرواة، وتخريج الأحاديث",
        "lang_label": "لغة الواجهة / Langue",
        "mode_label": "وضع الاستخدام",
        "mode_read": "تصفح عام (قراءة وبحث فقط - للباحثين)",
        "mode_edit": "وضع التحرير والإضافة (كلمة مرور المشرف)",
        "admin_pwd": "كلمة مرور المشرف",
        "admin_ok": "تم تفعيل وضع التحرير.",
        "admin_err": "كلمة المرور غير صحيحة.",
        "db_info": "قاعدة البيانات النشطة",
        "tabs": [
            "١. المكتبة وتخريج الأحاديث",
            "٢. فحص الأسانيد (Isnād)",
            "٣. شجرة الطرق والمتون",
            "٤. معجم الرواة",
            "٥. الجرح والتعديل والأسماء",
            "٦. المرويات والمصادر",
            "٧. دليل الاستخدام",
        ],
        "col_select": "اختر الديوان / المصدر",
        "num_input": "رقم الحديث",
        "btn_search": "بحث وعرض الحكم",
        "no_corpus": "لا توجد دواوين مستوردة في قاعدة البيانات بعد.",
        "not_found": "لم يُعثر على حديث بهذا الرقم في الديوان المحدد.",
        "grades_hdr": "أحكام العلماء والمحققين",
        "no_grades": "لا توجد أحكام مسجلة لهذا الحديث في الملف المستورد.",
        "isnad_raw_hdr": "نص الإسناد الخام",
        "matn_ar_hdr": "المتن العربي",
        "matn_tr_hdr": "الترجمة",
        "chain_select": "اختر الإسناد للفحص",
        "btn_analyze": "تشغيل الفحص الإسنادي",
        "no_chains": "لا توجد أسانيد مسجلة بعد.",
        "hadith_select": "اختر الحديث لعرض طرقه",
        "narr_search": "ابحث عن راوٍ (الاسم العربي، اللاتيني، الكنية أو الرقم)",
        "add_narr_hdr": "إضافة راوٍ جديد",
        "name_ar": "الاسم العربي",
        "name_fr": "الاسم اللاتيني / النقحرة",
        "bmin": "الولادة (أدنى - هـ)",
        "bmax": "الولادة (أقصى - هـ)",
        "dmin": "الوفاة (أدنى - هـ)",
        "dmax": "الوفاة (أقصى - هـ)",
        "bio_note": "ترجمة وملاحظات",
        "btn_save": "حفظ",
        "saved_msg": "تم الحفظ بنجاح.",
        "narr_select": "اختر الراوي",
        "aliases_hdr": "الكنى والألقاب والأسماء البديلة",
        "assess_hdr": "أقوال أئمة الجرح والتعديل",
        "rel_hdr": "توثيق السماع واللقاء (شيخ ← تلميذ)",
        "src_hdr": "المصادر والمراجع",
        "rel_labels": {
            "documented": "سماع موثّق (documented)",
            "alleged": "رواية مدّعاة (alleged)",
            "contested": "مختلف فيه (contested)",
            "rejected": "منفيّ / مرفوض (rejected)",
            "unknown": "غير معلوم (unknown)",
        },
        "chrono_labels": {
            "compatible": "✅ متوافق زمنياً",
            "incompatible": "❌ غير متوافق زمنياً (انقطاع محتمل)",
            "indeterminate": "⚠️ غير محدد (نقص تواريخ)",
        },
    },
    "fr": {
        "title": "⚖️ MIZAN — Plateforme d'analyse des chaînes de transmission (Isnād)",
        "subtitle": "Outil académique de critique prosopographique, chronologique et documentaire",
        "lang_label": "Langue / لغة الواجهة",
        "mode_label": "Mode d'accès",
        "mode_read": "Consultation publique (lecture seule — chercheurs)",
        "mode_edit": "Édition & administration (mot de passe)",
        "admin_pwd": "Mot de passe administrateur",
        "admin_ok": "Mode édition activé.",
        "admin_err": "Mot de passe incorrect.",
        "db_info": "Base de données active",
        "tabs": [
            "1. Bibliothèque & Vérification",
            "2. Analyse d'Isnād",
            "3. Arbre des voies (Ṭuruq)",
            "4. Dictionnaire des rapporteurs",
            "5. Jarḥ wa Taʿdīl & Variantes",
            "6. Relations & Sources",
            "7. Manuel d'utilisation",
        ],
        "col_select": "Recueil",
        
        "num_input": "Numéro du hadith",
        "btn_search": "Vérifier ce numéro",
        "no_corpus": "Aucun recueil importé dans la base.",
        "not_found": "Aucun hadith trouvé pour ce numéro dans ce recueil.",
        "grades_hdr": "Qualifications et verdicts des savants",
        "no_grades": "Aucune qualification enregistrée pour ce hadith.",
        "isnad_raw_hdr": "Chaîne brute",
        "matn_ar_hdr": "Texte arabe (Matn)",
        "matn_tr_hdr": "Traduction",
        "chain_select": "Chaîne à analyser",
        "btn_analyze": "Lancer l'analyse de la chaîne",
        "no_chains": "Aucune chaîne enregistrée.",
        "hadith_select": "Hadith à visualiser",
        "narr_search": "Rechercher un rapporteur (arabe, français, variante ou ID)",
        "add_narr_hdr": "Ajouter un rapporteur",
        "name_ar": "Nom arabe",
        "name_fr": "Nom français / translittéré",
        "bmin": "Naissance min. (AH)",
        "bmax": "Naissance max. (AH)",
        "dmin": "Décès min. (AH)",
        "dmax": "Décès max. (AH)",
        "bio_note": "Note biographique",
        "btn_save": "Enregistrer",
        "saved_msg": "Enregistré avec succès.",
        "narr_select": "Sélectionner un rapporteur",
        "aliases_hdr": "Variantes de noms, kunya, nisba",
        "assess_hdr": "Évaluations critiques (Jarḥ wa Taʿdīl)",
        "rel_hdr": "Relations documentaires Maître → Élève",
        "src_hdr": "Références bibliographiques",
        "rel_labels": {
            "documented": "Documentée (documented)",
            "alleged": "Alléguée (alleged)",
            "contested": "Contestée (contested)",
            "rejected": "Rejetée (rejected)",
            "unknown": "Inconnue (unknown)",
        },
        "chrono_labels": {
            "compatible": "✅ Compatible",
            "incompatible": "❌ Incompatible",
            "indeterminate": "⚠️ Indéterminé",
        },
    },
}


def resolve_db_path():
    """Utilise en priorité ./mizan.sqlite3 (déploiement web) sinon la base locale."""
    local_repo_db = Path("mizan.sqlite3")
    if local_repo_db.exists():
        return local_repo_db
    return default_db_path()


def get_db():
    db_path = resolve_db_path()
    db = Database(path=db_path)
    return db


# --- Barre latérale : Langue & Permissions ---
with st.sidebar:
    lang_choice = st.radio(
        "🌐 اللغة / Langue",
        options=["ar", "fr"],
        format_func=lambda x: "العربية (RTL)" if x == "ar" else "Français (LTR)",
        horizontal=True,
    )
    T = TEXTS[lang_choice]

    st.divider()
    mode = st.radio(T["mode_label"], [T["mode_read"], T["mode_edit"]])
    can_edit = False
    if mode == T["mode_edit"]:
        pwd = st.text_input(T["admin_pwd"], type="password")
        expected_pwd = st.secrets.get("ADMIN_PASSWORD", "mizan2026") if hasattr(st, "secrets") else "mizan2026"
        if pwd == expected_pwd:
            can_edit = True
            st.success(T["admin_ok"])
        elif pwd:
            st.error(T["admin_err"])

    st.divider()
    st.caption(f"{T['db_info']} : `{resolve_db_path().name}`")

# --- CSS RTL / LTR dynamique ---
if lang_choice == "ar":
    st.markdown(
        """
        <style>
        .stApp, .main, .block-container { direction: rtl; text-align: right; }
        [data-testid="stSidebar"] { direction: rtl; text-align: right; }
        input, textarea, select { direction: rtl; text-align: right; }
        .stTabs [data-baseweb="tab-list"] { flex-direction: row; }
        </style>
        """,
        unsafe_allow_html=True,
    )

st.title(T["title"])
st.caption(T["subtitle"])

db = get_db()

try:
    tabs = st.tabs(T["tabs"])

    # =========================================================================
    # TAB 1 : BIBLIOTHÈQUE & VÉRIFICATION PAR NUMÉRO
    # =========================================================================
    with tabs[0]:
        collections = db.list_corpus_collections()
        if not collections:
            st.info(T["no_corpus"])
        else:
            col_map = {f"{r['collection']} ({r['total']})": r["collection"] for r in collections}
            c1, c2, c3 = st.columns([3, 1, 1])
            with c1:
                selected_label = st.selectbox(T["col_select"], list(col_map.keys()))
            with c2:
                hadith_num = st.text_input(T["num_input"], value="1")
            with c3:
                st.write("")
                st.write("")
                do_search = st.button(T["btn_search"], use_container_width=True)

            if hadith_num.strip():
                rec = db.lookup_corpus_hadith(col_map[selected_label], hadith_num.strip())
                if rec is None:
                    st.warning(T["not_found"])
                else:
                    st.subheader(f"{rec['collection']} — #{rec['hadith_number']}")
                    if rec["book_name"]:
                        st.caption(rec["book_name"])

                    st.markdown(f"**{T['grades_hdr']}**")
                    grades = json.loads(rec["grades_json"] or "[]")
                    if grades:
                        for g in grades:
                            if isinstance(g, dict):
                                scholar = g.get("name") or g.get("scholar") or "—"
                                verdict = g.get("grade") or g.get("assessment") or ""
                                st.success(f"**{scholar}** : {verdict}")
                            else:
                                st.info(str(g))
                    else:
                        st.write(T["no_grades"])

                    if rec["raw_isnad"]:
                        st.markdown(f"**{T['isnad_raw_hdr']}**")
                        st.info(rec["raw_isnad"])

                    if rec["matn_ar"]:
                        st.markdown(f"**{T['matn_ar_hdr']}**")
                        st.markdown(f"> {rec['matn_ar']}")

                    if rec["matn_translation"]:
                        st.markdown(f"**{T['matn_tr_hdr']}**")
                        st.write(rec["matn_translation"])

    # =========================================================================
    # TAB 2 : ANALYSE D'ISNĀD
    # =========================================================================
    with tabs[1]:
        chains = db.list_isnads()
        if not chains:
            st.info(T["no_chains"])
        else:
            chain_map = {
                f"#{c['id']} — {c['title'] or '...'} ({c['label'] or '...'})": c["id"]
                for c in chains
            }
            sel_chain = st.selectbox(T["chain_select"], list(chain_map.keys()))
            if st.button(T["btn_analyze"]):
                res = analyze_isnad(db, chain_map[sel_chain], lang=lang_choice)
                st.caption(f"Engine {res['engine_version']} | Nodes: {res['node_count']} | Links: {res['link_count']}")
                for chk in res["checks"]:
                    st_code = chk["chronology"]["status"]
                    badge = T["chrono_labels"].get(st_code, st_code)
                    with st.expander(f"{chk['student']}  ←  {chk['teacher']}   |   {badge}", expanded=True):
                        st.write(f"**Formule / صيغة الأداء :** {chk['formula'] or '—'}")
                        st.write(f"**Chronologie / الزمن :** {chk['chronology']['reason']}")
                        rel = chk["documentary_relation"]
                        if rel:
                            r_lbl = T["rel_labels"].get(rel["relation_status"], rel["relation_status"])
                            st.write(f"**Relation / السماع :** {r_lbl} ({rel.get('evidence_type') or ''})")
                        st.info(chk["interpretation"])
                st.warning(res["warning"])

    # =========================================================================
    # TAB 3 : ARBRE DES VOIES (ṬURUQ)
    # =========================================================================
    with tabs[2]:
        hadiths = db.list_hadiths()
        if not hadiths:
            st.info(T["no_chains"])
        else:
            h_map = {f"#{h['id']} — {h['title'] or '...'}": h["id"] for h in hadiths}
            sel_h = st.selectbox(T["hadith_select"], list(h_map.keys()))
            tree = db.get_hadith_tree(h_map[sel_h])
            for ch in tree:
                with st.expander(f"#{ch['isnad_id']} — {ch['label']} ({ch['source_wording']})", expanded=True):
                    rows = []
                    for lk in ch["links"]:
                        person = lk["preferred_name_ar"] or lk["preferred_name_fr"] or lk["name_as_transmitted"] or "—"
                        rows.append({
                            "Pos / الطبقة": lk["position"],
                            "Narrator / الراوي": person,
                            "Formula / الصيغة": lk["transmission_formula"] or "—",
                            "Birth / الولادة": f"{lk['birth_min'] or '?'}–{lk['birth_max'] or '?'}",
                            "Death / الوفاة": f"{lk['death_min'] or '?'}–{lk['death_max'] or '?'}",
                            "Note / ملاحظة": lk["uncertainty_note"] or "",
                        })
                    if rows:
                        st.dataframe(rows, use_container_width=True, hide_index=True)

    # =========================================================================
    # TAB 4 : DICTIONNAIRE DES RAPPORTEURS
    # =========================================================================
    with tabs[3]:
        q = st.text_input(T["narr_search"])
        narrs = db.search_narrators(query=q, include_archived=False)
        table_data = [
            {
                "ID": n["id"],
                "الاسم العربي": n["preferred_name_ar"] or "",
                "Nom": n["preferred_name_fr"] or "",
                "الولادة (هـ)": f"{n['birth_min'] or '?'}–{n['birth_max'] or '?'}",
                "الوفاة (هـ)": f"{n['death_min'] or '?'}–{n['death_max'] or '?'}",
                "ملاحظات": n["biography_note"] or "",
            }
            for n in narrs
        ]
        st.dataframe(table_data, use_container_width=True, hide_index=True)

        if can_edit:
            st.divider()
            st.subheader(T["add_narr_hdr"])
            with st.form("add_narr_web"):
                nar = st.text_input(T["name_ar"])
                nfr = st.text_input(T["name_fr"])
                col1, col2, col3, col4 = st.columns(4)
                bmin = col1.number_input(T["bmin"], min_value=0, max_value=2000, value=0)
                bmax = col2.number_input(T["bmax"], min_value=0, max_value=2000, value=0)
                dmin = col3.number_input(T["dmin"], min_value=0, max_value=2000, value=0)
                dmax = col4.number_input(T["dmax"], min_value=0, max_value=2000, value=0)
                note = st.text_area(T["bio_note"])
                if st.form_submit_button(T["btn_save"]):
                    db.add_narrator(
                        nar, nfr,
                        bmin or None, bmax or None, dmin or None, dmax or None, note
                    )
                    st.success(T["saved_msg"])
                    st.rerun()

    # =========================================================================
    # TAB 5 : JARḤ WA TAʿDĪL & VARIANTES
    # =========================================================================
    with tabs[4]:
        active_n = db.list_narrators(include_archived=False)
        if active_n:
            n_map = {
                f"{n['preferred_name_ar'] or n['preferred_name_fr']} [#{n['id']}]": n["id"]
                for n in active_n
            }
            sel_n = st.selectbox(T["narr_select"], list(n_map.keys()))
            nid = n_map[sel_n]

            st.subheader(T["aliases_hdr"])
            aliases = db.list_aliases(nid)
            if aliases:
                st.dataframe(
                    [{"Alias": a["alias"], "Type": a["alias_type"], "Lang": a["language"], "Source": a["source_title"] or ""} for a in aliases],
                    use_container_width=True,
                    hide_index=True,
                )

            st.subheader(T["assess_hdr"])
            assess = db.list_assessments(nid)
            if assess:
                st.dataframe(
                    [
                        {
                            "Scholar / الناقد": a["scholar"],
                            "Verdict / الحكم": a["assessment"],
                            "Quote / النص": a["exact_quote"] or "",
                            "Scope / القيد": a["scope_note"] or "",
                            "Source / المصدر": a["source_title"] or "",
                        }
                        for a in assess
                    ],
                    use_container_width=True,
                    hide_index=True,
                )

    # =========================================================================
    # TAB 6 : RELATIONS & SOURCES
    # =========================================================================
    with tabs[5]:
        st.subheader(T["rel_hdr"])
        rels = db.list_relations()
        if rels:
            st.dataframe(
                [
                    {
                        "Teacher / الشيخ": r["teacher_ar"] or r["teacher_fr"],
                        "Student / التلميذ": r["student_ar"] or r["student_fr"],
                        "Status / الحالة": T["rel_labels"].get(r["relation_status"], r["relation_status"]),
                        "Evidence / القرينة": r["evidence_type"] or "",
                        "Source / المصدر": r["source_title"] or "",
                    }
                    for r in rels
                ],
                use_container_width=True,
                hide_index=True,
            )

        st.subheader(T["src_hdr"])
        srcs = db.list_sources()
        if srcs:
            st.dataframe(
                [
                    {
                        "Author / المؤلف": s["author"] or "",
                        "Title / الكتاب": s["title"],
                        "Vol / الجزء": s["volume"] or "",
                        "Page / الصفحة": s["page"] or "",
                    }
                    for s in srcs
                ],
                use_container_width=True,
                hide_index=True,
            )
            # =========================================================================
    # TAB 7 : MANUEL D'UTILISATION (BILINGUE AR / FR)
    # =========================================================================
    with tabs[6]:
        if lang_choice == "ar":
            st.markdown(
                """
                ### دليل استخدام منصة ميزان (MIZAN)

                **١. التبديل بين اللغتين ووضع الاستخدام (القائمة الجانبية)**
                * **لغة الواجهة :** يمكنك التبديل في أي وقت بين **العربية (RTL)** و**الفرنسية (LTR)**.
                * **وضع التصفح العام :** متاح لجميع الباحثين للقراءة والبحث دون تعديل قاعدة البيانات.
                * **وضع التحرير والإدارة :** مخصص للمشرف لإضافة رواة جدد (يتطلب كلمة المرور).

                ---

                **٢. شرح أقسام المنصة السبعة**
                1. **المكتبة وتخريج الأحاديث :** اختر الديوان، أدخل رقم الحديث، واضغط على **بحث وعرض الحكم** للاطلاع على النص العربي، الترجمة، وأحكام العلماء والمحققين.
                2. **فحص الأسانيد (Isnād) :** اختر إسناداً مسجلاً لتشغيل الفحص الزمني والوثائقي بين كل شيخ وتلميذ:
                   * ✅ **متوافق زمنياً :** التواريخ تسمح باللقاء والسماع.
                   * ❌ **غير متوافق زمنياً :** تعارض في تواريخ الولادة أو الوفاة (انقطاع محتمل).
                   * ⚠️ **غير محدد :** نقص في بيانات الولادة أو الوفاة لأحد الطرفين.
                3. **شجرة الطرق والمتون :** عرض جميع أسانيد الحديث الواحد ومقارنة طبقات الرواة وصيغ الأداء.
                4. **معجم الرواة :** البحث بالاسم العربي، النقحرة اللاتينية، الكنية أو الرقم التعريفي.
                5. **الجرح والتعديل والأسماء :** استعراض الكنى والألقاب وأقوال أئمة الجرح والتعديل مع توثيق المصادر.
                6. **المرويات والمصادر :** فهرس السماع الموثق بين الشيوخ والتلاميذ وقائمة المراجع المعتمدة.
                7. **دليل الاستخدام :** هذه الصفحة الإرشادية للباحثين.
                """
            )
        else:
            st.markdown(
                """
                ### Manuel d'utilisation de la plateforme MIZAN

                **1. Langue et mode d'accès (barre latérale gauche)**
                * **Langue d'interface :** basculez à tout moment entre **العربية (RTL)** et **Français (LTR)**.
                * **Consultation publique :** mode par défaut en lecture seule destiné aux chercheurs.
                * **Édition & administration :** réservé à l'administrateur pour ajouter des fiches (protégé par mot de passe).

                ---

                **2. Présentation des modules**
                1. **Bibliothèque & Vérification :** sélectionnez un recueil, saisissez le numéro du hadith et cliquez sur **Vérifier ce numéro** pour afficher le texte arabe (*matn*), la traduction et les verdicts des savants.
                2. **Analyse d'Isnād :** sélectionnez une chaîne enregistrée pour vérifier la cohérence chronologique et documentaire entre chaque maître et élève :
                   * ✅ **Compatible :** les dates permettent la rencontre.
                   * ❌ **Incompatible :** impossibilité chronologique (rupture probable).
                   * ⚠️ **Indéterminé :** dates de naissance ou de décès manquantes.
                3. **Arbre des voies (Ṭuruq) :** visualisation comparée de toutes les chaînes d'un même hadith.
                4. **Dictionnaire des rapporteurs :** recherche par nom arabe, translittération, *kunya* ou identifiant.
                5. **Jarḥ wa Taʿdīl & Variantes :** consultation des variantes onomastiques et des évaluations critiques sourcées.
                6. **Relations & Sources :** registre des attestations de transmission maître → élève et bibliographie.
                7. **Manuel d'utilisation :** ce guide intégré.
                """
            )
finally:
    db.close()
