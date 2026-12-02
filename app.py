import streamlit as st
import sqlite3, json, pandas as pd
from pathlib import Path
from datetime import date, datetime, timedelta

# =============================================================
# VETERINARIA RÍOS | Gestión clínica y administrativa
# SQLite local + respaldo/restauración integral JSON
# =============================================================
APP_DIR = Path(__file__).resolve().parent
DB_PATH = APP_DIR / "veterinaria_rios.db"
ACCESS_CODE = "67423798"  # Se conserva el código de acceso de la versión anterior.
BACKUP_FORMAT = "veterinaria_rios_json_v1"

TABLES = {
    "patients": ["id","name","species","breed","sex","birth_date","color","weight","microchip","sterilized","allergies","notes","owner_name","owner_phone","owner_email","owner_address","created_at"],
    "appointments": ["id","patient_id","patient_name","owner_name","phone","appointment_date","appointment_time","reason","status","notes","created_at"],
    "consultations": ["id","patient_id","patient_name","consult_date","reason","anamnesis","exam","diagnosis","treatment","prescription","weight","temperature","next_visit","professional","notes","created_at"],
    "vaccines": ["id","patient_id","patient_name","vaccine","application_date","next_date","batch","veterinarian","notes"],
    "procedures": ["id","patient_id","patient_name","kind","description","procedure_date","medication","dose","next_date","notes"],
    "inventory": ["id","item","category","quantity","unit","min_stock","expiry","cost","supplier","notes"],
    "payments": ["id","payment_date","patient_name","owner_name","concept","amount","method","notes"],
    "reminders": ["id","title","detail","due_date","patient_name","status"],
    "emergencies": ["id","emergency_date","patient_name","owner_name","phone","urgency","reason","actions","status","created_at"],
}

st.set_page_config(page_title="Veterinaria Ríos | Gestión integral", page_icon="🐾", layout="wide", initial_sidebar_state="expanded")

