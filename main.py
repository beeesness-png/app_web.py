import json
import sys
from datetime import datetime
from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QTextEdit, QPushButton, QTabWidget, QComboBox, QSpinBox,
    QMessageBox, QTableWidget, QTableWidgetItem, QHeaderView, QFormLayout,
    QCheckBox, QFileDialog, QGroupBox, QSplitter, QTreeWidget, QTreeWidgetItem
)
from mizan.database import Database
from mizan.isnad_engine import analyze_isnad


STRINGS = {
    "ar": {
        "win_title": "ميزان (MIZAN v0.3) — نظام دراسة وتحليل الأسانيد",
        "lang_label": "لغة الواجهة :",
        "tab_1": "١. الرواة",
        "tab_2": "٢. الأسماء والجرح والتعديل",
        "tab_3": "٣. المرويات والمصادر",
        "tab_4": "٤. الأسانيد وشجرة الطرق",
        "tab_5": "٥. الفحص الإسنادي",
        "tab_6": "٦. المكتبة وتخريج الأحاديث",
        "n_ar": "الاسم العربي المعتمد",
        "n_fr": "الاسم اللاتيني / النقحرة",
        "n_bmin": "الولادة (الحد الأدنى - هـ)",
        "n_bmax": "الولادة (الحد الأقصى - هـ)",
        "n_dmin": "الوفاة (الحد الأدنى - هـ)",
        "n_dmax": "الوفاة (الحد الأقصى - هـ)",
        "n_note": "ترجمة وملاحظات",
        "unknown_0": "غير معروف (0)",
        "btn_import_narr": "استيراد الرواة (CSV / JSON)…",
        "btn_backup": "نسخ احتياطي لقاعدة البيانات…",
        "btn_integrity": "فحص سلامة القاعدة",
        "btn_add_narr": "إضافة راوٍ",
        "btn_save_narr": "حفظ التعديلات (#{id})",
        "btn_edit_narr": "تعديل الراوي المحدد",
        "btn_cancel": "إلغاء",
        "btn_archive": "أرشفة الراوي المحدد",
        "btn_restore": "استعادة الراوي المحدد",
        "chk_archived": "إظهار المؤرشفين",
        "lbl_filter": "بحث :",
        "ph_search_narr": "ابحث بالاسم العربي أو اللاتيني أو الكنية أو الرقم…",
        "btn_clear": "مسح",
        "hdr_narr": ["الرقم", "الاسم العربي", "الاسم اللاتيني", "الولادة (هـ)", "الوفاة (هـ)"],
        "lbl_sel_narr": "الراوي المحدد :",
        "grp_alias": "الكنى والألقاب والأنساب والأسماء البديلة",
        "ph_alias": "الاسم البديل أو الكنية…",
        "btn_add_alias": "إضافة الاسم",
        "btn_del_alias": "حذف المحدد",
        "hdr_alias": ["الرقم", "الاسم البديل", "النوع", "اللغة", "المصدر"],
        "grp_assess": "أقوال أئمة الجرح والتعديل",
        "lbl_scholar": "الإمام الناقد",
        "ph_scholar": "مثال: ابن حجر، الذهبي، يحيى بن معين…",
        "lbl_verdict": "الحكم / المرتبة",
        "ph_verdict": "مثال: ثقة، صدوق، ضعيف، مدلس…",
        "lbl_quote": "النص الحرفي",
        "ph_quote": "نص قول الناقد (اختياري)",
        "lbl_scope": "القيد أو التخصيص",
        "ph_scope": "مثال: ثقة في غير أهل الشام",
        "lbl_source": "المصدر",
        "btn_add_assess": "إضافة القول",
        "btn_del_assess": "حذف المحدد",
        "hdr_assess": ["الرقم", "الناقد", "الحكم", "النص", "القيد", "المصدر"],
        "grp_rel": "توثيق السماع واللقاء (شيخ ← تلميذ)",
        "lbl_teacher": "الشيخ (الطبقة العليا)",
        "lbl_student": "التلميذ (الطبقة الدنيا)",
        "lbl_rel_status": "حالة السماع",
        "lbl_evidence": "نوع القرينة",
        "ph_evidence": "مثال: تصريح بالسماع، ذكره في التهذيب…",
        "lbl_note": "ملاحظة",
        "btn_add_rel": "حفظ العلاقة",
        "btn_del_rel": "حذف العلاقة المحددة",
        "hdr_rel": ["الرقم", "الشيخ", "التلميذ", "الحالة", "القرينة", "المصدر", "ملاحظة"],
        "grp_src": "المصادر والمراجع الحديثية",
        "ph_src_author": "المؤلف (مثال: ابن حجر)",
        "ph_src_title": "عنوان الكتاب *",
        "ph_src_vol": "الجزء",
        "ph_src_page": "الصفحة",
        "btn_add_src": "إضافة المصدر",
        "btn_del_src": "حذف المصدر",
        "hdr_src": ["الرقم", "المؤلف", "الكتاب", "الجزء", "الصفحة"],
        "grp_new_hadith": "١. حديث جديد + الإسناد الأول",
        "lbl_h_title": "عنوان / رمز الحديث",
        "lbl_h_matn": "متن الحديث",
        "lbl_i_label": "وصف الطريق",
        "lbl_i_src": "المصدر (نص حر)",
        "btn_create_chain": "إنشاء الحديث والإسناد",
        "grp_add_route": "٢. إضافة طريق آخر لحديث موجود",
        "lbl_ex_hadith": "الحديث الموجود",
        "lbl_ex_label": "وصف الطريق الجديد",
        "btn_add_route": "إضافة الطريق للحديث",
        "grp_links": "٣. بناء وتعديل طبقات الإسناد",
        "lbl_chain_act": "الإسناد النشط",
        "lbl_pos": "الطبقة (1 = المصنِّف / الأدنى)",
        "lbl_person": "الراوي المعيّن",
        "lbl_as_trans": "الاسم كما ورد في السند",
        "lbl_formula": "صيغة الأداء",
        "lbl_uncert": "ملاحظة أو إشكال",
        "btn_add_link": "إضافة حلقة",
        "btn_save_link": "حفظ الحلقة (#{id})",
        "btn_edit_short": "تعديل",
        "btn_del_short": "حذف",
        "hdr_links": ["الرقم", "الطبقة", "الراوي", "الاسم في السند", "صيغة الأداء", "ملاحظات"],
        "grp_tree": "شجرة الأسانيد والطرق للحديث",
        "lbl_tree_h": "اختر الحديث :",
        "hdr_tree": ["الطريق / الطبقة", "الراوي", "صيغة الأداء", "التواريخ (هـ)", "ملاحظات"],
        "lbl_analysis_hdr": "فحص الاتصال الزمني وتوثيق السماع بين طبقات السند",
        "btn_run_analysis": "فحص الإسناد المحدد",
        "btn_exp_txt": "تصدير التقرير (.txt)…",
        "btn_exp_json": "تصدير البيانات (.json)…",
        "grp_imp_corp": "استيراد دواوين السنة (البخاري، مسلم، أبو داود، الترمذي…)",
        "lbl_col_name": "اسم الديوان :",
        "ph_col_name": "مثال: سنن أبي داود",
        "btn_imp_corp": "استيراد ملف JSON / CSV…",
        "grp_search_corp": "البحث برقم الحديث وعرض أحكام النقاد",
        "lbl_col_sel": "الديوان :",
        "lbl_num": "رقم الحديث :",
        "ph_num": "مثال: 42",
        "btn_check_num": "عرض الحديث وحكمه",
        "btn_to_isnad": "نقل إلى ورشة الإسناد (تبويب ٤)",
        "lbl_grades_out": "أحكام العلماء والمحققين المسجلة :",
        "ph_grades_out": "تظهر هنا أحكام الألباني والأرنؤوط وأبي داود وغيرهم…",
        "lbl_text_out": "نص الحديث والمتن :",
        "ph_text_out": "النص العربي والترجمة…",
        "unidentified": "غير معيّن",
        "no_source": "بدون مصدر مربوط",
        "archived_tag": " (مؤرشف)",
        "unknown": "غير معروف",
        "msg_title": "ميزان",
        "rel_labels": {
            "documented": "سماع موثّق (documented)",
            "alleged": "رواية مدّعاة (alleged)",
            "contested": "مختلف فيه (contested)",
            "rejected": "منفيّ / مرفوض (rejected)",
            "unknown": "غير معلوم (unknown)",
        },
        "chrono_status": {
            "compatible": "متوافق زمنياً",
            "incompatible": "غير متوافق زمنياً (انقطاع محتمل)",
            "indeterminate": "غير محدد (نقص تواريخ)",
        },
    },
    "fr": {
        "win_title": "MIZAN v0.3 — Analyse des chaînes de transmission",
        "lang_label": "Langue :",
        "tab_1": "1. Rapporteurs",
        "tab_2": "2. Variantes & Évaluations",
        "tab_3": "3. Relations & Sources",
        "tab_4": "4. Chaînes & Arbre (isnād)",
        "tab_5": "5. Analyse",
        "tab_6": "6. Bibliothèque & Vérification",
        "n_ar": "Nom arabe préféré",
        "n_fr": "Nom français / translittéré",
        "n_bmin": "Naissance min. (AH)",
        "n_bmax": "Naissance max. (AH)",
        "n_dmin": "Décès min. (AH)",
        "n_dmax": "Décès max. (AH)",
        "n_note": "Notes biographiques",
        "unknown_0": "Inconnu (0)",
        "btn_import_narr": "Importer des rapporteurs (CSV / JSON)…",
        "btn_backup": "Sauvegarder la base…",
        "btn_integrity": "Vérifier l'intégrité de la base",
        "btn_add_narr": "Ajouter un rapporteur",
        "btn_save_narr": "Enregistrer (#{id})",
        "btn_edit_narr": "Modifier le rapporteur",
        "btn_cancel": "Annuler",
        "btn_archive": "Archiver le rapporteur",
        "btn_restore": "Restaurer le rapporteur",
        "chk_archived": "Afficher les archivés",
        "lbl_filter": "Filtre :",
        "ph_search_narr": "Rechercher par nom arabe, français, variante ou ID…",
        "btn_clear": "Effacer",
        "hdr_narr": ["ID", "Nom arabe", "Nom français", "Naissance", "Décès"],
        "lbl_sel_narr": "Rapporteur sélectionné :",
        "grp_alias": "Variantes de noms, kunya, nisba",
        "ph_alias": "Variante du nom…",
        "btn_add_alias": "Ajouter",
        "btn_del_alias": "Supprimer",
        "hdr_alias": ["ID", "Variante", "Type", "Langue", "Source"],
        "grp_assess": "Évaluations critiques — Jarḥ wa Taʿdīl",
        "lbl_scholar": "Savant critique",
        "ph_scholar": "Ex. : Ibn Ḥajar, al-Dhahabī…",
        "lbl_verdict": "Qualification",
        "ph_verdict": "Ex. : thiqa, ṣadūq, ḍaʿīf…",
        "lbl_quote": "Citation exacte",
        "ph_quote": "Citation (facultatif)",
        "lbl_scope": "Portée / restriction",
        "ph_scope": "Ex. : uniquement dans al-Shām",
        "lbl_source": "Source",
        "btn_add_assess": "Ajouter l'évaluation",
        "btn_del_assess": "Supprimer",
        "hdr_assess": ["ID", "Savant", "Évaluation", "Citation", "Portée", "Source"],
        "grp_rel": "Relations documentaires Maître → Élève",
        "lbl_teacher": "Maître",
        "lbl_student": "Élève",
        "lbl_rel_status": "Statut",
        "lbl_evidence": "Preuve",
        "ph_evidence": "Ex. : samāʿ explicite…",
        "lbl_note": "Note",
        "btn_add_rel": "Enregistrer la relation",
        "btn_del_rel": "Supprimer",
        "hdr_rel": ["ID", "Maître", "Élève", "Statut", "Preuve", "Source", "Note"],
        "grp_src": "Références bibliographiques",
        "ph_src_author": "Auteur",
        "ph_src_title": "Titre de l'ouvrage *",
        "ph_src_vol": "Vol.",
        "ph_src_page": "Page",
        "btn_add_src": "Ajouter",
        "btn_del_src": "Supprimer",
        "hdr_src": ["ID", "Auteur", "Titre", "Volume", "Page"],
        "grp_new_hadith": "1. Nouveau hadith + chaîne",
        "lbl_h_title": "Titre / identifiant",
        "lbl_h_matn": "Matn arabe",
        "lbl_i_label": "Libellé de chaîne",
        "lbl_i_src": "Source",
        "btn_create_chain": "Créer le hadith et sa chaîne",
        "grp_add_route": "2. Ajouter une voie (ṭarīq)",
        "lbl_ex_hadith": "Hadith existant",
        "lbl_ex_label": "Libellé de la voie",
        "btn_add_route": "Ajouter cette voie",
        "grp_links": "3. Maillons de la chaîne",
        "lbl_chain_act": "Chaîne active",
        "lbl_pos": "Position (1 = plus récent)",
        "lbl_person": "Rapporteur lié",
        "lbl_as_trans": "Nom transmis",
        "lbl_formula": "Formule",
        "lbl_uncert": "Incertitude",
        "btn_add_link": "Ajouter un maillon",
        "btn_save_link": "Enregistrer (#{id})",
        "btn_edit_short": "Modifier",
        "btn_del_short": "Supprimer",
        "hdr_links": ["ID", "Pos.", "Rapporteur", "Nom transmis", "Formule", "Incertitude"],
        "grp_tree": "Vue arborescente par hadith",
        "lbl_tree_h": "Hadith :",
        "hdr_tree": ["Chaîne / Pos.", "Rapporteur", "Formule", "Dates (AH)", "Incertitude"],
        "lbl_analysis_hdr": "Contrôles chronologiques et état documentaire",
        "btn_run_analysis": "Analyser la chaîne",
        "btn_exp_txt": "Exporter (.txt)…",
        "btn_exp_json": "Exporter (.json)…",
        "grp_imp_corp": "Importer un recueil complet (Bukhārī, Muslim, Abū Dāwūd…)",
        "lbl_col_name": "Recueil :",
        "ph_col_name": "Ex. : Sunan Abī Dāwūd",
        "btn_imp_corp": "Importer JSON / CSV…",
        "grp_search_corp": "Consulter un hadith par numéro",
        "lbl_col_sel": "Recueil :",
        "lbl_num": "N° :",
        "ph_num": "Ex. : 42",
        "btn_check_num": "Vérifier",
        "btn_to_isnad": "Vers l'atelier d'analyse (Onglet 4)",
        "lbl_grades_out": "Qualifications des savants :",
        "ph_grades_out": "Jugements enregistrés…",
        "lbl_text_out": "Texte intégral :",
        "ph_text_out": "Texte arabe et traduction…",
        "unidentified": "Non identifié",
        "no_source": "Aucune source liée",
        "archived_tag": " (archivé)",
        "unknown": "Inconnu",
        "msg_title": "MIZAN",
        "rel_labels": {
            "documented": "Documentée (documented)",
            "alleged": "Alléguée (alleged)",
            "contested": "Contestée (contested)",
            "rejected": "Rejetée (rejected)",
            "unknown": "Inconnue (unknown)",
        },
        "chrono_status": {
            "compatible": "compatible",
            "incompatible": "incompatible",
            "indeterminate": "indéterminé",
        },
    },
}


