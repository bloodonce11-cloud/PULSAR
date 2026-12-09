
import random
from collections import defaultdict

EQUIPMENT_OPTIONS = ["Gimnasio", "Mancuernas", "Barra", "Sin material"]

# --------------------------------------------------
# EJERCICIOS
# --------------------------------------------------

EXERCISES = [
    # PECHO
    {"name": "Press de banca", "muscle": "Pecho", "equipment": "Barra", "type": "compound"},
    {"name": "Press inclinado con mancuernas", "muscle": "Pecho", "equipment": "Mancuernas", "type": "compound"},
    {"name": "Press de pecho en máquina", "muscle": "Pecho", "equipment": "Gimnasio", "type": "compound"},
    {"name": "Aperturas con mancuernas", "muscle": "Pecho", "equipment": "Mancuernas", "type": "isolation"},
    {"name": "Cruce de poleas", "muscle": "Pecho", "equipment": "Gimnasio", "type": "isolation"},
    {"name": "Flexiones", "muscle": "Pecho", "equipment": "Sin material", "type": "compound"},
    {"name": "Press inclinado con barra", "muscle": "Pecho", "equipment": "Barra", "type": "compound"},
    {"name": "Press declinado con mancuernas", "muscle": "Pecho", "equipment": "Mancuernas", "type": "compound"},
    {"name": "Aperturas en máquina", "muscle": "Pecho", "equipment": "Gimnasio", "type": "isolation"},

    # ESPALDA
    {"name": "Jalón al pecho", "muscle": "Espalda", "equipment": "Gimnasio", "type": "compound"},
    {"name": "Remo sentado en polea", "muscle": "Espalda", "equipment": "Gimnasio", "type": "compound"},
    {"name": "Remo con mancuerna", "muscle": "Espalda", "equipment": "Mancuernas", "type": "compound"},
    {"name": "Remo con barra", "muscle": "Espalda", "equipment": "Barra", "type": "compound"},
    {"name": "Dominadas", "muscle": "Espalda", "equipment": "Gimnasio", "type": "compound"},
    {"name": "Pullover con mancuerna", "muscle": "Espalda", "equipment": "Mancuernas", "type": "isolation"},
    {"name": "Superman", "muscle": "Espalda", "equipment": "Sin material", "type": "isolation"},
    {"name": "Remo en máquina", "muscle": "Espalda", "equipment": "Gimnasio", "type": "compound"},
    {"name": "Remo con pecho apoyado", "muscle": "Espalda", "equipment": "Gimnasio", "type": "compound"},

    # HOMBROS
    {"name": "Press militar con mancuernas", "muscle": "Hombros", "equipment": "Mancuernas", "type": "compound"},
    {"name": "Press militar con barra", "muscle": "Hombros", "equipment": "Barra", "type": "compound"},
    {"name": "Press de hombros en máquina", "muscle": "Hombros", "equipment": "Gimnasio", "type": "compound"},
    {"name": "Elevaciones laterales", "muscle": "Hombros", "equipment": "Mancuernas", "type": "isolation"},
    {"name": "Elevaciones laterales en polea", "muscle": "Hombros", "equipment": "Gimnasio", "type": "isolation"},
    {"name": "Pájaros con mancuernas", "muscle": "Hombros", "equipment": "Mancuernas", "type": "isolation"},
    {"name": "Pike push-ups", "muscle": "Hombros", "equipment": "Sin material", "type": "compound"},
    {"name": "Pájaros en máquina", "muscle": "Hombros", "equipment": "Gimnasio", "type": "isolation"},

    # BÍCEPS
    {"name": "Curl de bíceps con mancuernas", "muscle": "Bíceps", "equipment": "Mancuernas", "type": "isolation"},
    {"name": "Curl con barra", "muscle": "Bíceps", "equipment": "Barra", "type": "isolation"},
    {"name": "Curl martillo", "muscle": "Bíceps", "equipment": "Mancuernas", "type": "isolation"},
    {"name": "Curl en polea", "muscle": "Bíceps", "equipment": "Gimnasio", "type": "isolation"},
    {"name": "Curl concentrado", "muscle": "Bíceps", "equipment": "Mancuernas", "type": "isolation"},
    {"name": "Curl predicador", "muscle": "Bíceps", "equipment": "Gimnasio", "type": "isolation"},
    {"name": "Curl inverso con barra", "muscle": "Bíceps", "equipment": "Barra", "type": "isolation"},

    # TRÍCEPS
    {"name": "Extensión de tríceps en polea", "muscle": "Tríceps", "equipment": "Gimnasio", "type": "isolation"},
    {"name": "Extensión por encima de la cabeza", "muscle": "Tríceps", "equipment": "Mancuernas", "type": "isolation"},
    {"name": "Press francés", "muscle": "Tríceps", "equipment": "Barra", "type": "isolation"},
    {"name": "Fondos en banco", "muscle": "Tríceps", "equipment": "Sin material", "type": "compound"},
    {"name": "Flexiones con agarre cerrado", "muscle": "Tríceps", "equipment": "Sin material", "type": "compound"},
    {"name": "Extensión de tríceps con mancuerna", "muscle": "Tríceps", "equipment": "Mancuernas", "type": "isolation"},

    # CUÁDRICEPS
    {"name": "Sentadilla con barra", "muscle": "Cuádriceps", "equipment": "Barra", "type": "compound"},
    {"name": "Prensa de piernas", "muscle": "Cuádriceps", "equipment": "Gimnasio", "type": "compound"},
    {"name": "Extensión de cuádriceps", "muscle": "Cuádriceps", "equipment": "Gimnasio", "type": "isolation"},
    {"name": "Sentadilla goblet", "muscle": "Cuádriceps", "equipment": "Mancuernas", "type": "compound"},
    {"name": "Sentadilla", "muscle": "Cuádriceps", "equipment": "Sin material", "type": "compound"},
    {"name": "Zancadas", "muscle": "Cuádriceps", "equipment": "Mancuernas", "type": "compound"},
    {"name": "Sentadilla búlgara", "muscle": "Cuádriceps", "equipment": "Mancuernas", "type": "compound"},

    # ISQUIOTIBIALES
    {"name": "Peso muerto rumano", "muscle": "Isquiotibiales", "equipment": "Barra", "type": "compound"},
    {"name": "Peso muerto rumano con mancuernas", "muscle": "Isquiotibiales", "equipment": "Mancuernas", "type": "compound"},
    {"name": "Curl femoral", "muscle": "Isquiotibiales", "equipment": "Gimnasio", "type": "isolation"},
    {"name": "Puente de glúteos", "muscle": "Isquiotibiales", "equipment": "Sin material", "type": "compound"},
    {"name": "Buenos días con barra", "muscle": "Isquiotibiales", "equipment": "Barra", "type": "compound"},

    # GLÚTEOS
    {"name": "Hip thrust", "muscle": "Glúteos", "equipment": "Gimnasio", "type": "compound"},
    {"name": "Hip thrust con barra", "muscle": "Glúteos", "equipment": "Barra", "type": "compound"},
    {"name": "Patada de glúteo en polea", "muscle": "Glúteos", "equipment": "Gimnasio", "type": "isolation"},
    {"name": "Abducciones de cadera", "muscle": "Glúteos", "equipment": "Gimnasio", "type": "isolation"},
    {"name": "Puente de glúteos con mancuerna", "muscle": "Glúteos", "equipment": "Mancuernas", "type": "compound"},

    # GEMELOS
    {"name": "Elevación de gemelos de pie", "muscle": "Gemelos", "equipment": "Mancuernas", "type": "isolation"},
    {"name": "Gemelos en máquina", "muscle": "Gemelos", "equipment": "Gimnasio", "type": "isolation"},
    {"name": "Elevación de gemelos", "muscle": "Gemelos", "equipment": "Sin material", "type": "isolation"},

    # TRAPECIO
    {"name": "Encogimientos con mancuernas", "muscle": "Trapecio", "equipment": "Mancuernas", "type": "isolation"},
    {"name": "Encogimientos con barra", "muscle": "Trapecio", "equipment": "Barra", "type": "isolation"},
    {"name": "Face pulls", "muscle": "Trapecio", "equipment": "Gimnasio", "type": "isolation"},

    # ABDOMEN
    {"name": "Crunch abdominal", "muscle": "Abdomen", "equipment": "Sin material", "type": "isolation"},
    {"name": "Crunch en máquina", "muscle": "Abdomen", "equipment": "Gimnasio", "type": "isolation"},
    {"name": "Elevaciones de piernas", "muscle": "Abdomen", "equipment": "Sin material", "type": "isolation"},
    {"name": "Plancha abdominal", "muscle": "Abdomen", "equipment": "Sin material", "type": "isolation"},
    {"name": "Crunch con mancuerna", "muscle": "Abdomen", "equipment": "Mancuernas", "type": "isolation"},
    {"name": "Pallof press", "muscle": "Abdomen", "equipment": "Gimnasio", "type": "isolation"},
]

