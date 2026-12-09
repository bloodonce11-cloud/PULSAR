
import json
import os
from datetime import date

import pandas as pd
import streamlit as st

from workout_engine import generate_workout, EQUIPMENT_OPTIONS

# --------------------------------------------------
# CONFIGURACIÓN
# --------------------------------------------------

st.set_page_config(
    page_title="PULSAR | Train Smarter",
    page_icon="🔴",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_DIR = "data"
PROFILE_FILE = os.path.join(DATA_DIR, "profile.json")
HISTORY_FILE = os.path.join(DATA_DIR, "history.json")
PLAN_FILE = os.path.join(DATA_DIR, "current_plan.json")

os.makedirs(DATA_DIR, exist_ok=True)


def load_json(path, default):
    if not os.path.exists(path):
        return default

    try:
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return default


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


DEFAULT_PROFILE = {
    "name": "",
    "age": 18,
    "height": 170,
    "weight": 65.0,
    "goal": "Hipertrofia (ganar músculo)",
    "level": "Principiante",
    "days": 3,
    "equipment": ["Gimnasio"],
    "duration": 60,
    "experience": "Menos de 1 año",
}

profile = load_json(PROFILE_FILE, DEFAULT_PROFILE.copy())
history = load_json(HISTORY_FILE, [])

if not isinstance(profile, dict):
    profile = DEFAULT_PROFILE.copy()

if not isinstance(history, list):
    history = []

for key, value in DEFAULT_PROFILE.items():
    if key not in profile:
        profile[key] = value

# Cargar rutina guardada
saved_plan_data = load_json(PLAN_FILE, {})

if not isinstance(saved_plan_data, dict):
    saved_plan_data = {}

if "plan" not in st.session_state:
    st.session_state.plan = saved_plan_data.get("plan")

if "plan_settings" not in st.session_state:
    st.session_state.plan_settings = saved_plan_data.get("settings")

if "completed_days" not in st.session_state:
    st.session_state.completed_days = saved_plan_data.get(
        "completed_days", []
    )

if not isinstance(st.session_state.completed_days, list):
    st.session_state.completed_days = []

if "last_split" not in st.session_state:
    current_plan = st.session_state.plan
    st.session_state.last_split = (
        current_plan.get("split_type") if isinstance(current_plan, dict) else None
    )

if "navigation" not in st.session_state:
    st.session_state.navigation = "Inicio"


def go_to_generator():
    st.session_state.navigation = "Generar rutina"


def save_current_plan():
    save_json(
        PLAN_FILE,
        {
            "plan": st.session_state.plan,
            "settings": st.session_state.plan_settings,
            "completed_days": st.session_state.completed_days,
        },
    )


# --------------------------------------------------
# ESTILO PULSAR ROJO
# --------------------------------------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background:
        radial-gradient(ellipse at 10% 0%, rgba(120, 0, 0, 0.20), transparent 35%),
        linear-gradient(145deg, #080808 0%, #101010 55%, #080808 100%);
    color: #f5f5f5;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #160707 0%, #090909 100%);
    border-right: 1px solid #401010;
}

[data-testid="stSidebar"] * {
    color: #eeeeee;
}

h1, h2, h3 {
    color: #ffffff !important;
    font-weight: 800 !important;
}

p, label, span {
    color: #dddddd;
}

.pulsar-logo {
    font-size: 34px;
    font-weight: 900;
    letter-spacing: 5px;
    color: #ff3030;
    margin-bottom: 0;
}

.pulsar-subtitle {
    color: #888888;
    font-size: 11px;
    letter-spacing: 3px;
    margin-top: -5px;
    margin-bottom: 25px;
}

.hero {
    padding: 35px;
    border-radius: 18px;
    background:
        linear-gradient(110deg, rgba(105, 0, 0, 0.48), rgba(20, 10, 10, 0.95)),
        #151515;
    border: 1px solid #642020;
    margin-bottom: 25px;
}

.hero-title {
    font-size: 42px;
    font-weight: 900;
    line-height: 1.1;
    color: white;
}

.hero-red {
    color: #ff3535;
}

.hero-description {
    color: #c0baba;
    font-size: 15px;
    margin-top: 12px;
}

.section-card {
    background: linear-gradient(145deg, #191313, #101010);
    border: 1px solid #382020;
    border-radius: 15px;
    padding: 20px;
    margin-bottom: 15px;
}

.metric-card {
    background: linear-gradient(145deg, #241010, #111111);
    border: 1px solid #5a2020;
    border-radius: 14px;
    padding: 18px;
    text-align: center;
}

.metric-value {
    font-size: 30px;
    font-weight: 900;
    color: #ff4545;
}

.metric-label {
    color: #aaaaaa;
    font-size: 12px;
    text-transform: uppercase;
    letter-spacing: 1px;
}

.exercise-card {
    background: linear-gradient(145deg, #1d1515, #111111);
    border: 1px solid #482020;
    border-left: 4px solid #e52b2b;
    border-radius: 12px;
    padding: 17px;
    margin-bottom: 12px;
}

.exercise-name {
    font-size: 18px;
    font-weight: 800;
    color: white;
}

.exercise-info {
    color: #ff7777;
    font-size: 13px;
    margin-top: 7px;
}

.stButton > button {
    background: linear-gradient(90deg, #a90e0e, #ed3030);
    color: white !important;
    border: none;
    border-radius: 9px;
    font-weight: 800;
    min-height: 43px;
    transition: 0.2s;
}

.stButton > button:hover {
    background: linear-gradient(90deg, #d51c1c, #ff4545);
    border: none;
    transform: translateY(-1px);
}

.stButton > button p {
    color: white !important;
}

div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div {
    background-color: #171111;
    border-color: #512222;
}

input, textarea {
    color: white !important;
}

.stSlider [data-baseweb="slider"] div {
    background-color: #e52b2b;
}

hr {
    border-color: #382020;
}

div[data-testid="stExpander"] {
    border: 1px solid #452020;
    border-radius: 10px;
    background: #141010;
}

footer {
    visibility: hidden;
}

#MainMenu {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# COMPONENTES
# --------------------------------------------------

def metric_card(label, value):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-value">{value}</div>
            <div class="metric-label">{label}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:
    st.markdown(
        '<div class="pulsar-logo">PULSAR</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="pulsar-subtitle">TRAIN SMARTER. BECOME STRONGER.</div>',
        unsafe_allow_html=True,
    )

    page = st.radio(
        "NAVEGACIÓN",
        [
            "Inicio",
            "Mi perfil",
            "Generar rutina",
            "Mi progreso",
        ],
        key="navigation",
        label_visibility="collapsed",
    )

    st.divider()
    st.caption("TU ENTRENAMIENTO. TU EVOLUCIÓN.")
    st.caption("PULSAR VERSION 3.1")


# --------------------------------------------------
# INICIO
# --------------------------------------------------

if page == "Inicio":

    st.markdown("""
    <div class="hero">
        <div class="hero-title">
            SUPERA TUS<br>
            <span class="hero-red">LÍMITES.</span>
        </div>
        <div class="hero-description">
            Entrena con inteligencia. Progresa con intención.
            Construye una versión más fuerte de ti.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("Tu panel de entrenamiento")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        metric_card("Peso actual", f"{profile['weight']} kg")

    with col2:
        metric_card("Días por semana", profile["days"])

    with col3:
        metric_card("Nivel", profile["level"])

    with col4:
        metric_card(
            "Días completados",
            len(st.session_state.completed_days),
        )

    st.write("")

    left, right = st.columns([1.3, 1])

    with left:
        st.markdown("### Bienvenido a PULSAR")

        st.write(
            "Tu centro de entrenamiento personal. "
            "Crea rutinas, registra tus marcas y sigue tu evolución."
        )

        st.button(
            "GENERAR MI ENTRENAMIENTO",
            use_container_width=True,
            on_click=go_to_generator,
        )

    with right:
        st.markdown("""
        <div class="section-card">
            <h3>⚡ PULSAR SYSTEM</h3>
            <p>01 · Rutinas adaptadas a tu nivel.</p>
            <p>02 · Distribuciones elegidas automáticamente.</p>
            <p>03 · Control de series y repeticiones.</p>
            <p>04 · Seguimiento de tu progreso.</p>
        </div>
        """, unsafe_allow_html=True)


# --------------------------------------------------
# PERFIL
# --------------------------------------------------

elif page == "Mi perfil":

    st.markdown("""
    <div class="hero">
        <div class="hero-title">TU <span class="hero-red">PERFIL.</span></div>
        <div class="hero-description">
            Configura tus datos para adaptar tus entrenamientos.
        </div>
    </div>
    """, unsafe_allow_html=True)

    with st.form("profile_form"):

        col1, col2 = st.columns(2)

        with col1:
            name = st.text_input("Nombre", value=profile["name"])

            age = st.number_input(
                "Edad",
                min_value=13,
                max_value=100,
                value=int(profile["age"]),
            )

            height = st.number_input(
                "Altura (cm)",
                min_value=100,
                max_value=230,
                value=int(profile["height"]),
            )

            weight = st.number_input(
                "Peso (kg)",
                min_value=25.0,
                max_value=300.0,
                value=float(profile["weight"]),
                step=0.1,
            )

        with col2:
            goals = [
                "Hipertrofia (ganar músculo)",
                "Fuerza",
                "Resistencia muscular",
                "Forma física general",
            ]

            goal = st.selectbox(
                "Objetivo",
                goals,
                index=goals.index(profile["goal"])
                if profile["goal"] in goals else 0,
            )

            levels = ["Principiante", "Intermedio", "Avanzado"]

            level = st.selectbox(
                "Nivel",
                levels,
                index=levels.index(profile["level"])
                if profile["level"] in levels else 0,
            )

            experiences = [
                "Menos de 1 año",
                "1-2 años",
                "2-4 años",
                "Más de 4 años",
            ]

            experience = st.selectbox(
                "Experiencia entrenando",
                experiences,
                index=experiences.index(profile["experience"])
                if profile["experience"] in experiences else 0,
            )

        st.markdown("### Disponibilidad")

        days = st.selectbox(
            "Días disponibles por semana",
            [1, 2, 3, 4, 5, 6],
            index=[1, 2, 3, 4, 5, 6].index(profile["days"])
            if profile["days"] in [1, 2, 3, 4, 5, 6] else 2,
        )

        durations = [30, 45, 60, 75, 90]

        duration = st.selectbox(
            "Tiempo por entrenamiento",
            durations,
            index=durations.index(profile["duration"])
            if profile["duration"] in durations else 2,
            format_func=lambda x: f"{x} minutos",
        )

        equipment = st.multiselect(
            "Material disponible",
            EQUIPMENT_OPTIONS,
            default=[
                item for item in profile["equipment"]
                if item in EQUIPMENT_OPTIONS
            ],
        )

        submitted = st.form_submit_button(
            "GUARDAR MI PERFIL",
            use_container_width=True,
        )

        if submitted:
            profile.update({
                "name": name,
                "age": age,
                "height": height,
                "weight": weight,
                "goal": goal,
                "level": level,
                "days": days,
                "duration": duration,
                "equipment": equipment if equipment else ["Sin material"],
                "experience": experience,
            })

            save_json(PROFILE_FILE, profile)
            st.success("Perfil guardado correctamente.")
            st.rerun()


# --------------------------------------------------
# GENERADOR AUTOMÁTICO
# --------------------------------------------------

elif page == "Generar rutina":

    st.markdown("""
    <div class="hero">
        <div class="hero-title">PULSAR <span class="hero-red">GENERATOR.</span></div>
        <div class="hero-description">
            Tú eliges tus días y objetivos. PULSAR diseña la distribución.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Configura tu entrenamiento")

    with st.form("workout_form"):

        col1, col2 = st.columns(2)

        with col1:
            days = st.selectbox(
                "¿Cuántos días quieres entrenar?",
                [1, 2, 3, 4, 5, 6],
                index=[1, 2, 3, 4, 5, 6].index(profile["days"])
                if profile["days"] in [1, 2, 3, 4, 5, 6] else 2,
            )

            goals = [
                "Hipertrofia (ganar músculo)",
                "Fuerza",
                "Resistencia muscular",
                "Forma física general",
            ]

            goal = st.selectbox(
                "Objetivo",
                goals,
                index=goals.index(profile["goal"])
                if profile["goal"] in goals else 0,
            )

        with col2:
            levels = ["Principiante", "Intermedio", "Avanzado"]

            level = st.selectbox(
                "Nivel",
                levels,
                index=levels.index(profile["level"])
                if profile["level"] in levels else 0,
            )

            durations = [30, 45, 60, 75, 90]

            duration = st.selectbox(
                "Tiempo disponible por sesión",
                durations,
                index=durations.index(profile["duration"])
                if profile["duration"] in durations else 2,
                format_func=lambda x: f"{x} minutos",
            )

        equipment = st.multiselect(
            "Material disponible",
            EQUIPMENT_OPTIONS,
            default=[
                item for item in profile["equipment"]
                if item in EQUIPMENT_OPTIONS
            ],
        )

        st.caption(
            "PULSAR elegirá automáticamente la distribución adecuada "
            "según tus días disponibles."
        )

        generate = st.form_submit_button(
            "⚡ GENERAR MI RUTINA",
            use_container_width=True,
        )

        if generate:
            if not equipment:
                st.error("Selecciona al menos un tipo de material.")
            else:
                plan = generate_workout(
                    days=days,
                    equipment=equipment,
                    goal=goal,
                    level=level,
                    duration=duration,
                    previous_split=st.session_state.last_split,
                )

                st.session_state.plan = plan
                st.session_state.last_split = plan["split_type"]

                st.session_state.plan_settings = {
                    "days": days,
                    "equipment": equipment,
                    "goal": goal,
                    "level": level,
                    "duration": duration,
                }

                # Una rutina nueva empieza sin días completados
                st.session_state.completed_days = []

                save_current_plan()
                st.rerun()

    # --------------------------------------------------
    # RESULTADOS Y DÍAS COMPLETADOS
    # --------------------------------------------------

    if st.session_state.plan:

        plan = st.session_state.plan
        settings = st.session_state.plan_settings or {}

        st.divider()
        st.markdown("## Tu rutina personalizada")

        st.markdown(
            f"""
            <div class="section-card">
                <h3>🔴 {plan['split_type']}</h3>
                <p>Objetivo: {settings.get('goal', 'No especificado')}</p>
                <p>Nivel: {settings.get('level', 'No especificado')}</p>
                <p>Días: {settings.get('days', len(plan['days']))} por semana</p>
                <p>Tiempo disponible: {settings.get('duration', '-')} minutos por sesión</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if len(plan.get("compatible_splits", [])) > 1:
            st.caption(
                "¿No te convence esta distribución? Pulsa otra vez "
                "«Generar mi rutina» para probar otra."
            )

        completed_days = st.session_state.completed_days
        total_days = len(plan["days"])
        completed_count = len(completed_days)

        st.markdown("### Tu progreso semanal")

        progress = completed_count / total_days if total_days else 0

        st.progress(progress)

        pc1, pc2, pc3 = st.columns(3)

        with pc1:
            metric_card("Completados", completed_count)

        with pc2:
            metric_card("Pendientes", max(0, total_days - completed_count))

        with pc3:
            metric_card("Progreso", f"{int(progress * 100)}%")

        if completed_count == total_days and total_days > 0:
            st.success("🏆 ¡Has completado todos los entrenamientos de esta rutina!")

        st.divider()

        c1, c2, c3 = st.columns(3)

        with c1:
            metric_card("Ejercicios", plan["total_exercises"])

        with c2:
            metric_card("Series totales", plan["total_sets"])

        with c3:
            metric_card("Tiempo semanal", f"{plan['weekly_time']} min")

        st.markdown("## Tus entrenamientos")

        for day in plan["days"]:

            day_number = day["day"]
            is_completed = day_number in st.session_state.completed_days

            with st.expander(
                f"{'✅' if is_completed else '🔴'} DÍA {day_number} · "
                f"{day['split']} · {day['estimated_minutes']} min",
                expanded=True,
            ):

                if is_completed:
                    st.success("¡Entrenamiento completado!")

                    if st.button(
                        f"DESMARCAR DÍA {day_number}",
                        key=f"undo_day_{day_number}",
                        use_container_width=True,
                    ):
                        st.session_state.completed_days.remove(day_number)
                        save_current_plan()
                        st.rerun()

                else:
                    if st.button(
                        f"✓ MARCAR DÍA {day_number} COMO COMPLETADO",
                        key=f"complete_day_{day_number}",
                        use_container_width=True,
                    ):
                        st.session_state.completed_days.append(day_number)
                        save_current_plan()
                        st.rerun()

                st.divider()

                if not day["exercises"]:
                    st.warning(
                        "No se han encontrado ejercicios disponibles "
                        "para esta sesión con el material seleccionado."
                    )

                for index, exercise in enumerate(day["exercises"], start=1):

                    st.markdown(
                        f"""
                        <div class="exercise-card">
                            <div class="exercise-name">
                                {index:02d}. {exercise['name']}
                            </div>
                            <div class="exercise-info">
                                {exercise['muscle']} ·
                                {exercise['sets']} series ·
                                {exercise['reps']} repeticiones ·
                                {exercise['rest']} segundos de descanso
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                    with st.expander(f"Técnica: {exercise['name']}"):
                        st.write(exercise["guide"])

        st.markdown("### Volumen semanal por grupo muscular")

        volume_data = pd.DataFrame([
            {"Músculo": muscle, "Series": sets}
            for muscle, sets in plan["volume"].items()
        ])

        if not volume_data.empty:
            st.bar_chart(
                volume_data.set_index("Músculo"),
                color="#e52b2b",
            )

        st.markdown("### Recuperación")

        recovery = plan.get("recovery", "Recupera adecuadamente entre sesiones.")

        if isinstance(recovery, list):
            recovery = "Deja tiempo suficiente para recuperar cada grupo muscular."

        st.info(recovery)

        st.caption(
            "Las duraciones son estimaciones. Ajusta la sesión a tu ritmo, "
            "descansos y técnica. La rutina es una propuesta inicial."
        )


# --------------------------------------------------
# PROGRESO
# --------------------------------------------------

elif page == "Mi progreso":

    st.markdown("""
    <div class="hero">
        <div class="hero-title">TU <span class="hero-red">PROGRESO.</span></div>
        <div class="hero-description">
            Registra tus entrenamientos y observa cómo evolucionas.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Resumen de entrenamientos")

    completed_count = len(st.session_state.completed_days)

    col1, col2 = st.columns(2)

    with col1:
        metric_card("Días completados", completed_count)

    with col2:
        metric_card("Marcas registradas", len(history))

    st.divider()
    st.markdown("### Registrar una marca")

    with st.form("progress_form"):

        col1, col2 = st.columns(2)

        with col1:
            exercise_name = st.text_input(
                "Ejercicio",
                placeholder="Ej. Press de banca",
            )

            training_date = st.date_input(
                "Fecha",
                value=date.today(),
            )

        with col2:
            weight_used = st.number_input(
                "Peso utilizado (kg)",
                min_value=0.0,
                max_value=500.0,
                value=0.0,
                step=0.5,
            )

            reps_done = st.number_input(
                "Repeticiones",
                min_value=1,
                max_value=200,
                value=10,
            )

        notes = st.text_input(
            "Notas",
            placeholder="Ej. Me sentí fuerte, buena técnica...",
        )

        save_progress = st.form_submit_button(
            "GUARDAR MARCA",
            use_container_width=True,
        )

        if save_progress:

            if not exercise_name.strip():
                st.error("Escribe el nombre del ejercicio.")
            else:
                history.append({
                    "exercise": exercise_name.strip(),
                    "date": training_date.isoformat(),
                    "weight": weight_used,
                    "reps": reps_done,
                    "notes": notes,
                })

                save_json(HISTORY_FILE, history)
                st.success("Marca guardada.")
                st.rerun()

    st.divider()
    st.markdown("### Historial de entrenamiento")

    if history:

        history_df = pd.DataFrame(history)
        history_df = history_df.sort_values("date", ascending=False)

        st.dataframe(
            history_df,
            use_container_width=True,
            hide_index=True,
        )

        exercise_options = sorted(
            history_df["exercise"].dropna().unique().tolist()
        )

        selected_exercise = st.selectbox(
            "Selecciona un ejercicio para ver tu evolución",
            exercise_options,
        )

        exercise_history = history_df[
            history_df["exercise"] == selected_exercise
        ].copy()

        exercise_history["date"] = pd.to_datetime(
            exercise_history["date"]
        )

        exercise_history = exercise_history.sort_values("date")

        st.markdown("### Evolución del peso")

        st.line_chart(
            exercise_history.set_index("date")["weight"],
            color="#ff4545",
        )

        best_weight = exercise_history["weight"].max()
        st.success(f"Tu mejor marca registrada: {best_weight} kg")

    else:
        st.info(
            "Todavía no tienes marcas registradas. "
            "Registra tu primer entrenamiento para empezar."
        )


# --------------------------------------------------
# PIE DE PÁGINA
# --------------------------------------------------

st.markdown(
    """
    <br>
    <div style="text-align:center; color:#666; font-size:11px; letter-spacing:2px;">
        PULSAR · TRAIN SMARTER. BECOME STRONGER.
    </div>
    """,
    unsafe_allow_html=True,
)
