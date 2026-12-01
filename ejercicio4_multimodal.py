"""
Ejercicio 4: Multimodal Avanzado
Análisis de imágenes con múltiples tipos de salida y contexto enriquecido.
Encadenamiento de APIs con Gemini (Visión) + Groq (Texto especializado).
"""

import os
import streamlit as st
from dotenv import load_dotenv
import google.generativeai as genai
from groq import Groq
from PIL import Image

# Cargar las API keys desde el archivo .env
load_dotenv()

# Configurar la página de Streamlit
st.set_page_config(
    page_title="Multimodal Avanzado",
    page_icon="🎨",
    layout="wide"
)

# ==========================================
# CONFIGURACIÓN DE TIPOS DE ANÁLISIS
# ==========================================
# Diccionario con los 5 análisis predeterminados + el personalizado
analysis_types = {
    "📝 Descripción Detallada": {
        "description": "Análisis objetivo y exhaustivo de todos los elementos visibles",
        "system_prompt": "Eres un experto en análisis visual y descripción detallada. Tu tarea es describir imágenes de forma objetiva, detallada y organizada.",
        "user_instruction": (
            "Basándote en la descripción de la imagen, genera una descripción detallada y profesional. "
            "Organiza tu respuesta en secciones: elementos principales, composición, colores dominantes, "
            "atmósfera y detalles técnicos. Usa un lenguaje claro y descriptivo."
        )
    },
    "📖 Contar una Historia": {
        "description": "Narrativa creativa basada en lo que muestra la imagen",
        "system_prompt": "Eres un escritor de cuentos cortos con gran imaginación. Creas historias envolventes basadas en elementos visuales.",
        "user_instruction": (
            "Basándote en la descripción de la imagen, crea una historia corta original de 3 a 5 párrafos. "
            "La historia debe estar inspirada en los elementos, atmósfera y emociones de la imagen. "
            "Incluye personajes, un inicio, desarrollo y un final evocador. Escribe en tercera persona."
        )
    },
    "🎭 Poema Creativo": {
        "description": "Poema original inspirado en las emociones de la imagen",
        "system_prompt": "Eres un poeta galardonado con sensibilidad artística. Creas poemas originales y evocadores.",
        "user_instruction": (
            "Basándote en la descripción de la imagen, crea un poema original de 4 a 6 estrofas. "
            "El poema debe capturar la esencia, los colores, texturas y emociones descritas. "
            "Usa metáforas, imágenes sensoriales y un ritmo poético cuidado."
        )
    },
    "💻 Análisis Técnico (Programación)": {
        "description": "Análisis enfocado en código, diagramas, arquitectura o contenido técnico",
        "system_prompt": "Eres un ingeniero de software senior con experiencia en revisión de código y arquitectura de sistemas.",
        "user_instruction": (
            "Analiza la descripción de la imagen como si fuera contenido técnico (código, diagrama, arquitectura, etc.). "
            "Proporciona:\n"
            "1. **Identificación**: Qué tipo de contenido técnico parece ser\n"
            "2. **Análisis**: Observaciones sobre estructura, patrones, buenas prácticas detectadas\n"
            "3. **Posibles mejoras**: Sugerencias técnicas si aplica\n"
            "4. **Resumen**: Conclusión breve\n\n"
            "Si la imagen no contiene elementos técnicos evidentes, indica qué aspectos podrías interpretar desde una perspectiva técnica."
        )
    },
    "🎉 Ocio y Entretenimiento": {
        "description": "Contenido divertido: chistes, curiosidades, memes o datos interesantes",
        "system_prompt": "Eres un creador de contenido entretenido, con humor inteligente y conocimiento de cultura popular.",
        "user_instruction": (
            "Basándote en la descripción de la imagen, genera contenido entretenido que incluya:\n"
            "1. 🤣 Un chiste o broma relacionada con la imagen\n"
            "2. 💭 Una curiosidad o dato interesante\n"
            "3. 🎬 Una referencia a películas, series o cultura pop si es posible\n"
            "4. ✨ Un título divertido tipo 'meme' para la imagen\n\n"
            "Mantén un tono ligero, divertido y apropiado para todo público."
        )
    }
}

# Título de la app
st.title("🎨 Multimodal Avanzado")
st.markdown(
    "Sube una imagen, personaliza el tipo de análisis y obtén resultados creativos "
    "generados por **Gemini** (visión) y **Groq** (texto especializado)."
)

# ==========================================
# FUNCIONES DE LÓGICA
# ==========================================