# --------------------------------------------------
# GUÍAS DE TÉCNICA
# --------------------------------------------------

GUIDES = {
    "Press de banca": "Apoya los pies, mantén los omóplatos estables y baja la barra con control.",
    "Press inclinado con mancuernas": "Controla la bajada y evita juntar los hombros hacia delante.",
    "Press de pecho en máquina": "Ajusta el asiento y empuja sin bloquear bruscamente los codos.",
    "Aperturas con mancuernas": "Mantén los codos ligeramente flexionados y evita estirar demasiado.",
    "Cruce de poleas": "Junta las manos delante del pecho sin balancear el cuerpo.",
    "Flexiones": "Mantén el cuerpo alineado y baja de forma controlada.",
    "Jalón al pecho": "Lleva la barra hacia la parte alta del pecho sin impulsarte.",
    "Remo sentado en polea": "Lleva los codos atrás manteniendo el torso estable.",
    "Remo con mancuerna": "Mantén la espalda neutra y lleva el codo hacia la cadera.",
    "Remo con barra": "Inclina el torso con la espalda neutra y evita los tirones.",
    "Dominadas": "Evita balancearte y controla tanto la subida como la bajada.",
    "Press militar con mancuernas": "Activa el abdomen y evita arquear la zona lumbar.",
    "Elevaciones laterales": "Sube hasta la altura de los hombros sin impulsarte.",
    "Curl de bíceps con mancuernas": "Mantén los codos cerca del cuerpo y evita balancearte.",
    "Curl martillo": "Mantén las muñecas neutras durante todo el movimiento.",
    "Extensión de tríceps en polea": "Mantén los codos cerca del cuerpo y controla la vuelta.",
    "Press francés": "Controla la bajada y evita abrir excesivamente los codos.",
    "Sentadilla con barra": "Mantén los pies firmes, el abdomen activo y la espalda neutra.",
    "Prensa de piernas": "No bloquees las rodillas ni despegues la pelvis del respaldo.",
    "Extensión de cuádriceps": "Sube y baja lentamente, sin utilizar impulso.",
    "Peso muerto rumano": "Lleva la cadera atrás y mantén la espalda neutra.",
    "Curl femoral": "Controla la vuelta y evita levantar la cadera.",
    "Hip thrust": "Extiende la cadera sin hiperextender la espalda.",
    "Crunch abdominal": "Eleva el tronco sin tirar del cuello.",
    "Elevaciones de piernas": "Evita arquear la zona lumbar.",
    "Plancha abdominal": "Mantén el abdomen activo y el cuerpo alineado.",
    "Face pulls": "Lleva la cuerda hacia la cara con los codos abiertos y controlados.",
}

