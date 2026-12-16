import os
import sqlite3
from datetime import datetime
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st
from streamlit_autorefresh import st_autorefresh

st.set_page_config(page_title="Polla Final | Bucaramanga vs Santa Fe", page_icon="⚽", layout="centered")

DB_PATH = os.getenv("POLLA_DB", "polla_final.db")
ADMIN_PASSWORD = os.getenv("POLLA_ADMIN_PASSWORD", "cambia-esta-clave")
TZ = ZoneInfo("America/Bogota")

# Listas iniciales de jugadores convocados / disponibles para la final.
# Puedes actualizarlas directamente aquí si se confirma alguna novedad.
BUCARAMANGA = [
    "Cristopher Fiermarín", "Diego Novoa", "Aldair Gutiérrez", "José Ortiz",
    "Carlos Romaña", "Adrián Murillo", "Martín Rea", "Kevin Londoño",
    "Brandon Caicedo", "Emmanuel Largacha", "Fredy Hinestroza",
    "Félix Charrupí", "Fabry Castro", "Víctor Cantillo", "Aldair Zárate",
    "Nilzo Ronaldo Ramírez", "Jhon Fredy Salazar", "Emerson Batalla",
    "Luciano Pons", "Omar Albornoz"
]
SANTA_FE = [
    "Andrés Mosquera Marmolejo", "Weimar Asprilla", "Emmanuel Olivera",
    "Iván Scarpetta", "Víctor Moreno", "Helibelton Palacios", "Christian Mafla",
    "Daniel Torres", "Jhojan Torres", "Luis Palacios", "Ómar Fernández",
    "Ewil Murillo", "Maximiliano Lovera", "Jader Obrian", "Hugo Rodallega",
    "Cristhian Portocarrero", "Emerson Rivaldo", "Franco Fagúndez",
    "Nahuel Bustos", "Martín Palacios", "Fabián Sambueza"
]
GOLEADORES = ["Cualquier jugador / otro", "No habrá goles"] + [
    f"Bucaramanga — {p}" for p in BUCARAMANGA
] + [f"Santa Fe — {p}" for p in SANTA_FE]

def db():
    con = sqlite3.connect(DB_PATH, check_same_thread=False)
    con.row_factory = sqlite3.Row
    con.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            participant TEXT NOT NULL UNIQUE,
            champion TEXT NOT NULL,
            home_goals INTEGER NOT NULL,
            away_goals INTEGER NOT NULL,
            scorer TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    con.execute("""
        CREATE TABLE IF NOT EXISTS match_state (
            id INTEGER PRIMARY KEY CHECK (id=1),
            home_goals INTEGER NOT NULL DEFAULT 0,
            away_goals INTEGER NOT NULL DEFAULT 0,
            scorer TEXT NOT NULL DEFAULT '',
            champion TEXT NOT NULL DEFAULT '',
            finished INTEGER NOT NULL DEFAULT 0,
            updated_at TEXT NOT NULL
        )
    """)
    con.execute("INSERT OR IGNORE INTO match_state (id, updated_at) VALUES (1, ?)",
                (datetime.now(TZ).isoformat(),))
    con.commit()
    return con

con = db()
state = con.execute("SELECT * FROM match_state WHERE id=1").fetchone()
match_finished = bool(state["finished"])

st.title("⚽ Polla de la Gran Final")
st.subheader("Atlético Bucaramanga vs. Independiente Santa Fe")
st.caption("Final Liga BetPlay 2026-II · Partido de vuelta · 16 de diciembre")
st.info("Puntaje máximo: **10 puntos** — Campeón 2 · Resultado 2 · Marcador exacto 5 · Goleador 1")

tab_polla, tab_ranking, tab_admin = st.tabs(["📝 Mi pronóstico", "🏆 Ranking en vivo", "🔐 Administración"])

with tab_polla:
    st.markdown("### Registra tu pronóstico")
    st.caption("Usa tu nombre o apodo de forma consistente. Un registro por participante; puedes editarlo antes del cierre.")
    locked = match_finished
    if locked:
        st.warning("La polla está cerrada. Ya no se pueden modificar pronósticos.")
    with st.form("prediction_form"):
        participant = st.text_input("Nombre o apodo", max_chars=40)
        champion = st.radio("¿Quién será el campeón?", ["Atlético Bucaramanga", "Independiente Santa Fe"], horizontal=True)
        c1, c2 = st.columns(2)
        hg = c1.number_input("Goles Bucaramanga", min_value=0, max_value=20, step=1)
        ag = c2.number_input("Goles Santa Fe", min_value=0, max_value=20, step=1)
        scorer = st.selectbox("¿Quién marcará gol?", GOLEADORES)
        submitted = st.form_submit_button("Guardar / actualizar pronóstico", disabled=locked)
        if submitted:
            participant = participant.strip()
            if not participant:
                st.error("Ingresa un nombre o apodo.")
            else:
                con.execute("""
                    INSERT INTO predictions (participant, champion, home_goals, away_goals, scorer, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    ON CONFLICT(participant) DO UPDATE SET
                        champion=excluded.champion, home_goals=excluded.home_goals,
                        away_goals=excluded.away_goals, scorer=excluded.scorer,
                        created_at=excluded.created_at
                """, (participant, champion, int(hg), int(ag), scorer, datetime.now(TZ).isoformat()))
                con.commit()
                st.success("¡Pronóstico guardado! Puedes volver a editarlo antes del cierre.")

