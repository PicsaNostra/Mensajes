import pandas as pd
import requests
import os
import time

# --- CONFIGURACIÓN ---
# Las claves se leen de los "Secretos" de GitHub para seguridad
API_KEY = os.getenv("CALLMEBOT_KEY")   # Tu API Key
GROUP_ID = os.getenv("WHATSAPP_GROUP") # El ID del grupo

def enviar_whatsapp_grupo(mensaje):
    # Codificar el mensaje para URL (espacios a %20, etc)
    mensaje_codificado = requests.utils.quote(mensaje)
    url = f"https://api.callmebot.com/whatsapp.php?source=php&apikey={API_KEY}&text={mensaje_codificado}&groupid={GROUP_ID}"
    
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            print("✅ Mensaje enviado al grupo.")
        else:
            print(f"❌ Error enviando: {response.text}")
    except Exception as e:
        print(f"❌ Error de conexión: {e}")

def procesar_hoja(nombre_hoja, df_raw):
    # 1. Leer el nombre de la persona en A1 (Fila 0, Columna 0)
    nombre_responsable = df_raw.iloc[0, 0] 
    
    # 2. Re-leer la hoja pero ahora usando la fila 2 como encabezados (header=1 porque es índice 0)
    #    Esto ignora la fila A1 temporalmente para estructurar la tabla
    df = pd.read_excel('compromisos.xlsx', sheet_name=nombre_hoja, header=1)
    
    # 3. Filtrar: Que "FIN" esté vacío (NaN o NaT)
    #    Si tiene fecha en FIN, se ignora.
    pendientes = df[df['FIN'].isna() | (df['FIN'] == '')]
    
    mensajes_a_enviar = []
    
    for index, fila in pendientes.iterrows():
        # Extraemos datos
        equipo = fila['EQUIPO']
        actividad = fila['ACTIVIDAD A RECORDAR']
        inicio = fila['FECHA DE INICIO']
        obs = fila['OBSERVACIONES']
        
        # Formatear fecha si es necesario
        fecha_str = str(inicio).split(' ')[0] # Quitar la hora si aparece
        
        # Construir el mensaje
        msg = (f"🔔 *RECORDATORIO*\n"
               f"👤 *Responsable:* {nombre_responsable}\n"
               f"🏢 *Equipo:* {equipo}\n"
               f"📝 *Actividad:* {actividad}\n"
               f"📅 *Inicio:* {fecha_str}\n"
               f"👀 *Obs:* {obs if pd.notna(obs) else 'Ninguna'}")
        
        mensajes_a_enviar.append(msg)
        
    return mensajes_a_enviar

# --- EJECUCIÓN PRINCIPAL ---
try:
    # Leer todas las hojas del Excel (sheet_name=None devuelve un diccionario de hojas)
    todas_las_hojas = pd.read_excel('compromisos.xlsx', sheet_name=None, header=None)
    
    for nombre_hoja, df_datos in todas_las_hojas.items():
        print(f"📂 Procesando hoja: {nombre_hoja}")
        mensajes = procesar_hoja(nombre_hoja, df_datos)
        
        for mensaje in mensajes:
            enviar_whatsapp_grupo(mensaje)
            time.sleep(2) # Pausa de 2 seg para no saturar al bot

except FileNotFoundError:
    print("❌ No se encuentra el archivo 'compromisos.xlsx'")