def get_guide(exercise_name):
    return GUIDES.get(
        exercise_name,
        "Realiza el movimiento de forma controlada, mantén una postura estable y evita los tirones."
    )

# --------------------------------------------------
# OBJETIVOS
# --------------------------------------------------

GOAL_SETTINGS = {
    "Hipertrofia": {"reps": "8-12", "rest": 90},
    "Fuerza": {"reps": "4-6", "rest": 150},
    "Resistencia": {"reps": "12-20", "rest": 60},
    "Forma física general": {"reps": "10-15", "rest": 75},
}

GOAL_ALIASES = {
    "Hipertrofia (ganar músculo)": "Hipertrofia",
    "Resistencia muscular": "Resistencia",
    "Pérdida de grasa": "Resistencia",
}

# --------------------------------------------------
# DISTRIBUCIONES
# --------------------------------------------------

SPLIT_TEMPLATES = {
    "Full Body": [
        ["Pecho", "Espalda", "Cuádriceps", "Hombros", "Bíceps", "Abdomen"],
        ["Espalda", "Pecho", "Isquiotibiales", "Glúteos", "Tríceps", "Abdomen"],
        ["Cuádriceps", "Pecho", "Espalda", "Hombros", "Gemelos", "Abdomen"],
    ],
    "Push / Pull / Legs (PPL)": [
        ["Pecho", "Hombros", "Tríceps"],
        ["Espalda", "Bíceps", "Trapecio"],
        ["Cuádriceps", "Isquiotibiales", "Glúteos", "Gemelos", "Abdomen"],
    ],
    "Upper / Lower (Torso / Pierna)": [
        ["Pecho", "Espalda", "Hombros", "Bíceps", "Tríceps"],
        ["Cuádriceps", "Isquiotibiales", "Glúteos", "Gemelos", "Abdomen"],
        ["Pecho", "Espalda", "Hombros", "Bíceps", "Tríceps"],
        ["Cuádriceps", "Isquiotibiales", "Glúteos", "Gemelos", "Abdomen"],
    ],
    "Push / Pull": [
        ["Pecho", "Hombros", "Tríceps"],
        ["Espalda", "Bíceps", "Trapecio"],
        ["Pecho", "Hombros", "Tríceps"],
        ["Espalda", "Bíceps", "Trapecio"],
    ],
    "Torso / Pierna + Arnold": [
        ["Pecho", "Espalda", "Hombros", "Bíceps", "Tríceps"],
        ["Cuádriceps", "Isquiotibiales", "Glúteos", "Gemelos"],
        ["Pecho", "Espalda", "Hombros"],
        ["Bíceps", "Tríceps", "Trapecio", "Abdomen"],
    ],
    "Upper / Lower / Push / Pull / Legs (ULPPL)": [
        ["Pecho", "Espalda", "Hombros", "Bíceps", "Tríceps"],
        ["Cuádriceps", "Isquiotibiales", "Glúteos", "Gemelos", "Abdomen"],
        ["Pecho", "Hombros", "Tríceps"],
        ["Espalda", "Bíceps", "Trapecio"],
        ["Cuádriceps", "Isquiotibiales", "Glúteos", "Gemelos"],
    ],
    "PPL + Arnold": [
        ["Pecho", "Hombros", "Tríceps"],
        ["Espalda", "Bíceps", "Trapecio"],
        ["Cuádriceps", "Isquiotibiales", "Glúteos", "Gemelos"],
        ["Pecho", "Espalda", "Abdomen"],
        ["Hombros", "Bíceps", "Tríceps"],
    ],
    "Bro Split (Weider)": [
        ["Pecho"],
        ["Espalda"],
        ["Hombros", "Trapecio"],
        ["Cuádriceps", "Isquiotibiales", "Glúteos", "Gemelos"],
        ["Bíceps", "Tríceps"],
    ],
    "PHAT": [
        ["Pecho", "Espalda", "Hombros"],
        ["Cuádriceps", "Isquiotibiales", "Glúteos"],
        ["Pecho", "Hombros", "Tríceps"],
        ["Espalda", "Bíceps", "Trapecio"],
        ["Cuádriceps", "Isquiotibiales", "Gemelos", "Abdomen"],
    ],
    "Arnold Split": [
        ["Pecho", "Espalda"],
        ["Hombros", "Bíceps", "Tríceps"],
        ["Cuádriceps", "Isquiotibiales", "Gemelos"],
        ["Pecho", "Espalda"],
        ["Hombros", "Bíceps", "Tríceps"],
        ["Cuádriceps", "Isquiotibiales", "Gemelos"],
    ],
    "PPL x Arnold Split": [
        ["Pecho", "Hombros", "Tríceps"],
        ["Espalda", "Bíceps"],
        ["Cuádriceps", "Isquiotibiales", "Glúteos", "Gemelos"],
        ["Pecho", "Espalda"],
        ["Hombros", "Bíceps", "Tríceps"],
        ["Cuádriceps", "Isquiotibiales", "Glúteos"],
    ],
}

