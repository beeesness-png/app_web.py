"""محرك ميزان للفحص الإسنادي (MIZAN Isnād Engine) — دعم العربية والفرنسية."""
import json

ENGINE_VERSION = "0.3.0-ar"


def _intervals_overlap(a_min, a_max, b_min, b_max):
    return max(a_min, b_min) <= min(a_max, b_max)


def chronological_check(teacher, student, lang="ar"):
    """
    فحص التداخل الزمني بين طبقتي الشيخ والتلميذ.
    """
    required = ("birth_min", "birth_max", "death_min", "death_max")
    if any(teacher[k] is None or student[k] is None for k in required):
        return {
            "status": "indeterminate",
            "reason": (
                "تواريخ الولادة أو الوفاة ناقصة أو غير محددة: يتعذر الفحص الزمني."
                if lang == "ar"
                else "Dates absentes ou incomplètes : contrôle chronologique impossible."
            ),
        }

    if _intervals_overlap(
        teacher["birth_min"], teacher["death_max"],
        student["birth_min"], student["death_max"],
    ):
        return {
            "status": "compatible",
            "reason": (
                "تتقاطع الفترتان العمريتان: السماع ممكن زمنياً، دون أن يثبت اللقاء الفعلي."
                if lang == "ar"
                else "Les intervalles de vie se chevauchent : la transmission est chronologiquement possible, sans preuve de rencontre."
            ),
        }
    return {
        "status": "incompatible",
        "reason": (
            "لا يوجد تقاطع زمني بين حياتي الراويين: يرجى التحقق من التواريخ أو تعيين الراوي أو الإسناد (احتمال انقطاع)."
            if lang == "ar"
            else "Les intervalles de vie ne se chevauchent pas : vérifier les dates, l'identité des personnes ou l'attribution de la chaîne."
        ),
    }


def analyze_isnad(db, isnad_id, lang="ar"):
    links = db.get_isnad(isnad_id)
    nodes = []
    for row in links:
        default_unknown = "راوٍ غير معيّن" if lang == "ar" else "Rapporteur non identifié"
        nodes.append({
            "position": row["position"],
            "narrator_id": row["narrator_id"],
            "name": row["preferred_name_ar"] or row["preferred_name_fr"] or row["name_as_transmitted"] or default_unknown,
            "transmitted_name": row["name_as_transmitted"],
            "formula": row["transmission_formula"],
            "uncertainty": row["uncertainty_note"],
            "birth_min": row["birth_min"],
            "birth_max": row["birth_max"],
            "death_min": row["death_min"],
            "death_max": row["death_max"],
        })

    checks = []
    for idx in range(len(nodes) - 1):
        recent = nodes[idx]
        earlier = nodes[idx + 1]
        if recent["narrator_id"] is None or earlier["narrator_id"] is None:
            result = {
                "status": "indeterminate",
                "reason": (
                    "أحد طرفي الإسناد غير مربوط ببطاقة راوٍ في قاعدة البيانات."
                    if lang == "ar"
                    else "Au moins un maillon n'est pas relié à une fiche de rapporteur."
                ),
            }
        else:
            result = chronological_check(earlier, recent, lang=lang)

        relation = None
        if recent["narrator_id"] and earlier["narrator_id"]:
            rows = db.conn.execute(
                """SELECT relation_status, evidence_type, note
                   FROM transmission_relations
                   WHERE teacher_id=? AND student_id=?
                   ORDER BY id DESC""",
                (earlier["narrator_id"], recent["narrator_id"]),
            ).fetchall()
            if rows:
                relation = dict(rows[0])

        checks.append({
            "student": recent["name"],
            "teacher": earlier["name"],
            "formula": recent["formula"],
            "chronology": result,
            "documentary_relation": relation,
            "interpretation": _interpret(result["status"], relation, lang=lang),
        })

    warning = (
        "تنبيه منهجي: هذا التحليل استرشادي فقط؛ فالإمكان الزمني لا يثبت السماع ولا اللقاء، ويجب مراجعة المصادر والعلل."
        if lang == "ar"
        else "Analyse indicative. La compatibilité chronologique ne prouve ni rencontre ni audition; les données saisies et leurs sources doivent être vérifiées."
    )

    summary = {
        "engine_version": ENGINE_VERSION,
        "isnad_id": isnad_id,
        "node_count": len(nodes),
        "link_count": len(checks),
        "checks": checks,
        "warning": warning,
    }
    db.execute(
        """INSERT INTO analysis_runs(isnad_id, engine_version, result_json)
           VALUES (?, ?, ?)""",
        (isnad_id, ENGINE_VERSION, json.dumps(summary, ensure_ascii=False)),
    )
    return summary


def _interpret(status, relation, lang="ar"):
    if lang == "ar":
        if status == "incompatible":
            return "تنبيه زمني: يجب فحص التواريخ وتعيين الرواة لاحتمال الانقطاع."
        if relation:
            rs = relation["relation_status"]
            if rs == "documented":
                return "رواية التلميذ عن الشيخ موثقة في البيانات المسجلة؛ يُراجع المصدر ونطاق السماع."
            if rs == "alleged":
                return "علاقة مروية أو مدّعاة دون جزم بثبوت السماع."
            if rs == "contested":
                return "علاقة مختلف فيها بين النقاد: تُجمع الأقوال وتُراجع المصادر المتعارضة."
            if rs == "rejected":
                return "علاقة منفيّة أو مرفوضة في مصدر مسجّل؛ يُتحقق من السياق."
        if status == "compatible":
            return "إمكان زمني (معاصرة) فقط؛ لم يُسجّل توثيق خاص للقاء أو السماع."
        return "البيانات غير كافية للحكم."

    if status == "incompatible":
        return "Alerte chronologique : examiner les dates et l'identification des personnes."
    if relation:
        rs = relation["relation_status"]
        if rs == "documented":
            return "Relation documentée dans les données saisies; contrôler la référence et la portée de la preuve."
        if rs == "alleged":
            return "Relation alléguée; elle ne doit pas être présentée comme établie."
        if rs == "contested":
            return "Relation contestée : conserver les avis et examiner les sources contradictoires."
        if rs == "rejected":
            return "Relation rejetée par une source enregistrée; vérifier le contexte et les éventuelles opinions divergentes."
    if status == "compatible":
        return "Possibilité chronologique seulement; rencontre et audition non établies."
    return "Données insuffisantes pour conclure."
