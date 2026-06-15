# 🎨 Características del Frontend

## Interfaz Principal

La interfaz web está diseñada para ser intuitiva y familiar, similar a ChatGPT:

### 🎯 Componentes Principales

#### 1. **Barra Lateral (Sidebar)**
- **Nueva conversación**: Botón prominente para iniciar chat nuevo
- **Cargar PDF**: Función drag & drop o click para subir documentos
- **Historial**: Lista de conversaciones anteriores
- **Gestión**: Opción para eliminar conversaciones

#### 2. **Área de Chat**
- **Mensajes del usuario**: Alineados a la derecha con icono de usuario
- **Respuestas del sistema**: Alineadas a la izquierda con icono de bot
- **Fuentes**: Cada respuesta muestra los documentos consultados
- **Markdown**: Soporte completo para formato de texto enriquecido

#### 3. **Input de Mensaje**
- **Textarea autoajustable**: Crece con el contenido
- **Envío con Enter**: Shift+Enter para nueva línea
- **Indicador de carga**: Spinner mientras se procesa

### 🌈 Esquema de Colores

```css
/* Tema oscuro inspirado en ChatGPT */
--chat-bg: #343541;        /* Fondo principal */
--sidebar-bg: #202123;     /* Barra lateral */
--message-bg: #444654;     /* Mensajes del asistente */
--hover-bg: #2A2B32;       /* Estados hover */
--accent: #10A37F;         /* Color de acento (verde) */
--text-primary: #ECECF1;   /* Texto principal */
--text-secondary: #C5C5D2; /* Texto secundario */
```

### 📱 Características Responsive

- **Desktop (>1024px)**: Sidebar visible, chat centrado
- **Tablet (768-1024px)**: Sidebar colapsable
- **Mobile (<768px)**: Sidebar oculto por defecto, diseño vertical

### ⚡ Funcionalidades Especiales

#### 1. **Visualización de Fuentes**
```jsx
// Cada respuesta incluye:
{
  filename: "documento.pdf",
  score: 0.89,  // Relevancia 89%
  content_preview: "Fragmento del texto..."
}
```

#### 2. **Persistencia Local**
- Conversaciones guardadas en `localStorage`
- Recuperación automática al recargar
- Sin necesidad de login

#### 3. **Indicadores de Estado**
- 🟢 Verde: Sistema conectado y funcionando
- 🟡 Amarillo: Conectando...
- 🔴 Rojo: Sistema offline

### 🔧 Personalización Fácil

#### Cambiar colores:
```javascript
// tailwind.config.js
colors: {
  'accent': '#YOUR_COLOR',  // Tu color preferido
}
```

#### Modificar comportamiento:
```typescript
// src/services/api.ts
const API_BASE_URL = '/api';  // Cambiar URL base
const TIMEOUT = 30000;        // Timeout en ms
```

### 🚀 Flujo de Usuario

1. **Inicio**: Página de bienvenida con botón "Nueva conversación"
2. **Carga PDF**: Arrastra o selecciona archivos PDF
3. **Pregunta**: Escribe tu consulta en el input
4. **Respuesta**: 
   - Texto generado por el LLM
   - Fuentes consultadas con scores
   - Opción de hacer preguntas de seguimiento
5. **Historial**: Todas las conversaciones se guardan automáticamente

### 📊 Métricas de Rendimiento

- **Time to First Byte**: <500ms
- **Carga inicial**: <2s
- **Respuesta de chat**: Depende del LLM (típicamente 2-10s)
- **Bundle size**: <500KB gzipped

### 🔐 Seguridad

- **Sin datos sensibles en frontend**: Todo procesado en backend
- **CORS configurado**: Solo dominios permitidos
- **Sanitización**: Markdown renderizado de forma segura
- **Sin cookies de tracking**: Privacidad respetada

### 🎭 Estados de la Interfaz

#### Estado Inicial
- Mensaje de bienvenida
- Botón CTA prominente
- Indicador de conexión

#### Estado de Chat Activo
- Mensajes en tiempo real
- Scroll automático
- Input siempre visible

#### Estado de Carga
- Spinner animado
- Input deshabilitado
- Mensaje "Pensando..."

#### Estado de Error
- Mensaje claro de error
- Opción de reintentar
- Sugerencias de solución

### 🛠️ Extensiones Futuras

- [ ] Modo claro/oscuro
- [ ] Exportar conversaciones
- [ ] Búsqueda en historial
- [ ] Compartir respuestas
- [ ] Soporte multiidioma
- [ ] Atajos de teclado
- [ ] Voice input
- [ ] Gráficos y visualizaciones










