# APIs de Inteligencia Artificial — LAB 12 (Taller 6)

> **Nota para el asistente de código (IA):** este documento es la conversión fiel de `taller_6 (1).docx`. Todas las imágenes del original son capturas de código, tablas, un diagrama de arquitectura, un árbol de carpetas y una lista de actividades. Cada una está **transcrita literalmente** (en bloques de código o tablas) y **descrita** justo donde aparecía en el documento, con la referencia al archivo en `imagenes/`. Si hay diferencia entre la imagen y la transcripción, prevalece la imagen.
>
> **Convención usada para las imágenes:**
> `🖼️ IMAGEN N` = posición exacta de la imagen N en el documento original, seguida de su descripción y su contenido transcrito.
>
> Al final hay una sección **"Observaciones y puntos a corregir"** con inconsistencias detectadas en el original, y un **Apéndice** con el código consolidado.

---

## 1. Comprender el objetivo del laboratorio

El objetivo del LAB 12 es integrar la API de OpenAI en una aplicación de coworking para que pueda realizar recomendaciones inteligentes sobre los espacios disponibles.

Imagina que estás desarrollando una plataforma donde los usuarios pueden reservar oficinas, salas de reuniones, escritorios o espacios de trabajo compartido.

Normalmente, una aplicación tradicional utiliza filtros:

- Precio máximo.
- Capacidad de personas.
- Disponibilidad.
- Tipo de espacio.

Con inteligencia artificial podemos ir más allá: el usuario puede expresar sus necesidades y la IA analiza la información para recomendarle el espacio más adecuado.

**Ejemplo práctico:**

Un usuario solicita:

> Necesito una sala para una reunión de 5 personas durante 3 horas. Mi presupuesto máximo es de $150.000. Necesito buena conexión a internet y un espacio tranquilo.

La aplicación envía esa información a OpenAI junto con los espacios disponibles.

La IA analiza las alternativas y devuelve una recomendación estructurada indicando:

- Qué espacio es el más adecuado.
- Por qué lo recomienda.
- Qué otras alternativas existen.
- Qué consejos debe tener en cuenta el usuario.

---

## 2. Comprender qué componentes intervienen

Antes de programar, debes entender cómo se relacionan las diferentes partes.

### Arquitectura de la integración con OpenAI

#### 🖼️ IMAGEN 1 — Diagrama de arquitectura (flujo vertical de 6 cajas)

- **Archivo:** `imagenes/image1.png` (707×572)
- **Descripción visual:** diagrama vertical con 6 tarjetas redondeadas apiladas, conectadas entre sí por flechas hacia abajo (↓). Cada tarjeta tiene un título en negrita y un subtítulo gris. Colores: las dos primeras en azul claro, la tercera en lila, la cuarta en verde claro, la quinta en beige/amarillo claro y la sexta en verde claro. La primera tarjeta lleva un ícono de persona.
- **Flujo transcrito (de arriba hacia abajo):**

```text
[Usuario]                   — Indica sus necesidades, presupuesto y duración
            ↓
[Aplicación / Backend]      — Recibe las preferencias y consulta los espacios disponibles
            ↓
[openai_client.py]          — Construye las instrucciones y prepara la solicitud a la IA
            ↓
[API de OpenAI]             — Analiza las preferencias y los espacios
            ↓
[Respuesta JSON]            — Recomendación, confianza, explicación y alternativas
            ↓
[Aplicación]                — Muestra la recomendación al usuario
```

En esta arquitectura:

- Python es el lenguaje de programación.
- OpenAI proporciona el modelo de inteligencia artificial.
- La API permite que tu aplicación se comunique con ese modelo.
- JSON es el formato utilizado para intercambiar información estructurada.
- El backend controla los datos, las solicitudes y las respuestas.

---

## 3. Preparar el entorno de trabajo

Antes de ejecutar el archivo `openai_client.py`, necesitas preparar el proyecto.

### Paso 1. Identificar la estructura del proyecto

Una estructura sencilla podría ser:

#### 🖼️ IMAGEN 2 — Árbol de carpetas del proyecto

- **Archivo:** `imagenes/image2.png` (165×187)
- **Descripción visual:** captura en fondo gris claro con texto monoespaciado que muestra un árbol de directorios con caracteres `├──`, `└──` y `|`.
- **Contenido transcrito:**

```text
coworking-project/
|
├── ai-service/
|   └── openai_client.py
|
├── main.py
├── .env
├── requirements.txt
└── README.md
```

> ⚠️ La carpeta se llama `ai-service` (con guion) en esta imagen, pero más adelante (sección 8) el documento indica que debe llamarse `ai_service` (con guion bajo) y contener un `__init__.py` para que funcionen las importaciones. Ver "Observaciones".

#### 🖼️ IMAGEN 3 — Tabla "¿Qué representa cada archivo?"

- **Archivo:** `imagenes/image3.png` (572×310)
- **Descripción visual:** captura de una tabla de 2 columnas con el título "¿Qué representa cada archivo?". Los nombres de archivo de la primera columna están en formato de código (fondo gris claro, fuente monoespaciada).
- **Contenido transcrito:**

| Archivo | Función |
| --- | --- |
| `ai-service/` | Contiene los servicios de inteligencia artificial. |
| `openai_client.py` | Contiene las funciones que se comunican con OpenAI. |
| `main.py` | Punto de entrada de la aplicación o backend. |
| `.env` | Almacena las variables de entorno y la API Key. |
| `requirements.txt` | Registra las dependencias necesarias. |
| `README.md` | Documenta el proyecto. |

### Paso 2. Instalar las dependencias

Abre la terminal de Visual Studio Code o la terminal de tu entorno de Python y ejecuta:

#### 🖼️ IMAGEN 4 — Bloque de código (Bash)

- **Archivo:** `imagenes/image4.png` (238×61)
- **Descripción visual:** bloque de código gris con encabezado "‹/› Bash" y una sola línea de comando (texto morado).

```bash
pip install openai python-dotenv
```

