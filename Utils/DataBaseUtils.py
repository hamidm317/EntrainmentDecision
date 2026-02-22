import sqlite3
import json
import sqlite3

def FCC_init_db(db_path):
    con = sqlite3.connect(db_path)
    cur = con.cursor()

    cur.execute("PRAGMA journal_mode=WAL;")      # بهتر برای نوشتن‌های مکرر
    cur.execute("PRAGMA foreign_keys=ON;")       # enforce روابط
    cur.execute("PRAGMA synchronous=NORMAL;")

    cur.execute("""
    CREATE TABLE IF NOT EXISTS file_properties (
        run_id TEXT PRIMARY KEY,
        session_id TEXT NOT NULL,
        subject_id TEXT NOT NULL,
        time_window TEXT,
        baseline TEXT,
        overlap_ratio INTEGER,
        channels TEXT,
        measure TEXT,
        freq_range TEXT,
        event TEXT
    );
    """)

    cur.execute("CREATE INDEX IF NOT EXISTS idx_runs_subject ON file_properties(subject_id);")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_results_measure ON file_properties(measure);")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_results_event ON file_properties(event);")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_results_freq ON file_properties(freq_range);")

    con.commit()
    con.close()


def FCC_insert_file_property(
    run_id: str,
    session_id: str,
    subject_id: str,
    time_window,
    baseline,
    overlap_ratio: int,
    channels,      # list/np.array/str
    measure: str,
    freq_range,
    event: str,
    db_path: str
):
    # تبدیل امن برای ذخیره در TEXT (ماشین‌پسند)
    def to_text(x):

        try:

            import numpy as np
            if isinstance(x, np.ndarray):
                x = x.tolist()

        except Exception:

            pass

        if isinstance(x, str):

            return x
        
        return json.dumps(x, ensure_ascii=False)

    con = sqlite3.connect(db_path)
    cur = con.cursor()
    cur.execute("PRAGMA foreign_keys=ON;")

    cur.execute(
        """
        INSERT INTO file_properties (
            run_id, session_id, subject_id, time_window, baseline, overlap_ratio,
            channels, measure, freq_range, event
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
        """,
        (
            run_id,
            session_id,
            subject_id,
            to_text(time_window),
            to_text(baseline),
            overlap_ratio,
            to_text(channels),
            measure,
            to_text(freq_range),
            event,
        ),
    )

    con.commit()
    con.close()