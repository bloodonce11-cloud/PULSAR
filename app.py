
import pandas as pd
import streamlit as st
from datetime import date
from supabase import create_client

from workout_engine import generate_workout, EQUIPMENT_OPTIONS


# ==================================================
# CONFIGURACIÓN
# ==================================================

st.set_page_config(
    page_title="PULSAR | Train Smarter",
    page_icon="🔴",
    layout="wide",
    initial_sidebar_state="expanded",
)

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


# ==================================================
# CONEXIÓN SUPABASE
# ==================================================

try:
    SUPABASE_URL = st.secrets["SUPABASE_URL"]
    SUPABASE_KEY = st.secrets["SUPABASE_KEY"]

    if "supabase_client" not in st.session_state:
        st.session_state.supabase_client = create_client(
            SUPABASE_URL,
            SUPABASE_KEY,
        )

    supabase = st.session_state.supabase_client

except Exception:
    st.error(
        "No se ha podido conectar con Supabase. "
        "Comprueba los Secrets de Streamlit."
    )
    st.stop()


# ==================================================
# FUNCIONES DE BASE DE DATOS
# ==================================================

def save_user_data():
    """Guarda exclusivamente los datos del usuario autenticado."""

    user_id = st.session_state.auth_user_id

    payload = {
        "user_id": user_id,
        "profile": st.session_state.profile,
        "history": st.session_state.history,
        "current_plan": {
            "plan": st.session_state.plan,
            "settings": st.session_state.plan_settings,
            "completed_days": st.session_state.completed_days,
        },
    }

    supabase.table("user_data").upsert(
        payload,
        on_conflict="user_id",
    ).execute()


def load_user_data():
    """Carga los datos privados del usuario autenticado."""

    user_id = st.session_state.auth_user_id

    response = (
        supabase.table("user_data")
        .select("profile, history, current_plan")
        .eq("user_id", user_id)
        .limit(1)
        .execute()
    )

    rows = response.data or []

    if rows:
        row = rows[0]

        profile = row.get("profile") or {}
        history = row.get("history") or []
        current_plan = row.get("current_plan") or {}

    else:
        profile = DEFAULT_PROFILE.copy()
        history = []
        current_plan = {}

    if not isinstance(profile, dict):
        profile = DEFAULT_PROFILE.copy()

    for key, value in DEFAULT_PROFILE.items():
        if key not in profile:
            profile[key] = value

    if not isinstance(history, list):
        history = []

    if not isinstance(current_plan, dict):
        current_plan = {}

    plan = current_plan.get("plan")
    settings = current_plan.get("settings")
    completed = current_plan.get("completed_days", [])

    if not isinstance(completed, list):
        completed = []

    st.session_state.profile = profile
    st.session_state.history = history
    st.session_state.plan = plan
    st.session_state.plan_settings = settings
    st.session_state.completed_days = completed

    st.session_state.last_split = (
        plan.get("split_type")
        if isinstance(plan, dict)
        else None
    )

    st.session_state.navigation = "Inicio"

    # Crear el registro inicial si todavía no existe.
    save_user_data()


# ==================================================
# AUTENTICACIÓN
# ==================================================

if "auth_user_id" not in st.session_state:
    st.session_state.auth_user_id = None

if "user_data_loaded" not in st.session_state:
    st.session_state.user_data_loaded = False

if "auth_message" not in st.session_state:
    st.session_state.auth_message = None


def logout():
    try:
        supabase.auth.sign_out()
    except Exception:
        pass

    keys_to_clear = [
        "auth_user_id",
        "user_data_loaded",
        "profile",
        "history",
        "plan",
        "plan_settings",
        "completed_days",
        "last_split",
        "navigation",
    ]

    for key in keys_to_clear:
        st.session_state.pop(key, None)

    st.rerun()