- `openai`: permite utilizar el SDK oficial de OpenAI.
- `python-dotenv`: permite cargar variables de entorno desde el archivo `.env`.

Si utilizas FastAPI, también necesitarás:

#### 🖼️ IMAGEN 5 — Bloque de código (Bash)

- **Archivo:** `imagenes/image5.png` (212×62)
- **Descripción visual:** bloque gris, encabezado "‹/› Bash", una línea de comando.

```bash
pip install fastapi uvicorn
```

### Paso 3. Crear la API Key

Necesitas una clave de API de OpenAI para autenticar las solicitudes.

Puedes obtenerla desde:

[Plataforma de OpenAI – API Keys](https://platform.openai.com/api-keys?utm_source=chatgpt.com)

La clave debe mantenerse privada. No debes publicarla en GitHub, compartirla en capturas de pantalla ni escribirla directamente en el código.

Crea el archivo `.env`:

#### 🖼️ IMAGEN 6 — Contenido del archivo `.env`

- **Archivo:** `imagenes/image6.png` (212×53)
- **Descripción visual:** bloque gris con encabezado "‹/› env" y una línea de texto.

```env
OPENAI_API_KEY=tu_clave_api
```

Después podrás leerla desde Python.

### Paso 4. Registrar las dependencias

En `requirements.txt` puedes colocar:

#### 🖼️ IMAGEN 7 — Contenido de `requirements.txt`

- **Archivo:** `imagenes/image7.png` (200×123)
- **Descripción visual:** bloque gris con encabezado "‹/› Texto sin formato" y 4 líneas, una por paquete.

```text
openai
python-dotenv
fastapi
uvicorn
```

Así podrás instalar las dependencias del proyecto con:

#### 🖼️ IMAGEN 8 — Bloque de código (Bash)

- **Archivo:** `imagenes/image8.png` (245×62)
- **Descripción visual:** bloque gris, encabezado "‹/› Bash", una línea de comando.

```bash
pip install -r requirements.txt
```

---

## 4. Explicación del código original

El archivo `openai_client.py` contiene **tres funciones independientes**. Cada una utiliza inteligencia artificial para resolver una necesidad diferente dentro de la plataforma.

#### 🖼️ IMAGEN 9 — Tabla resumen de las 3 funciones

- **Archivo:** `imagenes/image9.png` (636×165)
- **Descripción visual:** tabla de 2 columnas ("Función", "Objetivo"), nombres de función en formato código.
- **Contenido transcrito:**

| Función | Objetivo |
| --- | --- |
| `recommend_space()` | Recomendar el espacio más adecuado para un usuario. |
| `generate_space_description()` | Crear descripciones comerciales de los espacios. |
| `analyze_booking_pattern()` | Analizar patrones de uso y generar recomendaciones. |

### 4.1. Importar las librerías

#### 🖼️ IMAGEN 10 — Imports de `openai_client.py` (Python)

- **Archivo:** `imagenes/image10.png` (235×157)
- **Descripción visual:** bloque gris, encabezado "‹/› Python", 4 líneas de imports con resaltado de sintaxis (palabras clave `import`/`from` en rosa, nombres en morado).

```python
import os
from openai import OpenAI
import json
from typing import List, Dict
```

**¿Qué hace cada importación?**

- `os`: permite acceder a variables de entorno, como la API Key.
- `OpenAI`: proporciona el cliente para comunicarse con la API de OpenAI.
- `json`: permite convertir estructuras de Python en JSON y viceversa.
- `List`: permite indicar que una variable contiene una lista.
- `Dict`: permite indicar que una variable contiene un diccionario.

Por ejemplo:

#### 🖼️ IMAGEN 11 — Ejemplo de diccionario (Python)

- **Archivo:** `imagenes/image11.png` (203×136)
- **Descripción visual:** bloque gris, encabezado "‹/› Python"; strings en verde, número en naranja.

```python
usuario = {
    "nombre": "Carlos",
    "presupuesto": 150000
}
```

Esto es un diccionario de Python.

En cambio:

#### 🖼️ IMAGEN 12 — Ejemplo de lista de diccionarios (Python)

- **Archivo:** `imagenes/image12.png` (213×140)
- **Descripción visual:** bloque gris, encabezado "‹/› Python".

```python
usuarios = [
    {"nombre": "Carlos"},
    {"nombre": "Laura"}
]
```

Esto es una lista que contiene diccionarios.

Por eso se utilizan `Dict` y `List[Dict]` en las funciones.

### 4.2. Crear el cliente de OpenAI

#### 🖼️ IMAGEN 13 — Creación del cliente (Python)

- **Archivo:** `imagenes/image13.png` (372×92)
- **Descripción visual:** bloque gris, encabezado "‹/› Python", una sola línea.

```python
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
```

Esta instrucción establece la conexión con OpenAI.

Desglosemos:

- `os.getenv("OPENAI_API_KEY")`: busca la variable de entorno llamada `OPENAI_API_KEY`.
- `OpenAI(...)`: crea el cliente que realizará las solicitudes a OpenAI.
- `client`: almacena ese cliente para utilizarlo en las tres funciones.

La API Key funciona como una credencial de autenticación. Permite identificar y autorizar las solicitudes de tu aplicación.

---

## 5. Primera función: recomendar espacios de coworking

Esta es la función principal del laboratorio.

#### 🖼️ IMAGEN 14 — Firma de `recommend_space` (Python)

- **Archivo:** `imagenes/image14.png` (222×126)
- **Descripción visual:** bloque gris, encabezado "‹/› Python", firma de función en 4 líneas.

```python
async def recommend_space(
    user_preferences: Dict,
    available_spaces: List[Dict]
) -> Dict:
```

Primero entendamos qué significa esta declaración.

- `async def`: declara una función asíncrona.
- `recommend_space`: es el nombre de la función.
- `user_preferences`: recibe las preferencias del usuario.
- `available_spaces`: recibe la lista de espacios disponibles.
- `-> Dict`: indica que se espera que la función devuelva un diccionario.

En términos prácticos, la función necesita dos entradas:

### Entrada 1: preferencias del usuario

Por ejemplo:

#### 🖼️ IMAGEN 15 — Ejemplo de `user_preferences` (Python)

- **Archivo:** `imagenes/image15.png` (401×205)
- **Descripción visual:** bloque gris, encabezado "‹/› Python"; claves y strings en verde, números en naranja.

```python
user_preferences = {
    "need": "Sala de reuniones",
    "hours": 3,
    "budget": 150000,
    "people": 5,
    "notes": "Buena conexión a internet y ambiente tranquilo"
}
```

### Entrada 2: espacios disponibles

#### 🖼️ IMAGEN 16 — Ejemplo de `available_spaces` (Python)

- **Archivo:** `imagenes/image16.png` (292×440)
- **Descripción visual:** bloque gris alto, encabezado "‹/› Python", lista con 3 diccionarios. La captura aparece **cortada al final**: se ve el tercer diccionario hasta la línea `"wifi": True` y no se ve el cierre `}` ni `]`; se completa por lógica.

```python
available_spaces = [
    {
        "id": "ESP001",
        "name": "Sala Ejecutiva",
        "capacity": 6,
        "price_per_hour": 40000,
        "wifi": True
    },
    {
        "id": "ESP002",
        "name": "Oficina Privada",
        "capacity": 2,
        "price_per_hour": 25000,
        "wifi": True
    },
    {
        "id": "ESP003",
        "name": "Sala de Conferencias",
        "capacity": 10,
        "price_per_hour": 60000,
        "wifi": True
    }
]
```

La aplicación le entrega a la IA las necesidades del usuario y los espacios que realmente están disponibles.

### 5.1. Crear el prompt

El prompt es el conjunto de instrucciones que le damos al modelo de inteligencia artificial.

#### 🖼️ IMAGEN 17 — Prompt de `recommend_space` (Python)

- **Archivo:** `imagenes/image17.png` (460×297)
- **Descripción visual:** bloque gris, encabezado "‹/› Python"; f-string multilínea con triple comillas, texto en verde y expresiones `{...}` en negro/morado. Nótese el `$` literal antes de `{...}` en la línea del presupuesto.

```python
prompt = f"""
Eres un asistente experto en recomendar espacios de coworking.

Preferencias del usuario:
- Necesidad: {user_preferences.get('need', 'trabajo general')}
- Duración: {user_preferences.get('hours', 2)} horas
- Presupuesto máximo: ${user_preferences.get('budget', 100)}
- Número de personas: {user_preferences.get('people', 1)}
- Preferencias adicionales: {user_preferences.get('notes', 'ninguna')}

Espacios disponibles:
{json.dumps(available_spaces, indent=2)}
"""
```

Vamos por partes.

#### A. ¿Qué significa `f"""`?

Es una cadena de texto multilínea que permite insertar variables de Python dentro del texto.

Por ejemplo:

#### 🖼️ IMAGEN 18 — Ejemplo de f-string (Python)

- **Archivo:** `imagenes/image18.png` (191×130)
- **Descripción visual:** bloque gris, encabezado "‹/› Python", dos líneas separadas por un renglón en blanco.

```python
nombre = "Carlos"

mensaje = f"Hola {nombre}"
```

Resultado:

#### 🖼️ IMAGEN 19 — Resultado del f-string (texto plano)

- **Archivo:** `imagenes/image19.png` (153×67)
- **Descripción visual:** bloque gris, encabezado "‹/› Texto sin formato", una línea.
- *(En el docx, justo debajo de la imagen aparece también el mismo texto escrito: "Hola Carlos".)*

```text
Hola Carlos
```

En nuestro proyecto permite insertar las preferencias del usuario en las instrucciones que recibirá la IA.

#### B. ¿Qué hace `.get()`?

Permite obtener un valor de un diccionario.

Ejemplo:

#### 🖼️ IMAGEN 20 — Ejemplo de `.get()` (Python)

- **Archivo:** `imagenes/image20.png` (237×96)
- **Descripción visual:** bloque gris, encabezado "‹/› Python", una línea.

```python
user_preferences.get("hours", 2)
```

Significa:

- Si existe la propiedad `hours`, devuelve su valor.
- Si no existe, devuelve `2`.

Esto evita errores cuando el usuario no proporciona alguna preferencia opcional.

#### C. ¿Qué hace `json.dumps()`?

#### 🖼️ IMAGEN 21 — Uso de `json.dumps` (Python)

- **Archivo:** `imagenes/image21.png` (261×87)
- **Descripción visual:** bloque gris, encabezado "‹/› Python", una línea.

```python
json.dumps(available_spaces, indent=2)
```

Convierte la lista de espacios en un texto JSON legible.

El parámetro `indent=2` organiza la información con sangrías para facilitar su lectura.

Por ejemplo:

#### 🖼️ IMAGEN 22 — Salida JSON de `json.dumps` con indent=2

- **Archivo:** `imagenes/image22.png` (210×195)
- **Descripción visual:** bloque gris, encabezado "‹/› JSON"; claves en color ocre/mostaza, strings en verde, números en naranja. Muestra una lista con un solo objeto.

```json
[
  {
    "id": "ESP001",
    "name": "Sala Ejecutiva",
    "capacity": 6,
    "price_per_hour": 40000
  }
]
```

Esto permite enviar los espacios disponibles dentro del prompt.

### 5.2. Definir el formato de respuesta

El código solicita:

#### 🖼️ IMAGEN 23 — Formato de respuesta pedido a la IA (parte del prompt)

- **Archivo:** `imagenes/image23.png` (387×200)
- **Descripción visual:** bloque gris, encabezado "‹/› Python". La primera línea ("Responde en formato JSON con esta estructura:") se ve como texto del prompt, seguida de un objeto JSON-plantilla. **Es texto que va dentro del prompt**, no código Python ejecutable.

```text
Responde en formato JSON con esta estructura:
{
  "recommended_space_id": "id del espacio recomendado",
  "confidence": 0.0-1.0,
  "reasoning": "explicación breve de por qué",
  "alternatives": ["id1", "id2"],
  "tips": ["consejo1", "consejo2"]
}
```

Esto es muy importante porque no queremos recibir una respuesta desordenada o un párrafo que después sea difícil de procesar.

Queremos recibir datos estructurados.

#### 🖼️ Tabla de campos de la respuesta (esta tabla es texto nativo del docx, no imagen)

| Campo | Significado |
| --- | --- |
| `recommended_space_id` | Identificador del espacio recomendado. |
| `confidence` | Valor de confianza estimado por el modelo. |
| `reasoning` | Explicación de la recomendación. |
| `alternatives` | Otros espacios que podrían servir. |
| `tips` | Consejos para el usuario. |

Un ejemplo ilustrativo de respuesta sería:

#### 🖼️ IMAGEN 24 — Ejemplo de respuesta JSON de `recommend_space`

- **Archivo:** `imagenes/image24.png` (651×227)
- **Descripción visual:** bloque gris, encabezado "‹/› JSON", fuente pequeña. Objeto con 5 claves.

```json
{
  "recommended_space_id": "ESP001",
  "confidence": 0.95,
  "reasoning": "Tiene capacidad para cinco personas, cuenta con internet y se ajusta al presupuesto.",
  "alternatives": ["ESP003"],
  "tips": [
    "Confirma la disponibilidad antes de reservar.",
    "Verifica que el espacio cuente con los equipos necesarios."
  ]
}
```

Hay que tener presente que `confidence` no es una probabilidad estadística calibrada de que la recomendación sea correcta. Es una estimación generada por el modelo.

### 5.3. Enviar la solicitud a OpenAI

Esta parte establece la comunicación con el modelo.

#### 🖼️ IMAGEN 25 — Llamada a la API en `recommend_space` (Python)

- **Archivo:** `imagenes/image25.png` (550×336)
- **Descripción visual:** bloque gris, encabezado "‹/› Python"; llamada `client.chat.completions.create(` con parámetros indentados, lista `messages` con dos diccionarios (rol `system` y rol `user`).

```python
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
        {
            "role": "system",
            "content": "Eres un asistente de coworking. Responde SOLO en JSON válido."
        },
        {
            "role": "user",
            "content": prompt
        }
    ],
    temperature=0.3,
    response_format={"type": "json_object"}
)
```

#### A. `model="gpt-4o-mini"`

Indica qué modelo de inteligencia artificial se utilizará.

En este caso se utiliza GPT-4o mini.

#### B. `messages`

Contiene los mensajes que recibe el modelo.

Existen dos roles importantes:

- `system`: establece las instrucciones generales y el comportamiento que debe seguir la IA.
- `user`: contiene la solicitud específica que debe resolver.

En este caso, el mensaje `system` indica que debe actuar como asistente de coworking y responder exclusivamente en JSON.

El mensaje `user` contiene las preferencias y los espacios disponibles.

#### C. `temperature=0.3`

Controla el nivel de variación o aleatoriedad de las respuestas.

- Valores bajos: respuestas más consistentes y menos variables.
- Valores altos: respuestas más diversas y creativas.

Para recomendar espacios, un valor de 0.3 es razonable porque buscamos respuestas relativamente consistentes.

#### D. `response_format={"type": "json_object"}`

Solicita que la respuesta tenga un formato JSON válido.

Esto facilita procesar la información desde Python.

Sin embargo, el formato JSON no garantiza por sí solo que el identificador recomendado exista, que el precio sea correcto o que el espacio cumpla las condiciones. **La aplicación debe verificarlo.**

### 5.4. Convertir la respuesta a un diccionario

#### 🖼️ IMAGEN 26 — Parseo y retorno (Python)

- **Archivo:** `imagenes/image26.png` (395×125)
- **Descripción visual:** bloque gris, encabezado "‹/› Python", dos líneas (`return` en rosa).

```python
result = json.loads(response.choices[0].message.content)
return result
```

Aquí ocurren dos operaciones.

Primero:

#### 🖼️ IMAGEN 27 — Obtener el contenido de la respuesta (Python)

- **Archivo:** `imagenes/image27.png` (236×97)
- **Descripción visual:** bloque gris, encabezado "‹/› Python", una línea (el `0` aparece con barra, fuente monoespaciada).

```python
response.choices[0].message.content
```

Obtiene el contenido textual que devolvió el modelo.

Después:

#### 🖼️ IMAGEN 28 — `json.loads` (Python)

- **Archivo:** `imagenes/image28.png` (127×87)
- **Descripción visual:** bloque gris pequeño, encabezado "‹/› Python", una línea.

```python
json.loads(...)
```

Convierte ese texto JSON en un diccionario de Python.

Finalmente:

#### 🖼️ IMAGEN 29 — `return result` (Python)

- **Archivo:** `imagenes/image29.png` (117×82)
- **Descripción visual:** bloque gris pequeño, encabezado "‹/› Python", una línea.

```python
return result
```

Devuelve el diccionario a la aplicación para que pueda mostrarlo o utilizarlo.

**En resumen:** `recommend_space()` recibe las preferencias, envía la información a OpenAI, obtiene una recomendación y devuelve los resultados estructurados.

---

## 6. Segunda función: generar descripciones de espacios

Ahora revisemos la segunda función:

#### 🖼️ IMAGEN 30 — Firma de `generate_space_description` (Python)

- **Archivo:** `imagenes/image30.png` (396×100)
- **Descripción visual:** bloque gris, encabezado "‹/› Python", una línea.

```python
async def generate_space_description(space: Dict) -> str:
```

Su objetivo es generar automáticamente una descripción atractiva para cada espacio de coworking.

Por ejemplo, imagina que tienes un espacio registrado así:

#### 🖼️ IMAGEN 31 — Ejemplo de `space` (Python)

- **Archivo:** `imagenes/image31.png` (203×141)
- **Descripción visual:** bloque gris, encabezado "‹/› Python".

```python
space = {
    "name": "Sala Ejecutiva",
    "capacity": 6,
    "price_per_hour": 40000
}
```

La información es básica. Sin embargo, queremos mostrar una descripción más comercial a los usuarios.

### 6.1. Construir el prompt

#### 🖼️ IMAGEN 32 — Prompt de `generate_space_description` (Python)

- **Archivo:** `imagenes/image32.png` (513×267)
- **Descripción visual:** bloque gris, encabezado "‹/› Python"; f-string multilínea con texto verde. Hay un `$` literal antes de `{space.get('price_per_hour')}`.

```python
prompt = f"""
Genera una descripción atractiva y profesional para este espacio de coworking:
- Nombre: {space.get('name')}
- Capacidad: {space.get('capacity')} personas
- Precio: ${space.get('price_per_hour')}/hora

La descripción debe ser:
- Máximo 100 palabras
- Destacar beneficios
- Tono profesional pero amigable
"""
```

Aquí se crea una instrucción para que la IA redacte un texto comercial.

Se le proporcionan tres datos:

- Nombre del espacio.
- Capacidad máxima.
- Precio por hora.

También se establecen tres condiciones para la respuesta:

- No superar 100 palabras.
- Destacar los beneficios.
- Utilizar un tono profesional y amigable.

### 6.2. Enviar la solicitud

#### 🖼️ IMAGEN 33 — Llamada a la API en `generate_space_description` (Python)

- **Archivo:** `imagenes/image33.png` (337×182)
- **Descripción visual:** bloque gris, encabezado "‹/› Python".

```python
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": prompt}],
    temperature=0.7,
    max_tokens=150
)
```

Aquí tenemos algunas diferencias respecto a la primera función.

- `model`: utiliza nuevamente GPT-4o mini.
- `messages`: envía el prompt como mensaje del usuario.
- `temperature=0.7`: permite generar textos más variados y creativos.
- `max_tokens=150`: limita la extensión de la respuesta generada.

### 6.3. Devolver la descripción

#### 🖼️ IMAGEN 34 — Retorno del texto generado (Python)

- **Archivo:** `imagenes/image34.png` (352×87)
- **Descripción visual:** bloque gris, encabezado "‹/› Python", una línea.

```python
return response.choices[0].message.content.strip()
```

- `response.choices[0].message.content`: obtiene el texto generado.
- `.strip()`: elimina espacios en blanco al inicio y al final.
- `return`: devuelve la descripción.

Ejemplo de resultado:

> Sala Ejecutiva es un espacio ideal para reuniones de trabajo, encuentros empresariales y sesiones colaborativas. Tiene capacidad para seis personas y ofrece un ambiente profesional para desarrollar tus proyectos. Reserva por $40.000 la hora y disfruta de un entorno diseñado para favorecer la productividad.

**Aplicación real:** esta función podría utilizarse cuando un administrador registra un nuevo espacio y necesita generar automáticamente su descripción para publicarla en la plataforma.

---

## 7. Tercera función: analizar patrones de reservas

Esta función tiene un propósito diferente: analizar los datos históricos de utilización de los espacios.

Recibe una lista de diccionarios con información sobre el uso de los espacios y devuelve un análisis estructurado.

#### 🖼️ IMAGEN 35 — Firma de `analyze_booking_pattern` (Python)

- **Archivo:** `imagenes/image35.png` (448×95)
- **Descripción visual:** bloque gris, encabezado "‹/› Python", una línea.

```python
async def analyze_booking_pattern(usage_data: List[Dict]) -> Dict:
```

Por ejemplo:

#### 🖼️ IMAGEN 36 — Ejemplo de `usage_data` (Python)

- **Archivo:** `imagenes/image36.png` (262×442)
- **Descripción visual:** bloque gris alto, encabezado "‹/› Python", lista con 3 diccionarios (campos `space_id`, `date`, `hour`, `bookings`).

```python
usage_data = [
    {
        "space_id": "ESP001",
        "date": "2026-11-10",
        "hour": 8,
        "bookings": 5
    },
    {
        "space_id": "ESP001",
        "date": "2026-11-10",
        "hour": 10,
        "bookings": 12
    },
    {
        "space_id": "ESP002",
        "date": "2026-11-10",
        "hour": 14,
        "bookings": 2
    }
]
```

Estos datos representan la utilización de los espacios durante determinados horarios.

### 7.1. Construir el prompt

#### 🖼️ IMAGEN 37 — Prompt de `analyze_booking_pattern` (Python)

- **Archivo:** `imagenes/image37.png` (502×305)
- **Descripción visual:** bloque gris, encabezado "‹/› Python"; f-string multilínea. La parte de la plantilla JSON de respuesta se ve en color rosado/magenta; el resto en verde y negro.

```python
prompt = f"""
Analiza estos datos de uso de espacios de coworking y proporciona insights:

{json.dumps(usage_data[:20], indent=2)}

Responde en JSON:
{
  "peak_hours": [lista de horas pico],
  "underutilized_spaces": ["ids"],
  "recommendations": ["sugerencia1", "sugerencia2"],
  "predicted_demand_next_week": "alta/media/baja"
}
"""
```

> ⚠️ En un f-string real las llaves literales de la plantilla JSON deben escaparse como `{{` y `}}`. Ver "Observaciones".

Aquí se utiliza nuevamente `json.dumps()` para convertir los registros en texto JSON.

Pero hay algo importante:

#### 🖼️ IMAGEN 38 — Slice de los primeros 20 registros (Python)

- **Archivo:** `imagenes/image38.png` (161×98)
- **Descripción visual:** bloque gris pequeño, encabezado "‹/› Python", una línea.

```python
usage_data[:20]
```

Esto significa que solamente se tomarán los primeros 20 registros de la lista.

Por ejemplo, si existen 500 reservas, el prompt solamente enviará los primeros 20 registros.

Esto puede generar conclusiones poco representativas. En un proyecto real deberíamos calcular estadísticas de todos los registros o seleccionar una muestra representativa.

### 7.2. ¿Qué información debe devolver la IA?

#### 🖼️ IMAGEN 39 — Tabla de campos de la respuesta del análisis

- **Archivo:** `imagenes/image39.png` (617×177)
- **Descripción visual:** tabla de 2 columnas ("Campo", "Significado"), nombres de campo en formato código.

| Campo | Significado |
| --- | --- |
| `peak_hours` | Horarios en los que hay mayor demanda. |
| `underutilized_spaces` | Espacios con baja utilización. |
| `recommendations` | Recomendaciones para mejorar el uso. |
| `predicted_demand_next_week` | Estimación de demanda para la siguiente semana. |

Ejemplo ilustrativo:

#### 🖼️ IMAGEN 40 — Ejemplo de respuesta JSON del análisis

- **Archivo:** `imagenes/image40.png` (367×217)
- **Descripción visual:** bloque gris, encabezado "‹/› JSON".

```json
{
  "peak_hours": ["10:00", "14:00"],
  "underutilized_spaces": ["ESP002"],
  "recommendations": [
    "Ofrecer descuentos en horarios de baja demanda.",
    "Promocionar los espacios con menor utilización."
  ],
  "predicted_demand_next_week": "alta"
}
```

### 7.3. Enviar los datos y obtener el análisis

#### 🖼️ IMAGEN 41 — Llamada a la API en `analyze_booking_pattern` (Python)

- **Archivo:** `imagenes/image41.png` (387×192)
- **Descripción visual:** bloque gris con esquinas redondeadas, encabezado "‹/› Python".

```python
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": prompt}],
    temperature=0.3,
    response_format={"type": "json_object"}
)
```

Esta solicitud utiliza una temperatura baja porque queremos resultados más consistentes.

Después:

#### 🖼️ IMAGEN 42 — Retorno del análisis (Python)

- **Archivo:** `imagenes/image42.png` (350×117)
- **Descripción visual:** bloque gris, encabezado "‹/› Python", una línea.

```python
return json.loads(response.choices[0].message.content)
```

Convierte la respuesta JSON en un diccionario y lo devuelve.

**Importante:** la IA puede identificar patrones en los datos suministrados, pero su estimación de demanda futura no debe confundirse con un pronóstico estadístico validado. Para pronosticar demanda de manera confiable se necesitan suficientes datos históricos, fechas, estacionalidad y evaluación de los resultados.

---

## 8. Una corrección importante: mejorar el código para que funcione correctamente

Ya entendimos las tres funciones. Ahora hay un detalle técnico que debes corregir.

Tu código declara las funciones como:

#### 🖼️ IMAGEN 43 — Declaración asíncrona (Python)

- **Archivo:** `imagenes/image43.png` (227×98)
- **Descripción visual:** bloque gris, encabezado "‹/› Python", una línea.

```python
async def recommend_space(...)
```

Pero realiza las solicitudes así:

#### 🖼️ IMAGEN 44 — Llamada síncrona (Python)

- **Archivo:** `imagenes/image44.png` (307×95)
- **Descripción visual:** bloque gris, encabezado "‹/› Python", una línea.

```python
response = client.chat.completions.create(...)
```

Esto mezcla funciones asíncronas con un cliente síncrono.

**La solución recomendada** es utilizar `AsyncOpenAI` y colocar `await` delante de cada solicitud.

La documentación oficial del SDK muestra este patrón para las solicitudes asíncronas.

> **Resultado esperado de la corrección** (no estaba en imagen en el original, se deduce del texto): cambiar `from openai import OpenAI` por `from openai import AsyncOpenAI`, crear `client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))` y usar `response = await client.chat.completions.create(...)` en las **tres** funciones.

---

## 8. Ejecutar y probar las funciones

*(Este documento numera dos secciones como "8"; esta es la segunda.)*

Crear las funciones no significa que ya se hayan ejecutado. Debes invocarlas desde otro archivo o desde un entorno de pruebas.

Por ejemplo, puedes crear `test_ai.py`.

*(Este bloque es texto nativo del docx, no imagen.)*

```python
import asyncio

from ai_service.openai_client import (
    recommend_space,
    generate_space_description,
    analyze_booking_pattern
)

async def main():

    # Datos del usuario
    preferences = {
        "need": "Sala de reuniones",
        "hours": 3,
        "budget": 150000,
        "people": 5,
        "notes": "Buena conexión a internet"
    }

    # Espacios disponibles
    spaces = [
        {
            "id": "ESP001",
            "name": "Sala Ejecutiva",
            "capacity": 6,
            "price_per_hour": 40000,
            "wifi": True
        },
        {
            "id": "ESP002",
            "name": "Oficina Privada",
            "capacity": 2,
            "price_per_hour": 25000,
            "wifi": True
        }
    ]

    # Probar recomendación
    recommendation = await recommend_space(
        preferences,
        spaces
    )

    print("RECOMENDACIÓN:")
    print(recommendation)

    # Probar descripción
    description = await generate_space_description(
        spaces[0]
    )

    print("DESCRIPCIÓN:")
    print(description)

    # Probar análisis de reservas
    usage = [
        {"space_id": "ESP001", "hour": 10, "bookings": 8},
        {"space_id": "ESP001", "hour": 14, "bookings": 5},
        {"space_id": "ESP002", "hour": 10, "bookings": 1}
    ]

    analysis = await analyze_booking_pattern(usage)

    print("ANÁLISIS:")
    print(analysis)

asyncio.run(main())
```

Para que la importación funcione de esta manera, el directorio se llame `ai_service` en lugar de `ai-service` y que tenga un archivo `__init__.py`.

El comando:

#### 🖼️ IMAGEN 45 — `asyncio.run(main())` (Python)

- **Archivo:** `imagenes/image45.png` (165×72)
- **Descripción visual:** bloque gris pequeño, encabezado "‹/› Python", una línea.

```python
asyncio.run(main())
```

inicia el ciclo de ejecución asíncrona y permite ejecutar las tres funciones.

*(En el docx original, entre "El comando:" y "inicia el ciclo…" hay un bloque sobre Azure/análisis de sentimientos que parece pegado por error. Se conserva más abajo en "Contenido fuera de contexto".)*

### Resultado esperado

Al ejecutar las pruebas, deberías obtener tres resultados:

- Una recomendación de espacio para el usuario.
- Una descripción comercial generada por IA.
- Un análisis de los patrones de reservas.

Las respuestas concretas dependerán de los datos y de lo que genere el modelo.

#### 🖼️ IMAGEN 46 — "Lista de actividades" (checklist de tareas del taller)

- **Archivo:** `imagenes/image46.png` (470×608)
- **Descripción visual:** captura de una lista con título "Lista de actividades". Cada ítem tiene un **círculo vacío** a la izquierda (casilla sin marcar, ninguna completada), un título en negrita y debajo una descripción en gris. En la esquina inferior derecha se ve un botón circular con flecha hacia abajo (↓) superpuesto — es un elemento de la interfaz de donde se capturó, no es contenido. El último ítem aparece parcialmente tapado por ese botón. **Esta lista es el entregable/guion del taller.**
- **Contenido transcrito:**

- [ ] **1. Preparar el proyecto** — Crear las carpetas, el archivo `openai_client.py` y el entorno virtual.
- [ ] **2. Instalar dependencias** — Instalar `openai`, `python-dotenv` y las demás librerías necesarias.
- [ ] **3. Configurar la API Key** — Crear el archivo `.env` y guardar `OPENAI_API_KEY` de forma privada.
- [ ] **4. Implementar `recommend_space()`** — Recibir preferencias y espacios, consultar OpenAI y obtener una recomendación JSON.
- [ ] **5. Implementar `generate_space_description()`** — Enviar los datos de un espacio y obtener una descripción comercial.
- [ ] **6. Implementar `analyze_booking_pattern()`** — Enviar datos de reservas y obtener un análisis estructurado.
- [ ] **7. Corregir la ejecución asíncrona** — Utilizar `AsyncOpenAI` y `await` en las solicitudes.
- [ ] **8. Crear pruebas** — Probar las tres funciones con datos de ejemplo.
- [ ] **9. Verificar resultados** — Comprobar identificadores, precios, capacidad, JSON y respuestas.
- [ ] **10. Documentar el laboratorio** — Explicar las funciones, incluir capturas de ejecución y conclusiones.

---

## Contenido fuera de contexto (sentimientos con Azure)

En el docx original, entre "El comando:" y "inicia el ciclo de ejecución asíncrona…" aparece este texto, que no corresponde al tema de OpenAI/coworking de este taller (probablemente quedó pegado de otro laboratorio sobre Azure). Se conserva sin modificar:

Por ejemplo, un usuario deja este comentario:

**El espacio es cómodo, tiene buena conexión a internet y el personal fue muy amable.**

Azure puede analizar ese comentario y clasificar su sentimiento como positivo.

Otro comentario:

**La sala estaba sucia, el internet fallaba y nadie solucionó el problema.**

Podría clasificarse como negativo.

El análisis de sentimientos permite identificar problemas recurrentes, satisfacción de los usuarios y oportunidades de mejora.

Así, OpenAI ayuda a recomendar y generar contenido, mientras que Azure ayuda a interpretar las opiniones de los clientes.

> No hay ninguna actividad de la lista (imagen 46) que pida implementar Azure; **no implementar** a menos que el usuario lo pida.

---

## Observaciones y puntos a corregir (detectados al convertir)

1. **Nombre de carpeta:** el árbol (imagen 2) usa `ai-service/` pero el código de pruebas hace `from ai_service.openai_client import ...`. Hay que usar `ai_service/` (guion bajo) y crear `ai_service/__init__.py`.
2. **`load_dotenv()` no aparece en ningún fragmento:** el documento dice que `python-dotenv` carga el `.env`, pero ninguna captura llama a `load_dotenv()`. Sin eso, `os.getenv("OPENAI_API_KEY")` devuelve `None` si la variable no está exportada en el sistema. Agregar `from dotenv import load_dotenv` y `load_dotenv()` antes de crear el cliente.
3. **Async vs sync (sección 8):** pasar a `AsyncOpenAI` y `await client.chat.completions.create(...)` en las tres funciones.
4. **Llaves en f-strings (imágenes 17/23 y 37):** las plantillas JSON dentro de un f-string deben escribir `{{` y `}}` para las llaves literales; si no, Python lanza error al evaluar. En la imagen 37 está sin escapar tal como en el original.
5. **El formato de respuesta (imagen 23) pertenece al prompt:** en la imagen 17 el prompt termina en `{json.dumps(available_spaces, indent=2)}` y cierra con `"""`; el bloque de la imagen 23 debe ir **dentro** del mismo prompt, antes del cierre.
6. **Validación pendiente:** el texto indica que la app debe verificar que `recommended_space_id` exista en `available_spaces`, que el precio/capacidad cumplan las condiciones, y que `confidence` es solo una estimación del modelo.
7. **Muestra de 20 registros (`usage_data[:20]`):** limitación declarada en el documento; para algo más real, agregar estadísticas de todos los datos.
8. **Dos secciones numeradas "8":** "8. Una corrección importante…" y "8. Ejecutar y probar las funciones". Se mantuvo la numeración del original.
9. **Datos de prueba inconsistentes:** `test_ai.py` usa 2 espacios (ESP001, ESP002) y `usage` sin campo `date`, mientras que los ejemplos de las secciones 5 y 7 usan 3 espacios (ESP001–ESP003) y `usage_data` con `date`. Ambos son válidos como ejemplos.
10. **Enlace con parámetro de rastreo:** el enlace a las API Keys trae `?utm_source=chatgpt.com`; la URL limpia es `https://platform.openai.com/api-keys`.
11. **Moneda en el prompt:** los prompts usan `$` (p. ej. `${user_preferences.get('budget', 100)}`) pero el ejemplo del usuario habla de $150.000 (pesos colombianos). El valor por defecto `100` del presupuesto no es coherente con esa escala.

---

## Apéndice A — `ai_service/openai_client.py` consolidado (referencia)

> **Esto NO está tal cual en el docx**: es el ensamblaje de los fragmentos de las imágenes 10, 13, 14, 17, 23, 25, 26, 30, 32, 33, 34, 35, 37, 41, 42, **aplicando** la corrección asíncrona de la sección 8, `load_dotenv()` y el escape de llaves en f-strings. Los textos de prompts y parámetros (modelo, temperaturas, `max_tokens`) se mantienen idénticos a las capturas.

```python
import os
import json
from typing import List, Dict

from dotenv import load_dotenv
from openai import AsyncOpenAI

load_dotenv()

client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))


async def recommend_space(
    user_preferences: Dict,
    available_spaces: List[Dict]
) -> Dict:
    prompt = f"""
Eres un asistente experto en recomendar espacios de coworking.

Preferencias del usuario:
- Necesidad: {user_preferences.get('need', 'trabajo general')}
- Duración: {user_preferences.get('hours', 2)} horas
- Presupuesto máximo: ${user_preferences.get('budget', 100)}
- Número de personas: {user_preferences.get('people', 1)}
- Preferencias adicionales: {user_preferences.get('notes', 'ninguna')}

Espacios disponibles:
{json.dumps(available_spaces, indent=2)}

Responde en formato JSON con esta estructura:
{{
  "recommended_space_id": "id del espacio recomendado",
  "confidence": 0.0-1.0,
  "reasoning": "explicación breve de por qué",
  "alternatives": ["id1", "id2"],
  "tips": ["consejo1", "consejo2"]
}}
"""

    response = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": "Eres un asistente de coworking. Responde SOLO en JSON válido."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3,
        response_format={"type": "json_object"}
    )

    result = json.loads(response.choices[0].message.content)
    return result


async def generate_space_description(space: Dict) -> str:
    prompt = f"""
Genera una descripción atractiva y profesional para este espacio de coworking:
- Nombre: {space.get('name')}
- Capacidad: {space.get('capacity')} personas
- Precio: ${space.get('price_per_hour')}/hora

La descripción debe ser:
- Máximo 100 palabras
- Destacar beneficios
- Tono profesional pero amigable
"""

    response = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=150
    )

    return response.choices[0].message.content.strip()


async def analyze_booking_pattern(usage_data: List[Dict]) -> Dict:
    prompt = f"""
Analiza estos datos de uso de espacios de coworking y proporciona insights:

{json.dumps(usage_data[:20], indent=2)}

Responde en JSON:
{{
  "peak_hours": [lista de horas pico],
  "underutilized_spaces": ["ids"],
  "recommendations": ["sugerencia1", "sugerencia2"],
  "predicted_demand_next_week": "alta/media/baja"
}}
"""

    response = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        response_format={"type": "json_object"}
    )

    return json.loads(response.choices[0].message.content)
```

## Apéndice B — Estructura final esperada del proyecto

```text
coworking-project/
├── ai_service/
│   ├── __init__.py
│   └── openai_client.py
├── main.py
├── test_ai.py
├── .env                 # OPENAI_API_KEY=tu_clave_api  (NO subir a GitHub)
├── requirements.txt     # openai, python-dotenv, fastapi, uvicorn
└── README.md
```

## Apéndice C — Índice rápido de imágenes

| # | Tipo | Contenido | Sección |
| --- | --- | --- | --- |
| 1 | Diagrama | Arquitectura (Usuario → Backend → openai_client.py → API OpenAI → JSON → App) | 2 |
| 2 | Árbol de carpetas | `coworking-project/` | 3 · Paso 1 |
| 3 | Tabla | Qué representa cada archivo | 3 · Paso 1 |
| 4–5 | Bash | `pip install openai python-dotenv` / `pip install fastapi uvicorn` | 3 · Paso 2 |
| 6 | env | `OPENAI_API_KEY=tu_clave_api` | 3 · Paso 3 |
| 7 | Texto | contenido de `requirements.txt` | 3 · Paso 4 |
| 8 | Bash | `pip install -r requirements.txt` | 3 · Paso 4 |
| 9 | Tabla | Las 3 funciones y su objetivo | 4 |
| 10 | Python | imports | 4.1 |
| 11–12 | Python | dict y lista de dicts de ejemplo | 4.1 |
| 13 | Python | cliente OpenAI | 4.2 |
| 14–16 | Python | firma `recommend_space`, `user_preferences`, `available_spaces` | 5 |
| 17 | Python | prompt de `recommend_space` | 5.1 |
| 18–19 | Python / texto | ejemplo f-string y resultado | 5.1 A |
| 20 | Python | `.get()` | 5.1 B |
| 21–22 | Python / JSON | `json.dumps` y su salida | 5.1 C |
| 23–24 | prompt / JSON | formato de respuesta pedido y ejemplo | 5.2 |
| 25 | Python | llamada a la API | 5.3 |
| 26–29 | Python | parseo y retorno | 5.4 |
| 30–31 | Python | firma `generate_space_description` y ejemplo | 6 |
| 32–34 | Python | prompt, llamada, retorno | 6.1–6.3 |
| 35–36 | Python | firma `analyze_booking_pattern` y `usage_data` | 7 |
| 37–38 | Python | prompt y `usage_data[:20]` | 7.1 |
| 39–40 | Tabla / JSON | campos y ejemplo de respuesta | 7.2 |
| 41–42 | Python | llamada y retorno | 7.3 |
| 43–44 | Python | `async def` vs llamada síncrona | 8 (corrección) |
| 45 | Python | `asyncio.run(main())` | 8 (pruebas) |
| 46 | Checklist | Lista de actividades (10 tareas) | Final |
