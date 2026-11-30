# Demo en vivo

## Antes de la clase

1. Conéctate a `pc-uni` con VS Code por SSH.
2. Abre una terminal en `Machine learning III` y ejecuta:

   ```
   .\notmd\demo\iniciar_demo.bat
   ```

   Si ya estaba corriendo, solo avisa. Si no, carga los modelos en unos 20 segundos.
3. En la pestaña **Puertos** de VS Code, agrega el puerto `7860`.
4. En la laptop, abre `http://localhost:7860`.
5. Haz una prueba con un ejemplo antes de que te toque.

Si la pestaña Puertos no funciona, ejecuta esto en una terminal de la laptop y deja esa ventana abierta:

```
ssh -L 7860:127.0.0.1:7860 pc-uni
```

## Durante la exposición

Haz clic en una miniatura y luego en **Analizar**. Cada imagen tarda de 2 a 4 segundos.

| Miniatura | Qué mostrar |
|---|---|
| 1. Excavadora | ALTO: sin casco cerca de maquinaria |
| 2. Dos personas con casco | MEDIO: tienen casco, pero no chaleco |
| 3. Excavadoras en terreno | REVISAR: no se pudo verificar el casco, así que pide revisión humana |
| 4. Andamio | BAJO: casco y chaleco verificados |
| 5. Persona con camisa amarilla | **Origen: plantilla.** El validador rechaza el aviso de LoRA y entrega la plantilla |

También puedes subir otra foto, pero el resultado no está ensayado.

En la imagen 5, la persona lleva una camisa de alta visibilidad y el sistema reporta «sin chaleco». Eso coincide con las etiquetas del conjunto de datos, por si te lo preguntan.

## Si algo falla

- **La página no abre:** vuelve a ejecutar `iniciar_demo.bat` y revisa que el puerto siga en la pestaña Puertos.
- **Se cae la conexión o la red del salón:** abre `respaldo_demo.html` en la laptop. Son capturas reales y no necesitan internet. Descárgalo antes de la clase.
- **Detalles del error:** están en `notmd\demo\demo.log`.

## Después de la clase

```
.\notmd\demo\detener_demo.bat
```

Esto libera los 2.3 GB que la demo ocupa en la GPU.
