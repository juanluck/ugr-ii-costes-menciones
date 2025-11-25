# Estimador interactivo de costes del nuevo plan (UAG)

Esta herramienta estima la **Carga Docente en Unidades Asignatura–Grupo (UAG)** del plan nuevo del Grado de Ingeniería Informática (UGR), comparándola con el plan actual (248 UAG).  
Incluye:
- Vista del plan para el alumno.
- Comparativa global de costes.
- Desglose apilado por tipos de asignatura.
- Ratios y esperanza de alumnos.
- Proyección lineal del coste al pasar de 5 a 8 menciones.

## Requisitos
- Python 3.9+ recomendado
- `pip` o `conda`

## Instalación

Clona el repositorio:

```bash
git clone https://github.com/juanluck/ugr-ii-costes-menciones.git
cd ugr-ii-costes-menciones
```

Crea un entorno virtual (opcional pero recomendado):

```bash
python -m venv .venv
source .venv/bin/activate   # Linux/Mac
.venv\Scripts\activate      # Windows
```

Instala dependencias:

```bash
pip install -r requirements.txt
```

## Ejecución

Lanza la app con Streamlit:

```bash
streamlit run app/app.py
```

Se abrirá en tu navegador en una URL tipo:

```
http://localhost:8501
```

## Uso rápido
En la barra lateral puedes:
1. Ajustar la **oferta global de optativas (O)**.
2. Definir los 5 huecos de **3º-2º semestre** (tipo de asignatura).
3. Definir los 2 huecos variables de **4º-1º semestre**.

La app recalcula automáticamente costes, ratios y gráficas.

## Autores / Comisión
Herramienta desarrollada para apoyar la estimación de carga docente en la renovación del plan del Grado de Ingeniería Informática (UGR).