# --------------------------------------------------
# FUNCIONES DE DISTRIBUCIÓN
# --------------------------------------------------

def get_compatible_splits(days):
    days = max(1, min(int(days), 6))

    if days == 1:
        return ["Full Body"]

    return [
        name for name, template in SPLIT_TEMPLATES.items()
        if len(template) >= days
    ]

# --------------------------------------------------
# CÁLCULO DEL TIEMPO
# --------------------------------------------------

def estimate_exercise_time(exercise):
    sets = exercise["sets"]
    exercise_type = exercise.get("type", "isolation")

    try:
        low, high = exercise["reps"].split("-")
        average_reps = (int(low) + int(high)) / 2
    except (ValueError, AttributeError):
        average_reps = 12

    seconds_per_rep = 4 if exercise_type == "compound" else 3.5
    work_seconds = sets * average_reps * seconds_per_rep
    rest_seconds = max(0, sets - 1) * exercise["rest"]
    setup_seconds = 50 if exercise_type == "compound" else 35

    return work_seconds + rest_seconds + setup_seconds


def estimate_session_time(exercises):
    total_seconds = 8 * 60

    for exercise in exercises:
        total_seconds += estimate_exercise_time(exercise)

    if len(exercises) > 1:
        total_seconds += (len(exercises) - 1) * 40

    return round(total_seconds / 60)

# --------------------------------------------------
# SELECCIÓN DE EJERCICIOS
# --------------------------------------------------

def equipment_matches(exercise, equipment):
    if "Gimnasio" in equipment:
        return True

    if exercise["equipment"] == "Sin material":
        return True

    return exercise["equipment"] in equipment


