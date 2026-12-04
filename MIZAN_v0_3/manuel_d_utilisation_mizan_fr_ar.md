# ⚖️ MIZAN (ميزان) — Manuel d'Utilisation & Guide Méthodologique

**Plateforme d'analyse critique des chaînes de transmission (*Isnād*) et de vérification des hadiths**  
*Version Web & Bureau — Guide destiné aux chercheurs et administrateurs*

---

## 🇫🇷 PARTIE 1 : GUIDE EN FRANÇAIS

### 1. Présentation générale
**MIZAN** est un environnement numérique conçu pour assister les chercheurs dans l'étude critique des chaînes de transmission (*ʿilm al-isnād*), l'analyse prosopographique des rapporteurs (*ʿilm al-rijāl*) et la vérification rapide des hadiths (*takhrīj*) à travers les principaux recueils canoniques.

L'interface est intégralement bilingue (**Arabe RTL** et **Français LTR**) et accessible directement en ligne via navigateur sans installation préalable.

---

### 2. Prise en main de l'interface web
Dans la **barre latérale gauche** (ou droite en mode arabe), deux réglages principaux sont disponibles :
1. **Langue de l'interface (`🌐 اللغة / Langue`) :** Permet de basculer instantanément entre l'affichage **العربية (RTL)** et **Français (LTR)**.
2. **Mode d'accès :**
   * **Consultation publique (lecture seule) :** Mode actif par défaut pour tous les visiteurs et chercheurs. Permet la recherche, la visualisation des arbres et l'exécution des analyses sans risque de modification accidentelle de la base.
   * **Édition & administration :** Réservé aux responsables scientifiques (protégé par mot de passe) pour enrichir le dictionnaire des rapporteurs.

---

### 3. Présentation des 6 modules de recherche