st.markdown(r"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Nunito:wght@600;700;800;900&display=swap');
:root{--lilac:#9b8bd4;--lilac-dark:#7563b4;--lilac-pale:#f1edfb;--turq:#55c5c8;--turq-dark:#218f98;--turq-pale:#e8f8f8;--ink:#26364a;--muted:#718096;--paper:#fbfcff;}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif;color:var(--ink)}
.stApp{background:radial-gradient(circle at 90% 0%,#f0edff 0,transparent 28%),linear-gradient(180deg,#f8fbff 0%,#fbfaff 100%)}
.block-container{max-width:1500px;padding-top:1.35rem;padding-bottom:3rem}
section[data-testid="stSidebar"]{background:linear-gradient(180deg,#7162ad 0%,#4d9fa8 100%)}
section[data-testid="stSidebar"] *{color:#fff!important}
section[data-testid="stSidebar"] .stRadio label{padding:8px 11px;border-radius:12px}
section[data-testid="stSidebar"] .stRadio label:hover{background:#ffffff22}
.hero{background:linear-gradient(115deg,#7564b4 0%,#8d82cb 48%,#53bdc5 100%);border-radius:26px;padding:30px 34px;color:white;position:relative;overflow:hidden;box-shadow:0 14px 35px #7465b426}
.hero h1{font-family:'Nunito',sans-serif;font-size:2.45rem;font-weight:900;color:#fff;margin:0;letter-spacing:-1px}
.hero p{color:#f4f2ff;margin:.35rem 0 0;font-size:1rem}
.hero .art{position:absolute;right:32px;top:5px;font-size:6.6rem;opacity:.23;transform:rotate(-12deg)}
.eyebrow{text-transform:uppercase;letter-spacing:2px;font-size:.7rem;font-weight:800;color:#e7e2ff}
.section-title{font-family:'Nunito',sans-serif;font-weight:900;font-size:1.55rem;color:#4e477c;margin:.35rem 0 .15rem}
.subtle{color:var(--muted);font-size:.91rem}
.metric{background:#fff;border:1px solid #e8e8f5;border-radius:19px;padding:18px 20px;box-shadow:0 7px 22px #514a7b0c;min-height:116px}
.metric .label{font-size:.76rem;color:#77819a;font-weight:800;text-transform:uppercase;letter-spacing:.5px}
.metric .value{font-family:'Nunito',sans-serif;font-size:2rem;color:#7667b5;font-weight:900;margin-top:5px}
.metric .hint{font-size:.78rem;color:#9aa3b5}
.panel{background:#fff;border:1px solid #e8e9f5;border-radius:19px;padding:19px 21px;box-shadow:0 7px 22px #514a7b0b}
.pill{display:inline-block;border-radius:99px;padding:5px 11px;background:#f0edfb;color:#7563b4;font-size:.75rem;font-weight:800}
div.stButton>button,div.stDownloadButton>button{border-radius:12px;border:0;background:linear-gradient(100deg,#7969b9,#54bfc5);color:#fff;font-weight:800;min-height:2.65rem}
div.stButton>button:hover,div.stDownloadButton>button:hover{filter:brightness(.96);color:#fff}
div[data-testid="stForm"]{background:#fff;padding:18px;border:1px solid #e8e9f5;border-radius:17px}
[data-testid="stMetric"]{background:white;border:1px solid #ececf6;border-radius:15px;padding:12px}
.stTabs [data-baseweb="tab"]{font-weight:800}
hr{border-color:#e8e9f5}
.small-note{font-size:.82rem;color:#7b879a}
</style>
""", unsafe_allow_html=True)


def connect():
    con = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys=ON")
    return con


def init_db():
    schema = """
    CREATE TABLE IF NOT EXISTS patients(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL,species TEXT,breed TEXT,sex TEXT,birth_date TEXT,color TEXT,weight REAL,microchip TEXT,sterilized TEXT,allergies TEXT,notes TEXT,owner_name TEXT NOT NULL,owner_phone TEXT,owner_email TEXT,owner_address TEXT,created_at TEXT);
    CREATE TABLE IF NOT EXISTS appointments(id INTEGER PRIMARY KEY AUTOINCREMENT,patient_id INTEGER,patient_name TEXT,owner_name TEXT,phone TEXT,appointment_date TEXT,appointment_time TEXT,reason TEXT,status TEXT DEFAULT 'Pendiente',notes TEXT,created_at TEXT);
    CREATE TABLE IF NOT EXISTS consultations(id INTEGER PRIMARY KEY AUTOINCREMENT,patient_id INTEGER,patient_name TEXT,consult_date TEXT,reason TEXT,anamnesis TEXT,exam TEXT,diagnosis TEXT,treatment TEXT,prescription TEXT,weight REAL,temperature REAL,next_visit TEXT,professional TEXT,notes TEXT,created_at TEXT);
    CREATE TABLE IF NOT EXISTS vaccines(id INTEGER PRIMARY KEY AUTOINCREMENT,patient_id INTEGER,patient_name TEXT,vaccine TEXT,application_date TEXT,next_date TEXT,batch TEXT,veterinarian TEXT,notes TEXT);
    CREATE TABLE IF NOT EXISTS procedures(id INTEGER PRIMARY KEY AUTOINCREMENT,patient_id INTEGER,patient_name TEXT,kind TEXT,description TEXT,procedure_date TEXT,medication TEXT,dose TEXT,next_date TEXT,notes TEXT);
    CREATE TABLE IF NOT EXISTS inventory(id INTEGER PRIMARY KEY AUTOINCREMENT,item TEXT,category TEXT,quantity REAL,unit TEXT,min_stock REAL,expiry TEXT,cost REAL,supplier TEXT,notes TEXT);
    CREATE TABLE IF NOT EXISTS payments(id INTEGER PRIMARY KEY AUTOINCREMENT,payment_date TEXT,patient_name TEXT,owner_name TEXT,concept TEXT,amount REAL,method TEXT,notes TEXT);
    CREATE TABLE IF NOT EXISTS reminders(id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT,detail TEXT,due_date TEXT,patient_name TEXT,status TEXT DEFAULT 'Pendiente');
    CREATE TABLE IF NOT EXISTS emergencies(id INTEGER PRIMARY KEY AUTOINCREMENT,emergency_date TEXT,patient_name TEXT,owner_name TEXT,phone TEXT,urgency TEXT,reason TEXT,actions TEXT,status TEXT DEFAULT 'Abierta',created_at TEXT);
    """
    with connect() as con:
        con.executescript(schema)


def query(sql, params=()):
    with connect() as con:
        return pd.read_sql_query(sql, con, params=params)


def execute(sql, params=()):
    with connect() as con:
        cur = con.execute(sql, params)
        con.commit()
        return cur.lastrowid


def insert(table, values):
    cols = list(values.keys())
    sql = f"INSERT INTO {table} ({','.join(cols)}) VALUES ({','.join(['?']*len(cols))})"
    return execute(sql, tuple(values[c] for c in cols))


def all_data():
    with connect() as con:
        return {t: [dict(r) for r in con.execute(f"SELECT * FROM {t} ORDER BY id").fetchall()] for t in TABLES}


def make_backup():
    payload = {"format": BACKUP_FORMAT, "application": "VETERINARIA RÍOS", "created_at": datetime.now().isoformat(timespec="seconds"), "version": 1, "tables": all_data()}
    return json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")


def validate_backup(raw):
    try:
        obj = json.loads(raw.decode("utf-8-sig"))
    except Exception as e:
        raise ValueError(f"No se pudo leer el JSON: {e}")
    if not isinstance(obj, dict) or obj.get("format") != BACKUP_FORMAT or not isinstance(obj.get("tables"), dict):
        raise ValueError("El archivo no corresponde a un respaldo JSON válido de Veterinaria Ríos.")
    incoming = obj["tables"]
    clean = {}
    for table, cols in TABLES.items():
        records = incoming.get(table, [])
        if not isinstance(records, list):
            raise ValueError(f"La sección {table} tiene un formato incorrecto.")
        clean[table] = []
        for n, rec in enumerate(records, 1):
            if not isinstance(rec, dict):
                raise ValueError(f"Registro {n} de {table} no válido.")
            unknown = set(rec) - set(cols)
            if unknown:
                raise ValueError(f"El registro {n} de {table} contiene campos desconocidos: {', '.join(unknown)}")
            clean[table].append({c: rec.get(c) for c in cols})
    return clean, obj.get("created_at", "fecha desconocida")


def restore_replace(clean):
    with connect() as con:
        con.execute("PRAGMA defer_foreign_keys=ON")
        for table in reversed(list(TABLES)):
            con.execute(f"DELETE FROM {table}")
        for table, records in clean.items():
            cols = TABLES[table]
            for rec in records:
                values = [rec.get(c) for c in cols]
                con.execute(f"INSERT INTO {table} ({','.join(cols)}) VALUES ({','.join(['?']*len(cols))})", values)
        con.commit()


def delete_patient(patient_id):
    with connect() as con:
        pname = con.execute("SELECT name FROM patients WHERE id=?", (patient_id,)).fetchone()
        if pname:
            name = pname["name"]
            for table in ["appointments", "consultations", "vaccines", "procedures"]:
                con.execute(f"DELETE FROM {table} WHERE patient_id=?", (patient_id,))
            # Las tablas históricas que no guardan patient_id se limpian por nombre.
            for table in ["reminders", "emergencies", "payments"]:
                con.execute(f"DELETE FROM {table} WHERE patient_name=?", (name,))
            con.execute("DELETE FROM patients WHERE id=?", (patient_id,))
            con.commit()


def page_header(kicker, title, desc):
    st.markdown(f'<div class="eyebrow" style="color:#8c80c7">{kicker}</div><div class="section-title">{title}</div><div class="subtle">{desc}</div><br>', unsafe_allow_html=True)


def hero():
    st.markdown('<div class="hero"><div class="eyebrow">CUIDADO · CONFIANZA · BIENESTAR ANIMAL</div><h1>Veterinaria Ríos</h1><p>Gestión clínica y administrativa · Un cuidado más organizado para cada mascota</p><div class="art">🐾</div></div>', unsafe_allow_html=True)


def patient_options():
    df = query("SELECT id,name,owner_name FROM patients ORDER BY name")
    return {f"{r['name']} · {r['owner_name']} · ID {r['id']}": (int(r['id']), r['name'], r['owner_name']) for _, r in df.iterrows()}


def patient_selector(label="Paciente"):
    opts = patient_options()
    if not opts:
        st.info("Primero registra un paciente para asociar esta información.")
        return None
    choice = st.selectbox(label, list(opts.keys()))
    return opts[choice]


def metric_card(label, value, hint, emoji):
    st.markdown(f'<div class="metric"><div class="label">{emoji} &nbsp;{label}</div><div class="value">{value}</div><div class="hint">{hint}</div></div>', unsafe_allow_html=True)


init_db()
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    st.markdown("<br><br>", unsafe_allow_html=True)
    c1,c2,c3 = st.columns([1,1.15,1])
    with c2:
        st.markdown('<div class="hero" style="text-align:center"><div style="font-size:4rem">🐾</div><div class="eyebrow">ACCESO PRIVADO</div><h1>Veterinaria Ríos</h1><p>Tu espacio profesional de gestión veterinaria</p><div style="font-size:2.3rem;margin-top:12px">🐶 🐱 🐾</div></div>', unsafe_allow_html=True)
        st.write("")
        with st.form("login"):
            st.subheader("🔐 Iniciar sesión")
            code = st.text_input("Código de acceso", type="password", placeholder="Introduce tu código personal")
            submitted = st.form_submit_button("Ingresar al sistema", use_container_width=True)
            if submitted:
                if code.strip() == ACCESS_CODE:
                    st.session_state.authenticated = True
                    st.rerun()
                else:
                    st.error("Código incorrecto. Verifica e inténtalo nuevamente.")
        st.caption("Sistema privado · Veterinaria Ríos")
    st.stop()

MENU = ["🏠 Panel principal", "🐾 Pacientes", "📅 Agenda de citas", "🩺 Historias clínicas", "💉 Vacunas", "🧴 Tratamientos", "🥗 Nutrición y peso", "📦 Inventario", "💳 Finanzas", "🔔 Recordatorios", "🚨 Emergencias", "📊 Reportes", "🗂️ Administrar y eliminar", "🛡️ Copias de seguridad"]
with st.sidebar:
    st.markdown('<div style="text-align:center;padding:14px 0 20px"><div style="font-size:3.4rem">🐾</div><div style="font-family:Nunito;font-size:1.35rem;font-weight:900">VETERINARIA RÍOS</div><div style="font-size:.7rem;letter-spacing:2px;opacity:.85">GESTIÓN INTEGRAL</div><div style="font-size:1.8rem;margin-top:10px">🐕 🐈</div></div>', unsafe_allow_html=True)
    st.markdown("---")
    page = st.radio("MENÚ PRINCIPAL", MENU, label_visibility="visible")
    st.markdown("---")
    st.caption("Sesión privada activa")
    if st.button("Cerrar sesión", use_container_width=True):
        st.session_state.authenticated = False
        st.rerun()

# ---------------- DASHBOARD ----------------
if page == "🏠 Panel principal":
    hero(); st.write("")
    today = date.today().isoformat()
    counts = {t: int(query(f"SELECT COUNT(*) n FROM {t}").iloc[0]["n"]) for t in TABLES}
    today_ap = int(query("SELECT COUNT(*) n FROM appointments WHERE appointment_date=? AND status!='Cancelada'", (today,)).iloc[0]["n"])
    low = int(query("SELECT COUNT(*) n FROM inventory WHERE quantity<=min_stock").iloc[0]["n"])
    cols = st.columns(4)
    cards = [("Pacientes",counts["patients"],"Fichas registradas","🐾"),("Citas de hoy",today_ap,"Agenda diaria","🗓️"),("Historias clínicas",counts["consultations"],"Atenciones documentadas","🩺"),("Stock bajo",low,"Productos por revisar","📦")]
    for col,args in zip(cols,cards):
        with col: metric_card(*args)
    st.write("")
    a,b=st.columns([1.2,1])
    with a:
        st.markdown('<div class="panel">',unsafe_allow_html=True); st.subheader("🌸 Agenda de hoy")
        df=query("SELECT appointment_time AS Hora,patient_name AS Paciente,owner_name AS Responsable,reason AS Motivo,status AS Estado FROM appointments WHERE appointment_date=? ORDER BY appointment_time",(today,))
        st.dataframe(df,use_container_width=True,hide_index=True) if not df.empty else st.info("No hay citas registradas para hoy.")
        st.markdown('</div>',unsafe_allow_html=True)
    with b:
        st.markdown('<div class="panel">',unsafe_allow_html=True); st.subheader("✨ Próximos recordatorios")
        df=query("SELECT title AS Recordatorio,due_date AS Fecha,patient_name AS Paciente FROM reminders WHERE status='Pendiente' ORDER BY due_date LIMIT 8")
        st.dataframe(df,use_container_width=True,hide_index=True) if not df.empty else st.success("No hay recordatorios pendientes.")
        st.markdown('</div>',unsafe_allow_html=True)
    st.info("Consejo: descarga tu respaldo JSON después de cada jornada y guárdalo también en otro lugar seguro.")

# ---------------- PATIENTS ----------------
elif page == "🐾 Pacientes":
    page_header("REGISTRO Y DIRECTORIO", "Pacientes", "Fichas completas de mascotas y sus responsables.")
    t1,t2=st.tabs(["➕ Registrar paciente","📋 Directorio y fichas"])
    with t1:
        with st.form("new_patient",clear_on_submit=True):
            st.subheader("🐶 Datos del paciente")
            a,b,c=st.columns(3); name=a.text_input("Nombre del animal *"); species=b.selectbox("Especie",["Perro","Gato","Ave","Conejo","Roedor","Reptil","Otro"]); breed=c.text_input("Raza")
            d,e,f=st.columns(3); sex=d.selectbox("Sexo",["No especificado","Macho","Hembra"]); birth=e.date_input("Fecha de nacimiento",value=None); color=f.text_input("Color / señas particulares")
            g,h,i=st.columns(3); weight=g.number_input("Peso actual (kg)",min_value=0.0,step=.1); micro=h.text_input("Microchip / identificación"); sterilized=i.selectbox("Esterilizado",["No especificado","Sí","No"])
            st.subheader("👤 Responsable / propietario")
            j,k=st.columns(2); owner=j.text_input("Nombre del responsable *"); phone=k.text_input("Teléfono")
            l,m=st.columns(2); email=l.text_input("Correo electrónico"); address=m.text_input("Dirección")
            allergies=st.text_area("Alergias, enfermedades previas o alertas"); notes=st.text_area("Observaciones generales")
            ok=st.form_submit_button("💾 Guardar ficha del paciente",use_container_width=True)
            if ok:
                if not name.strip() or not owner.strip(): st.error("Completa el nombre del paciente y del responsable.")
                else:
                    insert("patients",dict(name=name.strip(),species=species,breed=breed,sex=sex,birth_date=str(birth) if birth else "",color=color,weight=weight,microchip=micro,sterilized=sterilized,allergies=allergies,notes=notes,owner_name=owner.strip(),owner_phone=phone,owner_email=email,owner_address=address,created_at=datetime.now().isoformat(timespec="seconds")))
                    st.success("Ficha registrada correctamente."); st.rerun()
    with t2:
        search=st.text_input("🔎 Buscar por mascota, responsable o teléfono")
        df=query("SELECT id AS ID,name AS Paciente,species AS Especie,breed AS Raza,sex AS Sexo,weight AS 'Peso (kg)',owner_name AS Responsable,owner_phone AS Teléfono FROM patients ORDER BY name")
        if search: df=df[df.astype(str).apply(lambda x:x.str.contains(search,case=False,na=False)).any(axis=1)]
        st.dataframe(df,use_container_width=True,hide_index=True)
        if not df.empty:
            pid=st.selectbox("Abrir ficha",df.ID.tolist(),format_func=lambda x:f"{df.loc[df.ID==x,'Paciente'].iloc[0]} · ID {x}")
            st.json(query("SELECT * FROM patients WHERE id=?",(int(pid),)).iloc[0].to_dict())
            st.warning("Eliminar una ficha también elimina las consultas, vacunas, procedimientos, citas, recordatorios, emergencias y pagos asociados por paciente.")
            confirm=st.checkbox("Confirmo que deseo eliminar esta ficha y sus registros asociados",key="delpatient")
            if st.button("🗑️ Eliminar paciente y su historial",disabled=not confirm):
                delete_patient(int(pid)); st.success("Paciente y registros asociados eliminados."); st.rerun()

# ---------------- APPOINTMENTS ----------------
elif page == "📅 Agenda de citas":
    page_header("ORGANIZACIÓN", "Agenda de citas", "Programa consultas, controles, vacunas y procedimientos.")
    with st.form("appointment",clear_on_submit=True):
        pat=patient_selector()
        a,b,c=st.columns(3); dt=a.date_input("Fecha",value=date.today()); tm=b.time_input("Hora"); status=c.selectbox("Estado",["Pendiente","Confirmada","Atendida","Cancelada"])
        reason=st.text_input("Motivo de la cita"); phone=st.text_input("Teléfono de contacto (opcional)"); notes=st.text_area("Notas")
        ok=st.form_submit_button("➕ Registrar cita",use_container_width=True)
        if ok and pat:
            pid,pname,owner=pat; ph=phone or (query("SELECT owner_phone FROM patients WHERE id=?",(pid,)).iloc[0][0] or "")
            insert("appointments",dict(patient_id=pid,patient_name=pname,owner_name=owner,phone=ph,appointment_date=str(dt),appointment_time=str(tm),reason=reason,status=status,notes=notes,created_at=datetime.now().isoformat()))
            st.success("Cita registrada."); st.rerun()
    st.subheader("Calendario de citas")
    filt=st.date_input("Consultar fecha",value=date.today(),key="filter_appointments")
    df=query("SELECT id AS ID,appointment_time AS Hora,patient_name AS Paciente,owner_name AS Responsable,phone AS Teléfono,reason AS Motivo,status AS Estado,notes AS Notas FROM appointments WHERE appointment_date=? ORDER BY appointment_time",(str(filt),))
    st.dataframe(df,use_container_width=True,hide_index=True) if not df.empty else st.info("No hay citas para esta fecha.")
    if not df.empty:
        aid=st.selectbox("Actualizar estado · ID",df.ID.tolist()); ns=st.selectbox("Nuevo estado",["Pendiente","Confirmada","Atendida","Cancelada"])
        if st.button("Actualizar estado"): execute("UPDATE appointments SET status=? WHERE id=?",(ns,int(aid))); st.success("Estado actualizado."); st.rerun()

# ---------------- CONSULTATIONS ----------------
elif page == "🩺 Historias clínicas":
    page_header("ATENCIÓN MÉDICA", "Historias clínicas", "Registra anamnesis, examen, diagnóstico, tratamiento y seguimiento.")
    with st.form("consult",clear_on_submit=True):
        pat=patient_selector()
        a,b,c=st.columns(3); dt=a.date_input("Fecha de consulta",value=date.today()); weight=b.number_input("Peso (kg)",min_value=0.0,step=.1); temp=c.number_input("Temperatura (°C)",min_value=0.0,max_value=50.0,step=.1)
        reason=st.text_input("Motivo de consulta"); anam=st.text_area("Anamnesis / antecedentes"); exam=st.text_area("Examen físico y hallazgos"); diagnosis=st.text_area("Diagnóstico o impresión clínica"); treatment=st.text_area("Tratamiento / plan terapéutico"); prescription=st.text_area("Prescripción e indicaciones")
        d,e=st.columns(2); nextv=d.date_input("Próximo control",value=date.today()+timedelta(days=14)); professional=e.text_input("Profesional responsable",value="Veterinaria Ríos"); notes=st.text_area("Observaciones adicionales")
        ok=st.form_submit_button("💾 Guardar historia clínica",use_container_width=True)
        if ok and pat:
            pid,pname,_=pat
            insert("consultations",dict(patient_id=pid,patient_name=pname,consult_date=str(dt),reason=reason,anamnesis=anam,exam=exam,diagnosis=diagnosis,treatment=treatment,prescription=prescription,weight=weight,temperature=temp,next_visit=str(nextv),professional=professional,notes=notes,created_at=datetime.now().isoformat()))
            if nextv: insert("reminders",dict(title="Control veterinario",detail=f"Seguimiento: {reason}",due_date=str(nextv),patient_name=pname,status="Pendiente"))
            st.success("Historia clínica guardada."); st.rerun()
    st.subheader("Historial registrado")
    q=st.text_input("Buscar por paciente, motivo o diagnóstico")
    df=query("SELECT id AS ID,consult_date AS Fecha,patient_name AS Paciente,reason AS Motivo,diagnosis AS Diagnóstico,weight AS 'Peso (kg)',next_visit AS 'Próximo control' FROM consultations ORDER BY consult_date DESC")
    if q: df=df[df.astype(str).apply(lambda x:x.str.contains(q,case=False,na=False)).any(axis=1)]
    st.dataframe(df,use_container_width=True,hide_index=True)
    if not df.empty:
        cid=st.selectbox("Ver detalle · ID",df.ID.tolist()); st.json(query("SELECT * FROM consultations WHERE id=?",(int(cid),)).iloc[0].to_dict())

# ---------------- VACCINES ----------------
elif page == "💉 Vacunas":
    page_header("PREVENCIÓN", "Vacunación", "Control de aplicaciones, lotes y próximas dosis.")
    with st.form("vaccine",clear_on_submit=True):
        pat=patient_selector(); a,b,c=st.columns(3); vaccine=a.text_input("Vacuna aplicada *"); applied=b.date_input("Fecha de aplicación",value=date.today()); nextd=c.date_input("Próxima dosis",value=date.today()+timedelta(days=30)); d,e=st.columns(2); batch=d.text_input("Lote"); vet=e.text_input("Profesional"); notes=st.text_area("Observaciones")
        ok=st.form_submit_button("💉 Registrar vacunación",use_container_width=True)
        if ok and pat:
            pid,pname,_=pat
            if vaccine.strip():
                insert("vaccines",dict(patient_id=pid,patient_name=pname,vaccine=vaccine,application_date=str(applied),next_date=str(nextd),batch=batch,veterinarian=vet,notes=notes)); insert("reminders",dict(title="Refuerzo de vacuna",detail=vaccine,due_date=str(nextd),patient_name=pname,status="Pendiente")); st.success("Vacunación registrada."); st.rerun()
            else: st.error("Escribe el nombre de la vacuna.")
    df=query("SELECT id AS ID,patient_name AS Paciente,vaccine AS Vacuna,application_date AS Aplicación,next_date AS 'Próxima dosis',batch AS Lote FROM vaccines ORDER BY application_date DESC"); st.dataframe(df,use_container_width=True,hide_index=True)

# ---------------- PROCEDURES ----------------
elif page == "🧴 Tratamientos":
    page_header("CUIDADO Y SEGUIMIENTO", "Tratamientos y procedimientos", "Desparasitaciones, curaciones, cirugías y otros procedimientos.")
    with st.form("procedure",clear_on_submit=True):
        pat=patient_selector(); a,b=st.columns(2); kind=a.selectbox("Tipo",["Desparasitación","Tratamiento","Cirugía","Curación","Baño medicado","Control","Otro"]); dt=b.date_input("Fecha",value=date.today()); desc=st.text_area("Descripción"); c,d=st.columns(2); med=c.text_input("Medicamento / producto"); dose=d.text_input("Dosis / indicación"); nextd=st.date_input("Próximo control",value=date.today()+timedelta(days=30)); notes=st.text_area("Observaciones")
        ok=st.form_submit_button("Guardar procedimiento",use_container_width=True)
        if ok and pat:
            pid,pname,_=pat; insert("procedures",dict(patient_id=pid,patient_name=pname,kind=kind,description=desc,procedure_date=str(dt),medication=med,dose=dose,next_date=str(nextd),notes=notes)); st.success("Procedimiento guardado."); st.rerun()
    df=query("SELECT id AS ID,patient_name AS Paciente,kind AS Tipo,procedure_date AS Fecha,description AS Descripción,medication AS Producto,dose AS Dosis,next_date AS 'Próximo control' FROM procedures ORDER BY procedure_date DESC"); st.dataframe(df,use_container_width=True,hide_index=True)

# ---------------- NUTRITION ----------------
elif page == "🥗 Nutrición y peso":
    page_header("BIENESTAR ANIMAL", "Nutrición y control de peso", "Seguimiento de peso, condición corporal, dieta y actividad.")
    with st.form("nutrition",clear_on_submit=True):
        pat=patient_selector(); a,b,c=st.columns(3); dt=a.date_input("Fecha de medición",value=date.today()); weight=b.number_input("Peso medido (kg)",min_value=.01,step=.1); bcs=c.select_slider("Condición corporal (BCS)",options=list(range(1,10)),value=5); diet=st.text_area("Alimentación actual / dieta indicada"); portions=st.text_area("Porciones y frecuencia"); activity=st.text_area("Actividad física"); goals=st.text_area("Objetivo y seguimiento")
        ok=st.form_submit_button("🥗 Guardar control nutricional",use_container_width=True)
        if ok and pat:
            pid,pname,_=pat; insert("consultations",dict(patient_id=pid,patient_name=pname,consult_date=str(dt),reason="Control nutricional",anamnesis=diet,diagnosis=f"Condición corporal: {bcs}/9",treatment=f"Porciones: {portions}. Actividad: {activity}. Objetivos: {goals}",weight=weight,notes="Control nutricional",created_at=datetime.now().isoformat())); st.success("Control nutricional guardado en la historia clínica."); st.rerun()
    opts=patient_options()
    if opts:
        choice=st.selectbox("Ver evolución de peso",list(opts.keys()),key="nutrition_history"); pid=opts[choice][0]; hist=query("SELECT consult_date AS Fecha,weight AS 'Peso (kg)',diagnosis AS 'Condición corporal' FROM consultations WHERE patient_id=? AND weight>0 ORDER BY consult_date",(pid,)); st.dataframe(hist,use_container_width=True,hide_index=True) if not hist.empty else st.info("Todavía no hay controles de peso.")
        if not hist.empty: st.line_chart(hist.set_index("Fecha")["Peso (kg)"])

# ---------------- INVENTORY ----------------
elif page == "📦 Inventario":
    page_header("GESTIÓN INTERNA", "Inventario", "Medicamentos, vacunas, alimentos, insumos y vencimientos.")
    with st.form("inventory",clear_on_submit=True):
        a,b,c=st.columns(3); item=a.text_input("Producto / insumo *"); cat=b.selectbox("Categoría",["Medicamentos","Vacunas","Alimentos","Higiene","Material médico","Accesorios","Otros"]); qty=c.number_input("Cantidad",min_value=0.0,step=1.0); d,e,f=st.columns(3); unit=d.selectbox("Unidad",["unidades","cajas","frascos","kg","g","ml","litros","paquetes"]); minstock=e.number_input("Stock mínimo",min_value=0.0,step=1.0); expiry=f.date_input("Vencimiento",value=None); g,h=st.columns(2); cost=g.number_input("Costo unitario (Bs)",min_value=0.0,step=1.0); supplier=h.text_input("Proveedor"); notes=st.text_area("Notas")
        ok=st.form_submit_button("Guardar producto",use_container_width=True)
        if ok:
            if item.strip(): insert("inventory",dict(item=item,category=cat,quantity=qty,unit=unit,min_stock=minstock,expiry=str(expiry) if expiry else "",cost=cost,supplier=supplier,notes=notes)); st.success("Producto añadido."); st.rerun()
            else: st.error("Escribe el nombre del producto.")
    df=query("SELECT id AS ID,item AS Producto,category AS Categoría,quantity AS Cantidad,unit AS Unidad,min_stock AS 'Stock mínimo',expiry AS Vencimiento,cost AS 'Costo Bs',supplier AS Proveedor FROM inventory ORDER BY item"); st.dataframe(df,use_container_width=True,hide_index=True)
    if not df.empty:
        low=df[df["Cantidad"]<=df["Stock mínimo"]]
        if not low.empty: st.warning("Productos que requieren reposición"); st.dataframe(low,use_container_width=True,hide_index=True)

# ---------------- FINANCE ----------------
elif page == "💳 Finanzas":
    page_header("ADMINISTRACIÓN", "Finanzas y pagos", "Registro de ingresos y consulta de movimientos.")
    with st.form("payment",clear_on_submit=True):
        a,b=st.columns(2); dt=a.date_input("Fecha",value=date.today()); patient=b.text_input("Paciente"); c,d=st.columns(2); owner=c.text_input("Responsable"); concept=d.text_input("Concepto"); e,f=st.columns(2); amount=e.number_input("Importe (Bs)",min_value=0.0,step=5.0); method=f.selectbox("Método",["Efectivo","QR","Transferencia","Tarjeta","Otro"]); notes=st.text_area("Observaciones")
        ok=st.form_submit_button("💳 Registrar ingreso",use_container_width=True)
        if ok: insert("payments",dict(payment_date=str(dt),patient_name=patient,owner_name=owner,concept=concept,amount=amount,method=method,notes=notes)); st.success("Movimiento registrado."); st.rerun()
    df=query("SELECT id AS ID,payment_date AS Fecha,patient_name AS Paciente,owner_name AS Responsable,concept AS Concepto,amount AS 'Importe (Bs)',method AS Método FROM payments ORDER BY payment_date DESC"); st.dataframe(df,use_container_width=True,hide_index=True); total=float(query("SELECT COALESCE(SUM(amount),0) total FROM payments").iloc[0][0]); st.metric("Ingresos registrados",f"Bs {total:,.2f}")

# ---------------- REMINDERS ----------------
elif page == "🔔 Recordatorios":
    page_header("SEGUIMIENTO", "Recordatorios", "Controles, refuerzos, tratamientos y tareas importantes.")
    with st.form("reminder",clear_on_submit=True):
        a,b=st.columns(2); title=a.text_input("Título *"); due=b.date_input("Fecha de vencimiento",value=date.today()); patient=st.text_input("Paciente relacionado (opcional)"); detail=st.text_area("Detalle"); ok=st.form_submit_button("Crear recordatorio",use_container_width=True)
        if ok and title.strip(): insert("reminders",dict(title=title,detail=detail,due_date=str(due),patient_name=patient,status="Pendiente")); st.success("Recordatorio creado."); st.rerun()
    df=query("SELECT id AS ID,title AS Recordatorio,detail AS Detalle,due_date AS Fecha,patient_name AS Paciente,status AS Estado FROM reminders ORDER BY due_date"); st.dataframe(df,use_container_width=True,hide_index=True)
    pending=df[df.Estado=="Pendiente"] if not df.empty else df
    if not pending.empty:
        rid=st.selectbox("Marcar como completado · ID",pending.ID.tolist())
        if st.button("✓ Completar recordatorio"): execute("UPDATE reminders SET status='Completado' WHERE id=?",(int(rid),)); st.success("Recordatorio completado."); st.rerun()

# ---------------- EMERGENCIES ----------------
elif page == "🚨 Emergencias":
    page_header("ATENCIÓN PRIORITARIA", "Emergencias", "Registro rápido y seguimiento de casos urgentes.")
    st.error("Si el animal presenta dificultad respiratoria, convulsiones, hemorragia intensa, pérdida de conciencia o intoxicación, prioriza la atención veterinaria inmediata.")
    with st.form("emergency",clear_on_submit=True):
        a,b=st.columns(2); patient=a.text_input("Nombre del paciente *"); owner=b.text_input("Responsable"); c,d=st.columns(2); phone=c.text_input("Teléfono"); urgency=d.selectbox("Nivel de urgencia",["🔴 Crítica - inmediata","🟠 Alta - urgente","🟡 Moderada - prioritaria"]); reason=st.text_area("Motivo y síntomas observados *"); actions=st.text_area("Acciones realizadas / indicaciones"); ok=st.form_submit_button("🚨 Guardar emergencia",use_container_width=True)
        if ok:
            if patient.strip() and reason.strip(): insert("emergencies",dict(emergency_date=datetime.now().isoformat(timespec="minutes"),patient_name=patient,owner_name=owner,phone=phone,urgency=urgency,reason=reason,actions=actions,status="Abierta",created_at=datetime.now().isoformat())); st.success("Emergencia registrada."); st.rerun()
            else: st.error("Completa el nombre del paciente y el motivo.")
    df=query("SELECT id AS ID,emergency_date AS Fecha,patient_name AS Paciente,owner_name AS Responsable,phone AS Teléfono,urgency AS Urgencia,reason AS Motivo,actions AS Acciones,status AS Estado FROM emergencies ORDER BY id DESC"); st.dataframe(df,use_container_width=True,hide_index=True)
    if not df.empty:
        open_df=df[df.Estado=="Abierta"]
        if not open_df.empty:
            eid=st.selectbox("Selecciona emergencia abierta",open_df.ID.tolist())
            if st.button("Marcar como atendida"): execute("UPDATE emergencies SET status='Atendida' WHERE id=?",(int(eid),)); st.success("Caso actualizado."); st.rerun()

# ---------------- REPORTS ----------------
elif page == "📊 Reportes":
    page_header("INFORMACIÓN Y CONTROL", "Reportes", "Consulta y descarga reportes individuales en CSV.")
    labels={"Pacientes":"patients","Citas":"appointments","Historias clínicas":"consultations","Vacunas":"vaccines","Tratamientos":"procedures","Inventario":"inventory","Ingresos":"payments","Recordatorios":"reminders","Emergencias":"emergencies"}
    label=st.selectbox("Selecciona un registro",list(labels)); table=labels[label]; df=query(f"SELECT * FROM {table} ORDER BY id DESC"); st.caption(f"{len(df)} registros"); st.dataframe(df,use_container_width=True,hide_index=True)
    if not df.empty: st.download_button("⬇️ Descargar reporte CSV",df.to_csv(index=False).encode("utf-8-sig"),file_name=f"veterinaria_rios_{table}.csv",mime="text/csv")

# ---------------- DELETE MANAGEMENT ----------------
elif page == "🗂️ Administrar y eliminar":
    page_header("CONTROL DE REGISTROS", "Administrar y eliminar", "Corrige registros equivocados. Las eliminaciones son permanentes: revisa el ID antes de confirmar.")
    st.warning("La eliminación no se puede deshacer. Descarga primero un respaldo JSON si existe alguna posibilidad de necesitar el registro.")
    labels={"Pacientes":"patients","Citas":"appointments","Historias clínicas":"consultations","Vacunas":"vaccines","Tratamientos":"procedures","Inventario":"inventory","Pagos":"payments","Recordatorios":"reminders","Emergencias":"emergencies"}
    label=st.selectbox("¿Qué tipo de registro deseas administrar?",list(labels)); table=labels[label]; df=query(f"SELECT * FROM {table} ORDER BY id DESC")
    if df.empty: st.info("No hay registros en esta sección.")
    else:
        st.dataframe(df,use_container_width=True,hide_index=True)
        def record_label(x):
            row = df.loc[df.id == x].iloc[0]
            title = next((str(row[k]) for k in ["name", "patient_name", "item", "title", "concept", "vaccine"] if k in row and pd.notna(row[k]) and str(row[k]).strip()), "Registro")
            return f"ID {x} · {title}"
        rid=st.selectbox("Selecciona el ID que deseas eliminar",df.id.tolist(),format_func=record_label)
        st.json(query(f"SELECT * FROM {table} WHERE id=?",(int(rid),)).iloc[0].to_dict())
        confirm=st.checkbox("Confirmo que seleccioné el registro correcto y deseo eliminarlo",key="confirm_single_delete")
        if st.button("🗑️ ELIMINAR REGISTRO SELECCIONADO",disabled=not confirm):
            if table=="patients": delete_patient(int(rid))
            else: execute(f"DELETE FROM {table} WHERE id=?",(int(rid),))
            st.success("Registro eliminado."); st.rerun()
    st.divider(); st.subheader("🧹 Eliminar todos los datos")
    st.error("Esta acción elimina TODOS los pacientes, historias, citas, vacunas, tratamientos, inventario, pagos, recordatorios y emergencias. No se puede deshacer.")
    typed=st.text_input('Para habilitar esta acción escribe exactamente: ELIMINAR TODO')
    if st.button("Eliminar absolutamente todos los registros",type="primary",disabled=typed!="ELIMINAR TODO"):
        with connect() as con:
            for table in reversed(list(TABLES)): con.execute(f"DELETE FROM {table}")
            con.commit()
        st.success("Todos los registros fueron eliminados."); st.rerun()

# ---------------- JSON BACKUPS ----------------
elif page == "🛡️ Copias de seguridad":
    page_header("PROTECCIÓN DE INFORMACIÓN", "Copias de seguridad", "Descarga un archivo JSON y úsalo para restaurar todo tu progreso cuando vuelvas a entrar.")
    counts={t:int(query(f"SELECT COUNT(*) n FROM {t}").iloc[0]["n"]) for t in TABLES}; total=sum(counts.values())
    st.markdown('<div class="panel">',unsafe_allow_html=True)
    st.subheader("📥 1. Descargar respaldo completo JSON")
    st.write("El respaldo reúne las nueve secciones de datos, conserva los identificadores y guarda la fecha de creación. No es Excel ni CSV: es un archivo .json que puedes guardar en tu computadora, memoria USB o nube personal.")
    c1,c2,c3=st.columns(3); c1.metric("Registros totales",total); c2.metric("Pacientes",counts["patients"]); c3.metric("Historias clínicas",counts["consultations"])
    st.download_button("⬇️ DESCARGAR RESPALDO COMPLETO .JSON",data=make_backup(),file_name=f"respaldo_veterinaria_rios_{date.today().isoformat()}.json",mime="application/json",use_container_width=True)
    st.caption("Recomendación: descarga un respaldo después de cada jornada y cada vez que realices cambios importantes.")
    st.markdown('</div>',unsafe_allow_html=True)
    st.write("")
    st.markdown('<div class="panel">',unsafe_allow_html=True)
    st.subheader("📤 2. Importar archivo JSON y restaurar")
    st.write("Selecciona un respaldo .json que hayas descargado anteriormente. La restauración reemplazará los datos actuales por el contenido del archivo seleccionado, incluidos los IDs originales.")
    uploaded=st.file_uploader("Selecciona tu respaldo JSON",type=["json"],accept_multiple_files=False)
    if uploaded is not None:
        try:
            preview, backup_date=validate_backup(uploaded.getvalue())
            preview_total=sum(len(v) for v in preview.values())
            st.success(f"Archivo válido · Creado: {backup_date} · {preview_total} registros encontrados.")
            with st.expander("Ver contenido del respaldo"):
                st.json({k:len(v) for k,v in preview.items()})
            st.warning("ATENCIÓN: al restaurar, se sustituirán todos los datos que estén actualmente en esta aplicación. Descarga primero un respaldo del estado actual si deseas conservarlo.")
            phrase=st.text_input('Para confirmar la restauración escribe exactamente: RESTAURAR RESPALDO',key="restore_phrase")
            if st.button("♻️ RESTAURAR TODO DESDE ESTE JSON",type="primary",disabled=phrase!="RESTAURAR RESPALDO"):
                restore_replace(preview); st.success("Restauración completada. Todos los registros del respaldo fueron recuperados."); st.rerun()
        except Exception as e:
            st.error(str(e))
    st.markdown('</div>',unsafe_allow_html=True)
    st.write("")
    st.info("IMPORTANTE SOBRE EL ALMACENAMIENTO: este archivo JSON queda en tu dispositivo cuando lo descargas. La aplicación publicada puede borrar su almacenamiento local al reiniciarse o redesplegarse. Para recuperar el progreso, vuelve a importar tu último JSON. Si no descargaste una copia antes de que se borren los datos, no habrá un archivo desde el cual recuperarlos.")
    st.caption("Privacidad: el JSON puede contener datos personales y clínicos. Guárdalo en un lugar privado y no lo compartas públicamente.")

st.markdown("<br><hr><div style='text-align:center;color:#9299aa;font-size:.82rem'>🐾 VETERINARIA RÍOS · Gestión integral · Cuidado responsable y bienestar animal</div>",unsafe_allow_html=True)
