# Aplicación de demostración

Interfaz en Gradio que ejecuta el sistema completo con los modelos entrenados: imagen → YOLOv8s → reglas → JSON → Qwen2.5-0.5B + LoRA → validador → aviso.

![Captura](captura_demo.png)

## Cómo correrla

Desde la raíz del repositorio, con el entorno del README instalado:

```bash
python demo/demo_epp.py
```

Cuando imprima `Listo ... Abrir http://localhost:7860`, abra esa dirección en el navegador. La primera vez descarga Qwen2.5-0.5B-Instruct (≈ 1 GB) de Hugging Face. Con GPU tarda unos 30 s en cargar y de 1.3 a 3 s por imagen; también corre en CPU (`CUDA_VISIBLE_DEVICES=-1`), más lento.

Para abrirla desde otra computadora u otra red (por ejemplo, la laptop en el salón mientras la demo corre en la PC con GPU), arránquela con `COMPARTIR=1` (en PowerShell: `$env:COMPARTIR='1'; python demo/demo_epp.py`). Gradio imprime un enlace público `https://….gradio.live` que funciona mientras el proceso siga abierto (hasta 72 h). Cualquiera con el enlace puede usar la demo: no lo publique y cierre el proceso al terminar.

Detector usado: `modelos/detector_optuna.pt` si existe; si no, `modelos/detector_avance2.pt`. Para forzar otro: `DETECTOR=modelos/detector_avance2.pt python demo/demo_epp.py`.

## Durante la exposición

Haga clic en una miniatura y luego en **Analizar**.

| Miniatura | Qué mostrar |
|---|---|
| 1. Excavadora | ALTO: sin casco cerca de maquinaria |
| 2. Dos personas con casco | MEDIO: tienen casco, pero no chaleco |
| 3. Excavadoras en terreno | REVISAR: no se pudo verificar el casco, así que pide revisión humana |
| 4. Andamio | BAJO: casco y chaleco verificados |
| 5. Persona con camisa amarilla | **Origen: plantilla.** El validador rechaza el aviso de LoRA y entrega la plantilla |

En la imagen 5, la persona lleva una camisa de alta visibilidad y el sistema reporta «sin chaleco»; eso coincide con las etiquetas del conjunto de datos.

## Si algo falla

`respaldo_demo.html` tiene capturas reales del sistema y no necesita internet ni GPU: ábralo en el navegador.