class MainWindow(QMainWindow):
    def __init__(self, lang="ar"):
        super().__init__()
        self.lang = lang
        self.db = Database()
        self.editing_narrator_id = None
        self.editing_link_id = None
        self.last_analysis_result = None
        self.current_corpus_record = None
        self._build_ui()
        self.refresh_lists()

    def t(self, key):
        return STRINGS[self.lang][key]

    def _build_ui(self):
        self.setWindowTitle(self.t("win_title"))
        self.resize(1300, 870)

        root = QWidget()
        root_layout = QVBoxLayout(root)

        lang_bar = QHBoxLayout()
        lang_bar.addStretch(1)
        lang_bar.addWidget(QLabel(self.t("lang_label")))
        self.lang_combo = QComboBox()
        self.lang_combo.addItem("العربية (RTL)", "ar")
        self.lang_combo.addItem("Français (LTR)", "fr")
        self.lang_combo.setCurrentIndex(0 if self.lang == "ar" else 1)
        self.lang_combo.currentIndexChanged.connect(self._switch_language)
        lang_bar.addWidget(self.lang_combo)
        root_layout.addLayout(lang_bar)

        self.tabs = QTabWidget()
        self.tabs.addTab(self._narrator_tab(), self.t("tab_1"))
        self.tabs.addTab(self._bio_tab(), self.t("tab_2"))
        self.tabs.addTab(self._relations_tab(), self.t("tab_3"))
        self.tabs.addTab(self._chain_tab(), self.t("tab_4"))
        self.tabs.addTab(self._analysis_tab(), self.t("tab_5"))
        self.tabs.addTab(self._corpus_tab(), self.t("tab_6"))
        root_layout.addWidget(self.tabs)
        self.setCentralWidget(root)

    def _switch_language(self):
        new_lang = self.lang_combo.currentData()
        if new_lang == self.lang:
            return
        cur_tab = self.tabs.currentIndex()
        self.lang = new_lang
        self.editing_narrator_id = None
        self.editing_link_id = None
        app = QApplication.instance()
        app.setLayoutDirection(Qt.RightToLeft if self.lang == "ar" else Qt.LeftToRight)
        self._build_ui()
        self.tabs.setCurrentIndex(cur_tab)
        self.refresh_lists()

    # =========================================================================
    # ONGLET 1 : RAPPORTEURS
    # =========================================================================
    def _narrator_tab(self):
        w = QWidget()
        layout = QVBoxLayout(w)
        form = QFormLayout()

        self.n_ar = QLineEdit()
        self.n_fr = QLineEdit()
        self.n_bmin = QSpinBox()
        self.n_bmax = QSpinBox()
        self.n_dmin = QSpinBox()
        self.n_dmax = QSpinBox()
        for spin in (self.n_bmin, self.n_bmax, self.n_dmin, self.n_dmax):
            spin.setRange(0, 2000)
            spin.setSpecialValueText(self.t("unknown_0"))
        self.n_note = QTextEdit()
        self.n_note.setMaximumHeight(75)

        form.addRow(self.t("n_ar"), self.n_ar)
        form.addRow(self.t("n_fr"), self.n_fr)
        form.addRow(self.t("n_bmin"), self.n_bmin)
        form.addRow(self.t("n_bmax"), self.n_bmax)
        form.addRow(self.t("n_dmin"), self.n_dmin)
        form.addRow(self.t("n_dmax"), self.n_dmax)
        form.addRow(self.t("n_note"), self.n_note)

        safety_buttons = QHBoxLayout()
        import_btn = QPushButton(self.t("btn_import_narr"))
        import_btn.clicked.connect(self.import_narrators)
        backup_btn = QPushButton(self.t("btn_backup"))
        backup_btn.clicked.connect(self.backup_database)
        integrity_btn = QPushButton(self.t("btn_integrity"))
        integrity_btn.clicked.connect(self.check_database_integrity)
        safety_buttons.addWidget(import_btn)
        safety_buttons.addWidget(backup_btn)
        safety_buttons.addWidget(integrity_btn)
        layout.addLayout(safety_buttons)

        buttons = QHBoxLayout()
        self.save_narrator_btn = QPushButton(self.t("btn_add_narr"))
        self.save_narrator_btn.clicked.connect(self.save_narrator)
        self.edit_narrator_btn = QPushButton(self.t("btn_edit_narr"))
        self.edit_narrator_btn.clicked.connect(self.load_selected_narrator)
        self.edit_narrator_btn.setEnabled(False)
        self.cancel_edit_btn = QPushButton(self.t("btn_cancel"))
        self.cancel_edit_btn.clicked.connect(self.cancel_narrator_edit)
        self.cancel_edit_btn.setEnabled(False)
        self.archive_narrator_btn = QPushButton(self.t("btn_archive"))
        self.archive_narrator_btn.setEnabled(False)
        self.archive_narrator_btn.clicked.connect(self.toggle_narrator_archive)

        buttons.addWidget(self.save_narrator_btn)
        buttons.addWidget(self.edit_narrator_btn)
        buttons.addWidget(self.cancel_edit_btn)
        buttons.addWidget(self.archive_narrator_btn)

        filter_bar = QHBoxLayout()
        self.narrator_search = QLineEdit()
        self.narrator_search.setPlaceholderText(self.t("ph_search_narr"))
        self.narrator_search.textChanged.connect(self.filter_narrators_table)
        clear_search_btn = QPushButton(self.t("btn_clear"))
        clear_search_btn.clicked.connect(self.narrator_search.clear)
        self.show_archived_checkbox = QCheckBox(self.t("chk_archived"))
        self.show_archived_checkbox.toggled.connect(self.refresh_lists)

        filter_bar.addWidget(QLabel(self.t("lbl_filter")))
        filter_bar.addWidget(self.narrator_search, 1)
        filter_bar.addWidget(clear_search_btn)
        filter_bar.addWidget(self.show_archived_checkbox)

        self.narrator_table = QTableWidget(0, 5)
        self.narrator_table.setHorizontalHeaderLabels(self.t("hdr_narr"))
        self.narrator_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.narrator_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.narrator_table.setSelectionMode(QTableWidget.SingleSelection)
        self.narrator_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.narrator_table.itemSelectionChanged.connect(
            lambda: self.edit_narrator_btn.setEnabled(
                self.editing_narrator_id is None and bool(self.narrator_table.selectedItems())
            )
        )
        self.narrator_table.itemSelectionChanged.connect(self.update_archive_button)

        layout.addLayout(form)
        layout.addLayout(buttons)
        layout.addLayout(filter_bar)
        layout.addWidget(self.narrator_table)
        return w

    # =========================================================================
    # ONGLET 2 : VARIANTES & ÉVALUATIONS
    # =========================================================================
    def _bio_tab(self):
        w = QWidget()
        layout = QVBoxLayout(w)

        top_bar = QHBoxLayout()
        top_bar.addWidget(QLabel(self.t("lbl_sel_narr")))
        self.bio_narrator_select = QComboBox()
        self.bio_narrator_select.currentIndexChanged.connect(self.refresh_bio_tables)
        top_bar.addWidget(self.bio_narrator_select, 1)
        layout.addLayout(top_bar)

        splitter = QSplitter(Qt.Vertical)

        alias_box = QGroupBox(self.t("grp_alias"))
        alias_layout = QVBoxLayout(alias_box)
        alias_form = QHBoxLayout()
        self.alias_text = QLineEdit()
        self.alias_text.setPlaceholderText(self.t("ph_alias"))
        self.alias_type = QComboBox()
        self.alias_type.addItems(["variant", "kunya", "nisba", "laqab", "ism"])
        self.alias_lang = QComboBox()
        self.alias_lang.addItems(["ar", "fr"])
        self.alias_source = QComboBox()
        add_alias_btn = QPushButton(self.t("btn_add_alias"))
        add_alias_btn.clicked.connect(self.add_alias_entry)
        del_alias_btn = QPushButton(self.t("btn_del_alias"))
        del_alias_btn.clicked.connect(self.delete_alias_entry)

        alias_form.addWidget(self.alias_text, 2)
        alias_form.addWidget(self.alias_type)
        alias_form.addWidget(self.alias_lang)
        alias_form.addWidget(self.alias_source, 1)
        alias_form.addWidget(add_alias_btn)
        alias_form.addWidget(del_alias_btn)

        self.alias_table = QTableWidget(0, 5)
        self.alias_table.setHorizontalHeaderLabels(self.t("hdr_alias"))
        self.alias_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.alias_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.alias_table.setEditTriggers(QTableWidget.NoEditTriggers)

        alias_layout.addLayout(alias_form)
        alias_layout.addWidget(self.alias_table)

        assess_box = QGroupBox(self.t("grp_assess"))
        assess_layout = QVBoxLayout(assess_box)
        assess_form = QFormLayout()
        self.assess_scholar = QLineEdit()
        self.assess_scholar.setPlaceholderText(self.t("ph_scholar"))
        self.assess_value = QLineEdit()
        self.assess_value.setPlaceholderText(self.t("ph_verdict"))
        self.assess_quote = QLineEdit()
        self.assess_quote.setPlaceholderText(self.t("ph_quote"))
        self.assess_scope = QLineEdit()
        self.assess_scope.setPlaceholderText(self.t("ph_scope"))
        self.assess_source = QComboBox()

        assess_btns = QHBoxLayout()
        add_assess_btn = QPushButton(self.t("btn_add_assess"))
        add_assess_btn.clicked.connect(self.add_assessment_entry)
        del_assess_btn = QPushButton(self.t("btn_del_assess"))
        del_assess_btn.clicked.connect(self.delete_assessment_entry)
        assess_btns.addWidget(add_assess_btn)
        assess_btns.addWidget(del_assess_btn)

        assess_form.addRow(self.t("lbl_scholar"), self.assess_scholar)
        assess_form.addRow(self.t("lbl_verdict"), self.assess_value)
        assess_form.addRow(self.t("lbl_quote"), self.assess_quote)
        assess_form.addRow(self.t("lbl_scope"), self.assess_scope)
        assess_form.addRow(self.t("lbl_source"), self.assess_source)

        self.assess_table = QTableWidget(0, 6)
        self.assess_table.setHorizontalHeaderLabels(self.t("hdr_assess"))
        self.assess_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.assess_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.assess_table.setEditTriggers(QTableWidget.NoEditTriggers)

        assess_layout.addLayout(assess_form)
        assess_layout.addLayout(assess_btns)
        assess_layout.addWidget(self.assess_table)

        splitter.addWidget(alias_box)
        splitter.addWidget(assess_box)
        layout.addWidget(splitter)
        return w

    # =========================================================================
    # ONGLET 3 : RELATIONS & SOURCES
    # =========================================================================
    def _relations_tab(self):
        w = QWidget()
        layout = QVBoxLayout(w)
        splitter = QSplitter(Qt.Vertical)

        rel_box = QGroupBox(self.t("grp_rel"))
        rel_layout = QVBoxLayout(rel_box)
        rel_form = QFormLayout()

        self.rel_teacher = QComboBox()
        self.rel_student = QComboBox()
        self.rel_status = QComboBox()
        for code, label in self.t("rel_labels").items():
            self.rel_status.addItem(label, code)
        self.rel_evidence = QLineEdit()
        self.rel_evidence.setPlaceholderText(self.t("ph_evidence"))
        self.rel_source = QComboBox()
        self.rel_note = QLineEdit()

        rel_form.addRow(self.t("lbl_teacher"), self.rel_teacher)
        rel_form.addRow(self.t("lbl_student"), self.rel_student)
        rel_form.addRow(self.t("lbl_rel_status"), self.rel_status)
        rel_form.addRow(self.t("lbl_evidence"), self.rel_evidence)
        rel_form.addRow(self.t("lbl_source"), self.rel_source)
        rel_form.addRow(self.t("lbl_note"), self.rel_note)

        rel_btns = QHBoxLayout()
        add_rel_btn = QPushButton(self.t("btn_add_rel"))
        add_rel_btn.clicked.connect(self.add_relation_entry)
        del_rel_btn = QPushButton(self.t("btn_del_rel"))
        del_rel_btn.clicked.connect(self.delete_relation_entry)
        rel_btns.addWidget(add_rel_btn)
        rel_btns.addWidget(del_rel_btn)

        self.rel_table = QTableWidget(0, 7)
        self.rel_table.setHorizontalHeaderLabels(self.t("hdr_rel"))
        self.rel_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.rel_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.rel_table.setEditTriggers(QTableWidget.NoEditTriggers)

        rel_layout.addLayout(rel_form)
        rel_layout.addLayout(rel_btns)
        rel_layout.addWidget(self.rel_table)

        src_box = QGroupBox(self.t("grp_src"))
        src_layout = QVBoxLayout(src_box)
        src_form = QHBoxLayout()
        self.src_author = QLineEdit()
        self.src_author.setPlaceholderText(self.t("ph_src_author"))
        self.src_title = QLineEdit()
        self.src_title.setPlaceholderText(self.t("ph_src_title"))
        self.src_vol = QLineEdit()
        self.src_vol.setPlaceholderText(self.t("ph_src_vol"))
        self.src_page = QLineEdit()
        self.src_page.setPlaceholderText(self.t("ph_src_page"))
        add_src_btn = QPushButton(self.t("btn_add_src"))
        add_src_btn.clicked.connect(self.add_source_entry)
        del_src_btn = QPushButton(self.t("btn_del_src"))
        del_src_btn.clicked.connect(self.delete_source_entry)

        src_form.addWidget(self.src_author, 2)
        src_form.addWidget(self.src_title, 3)
        src_form.addWidget(self.src_vol, 1)
        src_form.addWidget(self.src_page, 1)
        src_form.addWidget(add_src_btn)
        src_form.addWidget(del_src_btn)

        self.src_table = QTableWidget(0, 5)
        self.src_table.setHorizontalHeaderLabels(self.t("hdr_src"))
        self.src_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.src_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.src_table.setEditTriggers(QTableWidget.NoEditTriggers)

        src_layout.addLayout(src_form)
        src_layout.addWidget(self.src_table)

        splitter.addWidget(rel_box)
        splitter.addWidget(src_box)
        layout.addWidget(splitter)
        return w

    # =========================================================================
    # ONGLET 4 : CHAÎNES & ARBRE
    # =========================================================================
    def _chain_tab(self):
        w = QWidget()
        layout = QVBoxLayout(w)

        top_split = QSplitter(Qt.Horizontal)

        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)

        create_box = QGroupBox(self.t("grp_new_hadith"))
        form = QFormLayout(create_box)
        self.h_title = QLineEdit()
        self.h_matn = QTextEdit()
        self.h_matn.setMaximumHeight(50)
        self.i_label = QLineEdit()
        self.i_source = QLineEdit()
        form.addRow(self.t("lbl_h_title"), self.h_title)
        form.addRow(self.t("lbl_h_matn"), self.h_matn)
        form.addRow(self.t("lbl_i_label"), self.i_label)
        form.addRow(self.t("lbl_i_src"), self.i_source)
        create = QPushButton(self.t("btn_create_chain"))
        create.clicked.connect(self.create_chain)
        form.addRow(create)

        add_route_box = QGroupBox(self.t("grp_add_route"))
        route_form = QFormLayout(add_route_box)
        self.existing_hadith_select = QComboBox()
        self.extra_i_label = QLineEdit()
        self.extra_i_source = QLineEdit()
        add_route_btn = QPushButton(self.t("btn_add_route"))
        add_route_btn.clicked.connect(self.add_extra_isnad)
        route_form.addRow(self.t("lbl_ex_hadith"), self.existing_hadith_select)
        route_form.addRow(self.t("lbl_ex_label"), self.extra_i_label)
        route_form.addRow(self.t("lbl_i_src"), self.extra_i_source)
        route_form.addRow(add_route_btn)

        left_layout.addWidget(create_box)
        left_layout.addWidget(add_route_box)

        links_box = QGroupBox(self.t("grp_links"))
        links_layout = QVBoxLayout(links_box)

        form2 = QFormLayout()
        self.chain_select = QComboBox()
        self.chain_select.currentIndexChanged.connect(self.refresh_links_table)
        self.link_position = QSpinBox()
        self.link_position.setRange(1, 100)
        self.link_position.setValue(1)
        self.link_person = QComboBox()
        self.link_name = QLineEdit()
        self.link_formula = QLineEdit()
        self.link_uncertainty = QLineEdit()

        form2.addRow(self.t("lbl_chain_act"), self.chain_select)
        form2.addRow(self.t("lbl_pos"), self.link_position)
        form2.addRow(self.t("lbl_person"), self.link_person)
        form2.addRow(self.t("lbl_as_trans"), self.link_name)
        form2.addRow(self.t("lbl_formula"), self.link_formula)
        form2.addRow(self.t("lbl_uncert"), self.link_uncertainty)

        link_btns = QHBoxLayout()
        self.save_link_btn = QPushButton(self.t("btn_add_link"))
        self.save_link_btn.clicked.connect(self.save_link)
        self.edit_link_btn = QPushButton(self.t("btn_edit_short"))
        self.edit_link_btn.setEnabled(False)
        self.edit_link_btn.clicked.connect(self.load_selected_link)
        self.cancel_link_btn = QPushButton(self.t("btn_cancel"))
        self.cancel_link_btn.setEnabled(False)
        self.cancel_link_btn.clicked.connect(self.cancel_link_edit)
        self.del_link_btn = QPushButton(self.t("btn_del_short"))
        self.del_link_btn.setEnabled(False)
        self.del_link_btn.clicked.connect(self.delete_selected_link)

        link_btns.addWidget(self.save_link_btn)
        link_btns.addWidget(self.edit_link_btn)
        link_btns.addWidget(self.cancel_link_btn)
        link_btns.addWidget(self.del_link_btn)

        self.links_table = QTableWidget(0, 6)
        self.links_table.setHorizontalHeaderLabels(self.t("hdr_links"))
        self.links_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.links_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.links_table.setSelectionMode(QTableWidget.SingleSelection)
        self.links_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.links_table.itemSelectionChanged.connect(self.update_link_buttons)

        links_layout.addLayout(form2)
        links_layout.addLayout(link_btns)
        links_layout.addWidget(self.links_table)

        top_split.addWidget(left_widget)
        top_split.addWidget(links_box)
        top_split.setSizes([450, 750])

        tree_box = QGroupBox(self.t("grp_tree"))
        tree_layout = QVBoxLayout(tree_box)
        tree_bar = QHBoxLayout()
        tree_bar.addWidget(QLabel(self.t("lbl_tree_h")))
        self.tree_hadith_select = QComboBox()
        self.tree_hadith_select.currentIndexChanged.connect(self.refresh_hadith_tree)
        tree_bar.addWidget(self.tree_hadith_select, 1)

        self.hadith_tree = QTreeWidget()
        self.hadith_tree.setHeaderLabels(self.t("hdr_tree"))
        self.hadith_tree.header().setSectionResizeMode(QHeaderView.Stretch)

        tree_layout.addLayout(tree_bar)
        tree_layout.addWidget(self.hadith_tree)

        main_split = QSplitter(Qt.Vertical)
        main_split.addWidget(top_split)
        main_split.addWidget(tree_box)
        main_split.setSizes([480, 300])
        layout.addWidget(main_split)
        return w

    # =========================================================================
    # ONGLET 5 : ANALYSE
    # =========================================================================
    def _analysis_tab(self):
        w = QWidget()
        layout = QVBoxLayout(w)

        top = QHBoxLayout()
        self.analysis_select = QComboBox()
        btn = QPushButton(self.t("btn_run_analysis"))
        btn.clicked.connect(self.run_analysis)
        self.export_txt_btn = QPushButton(self.t("btn_exp_txt"))
        self.export_txt_btn.setEnabled(False)
        self.export_txt_btn.clicked.connect(lambda: self.export_analysis("txt"))
        self.export_json_btn = QPushButton(self.t("btn_exp_json"))
        self.export_json_btn.setEnabled(False)
        self.export_json_btn.clicked.connect(lambda: self.export_analysis("json"))

        top.addWidget(self.analysis_select, 2)
        top.addWidget(btn)
        top.addWidget(self.export_txt_btn)
        top.addWidget(self.export_json_btn)

        self.analysis_output = QTextEdit()
        self.analysis_output.setReadOnly(True)

        layout.addWidget(QLabel(self.t("lbl_analysis_hdr")))
        layout.addLayout(top)
        layout.addWidget(self.analysis_output)
        return w

    # =========================================================================
    # ONGLET 6 : BIBLIOTHÈQUE
    # =========================================================================
    def _corpus_tab(self):
        w = QWidget()
        layout = QVBoxLayout(w)

        imp_box = QGroupBox(self.t("grp_imp_corp"))
        imp_layout = QHBoxLayout(imp_box)
        self.corpus_import_name = QLineEdit()
        self.corpus_import_name.setPlaceholderText(self.t("ph_col_name"))
        imp_btn = QPushButton(self.t("btn_imp_corp"))
        imp_btn.clicked.connect(self.import_corpus)
        imp_layout.addWidget(QLabel(self.t("lbl_col_name")))
        imp_layout.addWidget(self.corpus_import_name, 1)
        imp_layout.addWidget(imp_btn)
        layout.addWidget(imp_box)

        search_box = QGroupBox(self.t("grp_search_corp"))
        search_layout = QHBoxLayout(search_box)
        self.corpus_collection_select = QComboBox()
        self.corpus_number_input = QLineEdit()
        self.corpus_number_input.setPlaceholderText(self.t("ph_num"))
        self.corpus_number_input.returnPressed.connect(self.search_corpus_hadith)
        search_btn = QPushButton(self.t("btn_check_num"))
        search_btn.clicked.connect(self.search_corpus_hadith)
        send_to_isnad_btn = QPushButton(self.t("btn_to_isnad"))
        send_to_isnad_btn.clicked.connect(self.transfer_corpus_to_isnad)

        search_layout.addWidget(QLabel(self.t("lbl_col_sel")))
        search_layout.addWidget(self.corpus_collection_select, 2)
        search_layout.addWidget(QLabel(self.t("lbl_num")))
        search_layout.addWidget(self.corpus_number_input, 1)
        search_layout.addWidget(search_btn)
        search_layout.addWidget(send_to_isnad_btn)
        layout.addWidget(search_box)

        self.corpus_grades_output = QTextEdit()
        self.corpus_grades_output.setReadOnly(True)
        self.corpus_grades_output.setMaximumHeight(175)
        self.corpus_grades_output.setPlaceholderText(self.t("ph_grades_out"))

        self.corpus_text_output = QTextEdit()
        self.corpus_text_output.setReadOnly(True)
        self.corpus_text_output.setPlaceholderText(self.t("ph_text_out"))

        layout.addWidget(QLabel(self.t("lbl_grades_out")))
        layout.addWidget(self.corpus_grades_output)
        layout.addWidget(QLabel(self.t("lbl_text_out")))
        layout.addWidget(self.corpus_text_output)
        return w

    # =========================================================================
    # RAFRAÎCHISSEMENT & ACTIONS
    # =========================================================================
    def filter_narrators_table(self):
        narrators = self.db.search_narrators(
            query=self.narrator_search.text(),
            include_archived=self.show_archived_checkbox.isChecked(),
        )
        self.narrator_table.setRowCount(len(narrators))
        for r, n in enumerate(narrators):
            self.narrator_table.setItem(r, 0, QTableWidgetItem(str(n["id"])))
            self.narrator_table.setItem(r, 1, QTableWidgetItem(n["preferred_name_ar"] or ""))
            fr_name = n["preferred_name_fr"] or ""
            if not n["is_active"]:
                fr_name += self.t("archived_tag")
            self.narrator_table.setItem(r, 2, QTableWidgetItem(fr_name))
            self.narrator_table.setItem(r, 3, QTableWidgetItem(self._fmt(n["birth_min"], n["birth_max"])))
            self.narrator_table.setItem(r, 4, QTableWidgetItem(self._fmt(n["death_min"], n["death_max"])))

    def refresh_lists(self):
        self.filter_narrators_table()
        active_narrators = self.db.list_narrators(include_archived=False)

        for combo, allow_none in (
            (self.link_person, True),
            (self.bio_narrator_select, False),
            (self.rel_teacher, False),
            (self.rel_student, False),
        ):
            current = combo.currentData()
            combo.clear()
            if allow_none:
                combo.addItem(self.t("unidentified"), None)
            for n in active_narrators:
                label = self._narrator_label(n)
                combo.addItem(f"{label} [#{n['id']}]", n["id"])
            if current is not None:
                idx = combo.findData(current)
                if idx >= 0:
                    combo.setCurrentIndex(idx)

        sources = self.db.list_sources()
        self.src_table.setRowCount(len(sources))
        for r, s in enumerate(sources):
            self.src_table.setItem(r, 0, QTableWidgetItem(str(s["id"])))
            self.src_table.setItem(r, 1, QTableWidgetItem(s["author"] or ""))
            self.src_table.setItem(r, 2, QTableWidgetItem(s["title"] or ""))
            self.src_table.setItem(r, 3, QTableWidgetItem(s["volume"] or ""))
            self.src_table.setItem(r, 4, QTableWidgetItem(s["page"] or ""))

        for combo in (self.alias_source, self.assess_source, self.rel_source):
            current = combo.currentData()
            combo.clear()
            combo.addItem(self.t("no_source"), None)
            for s in sources:
                author_part = f"{s['author']} — " if s["author"] else ""
                combo.addItem(f"#{s['id']} {author_part}{s['title']}", s["id"])
            if current is not None:
                idx = combo.findData(current)
                if idx >= 0:
                    combo.setCurrentIndex(idx)

        hadiths = self.db.list_hadiths()
        for combo in (self.existing_hadith_select, self.tree_hadith_select):
            current = combo.currentData()
            combo.clear()
            for h in hadiths:
                combo.addItem(f"#{h['id']} — {h['title'] or '...'}", h["id"])
            if current is not None:
                idx = combo.findData(current)
                if idx >= 0:
                    combo.setCurrentIndex(idx)

        chains = self.db.list_isnads()
        for combo in (self.chain_select, self.analysis_select):
            current = combo.currentData()
            combo.clear()
            for c in chains:
                combo.addItem(f"#{c['id']} — {c['title'] or '...'} / {c['label'] or '...'}", c["id"])
            if current is not None:
                idx = combo.findData(current)
                if idx >= 0:
                    combo.setCurrentIndex(idx)

        cur_col = self.corpus_collection_select.currentData()
        self.corpus_collection_select.clear()
        for row in self.db.list_corpus_collections():
            self.corpus_collection_select.addItem(
                f"{row['collection']} ({row['total']})", row["collection"]
            )
        if cur_col is not None:
            idx = self.corpus_collection_select.findData(cur_col)
            if idx >= 0:
                self.corpus_collection_select.setCurrentIndex(idx)

        self.refresh_bio_tables()
        self.refresh_relations_table()
        self.refresh_links_table()
        self.refresh_hadith_tree()

    def _narrator_label(self, n):
        if self.lang == "ar":
            return n["preferred_name_ar"] or n["preferred_name_fr"] or f"#{n['id']}"
        return n["preferred_name_fr"] or n["preferred_name_ar"] or f"#{n['id']}"

    def _fmt(self, a, b):
        if a is None or b is None:
            return self.t("unknown")
        return str(a) if a == b else f"{a}–{b}"

    def import_narrators(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, self.t("btn_import_narr"), str(Path.home()), "CSV / JSON (*.csv *.json)"
        )
        if not file_path:
            return
        try:
            report = self.db.import_narrators_from_file(file_path)
        except Exception as exc:
            QMessageBox.critical(self, self.t("msg_title"), str(exc))
            return
        self.refresh_lists()
        msg = (
            f"تم استيراد: {report['imported']} | تم تجاوز: {report['skipped']}"
            if self.lang == "ar"
            else f"Importés : {report['imported']} | Ignorés : {report['skipped']}"
        )
        QMessageBox.information(self, self.t("msg_title"), msg)

    def update_archive_button(self):
        row = self.narrator_table.currentRow()
        if row < 0 or self.narrator_table.item(row, 0) is None:
            self.archive_narrator_btn.setEnabled(False)
            return
        narrator_id = int(self.narrator_table.item(row, 0).text())
        narrator = self.db.get_narrator(narrator_id)
        if narrator is None or self.editing_narrator_id is not None:
            self.archive_narrator_btn.setEnabled(False)
            return
        archived = not bool(narrator["is_active"])
        self.archive_narrator_btn.setText(self.t("btn_restore") if archived else self.t("btn_archive"))
        self.archive_narrator_btn.setEnabled(True)
        self.edit_narrator_btn.setEnabled(not archived)

    def toggle_narrator_archive(self):
        row = self.narrator_table.currentRow()
        if row < 0 or self.narrator_table.item(row, 0) is None:
            return
        narrator_id = int(self.narrator_table.item(row, 0).text())
        narrator = self.db.get_narrator(narrator_id)
        if narrator is None:
            self.refresh_lists()
            return
        archived = not bool(narrator["is_active"])
        changed = self.db.restore_narrator(narrator_id) if archived else self.db.archive_narrator(narrator_id)
        if changed == 1:
            self.refresh_lists()
            self.archive_narrator_btn.setEnabled(False)
            self.edit_narrator_btn.setEnabled(False)

    def load_selected_narrator(self):
        row = self.narrator_table.currentRow()
        if row < 0:
            return
        narrator_id = int(self.narrator_table.item(row, 0).text())
        narrator = self.db.get_narrator(narrator_id)
        if narrator is None or not narrator["is_active"]:
            return
        self.editing_narrator_id = narrator_id
        self.n_ar.setText(narrator["preferred_name_ar"] or "")
        self.n_fr.setText(narrator["preferred_name_fr"] or "")
        self.n_bmin.setValue(narrator["birth_min"] or 0)
        self.n_bmax.setValue(narrator["birth_max"] or 0)
        self.n_dmin.setValue(narrator["death_min"] or 0)
        self.n_dmax.setValue(narrator["death_max"] or 0)
        self.n_note.setPlainText(narrator["biography_note"] or "")
        self.save_narrator_btn.setText(self.t("btn_save_narr").format(id=narrator_id))
        self.edit_narrator_btn.setEnabled(False)
        self.cancel_edit_btn.setEnabled(True)

    def cancel_narrator_edit(self):
        self.editing_narrator_id = None
        self.clear_narrator_form()
        self.save_narrator_btn.setText(self.t("btn_add_narr"))
        self.cancel_edit_btn.setEnabled(False)
        self.edit_narrator_btn.setEnabled(bool(self.narrator_table.selectedItems()))

    def clear_narrator_form(self):
        self.n_ar.clear()
        self.n_fr.clear()
        self.n_note.clear()
        for spin in (self.n_bmin, self.n_bmax, self.n_dmin, self.n_dmax):
            spin.setValue(0)

    def save_narrator(self):
        vals = [self.n_bmin.value(), self.n_bmax.value(), self.n_dmin.value(), self.n_dmax.value()]
        vals = [v if v else None for v in vals]
        if (vals[0] and vals[1] and vals[0] > vals[1]) or (vals[2] and vals[3] and vals[2] > vals[3]):
            QMessageBox.warning(
                self, self.t("msg_title"),
                "تواريخ غير متسقة (الحد الأدنى أكبر من الحد الأقصى)." if self.lang == "ar" else "Dates incohérentes."
            )
            return
        if self.editing_narrator_id is None:
            self.db.add_narrator(self.n_ar.text(), self.n_fr.text(), *vals, self.n_note.toPlainText())
        else:
            self.db.update_narrator(
                self.editing_narrator_id, self.n_ar.text(), self.n_fr.text(), *vals, self.n_note.toPlainText()
            )
            self.editing_narrator_id = None
        self.refresh_lists()
        self.clear_narrator_form()
        self.save_narrator_btn.setText(self.t("btn_add_narr"))
        self.cancel_edit_btn.setEnabled(False)
        self.edit_narrator_btn.setEnabled(False)

    def refresh_bio_tables(self):
        nid = self.bio_narrator_select.currentData()
        if nid is None:
            self.alias_table.setRowCount(0)
            self.assess_table.setRowCount(0)
            return
        aliases = self.db.list_aliases(nid)
        self.alias_table.setRowCount(len(aliases))
        for r, a in enumerate(aliases):
            self.alias_table.setItem(r, 0, QTableWidgetItem(str(a["id"])))
            self.alias_table.setItem(r, 1, QTableWidgetItem(a["alias"] or ""))
            self.alias_table.setItem(r, 2, QTableWidgetItem(a["alias_type"] or ""))
            self.alias_table.setItem(r, 3, QTableWidgetItem(a["language"] or ""))
            self.alias_table.setItem(r, 4, QTableWidgetItem(a["source_title"] or ""))

        assessments = self.db.list_assessments(nid)
        self.assess_table.setRowCount(len(assessments))
        for r, a in enumerate(assessments):
            self.assess_table.setItem(r, 0, QTableWidgetItem(str(a["id"])))
            self.assess_table.setItem(r, 1, QTableWidgetItem(a["scholar"] or ""))
            self.assess_table.setItem(r, 2, QTableWidgetItem(a["assessment"] or ""))
            self.assess_table.setItem(r, 3, QTableWidgetItem(a["exact_quote"] or ""))
            self.assess_table.setItem(r, 4, QTableWidgetItem(a["scope_note"] or ""))
            self.assess_table.setItem(r, 5, QTableWidgetItem(a["source_title"] or ""))

    def add_alias_entry(self):
        nid = self.bio_narrator_select.currentData()
        text = self.alias_text.text().strip()
        if nid and text:
            self.db.add_alias(
                nid, text, self.alias_type.currentText(),
                self.alias_lang.currentText(), self.alias_source.currentData()
            )
            self.alias_text.clear()
            self.refresh_bio_tables()

    def delete_alias_entry(self):
        row = self.alias_table.currentRow()
        if row >= 0:
            self.db.delete_alias(int(self.alias_table.item(row, 0).text()))
            self.refresh_bio_tables()

    def add_assessment_entry(self):
        nid = self.bio_narrator_select.currentData()
        scholar = self.assess_scholar.text().strip()
        val = self.assess_value.text().strip()
        if nid and scholar and val:
            self.db.add_assessment(
                nid, scholar, val, self.assess_quote.text().strip(),
                self.assess_source.currentData(), self.assess_scope.text().strip()
            )
            self.assess_scholar.clear()
            self.assess_value.clear()
            self.assess_quote.clear()
            self.assess_scope.clear()
            self.refresh_bio_tables()

    def delete_assessment_entry(self):
        row = self.assess_table.currentRow()
        if row >= 0:
            self.db.delete_assessment(int(self.assess_table.item(row, 0).text()))
            self.refresh_bio_tables()

    def refresh_relations_table(self):
        rels = self.db.list_relations()
        self.rel_table.setRowCount(len(rels))
        rel_labels = self.t("rel_labels")
        for r, rel in enumerate(rels):
            teacher = rel["teacher_ar"] or rel["teacher_fr"] or f"#{rel['teacher_id']}"
            student = rel["student_ar"] or rel["student_fr"] or f"#{rel['student_id']}"
            status_label = rel_labels.get(rel["relation_status"], rel["relation_status"])
            self.rel_table.setItem(r, 0, QTableWidgetItem(str(rel["id"])))
            self.rel_table.setItem(r, 1, QTableWidgetItem(teacher))
            self.rel_table.setItem(r, 2, QTableWidgetItem(student))
            self.rel_table.setItem(r, 3, QTableWidgetItem(status_label))
            self.rel_table.setItem(r, 4, QTableWidgetItem(rel["evidence_type"] or ""))
            self.rel_table.setItem(r, 5, QTableWidgetItem(rel["source_title"] or ""))
            self.rel_table.setItem(r, 6, QTableWidgetItem(rel["note"] or ""))

    def add_relation_entry(self):
        tid = self.rel_teacher.currentData()
        sid = self.rel_student.currentData()
        if tid is None or sid is None:
            return
        try:
            self.db.add_relation(
                tid, sid, self.rel_status.currentData(),
                self.rel_evidence.text().strip(),
                self.rel_source.currentData(),
                self.rel_note.text().strip(),
            )
        except Exception as exc:
            QMessageBox.warning(self, self.t("msg_title"), str(exc))
            return
        self.rel_evidence.clear()
        self.rel_note.clear()
        self.refresh_relations_table()

    def delete_relation_entry(self):
        row = self.rel_table.currentRow()
        if row >= 0:
            self.db.delete_relation(int(self.rel_table.item(row, 0).text()))
            self.refresh_relations_table()

    def add_source_entry(self):
        title = self.src_title.text().strip()
        if not title:
            return
        self.db.add_source(
            title=title,
            author=self.src_author.text().strip(),
            volume=self.src_vol.text().strip(),
            page=self.src_page.text().strip(),
        )
        self.src_author.clear()
        self.src_title.clear()
        self.src_vol.clear()
        self.src_page.clear()
        self.refresh_lists()

    def delete_source_entry(self):
        row = self.src_table.currentRow()
        if row >= 0:
            try:
                self.db.delete_source(int(self.src_table.item(row, 0).text()))
                self.refresh_lists()
            except Exception as exc:
                QMessageBox.warning(self, self.t("msg_title"), str(exc))

    def create_chain(self):
        if not self.h_title.text().strip():
            return
        try:
            self.db.create_hadith_with_isnad(
                self.h_title.text().strip(), self.h_matn.toPlainText(),
                self.i_label.text().strip(), self.i_source.text().strip()
            )
        except Exception as exc:
            QMessageBox.critical(self, self.t("msg_title"), str(exc))
            return
        self.h_title.clear()
        self.h_matn.clear()
        self.i_label.clear()
        self.i_source.clear()
        self.refresh_lists()

    def add_extra_isnad(self):
        hid = self.existing_hadith_select.currentData()
        if hid is None:
            return
        self.db.add_isnad(
            hid, label=self.extra_i_label.text().strip(), source_wording=self.extra_i_source.text().strip()
        )
        self.extra_i_label.clear()
        self.extra_i_source.clear()
        self.refresh_lists()

    def refresh_links_table(self):
        iid = self.chain_select.currentData()
        if iid is None:
            self.links_table.setRowCount(0)
            return
        links = self.db.get_isnad(iid)
        self.links_table.setRowCount(len(links))
        max_pos = 0
        for r, lk in enumerate(links):
            max_pos = max(max_pos, lk["position"])
            person = lk["preferred_name_ar"] or lk["preferred_name_fr"] or self.t("unidentified")
            if lk["narrator_id"]:
                person += f" [#{lk['narrator_id']}]"
                if not lk["is_active"]:
                    person += self.t("archived_tag")
            self.links_table.setItem(r, 0, QTableWidgetItem(str(lk["id"])))
            self.links_table.setItem(r, 1, QTableWidgetItem(str(lk["position"])))
            self.links_table.setItem(r, 2, QTableWidgetItem(person))
            self.links_table.setItem(r, 3, QTableWidgetItem(lk["name_as_transmitted"] or ""))
            self.links_table.setItem(r, 4, QTableWidgetItem(lk["transmission_formula"] or ""))
            self.links_table.setItem(r, 5, QTableWidgetItem(lk["uncertainty_note"] or ""))

        if self.editing_link_id is None:
            self.link_position.setValue(max_pos + 1)
        self.update_link_buttons()

    def refresh_hadith_tree(self):
        self.hadith_tree.clear()
        hid = self.tree_hadith_select.currentData()
        if hid is None:
            return
        chains = self.db.get_hadith_tree(hid)
        for ch in chains:
            root_title = f"#{ch['isnad_id']} — {ch['label']}"
            if ch["source_wording"]:
                root_title += f" ({ch['source_wording']})"
            chain_item = QTreeWidgetItem([root_title, f"({len(ch['links'])})", "", "", ""])
            for lk in ch["links"]:
                person = lk["preferred_name_ar"] or lk["preferred_name_fr"] or lk["name_as_transmitted"] or self.t("unidentified")
                if lk["narrator_id"]:
                    person += f" [#{lk['narrator_id']}]"
                dates = f"{self._fmt(lk['birth_min'], lk['birth_max'])} / {self._fmt(lk['death_min'], lk['death_max'])}"
                child = QTreeWidgetItem([
                    f"{lk['position']}",
                    person,
                    lk["transmission_formula"] or "—",
                    dates,
                    lk["uncertainty_note"] or "",
                ])
                chain_item.addChild(child)
            self.hadith_tree.addTopLevelItem(chain_item)
        self.hadith_tree.expandAll()

    def update_link_buttons(self):
        has_sel = bool(self.links_table.selectedItems())
        self.edit_link_btn.setEnabled(has_sel and self.editing_link_id is None)
        self.del_link_btn.setEnabled(has_sel and self.editing_link_id is None)

    def load_selected_link(self):
        row = self.links_table.currentRow()
        if row < 0:
            return
        link_id = int(self.links_table.item(row, 0).text())
        iid = self.chain_select.currentData()
        links = self.db.get_isnad(iid)
        target = next((lk for lk in links if lk["id"] == link_id), None)
        if target is None:
            return
        self.editing_link_id = link_id
        self.link_position.setValue(target["position"])
        idx = self.link_person.findData(target["narrator_id"])
        self.link_person.setCurrentIndex(idx if idx >= 0 else 0)
        self.link_name.setText(target["name_as_transmitted"] or "")
        self.link_formula.setText(target["transmission_formula"] or "")
        self.link_uncertainty.setText(target["uncertainty_note"] or "")
        self.save_link_btn.setText(self.t("btn_save_link").format(id=link_id))
        self.edit_link_btn.setEnabled(False)
        self.del_link_btn.setEnabled(False)
        self.cancel_link_btn.setEnabled(True)

    def cancel_link_edit(self):
        self.editing_link_id = None
        self.link_name.clear()
        self.link_formula.clear()
        self.link_uncertainty.clear()
        self.save_link_btn.setText(self.t("btn_add_link"))
        self.cancel_link_btn.setEnabled(False)
        self.refresh_links_table()

    def save_link(self):
        iid = self.chain_select.currentData()
        if iid is None:
            return
        pid = self.link_person.currentData()
        try:
            if self.editing_link_id is None:
                self.db.add_link(
                    iid, self.link_position.value(), pid,
                    self.link_name.text().strip(),
                    self.link_formula.text().strip(),
                    self.link_uncertainty.text().strip(),
                )
            else:
                self.db.update_link(
                    self.editing_link_id, self.link_position.value(), pid,
                    self.link_name.text().strip(),
                    self.link_formula.text().strip(),
                    self.link_uncertainty.text().strip(),
                )
                self.editing_link_id = None
                self.save_link_btn.setText(self.t("btn_add_link"))
                self.cancel_link_btn.setEnabled(False)
        except Exception as exc:
            QMessageBox.warning(self, self.t("msg_title"), str(exc))
            return
        self.link_name.clear()
        self.link_formula.clear()
        self.link_uncertainty.clear()
        self.refresh_links_table()
        self.refresh_hadith_tree()

    def delete_selected_link(self):
        row = self.links_table.currentRow()
        if row >= 0:
            self.db.delete_link(int(self.links_table.item(row, 0).text()))
            self.refresh_links_table()
            self.refresh_hadith_tree()

    def run_analysis(self):
        iid = self.analysis_select.currentData()
        if iid is None:
            return
        result = analyze_isnad(self.db, iid, lang=self.lang)
        self.last_analysis_result = result
        self.export_txt_btn.setEnabled(True)
        self.export_json_btn.setEnabled(True)

        rel_labels = self.t("rel_labels")
        c_status = self.t("chrono_status")

        if self.lang == "ar":
            lines = [
                f"ميزان (MIZAN) — محرك {result['engine_version']}",
                f"الإسناد #{iid} | عدد الرواة: {result['node_count']} | الحلقات المفحوصة: {result['link_count']}",
                "=" * 72,
                "",
            ]
            for c in result["checks"]:
                rel = c["documentary_relation"]
                if rel:
                    st_txt = rel_labels.get(rel["relation_status"], rel["relation_status"])
                    ev = f" ({rel['evidence_type']})" if rel.get("evidence_type") else ""
                    note = f" — {rel['note']}" if rel.get("note") else ""
                    rel_str = f"{st_txt}{ev}{note}"
                else:
                    rel_str = "لم يُسجّل توثيق خاص للسماع في القاعدة"
                st_code = c["chronology"]["status"]
                lines += [
                    f"التلميذ: {c['student']}   ←   الشيخ: {c['teacher']}",
                    f"  صيغة الأداء : {c['formula'] or 'غير مذكورة'}",
                    f"  الفحص الزمني : [{c_status.get(st_code, st_code)}] {c['chronology']['reason']}",
                    f"  حالة السماع  : {rel_str}",
                    f"  الخلاصة      : {c['interpretation']}",
                    "",
                ]
            lines.append(result["warning"])
        else:
            lines = [
                f"MIZAN — moteur {result['engine_version']}",
                f"Chaîne #{iid} | Maillons : {result['node_count']} | Relations : {result['link_count']}",
                "=" * 72,
                "",
            ]
            for c in result["checks"]:
                rel = c["documentary_relation"]
                if rel:
                    st_txt = rel_labels.get(rel["relation_status"], rel["relation_status"])
                    ev = f" ({rel['evidence_type']})" if rel.get("evidence_type") else ""
                    note = f" — {rel['note']}" if rel.get("note") else ""
                    rel_str = f"{st_txt}{ev}{note}"
                else:
                    rel_str = "aucune preuve documentaire enregistrée"
                lines += [
                    f"{c['student']}  <--  {c['teacher']}",
                    f"  Formule     : {c['formula'] or 'non renseignée'}",
                    f"  Chronologie : [{c['chronology']['status']}] {c['chronology']['reason']}",
                    f"  Relation    : {rel_str}",
                    f"  Lecture     : {c['interpretation']}",
                    "",
                ]
            lines.append("AVERTISSEMENT : " + result["warning"])

        self.analysis_output.setPlainText("\n".join(lines))

    def export_analysis(self, fmt):
        if not self.last_analysis_result:
            return
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        iid = self.last_analysis_result["isnad_id"]
        ext = "json" if fmt == "json" else "txt"
        suggested = str(Path.home() / f"MIZAN_isnad_{iid}_{stamp}.{ext}")
        destination, _ = QFileDialog.getSaveFileName(self, self.t("msg_title"), suggested)
        if not destination:
            return
        content = (
            json.dumps(self.last_analysis_result, ensure_ascii=False, indent=2)
            if fmt == "json"
            else self.analysis_output.toPlainText()
        )
        Path(destination).write_text(content, encoding="utf-8")

    def import_corpus(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, self.t("btn_imp_corp"), str(Path.home()), "JSON / CSV (*.json *.csv)"
        )
        if not file_path:
            return
        col_name = self.corpus_import_name.text().strip() or Path(file_path).stem
        try:
            res = self.db.import_corpus_file(file_path, default_collection=col_name)
        except Exception as exc:
            QMessageBox.critical(self, self.t("msg_title"), str(exc))
            return
        self.refresh_lists()
        msg = (
            f"الديوان: {res['collection']}\n• حديث جديد: {res['imported']}\n• حديث محدّث: {res['updated']}"
            if self.lang == "ar"
            else f"Recueil : {res['collection']}\n• Importés : {res['imported']}\n• Mis à jour : {res['updated']}"
        )
        QMessageBox.information(self, self.t("msg_title"), msg)

    def search_corpus_hadith(self):
        col = self.corpus_collection_select.currentData()
        num = self.corpus_number_input.text().strip()
        if not col or not num:
            return
        rec = self.db.lookup_corpus_hadith(col, num)
        self.current_corpus_record = rec
        if rec is None:
            self.corpus_grades_output.setPlainText(
                f"لا يوجد حديث برقم {num} في {col}." if self.lang == "ar" else f"Aucun hadith {num} dans {col}."
            )
            self.corpus_text_output.clear()
            return

        grades = json.loads(rec["grades_json"] or "[]")
        grade_lines = [f"{rec['collection']} — #{rec['hadith_number']}"]
        if rec["book_name"]:
            grade_lines.append(rec["book_name"])
        grade_lines.append("-" * 60)
        if grades:
            for g in grades:
                if isinstance(g, dict):
                    scholar = g.get("name") or g.get("scholar") or "الناقد"
                    verdict = g.get("grade") or g.get("assessment") or ""
                    grade_lines.append(f"• {scholar} : {verdict}")
                else:
                    grade_lines.append(f"• {g}")
        else:
            grade_lines.append(
                "لا توجد أحكام مسجلة في هذا الملف." if self.lang == "ar" else "Aucune qualification enregistrée."
            )
        self.corpus_grades_output.setPlainText("\n".join(grade_lines))

        text_parts = []
        if rec["raw_isnad"]:
            text_parts.append(rec["raw_isnad"] + "\n")
        if rec["matn_ar"]:
            text_parts.append(rec["matn_ar"] + "\n")
        if rec["matn_translation"]:
            text_parts.append(rec["matn_translation"])
        self.corpus_text_output.setPlainText("\n".join(text_parts))

    def transfer_corpus_to_isnad(self):
        rec = self.current_corpus_record
        if rec is None:
            return
        title = f"{rec['collection']} #{rec['hadith_number']}"
        self.db.create_hadith_with_isnad(
            title=title, matn_ar=rec["matn_ar"] or "", label="الطريق الرئيسي" if self.lang == "ar" else "Voie principale",
            source_wording=title,
        )
        self.refresh_lists()
        QMessageBox.information(
            self, self.t("msg_title"),
            f"تم نقل الحديث « {title} » إلى تبويب الأسانيد." if self.lang == "ar" else f"Hadith « {title} » transféré."
        )

    def backup_database(self):
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        suggested = str(Path.home() / f"MIZAN_v0_3_backup_{stamp}.sqlite3")
        destination, _ = QFileDialog.getSaveFileName(self, self.t("btn_backup"), suggested, "SQLite (*.sqlite3 *.db)")
        if destination:
            saved = self.db.backup_to(destination)
            QMessageBox.information(self, self.t("msg_title"), str(saved))

    def check_database_integrity(self):
        report = self.db.integrity_report()
        if report["integrity_ok"] and report["foreign_keys_ok"]:
            QMessageBox.information(
                self, self.t("msg_title"),
                "قاعدة البيانات سليمة تماماً." if self.lang == "ar" else "Base SQLite intègre."
            )
        else:
            QMessageBox.warning(self, self.t("msg_title"), "\n".join(report["integrity_messages"]))

    def closeEvent(self, event):
        self.db.close()
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setLayoutDirection(Qt.RightToLeft)
    win = MainWindow(lang="ar")
    win.show()
    sys.exit(app.exec())