def authentication_screen():

    st.markdown("""
    <div class="auth-container">
        <div class="pulsar-logo">PULSAR</div>
        <div class="pulsar-subtitle">
            TRAIN SMARTER. BECOME STRONGER.
        </div>
        <h1>ENTRA EN TU <span style="color:#ff3535">NUEVA ERA.</span></h1>
        <p>Tu entrenamiento. Tu evolución. Tu progreso.</p>
    </div>
    """, unsafe_allow_html=True)

    login_tab, register_tab, recovery_tab = st.tabs([
        "Iniciar sesión",
        "Crear cuenta",
        "Recuperar contraseña",
    ])

    with login_tab:

        st.subheader("Bienvenido de nuevo")

        with st.form("login_form"):

            email = st.text_input(
                "Correo electrónico",
                placeholder="tu@email.com",
            )

            password = st.text_input(
                "Contraseña",
                type="password",
            )

            submitted = st.form_submit_button(
                "INICIAR SESIÓN",
                use_container_width=True,
            )

            if submitted:

                if not email.strip() or not password:
                    st.error("Completa el correo y la contraseña.")

                else:
                    try:
                        response = supabase.auth.sign_in_with_password({
                            "email": email.strip(),
                            "password": password,
                        })

                        if response.user:
                            st.session_state.auth_user_id = str(
                                response.user.id
                            )
                            st.session_state.user_data_loaded = False
                            st.rerun()

                    except Exception:
                        st.error(
                            "No se ha podido iniciar sesión. "
                            "Comprueba tus datos y confirma tu correo "
                            "si todavía no lo has hecho."
                        )

    with register_tab:

        st.subheader("Crea tu cuenta PULSAR")

        with st.form("register_form"):

            email = st.text_input(
                "Correo electrónico",
                placeholder="tu@email.com",
                key="register_email",
            )

            password = st.text_input(
                "Contraseña",
                type="password",
                key="register_password",
            )

            confirm_password = st.text_input(
                "Repite la contraseña",
                type="password",
            )

            accepted = st.checkbox(
                "He leído y acepto la política de privacidad y los términos de uso."
            )

            submitted = st.form_submit_button(
                "CREAR MI CUENTA",
                use_container_width=True,
            )

            if submitted:

                if not email.strip() or not password:
                    st.error("Completa todos los campos.")

                elif len(password) < 8:
                    st.error(
                        "La contraseña debe tener al menos 8 caracteres."
                    )

                elif password != confirm_password:
                    st.error("Las contraseñas no coinciden.")

                elif not accepted:
                    st.error("Debes aceptar los términos y la privacidad.")

                else:
                    try:
                        response = supabase.auth.sign_up({
                            "email": email.strip(),
                            "password": password,
                        })

                        if response.session and response.user:
                            st.session_state.auth_user_id = str(
                                response.user.id
                            )
                            st.session_state.user_data_loaded = False
                            st.success("¡Cuenta creada!")
                            st.rerun()

                        else:
                            st.success(
                                "¡Registro completado! "
                                "Revisa tu correo y confirma tu cuenta "
                                "antes de iniciar sesión."
                            )

                    except Exception:
                        st.error(
                            "No se ha podido crear la cuenta. "
                            "Puede que el correo ya esté registrado "
                            "o que haya algún problema con los datos."
                        )

    with recovery_tab:

        st.subheader("Recupera tu contraseña")

        with st.form("recovery_form"):

            email = st.text_input(
                "Correo de tu cuenta",
                placeholder="tu@email.com",
                key="recovery_email",
            )

            submitted = st.form_submit_button(
                "ENVIAR ENLACE DE RECUPERACIÓN",
                use_container_width=True,
            )

            if submitted:

                if not email.strip():
                    st.error("Escribe tu correo electrónico.")

                else:
                    try:
                        supabase.auth.reset_password_for_email(
                            email.strip()
                        )

                        st.success(
                            "Si la cuenta existe, recibirás un correo "
                            "con las instrucciones de recuperación."
                        )

                    except Exception:
                        st.error(
                            "No se ha podido enviar el correo. "
                            "Inténtalo de nuevo más tarde."
                        )


# ==================================================
# ESTILO PULSAR
# ==================================================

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

.auth-container {
    text-align: center;
    padding: 25px 10px 15px 10px;
}

