"""Couche SQLite de MIZAN v0.3 — opérations prudentes, bibliothèque, import et sauvegardes."""

import csv
import json
import os
import sqlite3
from pathlib import Path


def default_db_path():
    """Use a version-isolated data directory; never open the v0.2 database implicitly."""
    base = os.environ.get("LOCALAPPDATA")
    if base:
        folder = Path(base) / "MIZAN_v0_3"
    else:
        folder = Path.home() / ".local" / "share" / "MIZAN_v0_3"
    folder.mkdir(parents=True, exist_ok=True)
    return folder / "mizan.sqlite3"


SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS narrators (
    id INTEGER PRIMARY KEY,
    preferred_name_ar TEXT,
    preferred_name_fr TEXT,
    birth_min INTEGER, birth_max INTEGER,
    death_min INTEGER, death_max INTEGER,
    birth_calendar TEXT DEFAULT 'hijri',
    death_calendar TEXT DEFAULT 'hijri',
    biography_note TEXT,
    is_active INTEGER NOT NULL DEFAULT 1 CHECK(is_active IN (0, 1)),
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS narrator_aliases (
    id INTEGER PRIMARY KEY,
    narrator_id INTEGER NOT NULL REFERENCES narrators(id) ON DELETE CASCADE,
    alias TEXT NOT NULL,
    alias_type TEXT,
    language TEXT DEFAULT 'ar',
    source_id INTEGER
);

CREATE TABLE IF NOT EXISTS sources (
    id INTEGER PRIMARY KEY,
    author TEXT,
    title TEXT NOT NULL,
    editor TEXT,
    publisher TEXT,
    publication_year TEXT,
    volume TEXT,
    page TEXT,
    url_or_identifier TEXT,
    quotation TEXT,
    notes TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS narrator_assessments (
    id INTEGER PRIMARY KEY,
    narrator_id INTEGER NOT NULL REFERENCES narrators(id) ON DELETE CASCADE,
    scholar TEXT NOT NULL,
    assessment TEXT NOT NULL,
    exact_quote TEXT,
    source_id INTEGER REFERENCES sources(id),
    scope_note TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS transmission_relations (
    id INTEGER PRIMARY KEY,
    teacher_id INTEGER NOT NULL REFERENCES narrators(id),
    student_id INTEGER NOT NULL REFERENCES narrators(id),
    relation_status TEXT NOT NULL CHECK(relation_status IN
      ('documented','alleged','contested','rejected','unknown')),
    evidence_type TEXT,
    source_id INTEGER REFERENCES sources(id),
    note TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS hadith_records (
    id INTEGER PRIMARY KEY,
    title TEXT,
    matn_ar TEXT,
    matn_fr TEXT,
    notes TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS isnads (
    id INTEGER PRIMARY KEY,
    hadith_id INTEGER NOT NULL REFERENCES hadith_records(id) ON DELETE CASCADE,
    label TEXT,
    source_id INTEGER REFERENCES sources(id),
    source_wording TEXT,
    notes TEXT
);

CREATE TABLE IF NOT EXISTS isnad_links (
    id INTEGER PRIMARY KEY,
    isnad_id INTEGER NOT NULL REFERENCES isnads(id) ON DELETE CASCADE,
    position INTEGER NOT NULL CHECK(position >= 1),
    narrator_id INTEGER REFERENCES narrators(id),
    name_as_transmitted TEXT,
    transmission_formula TEXT,
    uncertainty_note TEXT,
    UNIQUE(isnad_id, position)
);

CREATE TABLE IF NOT EXISTS analysis_runs (
    id INTEGER PRIMARY KEY,
    isnad_id INTEGER NOT NULL REFERENCES isnads(id) ON DELETE CASCADE,
    engine_version TEXT NOT NULL,
    result_json TEXT NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS hadith_corpus (
    id INTEGER PRIMARY KEY,
    collection TEXT NOT NULL,
    hadith_number TEXT NOT NULL,
    book_name TEXT,
    matn_ar TEXT,
    matn_translation TEXT,
    raw_isnad TEXT,
    grades_json TEXT,
    source_file TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(collection, hadith_number)
);

CREATE INDEX IF NOT EXISTS idx_alias_name ON narrator_aliases(alias);
CREATE INDEX IF NOT EXISTS idx_isnad_links_chain ON isnad_links(isnad_id, position);
CREATE INDEX IF NOT EXISTS idx_rel_teacher_student ON transmission_relations(teacher_id, student_id);
CREATE INDEX IF NOT EXISTS idx_corpus_lookup ON hadith_corpus(collection, hadith_number);
"""


class Database:
    def __init__(self, path=None):
        self.path = str(path or default_db_path())
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.conn.executescript(SCHEMA)
        columns = {row[1] for row in self.conn.execute("PRAGMA table_info(narrators)")}
        if "is_active" not in columns:
            self.conn.execute(
                "ALTER TABLE narrators ADD COLUMN is_active INTEGER NOT NULL DEFAULT 1"
            )
        self.conn.commit()

    def execute(self, sql, params=()):
        cur = self.conn.execute(sql, params)
        self.conn.commit()
        return cur

    # =========================================================================
    # RAPPORTEURS
    # =========================================================================

    def add_narrator(self, name_ar="", name_fr="", birth_min=None, birth_max=None,
                     death_min=None, death_max=None, note=""):
        cur = self.execute(
            """INSERT INTO narrators
               (preferred_name_ar, preferred_name_fr, birth_min, birth_max,
                death_min, death_max, biography_note)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (name_ar, name_fr, birth_min, birth_max, death_min, death_max, note),
        )
        return cur.lastrowid

    def get_narrator(self, narrator_id):
        return self.conn.execute(
            "SELECT * FROM narrators WHERE id=?", (narrator_id,)
        ).fetchone()

    def list_narrators(self, include_archived=False):
        sql = "SELECT * FROM narrators"
        if not include_archived:
            sql += " WHERE is_active=1"
        return self.conn.execute(sql + " ORDER BY id DESC").fetchall()

    def search_narrators(self, query="", include_archived=False):
        """Filtre les rapporteurs par nom arabe, français, ID ou variante (alias)."""
        q = query.strip()
        if not q:
            return self.list_narrators(include_archived=include_archived)
        like = f"%{q}%"
        sql = """
            SELECT DISTINCT n.*
            FROM narrators n
            LEFT JOIN narrator_aliases a ON a.narrator_id = n.id
            WHERE (
                CAST(n.id AS TEXT) = ?
                OR n.preferred_name_ar LIKE ?
                OR n.preferred_name_fr LIKE ?
                OR a.alias LIKE ?
            )
        """
        if not include_archived:
            sql += " AND n.is_active = 1"
        sql += " ORDER BY n.id DESC"
        return self.conn.execute(sql, (q, like, like, like)).fetchall()

    def archive_narrator(self, narrator_id):
        return self.execute(
            "UPDATE narrators SET is_active=0 WHERE id=? AND is_active=1",
            (narrator_id,),
        ).rowcount

    def restore_narrator(self, narrator_id):
        return self.execute(
            "UPDATE narrators SET is_active=1 WHERE id=? AND is_active=0",
            (narrator_id,),
        ).rowcount

    def update_narrator(self, narrator_id, name_ar="", name_fr="",
                        birth_min=None, birth_max=None, death_min=None,
                        death_max=None, note=""):
        return self.execute(
            """UPDATE narrators
               SET preferred_name_ar=?, preferred_name_fr=?,
                   birth_min=?, birth_max=?, death_min=?, death_max=?,
                   biography_note=?
               WHERE id=? AND is_active=1""",
            (name_ar, name_fr, birth_min, birth_max, death_min, death_max,
             note, narrator_id),
        ).rowcount

    def import_narrators_from_file(self, file_path):
        """
        Importe une liste de rapporteurs depuis un fichier .csv ou .json.
        Retourne un dictionnaire {'imported': int, 'skipped': int, 'errors': list}.
        """
        path = Path(file_path)
        ext = path.suffix.lower()
        rows = []

        if ext == ".json":
            data = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(data, list):
                raise ValueError("Le fichier JSON doit contenir une liste d'objets.")
            rows = data
        elif ext == ".csv":
            with path.open("r", encoding="utf-8-sig", newline="") as f:
                sample = f.read(2048)
                f.seek(0)
                try:
                    dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
                except csv.Error:
                    dialect = csv.excel
                reader = csv.DictReader(f, dialect=dialect)
                rows = list(reader)
        else:
            raise ValueError("Format non supporté. Utilisez un fichier .csv ou .json.")

        def _to_int(val):
            if val is None or str(val).strip() == "":
                return None
            return int(float(str(val).strip()))

        imported = 0
        skipped = 0
        errors = []

        with self.conn:
            for idx, row in enumerate(rows, start=1):
                try:
                    name_ar = str(row.get("preferred_name_ar") or row.get("name_ar") or "").strip()
                    name_fr = str(row.get("preferred_name_fr") or row.get("name_fr") or "").strip()
                    if not name_ar and not name_fr:
                        skipped += 1
                        continue

                    bmin = _to_int(row.get("birth_min"))
                    bmax = _to_int(row.get("birth_max"))
                    dmin = _to_int(row.get("death_min"))
                    dmax = _to_int(row.get("death_max"))
                    note = str(row.get("biography_note") or row.get("note") or "").strip()

                    if bmin and bmax and bmin > bmax:
                        raise ValueError("birth_min > birth_max")
                    if dmin and dmax and dmin > dmax:
                        raise ValueError("death_min > death_max")

                    exists = self.conn.execute(
                        """SELECT id FROM narrators
                           WHERE preferred_name_ar=? AND preferred_name_fr=?""",
                        (name_ar, name_fr),
                    ).fetchone()
                    if exists:
                        skipped += 1
                        continue

                    self.conn.execute(
                        """INSERT INTO narrators
                           (preferred_name_ar, preferred_name_fr, birth_min, birth_max,
                            death_min, death_max, biography_note)
                           VALUES (?, ?, ?, ?, ?, ?, ?)""",
                        (name_ar, name_fr, bmin, bmax, dmin, dmax, note),
                    )
                    imported += 1
                except Exception as exc:
                    errors.append(f"Ligne {idx} : {exc}")

        return {"imported": imported, "skipped": skipped, "errors": errors}

    # =========================================================================
    # VARIANTES (ALIASES) & ÉVALUATIONS
    # =========================================================================

    def add_alias(self, narrator_id, alias, alias_type="variant", language="ar", source_id=None):
        return self.execute(
            """INSERT INTO narrator_aliases
               (narrator_id, alias, alias_type, language, source_id)
               VALUES (?, ?, ?, ?, ?)""",
            (narrator_id, alias, alias_type, language, source_id),
        ).lastrowid

    def list_aliases(self, narrator_id):
        return self.conn.execute(
            """SELECT a.*, s.title AS source_title
               FROM narrator_aliases a
               LEFT JOIN sources s ON s.id = a.source_id
               WHERE a.narrator_id=? ORDER BY a.id DESC""",
            (narrator_id,),
        ).fetchall()

    def delete_alias(self, alias_id):
        return self.execute("DELETE FROM narrator_aliases WHERE id=?", (alias_id,)).rowcount

    def add_assessment(self, narrator_id, scholar, assessment, exact_quote="",
                       source_id=None, scope_note=""):
        return self.execute(
            """INSERT INTO narrator_assessments
               (narrator_id, scholar, assessment, exact_quote, source_id, scope_note)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (narrator_id, scholar, assessment, exact_quote, source_id, scope_note),
        ).lastrowid

    def list_assessments(self, narrator_id):
        return self.conn.execute(
            """SELECT a.*, s.title AS source_title
               FROM narrator_assessments a
               LEFT JOIN sources s ON s.id = a.source_id
               WHERE a.narrator_id=? ORDER BY a.id DESC""",
            (narrator_id,),
        ).fetchall()

    def delete_assessment(self, assessment_id):
        return self.execute("DELETE FROM narrator_assessments WHERE id=?", (assessment_id,)).rowcount

    # =========================================================================
    # SOURCES
    # =========================================================================

    def add_source(self, title, author="", editor="", publisher="", publication_year="",
                   volume="", page="", url_or_identifier="", quotation="", notes=""):
        return self.execute(
            """INSERT INTO sources
               (author, title, editor, publisher, publication_year, volume, page,
                url_or_identifier, quotation, notes)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (author, title, editor, publisher, publication_year, volume, page,
             url_or_identifier, quotation, notes),
        ).lastrowid

    def list_sources(self):
        return self.conn.execute("SELECT * FROM sources ORDER BY id DESC").fetchall()

    def delete_source(self, source_id):
        return self.execute("DELETE FROM sources WHERE id=?", (source_id,)).rowcount

    # =========================================================================
    # RELATIONS DOCUMENTAIRES
    # =========================================================================

    def add_relation(self, teacher_id, student_id, relation_status, evidence_type="",
                     source_id=None, note=""):
        if teacher_id == student_id:
            raise ValueError("Un rapporteur ne peut pas être son propre maître.")
        return self.execute(
            """INSERT INTO transmission_relations
               (teacher_id, student_id, relation_status, evidence_type, source_id, note)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (teacher_id, student_id, relation_status, evidence_type, source_id, note),
        ).lastrowid

    def list_relations(self):
        return self.conn.execute(
            """SELECT r.*,
                      t.preferred_name_ar AS teacher_ar, t.preferred_name_fr AS teacher_fr,
                      st.preferred_name_ar AS student_ar, st.preferred_name_fr AS student_fr,
                      s.title AS source_title
               FROM transmission_relations r
               JOIN narrators t ON t.id = r.teacher_id
               JOIN narrators st ON st.id = r.student_id
               LEFT JOIN sources s ON s.id = r.source_id
               ORDER BY r.id DESC"""
        ).fetchall()

    def delete_relation(self, relation_id):
        return self.execute("DELETE FROM transmission_relations WHERE id=?", (relation_id,)).rowcount

    # =========================================================================
    # HADITHS, CHAÎNES & MAILLONS
    # =========================================================================

    def add_hadith(self, title="", matn_ar="", matn_fr="", notes=""):
        return self.execute(
            """INSERT INTO hadith_records(title, matn_ar, matn_fr, notes)
               VALUES (?, ?, ?, ?)""",
            (title, matn_ar, matn_fr, notes),
        ).lastrowid

    def list_hadiths(self):
        return self.conn.execute(
            "SELECT * FROM hadith_records ORDER BY id DESC"
        ).fetchall()

    def add_isnad(self, hadith_id, label="", source_wording="", source_id=None):
        return self.execute(
            """INSERT INTO isnads(hadith_id, label, source_wording, source_id)
               VALUES (?, ?, ?, ?)""",
            (hadith_id, label, source_wording, source_id),
        ).lastrowid

    def create_hadith_with_isnad(self, title, matn_ar="", label="",
                                 source_wording="", source_id=None):
        """Create the hadith and its first isnad atomically (all-or-nothing)."""
        with self.conn:
            cur = self.conn.execute(
                "INSERT INTO hadith_records(title, matn_ar) VALUES (?, ?)",
                (title, matn_ar),
            )
            hadith_id = cur.lastrowid
            cur = self.conn.execute(
                """INSERT INTO isnads(hadith_id, label, source_wording, source_id)
                   VALUES (?, ?, ?, ?)""",
                (hadith_id, label, source_wording, source_id),
            )
            return hadith_id, cur.lastrowid

    def add_link(self, isnad_id, position, narrator_id=None, transmitted_name="",
                 formula="", uncertainty=""):
        if int(position) < 1:
            raise ValueError("La position d'un maillon doit être supérieure ou égale à 1.")
        try:
            self.conn.execute("BEGIN IMMEDIATE")
            if narrator_id is not None:
                narrator = self.conn.execute(
                    "SELECT is_active FROM narrators WHERE id=?", (narrator_id,)
                ).fetchone()
                if narrator is None or not narrator["is_active"]:
                    raise ValueError(
                        "Un nouveau maillon ne peut référencer qu'un rapporteur actif."
                    )
            cur = self.conn.execute(
                """INSERT INTO isnad_links
                   (isnad_id, position, narrator_id, name_as_transmitted,
                    transmission_formula, uncertainty_note)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (isnad_id, position, narrator_id, transmitted_name, formula, uncertainty),
            )
            self.conn.commit()
            return cur.lastrowid
        except Exception:
            self.conn.rollback()
            raise

    def update_link(self, link_id, position, narrator_id=None, transmitted_name="",
                    formula="", uncertainty=""):
        if int(position) < 1:
            raise ValueError("La position d'un maillon doit être supérieure ou égale à 1.")
        try:
            self.conn.execute("BEGIN IMMEDIATE")
            if narrator_id is not None:
                narrator = self.conn.execute(
                    "SELECT is_active FROM narrators WHERE id=?", (narrator_id,)
                ).fetchone()
                if narrator is None or not narrator["is_active"]:
                    raise ValueError(
                        "Le maillon ne peut référencer qu'un rapporteur actif."
                    )
            cur = self.conn.execute(
                """UPDATE isnad_links
                   SET position=?, narrator_id=?, name_as_transmitted=?,
                       transmission_formula=?, uncertainty_note=?
                   WHERE id=?""",
                (position, narrator_id, transmitted_name, formula, uncertainty, link_id),
            )
            self.conn.commit()
            return cur.rowcount
        except Exception:
            self.conn.rollback()
            raise

    def delete_link(self, link_id):
        return self.execute("DELETE FROM isnad_links WHERE id=?", (link_id,)).rowcount

    def get_isnad(self, isnad_id):
        return self.conn.execute(
            """SELECT l.*, n.preferred_name_ar, n.preferred_name_fr,
                      n.birth_min, n.birth_max, n.death_min, n.death_max,
                      n.is_active
               FROM isnad_links l LEFT JOIN narrators n ON n.id=l.narrator_id
               WHERE l.isnad_id=? ORDER BY l.position""",
            (isnad_id,),
        ).fetchall()

    def list_isnads(self):
        return self.conn.execute(
            """SELECT i.id, i.label, h.title
               FROM isnads i JOIN hadith_records h ON h.id=i.hadith_id
               ORDER BY i.id DESC"""
        ).fetchall()

    def get_hadith_tree(self, hadith_id):
        """Retourne toutes les chaînes d'un hadith avec leurs maillons ordonnés."""
        chains = self.conn.execute(
            "SELECT * FROM isnads WHERE hadith_id=? ORDER BY id ASC",
            (hadith_id,),
        ).fetchall()
        tree = []
        for ch in chains:
            links = self.get_isnad(ch["id"])
            tree.append({
                "isnad_id": ch["id"],
                "label": ch["label"] or f"Chaîne #{ch['id']}",
                "source_wording": ch["source_wording"] or "",
                "links": links,
            })
        return tree

    def list_analysis_runs(self, isnad_id=None):
        if isnad_id is not None:
            return self.conn.execute(
                "SELECT * FROM analysis_runs WHERE isnad_id=? ORDER BY id DESC",
                (isnad_id,),
            ).fetchall()
        return self.conn.execute("SELECT * FROM analysis_runs ORDER BY id DESC").fetchall()

    # =========================================================================
    # BIBLIOTHÈQUE DES RECUEILS (TOUS HADITHS)
    # =========================================================================

    def import_corpus_file(self, file_path, default_collection="Abū Dāwūd"):
        """
        Importe un recueil complet de hadiths (.json ou .csv) dans hadith_corpus.
        Supporte les structures standards (fawazahmed0/hadith-api, Sunnah.com, CSV).
        """
        path = Path(file_path)
        ext = path.suffix.lower()
        items = []
        inferred_collection = default_collection.strip() or path.stem

        if ext == ".json":
            raw = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                meta = raw.get("metadata", {})
                if isinstance(meta, dict) and meta.get("name"):
                    inferred_collection = str(meta["name"]).strip()
                items = raw.get("hadiths") or raw.get("data") or []
            elif isinstance(raw, list):
                items = raw
            else:
                raise ValueError("Structure JSON non reconnue.")
        elif ext == ".csv":
            with path.open("r", encoding="utf-8-sig", newline="") as f:
                sample = f.read(2048)
                f.seek(0)
                try:
                    dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
                except csv.Error:
                    dialect = csv.excel
                items = list(csv.DictReader(f, dialect=dialect))
        else:
            raise ValueError("Format non supporté. Utilisez un fichier .json ou .csv.")

        imported = 0
        updated = 0
        errors = []

        with self.conn:
            for idx, entry in enumerate(items, start=1):
                try:
                    if not isinstance(entry, dict):
                        continue
                    col = str(
                        entry.get("collection")
                        or entry.get("book")
                        or inferred_collection
                    ).strip()

                    num_raw = (
                        entry.get("hadith_number")
                        if entry.get("hadith_number") is not None
                        else entry.get("hadithnumber")
                        if entry.get("hadithnumber") is not None
                        else entry.get("number")
                    )
                    if num_raw is None or str(num_raw).strip() == "":
                        continue
                    num_str = str(num_raw).strip()
                    if num_str.endswith(".0"):
                        num_str = num_str[:-2]

                    matn_ar = str(entry.get("matn_ar") or entry.get("arabic") or "").strip()
                    matn_tr = str(
                        entry.get("matn_translation")
                        or entry.get("text")
                        or entry.get("translation")
                        or ""
                    ).strip()
                    if not matn_ar and any("\u0600" <= ch <= "\u06FF" for ch in matn_tr):
                        matn_ar, matn_tr = matn_tr, ""

                    book_name = str(entry.get("book_name") or entry.get("chapter") or "").strip()
                    raw_isnad = str(entry.get("raw_isnad") or entry.get("isnad") or "").strip()

                    grades = entry.get("grades") or entry.get("grade") or []
                    if isinstance(grades, str):
                        grades = [{"name": "Qualification", "grade": grades}] if grades.strip() else []
                    grades_str = json.dumps(grades, ensure_ascii=False)

                    existing = self.conn.execute(
                        "SELECT id, matn_ar, matn_translation, grades_json FROM hadith_corpus WHERE collection=? AND hadith_number=?",
                        (col, num_str),
                    ).fetchone()

                    if existing:
                        new_ar = matn_ar or existing["matn_ar"]
                        new_tr = matn_tr or existing["matn_translation"]
                        new_grades = grades_str if grades else existing["grades_json"]
                        self.conn.execute(
                            """UPDATE hadith_corpus
                               SET matn_ar=?, matn_translation=?, grades_json=?,
                                   book_name=COALESCE(NULLIF(?, ''), book_name),
                                   raw_isnad=COALESCE(NULLIF(?, ''), raw_isnad)
                               WHERE id=?""",
                            (new_ar, new_tr, new_grades, book_name, raw_isnad, existing["id"]),
                        )
                        updated += 1
                    else:
                        self.conn.execute(
                            """INSERT INTO hadith_corpus
                               (collection, hadith_number, book_name, matn_ar,
                                matn_translation, raw_isnad, grades_json, source_file)
                               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                            (col, num_str, book_name, matn_ar, matn_tr, raw_isnad, grades_str, path.name),
                        )
                        imported += 1
                except Exception as exc:
                    errors.append(f"Entrée {idx} : {exc}")

        return {
            "collection": inferred_collection,
            "imported": imported,
            "updated": updated,
            "errors": errors,
        }

    def list_corpus_collections(self):
        return self.conn.execute(
            """SELECT collection, COUNT(*) AS total
               FROM hadith_corpus
               GROUP BY collection
               ORDER BY collection ASC"""
        ).fetchall()

    def lookup_corpus_hadith(self, collection, hadith_number):
        num = str(hadith_number).strip()
        return self.conn.execute(
            """SELECT * FROM hadith_corpus
               WHERE collection=? AND hadith_number=?""",
            (collection, num),
        ).fetchone()

    # =========================================================================
    # MAINTENANCE & SAUVEGARDE
    # =========================================================================

    def integrity_report(self):
        """Return SQLite integrity and foreign-key findings without changing data."""
        integrity = [row[0] for row in self.conn.execute("PRAGMA integrity_check")]
        foreign_keys = [tuple(row) for row in self.conn.execute("PRAGMA foreign_key_check")]
        return {
            "integrity_ok": integrity == ["ok"],
            "integrity_messages": integrity,
            "foreign_key_violations": foreign_keys,
            "foreign_keys_ok": not foreign_keys,
        }

    def backup_to(self, destination):
        """Create a consistent SQLite snapshot without closing the live connection."""
        destination = Path(destination).expanduser().resolve()
        source = Path(self.path).expanduser().resolve()
        if destination == source:
            raise ValueError("Le fichier de sauvegarde doit être différent de la base active.")
        destination.parent.mkdir(parents=True, exist_ok=True)
        target = sqlite3.connect(str(destination))
        try:
            self.conn.backup(target)
        finally:
            target.close()
        return destination

    def close(self):
        self.conn.close()
