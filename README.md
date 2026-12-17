# Clima Puno · Dashboard y predicción de heladas

Aplicación web del Proyecto Final de Visualización de Datos (UNA Puno).
Muestra el clima de las 13 provincias de Puno (1990-2025), el pronóstico de temperatura de 2026,
el riesgo de heladas y el dashboard de Power BI.

## Estructura

```
app.py                  aplicación (Streamlit)
requirements.txt        librerías (la celda de Colab lo reemplaza con la versión exacta de scikit-learn)
.streamlit/config.toml  colores de la app
datos/                  9 CSV generados por el cuaderno de Colab
modelo/                 modelo_heladas.pkl e info_modelo_heladas.json
```

## Probar en la computadora (opcional)

```
pip install -r requirements.txt
streamlit run app.py
```

## Publicar en internet

1. Crear un repositorio público en GitHub y subir todo el contenido de esta carpeta.
2. Entrar a https://share.streamlit.io con la cuenta de GitHub → Create app → elegir el repositorio,
   la rama `main` y el archivo `app.py`. En "Advanced settings" elegir la misma versión de Python que usó Colab.
3. Para mostrar Power BI: copiar el enlace de "Publicar en la web" en la variable `POWERBI_URL` de `app.py`.