.auth-container h1 {
    font-size: 32px;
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

.stButton > button,
.stFormSubmitButton > button {
    background: linear-gradient(90deg, #a90e0e, #ed3030);
    color: white !important;
    border: none;
    border-radius: 9px;
    font-weight: 800;
    min-height: 43px;
    transition: 0.2s;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: linear-gradient(90deg, #d51c1c, #ff4545);
    border: none;
    transform: translateY(-1px);
}

.stButton > button p,
.stFormSubmitButton > button p {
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


# ==================================================
# COMPONENTES
# ==================================================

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


def go_to_generator():
    st.session_state.navigation = "Generar rutina"


def save_current_plan():
    save_user_data()


# ==================================================
# MOSTRAR AUTENTICACIÓN SI NO HAY SESIÓN
# ==================================================

if not st.session_state.auth_user_id:

    authentication_screen()
    st.stop()


# ==================================================
# CARGAR DATOS DEL USUARIO
# ==================================================

if not st.session_state.user_data_loaded:

    try:
        load_user_data()
        st.session_state.user_data_loaded = True

    except Exception:
        st.error(
            "No se han podido cargar tus datos. "
            "Comprueba la conexión con Supabase y las políticas RLS."
        )

        if st.button("Cerrar sesión"):
            logout()

        st.stop()


profile = st.session_state.profile
history = st.session_state.history


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.markdown(
        '<div class="pulsar-logo">PULSAR</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="pulsar-subtitle">TRAIN SMARTER. BECOME STRONGER.</div>',
        unsafe_allow_html=True,
    )

    st.caption("CUENTA ACTIVA")
    st.caption(st.session_state.auth_user_id[:8] + "...")

    if st.button("CERRAR SESIÓN", use_container_width=True):
        logout()

    st.divider()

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
    st.caption("PULSAR VERSION 4.0")


# ==================================================
# INICIO
# ==================================================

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


# ==================================================
# PERFIL
# ==================================================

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

            name = st.text_input(
                "Nombre",
                value=profile["name"],
            )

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

            levels = [
                "Principiante",
                "Intermedio",
                "Avanzado",
            ]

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

            try:
                save_user_data()
                st.success("Perfil guardado correctamente.")
                st.rerun()

            except Exception:
                st.error("No se ha podido guardar tu perfil.")


# ==================================================
# GENERADOR AUTOMÁTICO
# ==================================================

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

            levels = [
                "Principiante",
                "Intermedio",
                "Avanzado",
            ]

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

                try:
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

                    st.session_state.completed_days = []

                    save_current_plan()
                    st.rerun()

                except Exception as error:
                    st.error(f"No se ha podido generar la rutina: {error}")

    # RESULTADOS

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
            st.success(
                "🏆 ¡Has completado todos los entrenamientos de esta rutina!"
            )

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

                for index, exercise in enumerate(
                    day["exercises"],
                    start=1,
                ):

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

        recovery = plan.get(
            "recovery",
            "Recupera adecuadamente entre sesiones.",
        )

        if isinstance(recovery, list):
            recovery = (
                "Deja tiempo suficiente para recuperar "
                "cada grupo muscular."
            )

        st.info(recovery)

        st.caption(
            "Las duraciones son estimaciones. Ajusta la sesión a tu ritmo, "
            "descansos y técnica. La rutina es una propuesta inicial."
        )


# ==================================================
# PROGRESO
# ==================================================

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

                try:
                    save_user_data()
                    st.success("Marca guardada.")
                    st.rerun()

                except Exception:
                    history.pop()
                    st.error("No se ha podido guardar la marca.")

    st.divider()
    st.markdown("### Historial de entrenamiento")

    if history:

        history_df = pd.DataFrame(history)
        history_df = history_df.sort_values(
            "date",
            ascending=False,
        )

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

        st.success(
            f"Tu mejor marca registrada: {best_weight} kg"
        )

    else:

        st.info(
            "Todavía no tienes marcas registradas. "
            "Registra tu primer entrenamiento para empezar."
        )


# ==================================================
# PIE DE PÁGINA
# ==================================================

st.markdown(
    """
    <br>
    <div style="text-align:center; color:#666; font-size:11px; letter-spacing:2px;">
        PULSAR · TRAIN SMARTER. BECOME STRONGER.
    </div>
    """,
    unsafe_allow_html=True,
)