with tab_ranking:
    st.markdown("### Ranking")
    st.caption("Se actualiza automáticamente cada 30 segundos. La puntuación durante el partido es provisional.")
    st_autorefresh(interval=30_000, key="ranking_refresh")
    state = con.execute("SELECT * FROM match_state WHERE id=1").fetchone()
    predictions = pd.read_sql_query("SELECT * FROM predictions", con)
    if predictions.empty:
        st.write("Aún no hay participantes.")
    else:
        live_h, live_a = int(state["home_goals"]), int(state["away_goals"])
        live_result = "Atlético Bucaramanga" if live_h > live_a else (
            "Independiente Santa Fe" if live_a > live_h else "Empate")
        actual_scorers = [x for x in state["scorer"].split("||") if x]
        actual_champion = state["champion"]
        rows = []
        for _, p in predictions.iterrows():
            pts_champ = 2 if actual_champion and p["champion"] == actual_champion else 0
            predicted_result = "Atlético Bucaramanga" if p["home_goals"] > p["away_goals"] else (
                "Independiente Santa Fe" if p["away_goals"] > p["home_goals"] else "Empate")
            pts_result = 2 if predicted_result == live_result else 0
            pts_exact = 5 if int(p["home_goals"]) == live_h and int(p["away_goals"]) == live_a else 0
            pts_scorer = 1 if p["scorer"] in actual_scorers else 0
            total = pts_champ + pts_result + pts_exact + pts_scorer
            rows.append({
                "Participante": p["participant"],
                "Pronóstico campeón": p["champion"],
                "Marcador pronosticado": f'{int(p["home_goals"])} - {int(p["away_goals"])}',
                "Goleador pronosticado": p["scorer"],
                "Pts. campeón": pts_champ,
                "Pts. resultado": pts_result,
                "Pts. marcador": pts_exact,
                "Pts. goleador": pts_scorer,
                "Total": total
            })
        rank = pd.DataFrame(rows).sort_values(
            ["Total", "Pts. marcador", "Pts. resultado"],
            ascending=False
        )
        rank.insert(0, "Pos.", range(1, len(rank) + 1))
        st.markdown(f"**Marcador actualizado: Bucaramanga {live_h} – {live_a} Santa Fe**")
        if state["updated_at"]:
            st.caption(f"Última actualización administrativa: {state['updated_at']}")
        st.dataframe(rank, use_container_width=True, hide_index=True)
        st.caption("Campeón suma cuando el administrador lo registra. Resultado y marcador se calculan con el marcador ingresado en vivo.")

with tab_admin:
    st.markdown("### Actualizar partido y puntajes")
    password = st.text_input("Clave de administrador", type="password")
    if password == ADMIN_PASSWORD:
        st.success("Acceso autorizado")
        state = con.execute("SELECT * FROM match_state WHERE id=1").fetchone()
        with st.form("live_update"):
            c1, c2 = st.columns(2)
            live_h = c1.number_input("Marcador Bucaramanga", min_value=0, max_value=20, value=int(state["home_goals"]))
            live_a = c2.number_input("Marcador Santa Fe", min_value=0, max_value=20, value=int(state["away_goals"]))
            scorers_actual = st.multiselect(
                "Goleadores reales (selecciona todos los que hayan anotado)",
                GOLEADORES[2:]
            )
            champ_actual = st.selectbox("Campeón (seleccionar solo cuando se defina)", ["", "Atlético Bucaramanga", "Independiente Santa Fe"])
            finished = st.checkbox("Partido finalizado / cerrar la polla", value=bool(state["finished"]))
            save_live = st.form_submit_button("Actualizar marcador y ranking")
            if save_live:
                con.execute("""
                    UPDATE match_state SET home_goals=?, away_goals=?, scorer=?, champion=?,
                    finished=?, updated_at=? WHERE id=1
                """, (int(live_h), int(live_a), "||".join(scorers_actual), champ_actual, int(finished), datetime.now(TZ).isoformat()))
                con.commit()
                st.success("Marcador y ranking actualizados.")
                st.rerun()
        st.warning("Para desbloquear la polla, desmarca 'Partido finalizado' y guarda. La clave se configura con POLLA_ADMIN_PASSWORD.")
    elif password:
        st.error("Clave incorrecta")

st.divider()
st.caption("Polla recreativa. Los pronósticos se guardan en la base de datos SQLite del servidor.")

