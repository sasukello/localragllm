# Frontend - Local LLM RAG Chat

Interfaz web estilo ChatGPT para interactuar con tu sistema RAG local.

## 🚀 Características

- 💬 Interfaz de chat intuitiva estilo ChatGPT
- 📁 Carga de PDFs directamente desde la interfaz
- 💾 Historial de conversaciones persistente
- 🔍 Visualización de fuentes consultadas
- 🎨 Tema oscuro elegante
- ⚡ Respuestas en tiempo real
- 📱 Diseño responsive

## 🛠️ Tecnologías

- **React 18** con TypeScript
- **Vite** para desarrollo rápido
- **Tailwind CSS** para estilos
- **Lucide React** para iconos
- **React Markdown** para renderizar respuestas
- **Axios** para peticiones HTTP

## 📦 Instalación

```bash
# Desde la carpeta del proyecto principal
cd frontend

# Instalar dependencias
npm install

# Iniciar en modo desarrollo
npm run dev
```

## 🔧 Configuración

El frontend se conecta automáticamente al backend en `http://localhost:8000`. 
Si tu API está en otro puerto, modifica `vite.config.ts`:

```typescript
proxy: {
  '/api': {
    target: 'http://localhost:8000', // Cambia el puerto aquí
    changeOrigin: true,
  }
}
```

## 🎯 Uso

1. **Nueva conversación**: Click en el botón "Nueva conversación"
2. **Cargar PDF**: Click en "Cargar PDF" en la barra lateral
3. **Hacer preguntas**: Escribe tu pregunta y presiona Enter
4. **Ver fuentes**: Las respuestas incluyen las fuentes consultadas

## 🏗️ Estructura

```
frontend/
├── src/
│   ├── components/      # Componentes React
│   │   ├── Chat.tsx    # Componente principal del chat
│   │   ├── Sidebar.tsx # Barra lateral
│   │   └── MessageList.tsx # Lista de mensajes
│   ├── services/       # Servicios de API
│   │   └── api.ts     # Cliente API
│   ├── styles/        # Estilos CSS
│   └── App.tsx       # Componente principal
├── public/           # Archivos estáticos
└── package.json     # Dependencias
```

## 🔄 Scripts

- `npm run dev` - Inicia el servidor de desarrollo
- `npm run build` - Construye para producción
- `npm run preview` - Vista previa de producción

## 🎨 Personalización

### Colores
Los colores están definidos en `tailwind.config.js`:

```javascript
colors: {
  'chat-bg': '#343541',      // Fondo principal
  'sidebar-bg': '#202123',   // Fondo sidebar
  'accent': '#10A37F',       // Color de acento
}
```

### Componentes
Cada componente está en su archivo separado para fácil modificación:
- `Chat.tsx` - Lógica del chat
- `MessageList.tsx` - Renderizado de mensajes
- `Sidebar.tsx` - Navegación y gestión de archivos

## 📸 Screenshots

La interfaz se ve similar a ChatGPT con:
- Barra lateral izquierda para conversaciones
- Área principal de chat
- Input inferior para escribir preguntas
- Indicador de estado del sistema

## 🐛 Solución de problemas

### El frontend no se conecta al backend
- Verifica que el backend esté corriendo en el puerto 8000
- Revisa la consola del navegador para errores
- Asegúrate de que CORS esté configurado en el backend

### Los estilos no se cargan
- Ejecuta `npm install` nuevamente
- Verifica que Tailwind CSS esté instalado
- Revisa que `postcss.config.js` exista

### Error al cargar PDFs
- Verifica el tamaño máximo permitido en el backend
- Asegúrate de que el endpoint `/api/documents/upload` esté activo
- Revisa los permisos de la carpeta `data/raw_pdfs`