def select_exercise(muscle, equipment, weekly_used, daily_used):
    candidates = [
        exercise for exercise in EXERCISES
        if exercise["muscle"] == muscle
        and equipment_matches(exercise, equipment)
        and exercise["name"] not in daily_used
    ]

    if not candidates:
        return None

    fresh = [
        exercise for exercise in candidates
        if exercise["name"] not in weekly_used
    ]

    if fresh:
        candidates = fresh

    selected = random.choice(candidates).copy()

    daily_used.add(selected["name"])
    weekly_used.add(selected["name"])

    return selected

# --------------------------------------------------
# SERIES Y REPETICIONES
# --------------------------------------------------

def choose_sets(exercise, exercise_index, level):
    level = str(level).lower()

    is_beginner = level in ("principiante", "beginner")
    is_advanced = level in ("avanzado", "advanced")

    if is_beginner:
        if exercise_index < 2 and exercise["type"] == "compound":
            return 3
        return 2

    if exercise["type"] == "compound":
        if exercise_index < 3:
            return 3
        if is_advanced and exercise_index < 5:
            return 3
        return 2

    if is_advanced and exercise_index < 3:
        return 3

    if exercise_index == 0:
        return 3

    return 2

# --------------------------------------------------
# GENERADOR PRINCIPAL
# --------------------------------------------------

def generate_workout(
    days,
    equipment,
    goal,
    level,
    duration,
    previous_split=None,
):
    days = max(1, min(int(days), 6))
    duration = max(20, int(duration))

    if isinstance(equipment, str):
        equipment = [equipment]

    if not equipment:
        equipment = ["Sin material"]

    normalized_goal = GOAL_ALIASES.get(goal, goal)
    goal_config = GOAL_SETTINGS.get(
        normalized_goal,
        GOAL_SETTINGS["Hipertrofia"]
    )

    compatible_splits = get_compatible_splits(days)

    available_splits = [
        split for split in compatible_splits
        if split != previous_split
    ]

    if not available_splits:
        available_splits = compatible_splits

    split_type = random.choice(available_splits)
    template = SPLIT_TEMPLATES[split_type]

    weekly_used = set()
    generated_days = []
    weekly_volume = defaultdict(int)

    total_exercises = 0
    total_sets = 0
    max_exercises_per_day = 8

    for day_index in range(days):
        muscles = template[day_index % len(template)]
        daily_used = set()
        daily_exercises = []

        muscle_attempts = defaultdict(int)
        attempts = 0

        while attempts < 80:
            current_time = estimate_session_time(daily_exercises)

            if current_time >= duration:
                break

            if len(daily_exercises) >= max_exercises_per_day:
                break

            # Alternar grupos musculares de la distribución.
            muscle_position = attempts % len(muscles)
            muscle = muscles[muscle_position]

            selected = select_exercise(
                muscle,
                equipment,
                weekly_used,
                daily_used,
            )

            attempts += 1

            if selected is None:
                continue

            exercise_index = len(daily_exercises)

            sets = choose_sets(
                selected,
                exercise_index,
                level,
            )

            selected["sets"] = sets
            selected["reps"] = goal_config["reps"]
            selected["rest"] = goal_config["rest"]
            selected["rest_seconds"] = goal_config["rest"]
            selected["guide"] = get_guide(selected["name"])

            # No añadir un ejercicio si supera demasiado el tiempo disponible.
            proposed_time = estimate_session_time(
                daily_exercises + [selected]
            )

            if daily_exercises and proposed_time > duration + 5:
                continue

            daily_exercises.append(selected)
            muscle_attempts[muscle] += 1

            weekly_volume[muscle] += sets
            total_sets += sets
            total_exercises += 1

        generated_days.append({
            "day": f"Día {day_index + 1}",
            "split": " + ".join(muscles),
            "exercises": daily_exercises,
            "estimated_minutes": estimate_session_time(daily_exercises),
            "target_minutes": duration,
        })

    average_session_time = round(
        sum(day["estimated_minutes"] for day in generated_days) / days
    )

    weekly_time = sum(
        day["estimated_minutes"] for day in generated_days
    )

    return {
        "split_type": split_type,
        "compatible_splits": compatible_splits,
        "days": generated_days,
        "volume": dict(weekly_volume),
        "recovery": (
            "Deja tiempo suficiente para recuperar los músculos trabajados. "
            "Evita entrenar intensamente el mismo grupo muscular en días consecutivos."
        ),
        "total_exercises": total_exercises,
        "total_sets": total_sets,
        "average_session_time": average_session_time,
        "weekly_time": weekly_time,
    }
