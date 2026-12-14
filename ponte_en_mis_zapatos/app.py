import os
import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, 'templates'),
    static_folder=os.path.join(BASE_DIR, 'static')
)
app.secret_key = os.environ.get("SECRET_KEY", "ponte_en_mis_zapatos_v2_2026")
DB_NAME = os.path.join(BASE_DIR, "empatia.db")


def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS compromisos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            grupo TEXT NOT NULL,
            accion TEXT NOT NULL,
            mensaje TEXT NOT NULL,
            fecha TEXT NOT NULL
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS historias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            alias TEXT NOT NULL,
            situacion TEXT NOT NULL,
            fecha TEXT NOT NULL
        )
    ''')
    c.execute('SELECT COUNT(*) FROM compromisos')
    if c.fetchone()[0] == 0:
        ejemplos = [
            ("Valeria Morales", "3-A", "Escucha activa sin prejuicios", "Me comprometo a escuchar la historia completa de mis compañeros antes de opinar o sacar conclusiones apresuradas.", "12/12/2026"),
            ("Diego Ramírez", "3-I", "Inclusión en equipos y actividades", "Prometo abrir espacio en mi equipo de trabajo y en los descansos a quien suele quedarse aislado.", "13/12/2026"),
            ("Fernanda López", "2-B", "Cero burlas ni difusión digital", "Me comprometo a detener cualquier cadena de memes, rumores o comentarios que humillen a alguien en el salón o en redes.", "14/12/2026")
        ]
        c.executemany(
            'INSERT INTO compromisos (nombre, grupo, accion, mensaje, fecha) VALUES (?, ?, ?, ?, ?)',
            ejemplos
        )
    conn.commit()
    conn.close()


init_db()


@app.route('/', methods=['GET', 'POST'])
def inicio():
    if request.method == 'POST':
        alias = request.form.get('alias', 'Anónimo').strip() or 'Anónimo'
        situacion = request.form.get('situacion', '').strip()
        if situacion:
            fecha_hoy = datetime.now().strftime("%d/%m/%Y")
            conn = sqlite3.connect(DB_NAME)
            c = conn.cursor()
            c.execute(
                'INSERT INTO historias (alias, situacion, fecha) VALUES (?, ?, ?)',
                (alias, situacion, fecha_hoy)
            )
            conn.commit()
            conn.close()
            flash("Tu testimonio quedó guardado en el archivo de experiencias. Gracias por compartir tu mirada.")
        return redirect(url_for('inicio'))

    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('SELECT alias, situacion, fecha FROM historias ORDER BY id DESC LIMIT 6')
    historias = [{"alias": r[0], "situacion": r[1], "fecha": r[2]} for r in c.fetchall()]
    conn.close()
    return render_template('inicio.html', active='inicio', historias=historias)


@app.route('/perspectivas')
def perspectivas():
    categoria = request.args.get('cat', 'todas')
    todas = [
        {
            "cat": "aula",
            "etiqueta": "Dinámica en el Aula",
            "titulo": "El compañero que evita participar en clase",
            "apariencia": "Desde afuera parece desinteresado, distraído o poco comprometido con la materia.",
            "realidad": "En sus zapatos, puede experimentar ansiedad social, miedo intenso a equivocarse frente a treinta personas o inseguridad por burlas recibidas en ciclos anteriores.",
            "accion": "Validar sus aportaciones cuando habla, evitar risas ante un error y ofrecer apoyo en trabajos en pareja."
        },
        {
            "cat": "digital",
            "etiqueta": "Entorno Digital y Redes",
            "titulo": "El protagonista involuntario de stickers y memes",
            "apariencia": "El grupo lo minimiza diciendo que 'solo es cotorreo sano' y que no debería tomárselo tan en serio.",
            "realidad": "En sus zapatos, cada notificación del celular se vuelve una fuente de angustia. La burla digital no termina al sonar el timbre: lo acompaña en su casa las 24 horas.",
            "accion": "No reenviar ni reaccionar con risa a contenido sin consentimiento, reportarlo y respaldar a la persona en privado."
        },
        {
            "cat": "emocional",
            "etiqueta": "Contexto Personal y Emocional",
            "titulo": "Quien responde con frialdad o se aísla",
            "apariencia": "Se percibe como alguien cortante, serio o que rechaza la convivencia con el resto del grupo.",
            "realidad": "En sus zapatos, muchas veces esa coraza protege a alguien que atraviesa problemas económicos en casa, enfermedades familiares o sobrecarga emocional.",
            "accion": "Acercarse con respeto sin invadir su privacidad, haciéndole saber que cuenta con un compañero confiable."
        },
        {
            "cat": "aula",
            "etiqueta": "Dinámica en el Aula",
            "titulo": "El estudiante de nuevo ingreso",
            "apariencia": "Permanece solo en los descansos revisando su cuaderno o mirando su teléfono.",
            "realidad": "En sus zapatos, integrarse a grupos de amistad ya consolidados resulta intimidante cuando nadie da el primer paso para saludar.",
            "accion": "Invitarlo a compartir mesa en el receso, explicarle cómo trabajan los profesores y presentarlo con el grupo."
        },
        {
            "cat": "digital",
            "etiqueta": "Entorno Digital y Redes",
            "titulo": "Excluido de grupos de trabajo y chats",
            "apariencia": "Nadie lo etiqueta ni lo agrega a los grupos donde se organizan tareas o salidas.",
            "realidad": "En sus zapatos, la invisibilidad constante genera la sensación de no pertenecer y afecta directamente su autoestima y rendimiento académico.",
            "accion": "Asegurar que todos los integrantes del salón estén incluidos en los canales de información escolar."
        },
        {
            "cat": "emocional",
            "etiqueta": "Contexto Personal y Emocional",
            "titulo": "Quien decide pedir orientación",
            "apariencia": "Algunos compañeros lo etiquetan injustamente de exagerado por acudir con un docente u orientador.",
            "realidad": "En sus zapatos, pedir ayuda requiere valentía para romper el silencio y detener una situación que rebasa sus fuerzas.",
            "accion": "Respaldar su decisión y reconocer que buscar apoyo profesional es un acto de autocuidado."
        }
    ]
    filtradas = todas if categoria == 'todas' else [p for p in todas if p['cat'] == categoria]
    return render_template('perspectivas.html', active='perspectivas', tarjetas=filtradas, cat_actual=categoria)


@app.route('/acciones', methods=['GET', 'POST'])
def acciones():
    # Replaced breathing circle with concrete "Traductor de Empatía" (Prejuicio -> Mirada Empática) + Habit checklist
    comparativas = [
        {
            "frase_comun": "“Qué exagerado, solo era una broma entre amigos.”",
            "en_sus_zapatos": "Si la broma se repite todos los días frente a los demás, deja de ser humor y se convierte en humillación pública.",
            "respuesta_empatica": "“Si a la otra persona le incomoda, deja de ser gracioso. Mejor cambiamos de tema.”"
        },
        {
            "frase_comun": "“Nunca hace nada en equipo, mejor no lo metemos.”",
            "en_sus_zapatos": "Tal vez no sabe cómo iniciar o teme que rechacen sus ideas desde el primer minuto.",
            "respuesta_empatica": "“¿Qué parte del proyecto te gustaría investigar? Nosotros te apoyamos para armarlo.”"
        },
        {
            "frase_comun": "“Ese no es mi problema, yo no fui quien lo molestó.”",
            "en_sus_zapatos": "Para quien sufre acoso, el silencio de todo el salón se siente como aprobación hacia el agresor.",
            "respuesta_empatica": "“No voy a quedarme mirando; vamos con el tutor o acompañemos a nuestro compañero.”"
        }
    ]

    lista_habitos = [
        "Escucho la opinión completa de mis compañeros sin interrumpir ni hacer gestos de burla.",
        "Llamo a cada persona por su nombre evitando apodos basados en su físico o forma de ser.",
        "Integro activamente en equipos escolares a quienes suelen quedarse al margen.",
        "Freno la difusión de fotos, audios o rumores que puedan avergonzar a alguien.",
        "Pregunto con sinceridad cómo está un compañero cuando noto cambios bruscos en su ánimo.",
        "Reconozco mis errores y pido disculpas cuando mis palabras llegan a lastimar a alguien."
    ]
    marcados = []
    porcentaje = None

    if request.method == 'POST':
        marcados = request.form.getlist('habitos')
        porcentaje = round((len(marcados) / len(lista_habitos)) * 100)

    return render_template(
        'acciones.html',
        active='acciones',
        comparativas=comparativas,
        lista_habitos=lista_habitos,
        marcados=marcados,
        porcentaje=porcentaje
    )


@app.route('/compromiso', methods=['GET', 'POST'])
def compromiso():
    ultimo_registro = None
    if request.method == 'POST':
        nombre = request.form.get('nombre', '').strip()
        grupo = request.form.get('grupo', '').strip()
        accion = request.form.get('accion', '').strip()
        mensaje = request.form.get('mensaje', '').strip()
        if nombre and grupo and accion and mensaje:
            fecha_hoy = datetime.now().strftime("%d/%m/%Y")
            conn = sqlite3.connect(DB_NAME)
            c = conn.cursor()
            c.execute(
                'INSERT INTO compromisos (nombre, grupo, accion, mensaje, fecha) VALUES (?, ?, ?, ?, ?)',
                (nombre, grupo, accion, mensaje, fecha_hoy)
            )
            conn.commit()
            conn.close()
            ultimo_registro = {
                "nombre": nombre,
                "grupo": grupo,
                "accion": accion,
                "mensaje": mensaje,
                "fecha": fecha_hoy
            }
            flash("¡Tu compromiso quedó registrado oficialmente en el mural del grupo!")

    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('SELECT nombre, grupo, accion, mensaje, fecha FROM compromisos ORDER BY id DESC')
    lista_compromisos = [
        {"nombre": r[0], "grupo": r[1], "accion": r[2], "mensaje": r[3], "fecha": r[4]}
        for r in c.fetchall()
    ]
    conn.close()
    return render_template(
        'compromiso.html',
        active='compromiso',
        compromisos=lista_compromisos,
        ultimo=ultimo_registro
    )


@app.route('/english')
def english():
    return render_template('english.html', active='english')


if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