def analyze_image_with_gemini(image_file, extra_context=None):
    """
    Envía la imagen a Google Gemini y pide una descripción base.
    Si hay contexto extra (nombres, ubicación), se incluye para enriquecer el análisis.
    """
    try:
        genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
        model = genai.GenerativeModel("gemini-3.5-flash")

        # Prompt base
        prompt = (
            "Describe esta imagen en detalle. Menciona los elementos principales, "
            "colores, atmósfera, texturas, composición y las emociones que transmite. "
            "Sé muy descriptivo y objetivo."
        )

        # Si el usuario proporcionó contexto extra, lo agregamos al prompt
        if extra_context and extra_context.strip():
            prompt += (
                f"\n\nINFORMACIÓN ADICIONAL PROPORCIONADA POR EL USUARIO:\n"
                f"{extra_context}\n\n"
                f"Ten en cuenta esta información al hacer tu descripción. "
                f"Incorpora los nombres, contexto y detalles mencionados."
            )

        response = model.generate_content([prompt, image_file])
        return response.text

    except Exception as e:
        st.error(f"❌ Error con Gemini (Visión): {e}")
        return None


def generate_content_with_groq(description, analysis_type, extra_context=None):
    """
    Envía la descripción + tipo de análisis a Groq para generar el contenido final.
    """
    try:
        client = Groq(api_key=os.getenv("GROQ_API_KEY"))

        # Obtener la configuración del tipo de análisis seleccionado
        config = analysis_types[analysis_type]
        system_prompt = config["system_prompt"]
        user_instruction = config["user_instruction"]

        # Construir el mensaje del usuario
        user_message = (
            f"{user_instruction}\n\n"
            f"DESCRIPCIÓN DETALLADA DE LA IMAGEN:\n{description}"
        )

        # Agregar contexto extra si existe
        if extra_context and extra_context.strip():
            user_message += (
                f"\n\nCONTEXTO ADICIONAL DEL USUARIO:\n{extra_context}\n"
                f"Por favor, incorpora este contexto en tu respuesta de forma natural."
            )

        response = client.chat.completions.create(
            model="qwen/qwen3.8-27b",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ],
            max_tokens=800,
            temperature=0.8
        )

        return response.choices[0].message.content

    except Exception as e:
        st.error(f"❌ Error con Groq (Generación): {e}")
        return None


# ==========================================
# INTERFAZ DE USUARIO
# ==========================================

st.markdown("### 📷 Paso 1: Sube una imagen")
uploaded_file = st.file_uploader(
    "Elige una imagen (JPG, PNG)",
    type=["jpg", "jpeg", "png"],
    help="Sube cualquier imagen que quieras analizar"
)

