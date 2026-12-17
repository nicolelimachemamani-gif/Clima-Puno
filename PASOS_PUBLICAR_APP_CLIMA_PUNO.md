# Publicar la app "Clima Puno" (web en Streamlit + APK)

Instrucciones para el asistente que trabaje en esta computadora. Sigue los pasos en orden, confirma cada uno antes de pasar al siguiente y pide al usuario lo que solo él puede hacer (iniciar sesión, aprobar permisos, elegir opciones en el navegador).

## Contexto

- Proyecto final del curso Visualización de Datos (UNA Puno). Integrantes: Limache Mamani, Garen Nicole; Mendoza Pari, Kenyo; Vilchez Copa, Fiorela Maryori.
- La app es un dashboard en **Streamlit** con datos del clima de las 13 provincias de Puno (1990-2025), pronóstico de temperatura 2026 y un modelo de predicción de heladas (scikit-learn).
- La carpeta de la app se llama **`app_clima_puno`** y está en la computadora del usuario (probablemente en `Descargas`). Si no la encuentras, pregúntale dónde está.

## Estructura esperada de la carpeta

```
app_clima_puno/
├── .streamlit/config.toml
├── datos/                      9 archivos .csv
│   ├── importancia_variables.csv
│   ├── metricas_modelos.csv
│   ├── prediccion_manana.csv
│   ├── probabilidad_helada_mes.csv
│   ├── pronostico_temperatura.csv
│   ├── provincias.csv
│   ├── resumen_anual.csv
│   ├── resumen_mensual.csv
│   └── tendencias.csv
├── modelo/
│   ├── modelo_heladas.pkl
│   └── info_modelo_heladas.json
├── app.py
├── README.md
└── requirements.txt            incluye scikit-learn==<versión exacta usada en Colab>
```

No modifiques `app.py`, los CSV ni el modelo, salvo lo indicado en el paso 6.

---

## Paso 1. Verificar la carpeta

1. Confirma que existen todos los archivos de la estructura anterior.
2. Si en `datos/` o `modelo/` hay archivos `LEEME.txt`, bórralos.
3. Confirma que `modelo/modelo_heladas.pkl` pesa menos de 100 MB (límite de GitHub).
4. Abre `requirements.txt` y confirma que contiene una línea `scikit-learn==X.Y.Z` (versión exacta). Si solo dice `scikit-learn`, avisa al usuario: debe copiar la versión que imprimió la última celda del Colab.

## Paso 2. Probar la app en la computadora (recomendado)

```bash
cd <ruta>/app_clima_puno
python -m venv .venv
# Windows:
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

- Se abre `http://localhost:8501`. Revisa con el usuario las 5 pestañas: Panorama, Mi provincia, Predicciones (incluido el simulador), Power BI y Proyecto.
- Si `pip` no encuentra la versión exacta de scikit-learn, revisa la versión de Python instalada: debe ser compatible con esa versión de scikit-learn (la de Colab suele ser Python 3.12).
- Cierra el servidor con Ctrl + C cuando termine la prueba.

## Paso 3. Crear `.gitignore`

Crea en `app_clima_puno/` un archivo `.gitignore` con este contenido:

```
.venv/
__pycache__/
*.pyc
.DS_Store
```

## Paso 4. Subir a GitHub

1. Verifica que Git esté instalado (`git --version`). Si no, instálalo desde https://git-scm.com.
2. Pide al usuario su nombre de usuario de GitHub y que inicie sesión cuando se le solicite.
3. Inicializa y sube el repositorio:

```bash
cd <ruta>/app_clima_puno
git init
git add .
git commit -m "App web Clima Puno: dashboard y predicción de heladas"
git branch -M main
```

4. Crea el repositorio **público** llamado `clima-puno`:
   - Si GitHub CLI está instalado y autenticado: `gh repo create clima-puno --public --source . --push`
   - Si no: pide al usuario que lo cree en https://github.com/new (nombre `clima-puno`, **Public**, sin README ni .gitignore ni licencia) y luego ejecuta:

```bash
git remote add origin https://github.com/<USUARIO>/clima-puno.git
git push -u origin main
```

5. Confirma en `https://github.com/<USUARIO>/clima-puno` que se ven `app.py`, `requirements.txt`, `.streamlit/`, `datos/` y `modelo/`.

## Paso 5. Publicar en Streamlit Community Cloud

Este paso lo hace el usuario en el navegador. Guíalo:

1. Entrar a https://share.streamlit.io e iniciar sesión con **GitHub** (aceptar los permisos).
2. **Create app** → **Deploy a public app from GitHub**.
3. Repository: `<USUARIO>/clima-puno` · Branch: `main` · Main file path: `app.py`.
4. App URL: elegir un nombre corto, por ejemplo `clima-puno` (queda `https://clima-puno.streamlit.app`).
5. **Advanced settings → Python version:** la misma versión que usó Colab (por ejemplo 3.12).
6. **Deploy**. La primera vez tarda entre 2 y 5 minutos.

Si aparece un error:
- `ModuleNotFoundError` o error al instalar scikit-learn: la versión de Python elegida no es compatible con la versión fijada en `requirements.txt`. Cambiar la versión de Python en **Settings** de la app y reiniciar.
- Error al cargar `modelo_heladas.pkl`: la versión de scikit-learn instalada no coincide con la de Colab. Revisar `requirements.txt`.
- Error de archivo no encontrado en `datos/`: falta algún CSV en el repositorio.

Al terminar, anota la URL pública de la app.

## Paso 6. Agregar el dashboard de Power BI (cuando esté publicado)

1. El dashboard se publica desde Power BI Service: **Archivo → Insertar informe → Publicar en la web (público)**. Se obtiene un enlace que empieza con `https://app.powerbi.com/view?r=`.
2. En `app.py`, reemplaza la línea:

```python
POWERBI_URL = ""
```

por:

```python
POWERBI_URL = "https://app.powerbi.com/view?r=..."
```

3. Sube el cambio:

```bash
git add app.py
git commit -m "Agregar enlace del dashboard de Power BI"
git push
```

Streamlit Cloud actualiza la app automáticamente en uno o dos minutos. Como la APK abre la web, también se actualiza sin reinstalarla.

Nota: si la cuenta de la universidad no permite "Publicar en la web", la pestaña Power BI mostrará un mensaje informativo y el dashboard se presentará desde Power BI Desktop.

## Paso 7. Crear la APK (Android)

La APK es un envoltorio (WebView) que abre la URL pública de la app. Requiere que el paso 5 esté terminado.

### Opción A: Android Studio (recomendada si está instalado)

1. Nuevo proyecto **Empty Views Activity**, lenguaje Kotlin, nombre **Clima Puno**, paquete `pe.edu.unap.climapuno`, SDK mínimo 24.
2. En `AndroidManifest.xml` agrega el permiso:

```xml
<uses-permission android:name="android.permission.INTERNET" />
```

3. En `activity_main.xml`, un `WebView` a pantalla completa con id `webview`.
4. En `MainActivity.kt`:

```kotlin
package pe.edu.unap.climapuno

import android.os.Bundle
import android.webkit.WebView
import android.webkit.WebViewClient
import androidx.activity.OnBackPressedCallback
import androidx.appcompat.app.AppCompatActivity

class MainActivity : AppCompatActivity() {
    private lateinit var web: WebView
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)
        web = findViewById(R.id.webview)
        web.settings.javaScriptEnabled = true
        web.settings.domStorageEnabled = true
        web.webViewClient = WebViewClient()
        web.loadUrl("https://clima-puno.streamlit.app/?embed=true")
        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() {
                if (web.canGoBack()) web.goBack() else finish()
            }
        })
    }
}
```

   Cambia la URL por la URL real del paso 5 (mantén `?embed=true`, que oculta los menús de Streamlit).
5. Ícono: **res → New → Image Asset**, con un copo de nieve o el escudo del proyecto.
6. **Build → Build App Bundle(s) / APK(s) → Build APK(s)**. El archivo queda en `app/build/outputs/apk/debug/app-debug.apk`.
7. Renómbralo como `Clima_Puno.apk` y pruébalo en un celular Android (activar "Instalar apps de fuentes desconocidas").

### Opción B: sin Android Studio

Usar un servicio gratuito que convierta una URL en APK (por ejemplo, WebIntoApp o similares): ingresar la URL pública de la app, el nombre **Clima Puno** y un ícono, y descargar la APK generada. Probarla en un celular antes de entregarla.

Nota: Streamlit Community Cloud "duerme" las apps sin visitas durante varios días. Antes de exponer, abrir la URL una vez en el navegador y pulsar "Yes, get this app back up" si aparece.

## Paso 8. Entregables

Guardar en Google Drive, dentro de `Proyecto_Clima_Puno/08_App_Web/`:

- Un archivo de texto `enlaces.txt` con la URL de la app web, la URL del repositorio de GitHub y la URL de Power BI.
- `Clima_Puno.apk`.
- Una copia comprimida de la carpeta `app_clima_puno` (sin `.venv`).