#### Onglet 1 : Bibliothèque & Vérification (`المكتبة وتخريج الأحاديث`)
Ce module permet d'interroger directement les recueils de hadiths importés dans la base :
1. Sélectionnez le **Recueil** souhaité dans la liste déroulante (le nombre total de hadiths indexés s'affiche entre parenthèses).
2. Saisissez le **Numéro du hadith** recherché (ex. `1`, `42`, `1540`).
3. Cliquez sur **Vérifier ce numéro**.
4. **Résultats affichés :**
   * Les **qualifications et verdicts des savants** (*ḥukm al-ḥadīth* : *Ṣaḥīḥ*, *Ḥasan*, *Ḍaʿīf*, etc., accompagnés du nom du savant ou du vérificateur).
   * La **chaîne brute** (*sanad*).
   * Le **texte arabe complet** (*matn*) et sa **traduction** (si disponible dans le recueil).

#### Onglet 2 : Analyse d'Isnād (`فحص الأسانيد`)
Ce module exécute le moteur d'analyse chronologique et documentaire sur une chaîne enregistrée :
1. Choisissez une chaîne dans le menu **Chaîne à analyser**.
2. Cliquez sur **Lancer l'analyse de la chaîne**.
3. Le moteur examine chaque maillon **Élève ← Maître** et affiche :
   * **La formule de transmission** (*ṣīghat al-adāʾ* : *ḥaddathanā*, *akhbaranā*, *ʿan*, etc.).
   * **La compatibilité chronologique :**
     * ✅ **Compatible :** Les dates de naissance et de décès permettent la rencontre.
     * ❌ **Incompatible :** Rupture chronologique avérée (*inqiṭāʿ* — décès du maître antérieur à la naissance de l'élève).
     * ⚠️ **Indéterminé :** Données biographiques incomplètes nécessitant une vérification manuelle.
   * **La relation documentaire :** Indique si l'audition (*samāʿ*) entre le maître et l'élève est attestée (*documented*), alléguée (*alleged*), contestée (*contested*) ou rejetée (*rejected*).

#### Onglet 3 : Arbre des voies (`شجرة الطرق والمتون`)
Permet de visualiser l'ensemble des voies de transmission (*ṭuruq*) rattachées à un même hadith :
* Sélectionnez un hadith dans la liste pour déplier chacune de ses chaînes, strate par strate (*ṭabaqa*), avec les fourchettes chronologiques (naissance/décès en années de l'Hégire) et les notes d'incertitude.

#### Onglet 4 : Dictionnaire des rapporteurs (`معجم الرواة`)
Base prosopographique des transmetteurs :
* Utilisez la barre de recherche pour filtrer instantanément par **nom arabe**, **translittération française**, **kunya/nisba** ou **identifiant numérique**.
* *(Mode Administrateur uniquement)* : Un formulaire en bas de page permet d'ajouter un nouveau rapporteur avec ses bornes chronologiques minimales et maximales (AH) et sa notice biographique.

#### Onglet 5 : Jarḥ wa Taʿdīl & Variantes (`الجرح والتعديل والأسماء`)
Fiche détaillée pour chaque rapporteur sélectionné :
* **Variantes de noms :** Liste des *kunya*, *laqab*, *nisba* et formes alternatives rattachées au rapporteur avec leur source.
* **Évaluations critiques (*Jarḥ wa Taʿdīl*) :** Recense les jugements des imams de la critique (nom du critique, qualification, citation exacte, restriction éventuelle et référence bibliographique).

#### Onglet 6 : Relations & Sources (`المرويات والمصادر`)
* **Relations Maître → Élève :** Tableau récapitulatif des liens de transmission documentés dans la base, avec la nature de la preuve (*evidence_type*) et la source.
* **Références bibliographiques :** Index des ouvrages utilisés (auteur, titre, tome, page).

---

### 4. Guide de l'administrateur (Mise à jour en ligne)
* **Modifier le mot de passe administrateur :** Sur Streamlit Cloud, ouvrez **Settings → Secrets** et ajoutez la ligne :
  ```toml
  ADMIN_PASSWORD = "votre_nouveau_mot_de_passe"
  ```
* **Mettre à jour la base de données complète :** Si vous importez de nouveaux recueils JSON ou ajoutez de nombreuses chaînes sur votre logiciel de bureau (`main.py`), compressez le fichier `%LOCALAPPDATA%\MIZAN_v0_3\mizan.sqlite3` en `mizan.zip` et téléversez-le sur votre dépôt GitHub pour actualiser automatiquement le site en ligne.

---
---

## 🇸🇦 القسم الثاني : الدليل باللغة العربية

### ١. التعريف بالمنصة
**ميزان (MIZAN)** منصة علمية رقمية مخصصة للباحثين في علوم الحديث، تهدف إلى تسهيل فحص الاتصال الإسنادي، ودراسة تراجم الرواة ووفياتهم، وتخريج الأحاديث وبيان أحكام العلماء عليها انطلاقاً من الدواوين الحديثية المعتمدة.

تتميز المنصة بواجهة ثنائية اللغة (**العربية من اليمين إلى اليسار RTL** والفرنسية) وتعمل مباشرة عبر متصفح الإنترنت دون الحاجة إلى تثبيت برامج إضافية.

---

### ٢. إعدادات الواجهة وصلاحيات الاستخدام
تتيح القائمة الجانبية التحكم في خيارين أساسيين:
1. **لغة الواجهة (`🌐 اللغة / Langue`) :** للتبديل الفوري بين الواجهة العربية والفرنسية.
2. **وضع الاستخدام :**
   * **تصفح عام (قراءة وبحث فقط) :** الوضع الافتراضي المتاح لجميع الباحثين والزوار للاستعلام والبحث دون إمكانية تعديل البيانات.
   * **وضع التحرير والإضافة :** مخصص للمشرفين العلميين (محمي بكلمة مرور) لإضافة رواة جدد وتحديث البيانات.

---

### ٣. شرح أقسام المنصة الستة

#### القسم الأول: المكتبة وتخريج الأحاديث
يتيح هذا القسم البحث المباشر برقم الحديث داخل الدواوين المستوردة:
1. اختر **الديوان / المصدر** من القائمة المنسدلة (يظهر بجانب كل ديوان عدد الأحاديث المفهرسة).
2. أدخل **رقم الحديث** المطلوب (مثل: `1` أو `42`).
3. اضغط على زر **بحث وعرض الحكم**.
4. **النتائج المعروضة :**
   * **أحكام العلماء والمحققين :** بيان درجة الحديث (*صحيح، حسن، ضعيف...*) مع اسم العالم أو المحقق.
   * **نص الإسناد الخام** كما ورد في المصدر.
   * **المتن العربي** كاملاً مع الترجمة إن وُجدت.

#### القسم الثاني: فحص الأسانيد (Isnād)
يقوم هذا المحرك بتحليل الاتصال الزمني والتوثيقي لكل إسناد مسجل:
1. اختر الإسناد من قائمة **اختر الإسناد للفحص**.
2. اضغط على **تشغيل الفحص الإسنادي**.
3. يعرض المحرك نتيجة الفحص بين كل **تلميذ ← شيخ** وفق المعايير التالية:
   * **صيغة الأداء :** (*حدثنا، أخبرنا، عن...*).
   * **التوافق الزمني :**
     * ✅ **متوافق زمنياً :** تواريخ الولادة والوفاة تتيح إمكانية اللقي والمعاصرة.
     * ❌ **غير متوافق زمنياً :** وجود انقطاع زمني مؤكد (وفاة الشيخ قبل ولادة التلميذ).
     * ⚠️ **غير محدد :** نقص في تواريخ الولادة أو الوفاة يستدعي المراجعة.
   * **توثيق السماع :** يبيّن هل السماع بين الراويين موثّق (*documented*)، أم مدّعى (*alleged*)، أم مختلف فيه (*contested*)، أم منفيّ (*rejected*).

#### القسم الثالث: شجرة الطرق والمتون
يعرض كافة الطرق والأسانيد الواردة لحديث واحد مرتبةً حسب الطبقات، مع بيان تواريخ الولادة والوفاة بالهجري والملاحظات النقدية لكل راوٍ.

#### القسم الرابع: معجم الرواة
قاعدة بيانات شاملة للرواة:
* يتيح مربع البحث الفوري الاستعلام بالاسم العربي، أو النقحرة اللاتينية، أو الكنية، أو الرقم التعريفي للراوي.
* *(في وضع المشرف)* : يظهر نموذج في أسفل الصفحة لإضافة راوٍ جديد وتحديد تواريخ ولادته ووفاته (الأدنى والأقصى بالهجري) وترجمته.

#### القسم الخامس: الجرح والتعديل والأسماء
يعرض البطاقة النقدية التفصيلية للراوي المختار:
* **الكنى والألقاب والأسماء البديلة :** لضبط التصحيف وتمييز المتشابهين مع ذكر المصدر.
* **أقوال أئمة الجرح والتعديل :** عرض أقوال النقاد في الراوي، ونص العبارة، وأي قيد أو تخصيص (مثل الرواية عن شيخ معين أو في بلد معين) مع عزوها إلى مصادرها.

#### القسم السادس: المرويات والمصادر
* **توثيق السماع واللقاء (شيخ ← تلميذ) :** جدول يوثّق العلاقات الإسنادية المعتمدة والقرائن الدالة عليها.
* **المصادر والمراجع :** قائمة الكتب المعتمدة في التوثيق (المؤلف، الكتاب، الجزء، الصفحة).