if uploaded_file is not None:
    # Mostrar la imagen subida
    image = Image.open(uploaded_file)
    st.image(
        image,
        caption="Imagen subida para análisis",
        use_container_width=True
    )

    st.markdown("---")
    st.markdown("### 🎯 Paso 2: Selecciona el tipo de análisis")

    # Lista desplegable con las 5 opciones + "Otro"
    analysis_options = list(analysis_types.keys()) + ["✨ Otro (Personalizado)"]
    
    selected_analysis = st.selectbox(
        "¿Qué tipo de contenido quieres generar a partir de la imagen?",
        analysis_options,
        help="Cada opción usa un System Prompt diferente para obtener resultados especializados"
    )

    # Mostrar descripción de la opción seleccionada
    if selected_analysis != "✨ Otro (Personalizado)":
        st.info(f"📌 {analysis_types[selected_analysis]['description']}")
    else:
        st.info("📌 Escribe tu propio tipo de análisis personalizado")

    # Campo personalizado si se seleccionó "Otro"
    custom_analysis = None
    custom_instruction = None
    
    if selected_analysis == "✨ Otro (Personalizado)":
        custom_instruction = st.text_area(
            "Describe qué tipo de análisis o contenido deseas:",
            height=100,
            placeholder="Ej: Analiza esta imagen como un crítico de arte y escribe una reseña profesional, o: Genera 5 ideas de posts para Instagram basadas en esta imagen...",
            help="Sé específico sobre el estilo, tono y formato que deseas en la respuesta"
        )
        
        if not custom_instruction or not custom_instruction.strip():
            st.warning("⚠️ Por favor describe el tipo de análisis que deseas realizar")

    st.markdown("---")
    st.markdown("### 📋 Paso 3: Contexto adicional (opcional)")

    # Checkbox para activar el contexto adicional
    use_extra_context = st.checkbox(
        "Añadir información extra para enriquecer el análisis",
        help="Activa esta opción para proporcionar nombres, contexto o detalles específicos sobre la imagen"
    )

    extra_context = None
    if use_extra_context:
        extra_context = st.text_area(
            "Información adicional sobre la imagen:",
            height=100,
            placeholder=(
                "Ejemplos de información útil:\n"
                "- Nombres de las personas que aparecen: 'Juan, María y Pedro'\n"
                "- Ubicación: 'Playa de Cancún, México'\n"
                "- Fecha o época: 'Navidad 2023'\n"
                "- Contexto: 'Reunión familiar de cumpleaños'\n"
                "- Detalles importantes: 'El perro se llama Max, tiene 3 años'"
            ),
            help="Esta información se usará para enriquecer tanto la descripción de Gemini como el contenido final de Groq"
        )

    st.markdown("---")

    # ==========================================
    # BOTÓN PRINCIPAL DE EJECUCIÓN
    # ==========================================
    if st.button(
        "🎨 Analizar imagen y generar contenido",
        type="primary",
        use_container_width=True
    ):
        
        # Validación: si es "Otro", debe haber instrucción personalizada
        if selected_analysis == "✨ Otro (Personalizado)" and (not custom_instruction or not custom_instruction.strip()):
            st.error("❌ Debes escribir una instrucción personalizada antes de continuar")
            st.stop()

        # PASO A: Gemini describe la imagen (con contexto extra si existe)
        with st.spinner("🔍 Paso 1: Analizando imagen con Google Gemini..."):
            description = analyze_image_with_gemini(image, extra_context)

        if description:
            # Mostrar descripción intermedia
            with st.expander("📝 Descripción base generada por Gemini (clic para ver)", expanded=False):
                st.info(description)

            # PASO B: Groq genera el contenido final
            with st.spinner(f"✨ Paso 2: Generando contenido con Groq ({selected_analysis})..."):
                
                # Si es personalizado, crear configuración dinámica
                if selected_analysis == "✨ Otro (Personalizado)":
                    dynamic_config = {
                        "system_prompt": "Eres un asistente experto que genera contenido personalizado basado en descripciones visuales.",
                        "user_instruction": custom_instruction
                    }
                    analysis_types["✨ Otro (Personalizado)"] = dynamic_config
                    content = generate_content_with_groq(description, selected_analysis, extra_context)
                else:
                    content = generate_content_with_groq(description, selected_analysis, extra_context)

            if content:
                st.markdown("---")
                st.markdown(f"### 🎭 Resultado Final: {selected_analysis}")
                st.success(content)

                # Botón de descarga con toda la información
                download_data = (
                    f"TIPO DE ANÁLISIS: {selected_analysis}\n"
                    f"{'=' * 60}\n\n"
                )
                
                if extra_context:
                    download_data += (
                        f"CONTEXTO ADICIONAL:\n{extra_context}\n"
                        f"{'=' * 60}\n\n"
                    )
                
                download_data += (
                    f"DESCRIPCIÓN BASE (Gemini):\n{description}\n"
                    f"{'=' * 60}\n\n"
                    f"CONTENIDO GENERADO (Groq):\n{content}"
                )

                st.download_button(
                    label="📥 Descargar análisis completo",
                    data=download_data,
                    file_name=f"analisis_multimodal_{selected_analysis.replace(' ', '_').replace('✨_', '')}.txt",
                    mime="text/plain"
                )

# ==========================================
# SECCIÓN DE IDEAS Y FOOTER
# ==========================================
st.markdown("---")
st.markdown("### 💡 Ideas de imágenes para probar:")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    **🏞️ Para Descripciones e Historias:**
    - Paisajes naturales
    - Retratos familiares
    - Escenas urbanas
    - Fotografía artística
    """)

with col2:
    st.markdown("""
    **💻 Para Análisis Técnico:**
    - Capturas de código
    - Diagramas UML
    - Wireframes o mockups
    - Arquitectura de sistemas
    """)

with col3:
    st.markdown("""
    **🎉 Para Ocio y Poemas:**
    - Fotos de mascotas
    - Comida creativa
    - Arte abstracto
    - Memes o imágenes graciosas
    """)

st.markdown("---")
st.markdown("### 🎯 Ejemplos de contexto adicional útil:")
st.markdown("""
- **👥 Personas**: "En la foto aparecen mis abuelos: Don José (85 años) y Doña Carmen (82 años)"
- **📍 Ubicación**: "Tomada en el Parque Nacional Yosemite, California"
- **📅 Momento**: "Navidad 2023, durante la cena familiar"
- **🎨 Contexto**: "Es una pintura al óleo que hice como proyecto universitario"
- **🐕 Mascotas**: "Mi perro Rocky, un Golden Retriever de 3 años"
""")

st.markdown(
    """
    <div style='text-align: center; color: #888; margin-top: 40px;'>
        <p>💡 <strong>Concepto clave aprendido:</strong> Encadenamiento de APIs con contexto enriquecido.</p>
        <p>La salida de Gemini + el contexto del usuario alimentan a Groq para generar contenido especializado.</p>
        <p>Desarrollado con Google Gemini (Visión) + Groq (Texto Especializado)</p>
    </div>
    """,
    unsafe_allow_html=True
)