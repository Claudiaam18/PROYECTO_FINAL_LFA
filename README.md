# 🧠 Chomsky Classifier AI

Aplicación interactiva en **Python + Streamlit** para clasificar **gramáticas y autómatas** según la **Jerarquía de Chomsky**.  
Incluye:
- Clasificación automática de gramáticas y autómatas
- Visualización con **Graphviz**
- Modo tutor (quiz interactivo)
- Generación de reportes PDF

---

## 🚀 Instalación

### 1. Clonar el repositorio
```bash
git clone https://github.com/usuario/Proyecto_Final_LFA.git
cd Proyecto_Final_LFA
2. Crear entorno virtual (recomendado)
bash
python -m venv venv
Activar entorno:

Windows (PowerShell):

bash
venv\Scripts\activate
Linux/Mac:

bash
source venv/bin/activate
3. Instalar dependencias
bash
pip install -r requirements.txt
📌 Si no tienes requirements.txt, instala manualmente:

bash
pip install streamlit graphviz fpdf reportlab
⚙️ Dependencias del sistema
Además de las librerías de Python, necesitas instalar Graphviz en tu sistema:

Windows: Descarga desde Graphviz Download Instala y agrega la carpeta bin/ al PATH (ejemplo: C:\Program Files\Graphviz\bin).

Linux (Debian/Ubuntu):

bash
sudo apt-get install graphviz
MacOS (Homebrew):

bash
brew install graphviz
▶️ Ejecución
Una vez instalado todo, ejecuta:

bash
streamlit run main.py
Esto abrirá la aplicación en tu navegador en:

Código
http://localhost:8501
📘 Módulos principales
Grammar.py → Representa gramáticas formales

GrammarParser.py → Convierte texto en objetos Grammar

Classifier.py → Clasifica gramáticas según Chomsky

Automaton.py → Representa y clasifica autómatas

Visualizer.py → Genera diagramas con Graphviz

ExampleGenerator.py → Genera ejemplos de gramáticas

Tutor.py → Modo quiz interactivo

ReportGenerator.py → Crea reportes PDF

main.py → Interfaz principal en Streamlit

🎓 Modos disponibles
Clasificar Gramática Ingresa reglas y obtén clasificación + diagrama.

Clasificar Autómata Define un autómata y obtén su tipo + visualización.

Modo Tutor (Quiz) Practica con ejercicios aleatorios y recibe retroalimentación.

Generar Reporte Exporta resultados y diagramas a PDF.

📦 requirements.txt sugerido
txt
streamlit==1.51.0
graphviz
fpdf
reportlab
numpy<3
pandas<3
altair<6
click<9
gitpython<4
packaging<26
pydeck<1
tenacity<10
toml<2
tornado<7
typing-extensions<5
watchdog<7
🛠️ Notas
Asegúrate de que Graphviz esté instalado y en el PATH, de lo contrario los diagramas no se generarán.

El proyecto está diseñado para Python 3.10+.

Puedes personalizar los ejemplos en ExampleGenerator.py para tus clases.