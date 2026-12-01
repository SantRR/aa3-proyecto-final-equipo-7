# Reproducción del sistema completo en otra máquina

Prueba de Edgar Ivan Galvez Ortega (1 de diciembre de 2026). Se corrió la cadena completa de `demo/demo_epp.py` (detector → reglas → JSON → Qwen2.5-0.5B + LoRA → validador) sobre las 5 imágenes de `demo/ejemplos/`, en una computadora distinta a la que se usó para entrenar.

**Máquina:** NVIDIA GeForce RTX 4070 SUPER · PyTorch 2.6.0 (CUDA 12.4) · Windows 11.
**Cómo se midió:** después de una imagen de calentamiento, cada imagen se analizó 3 veces y se reporta la mediana del tiempo total (detección, generación del aviso y validación).

## Con el detector del Avance 2 (`modelos/detector_avance2.pt`)

| Imagen | Esperado (`demo/LEEME.md`) | Nivel obtenido | Origen del aviso | Segundos |
|---|---|---|---|---|
| 1_alto.jpg | ALTO | ALTO | LoRA | 2.23 |
| 2_medio.jpg | MEDIO | MEDIO | LoRA | 1.66 |
| 3_revisar.jpg | REVISAR | REVISAR | LoRA | 1.61 |
| 4_bajo.jpg | BAJO | BAJO | LoRA | 0.88 |
| 5_respaldo.jpg | plantilla | MEDIO | plantilla | 0.74 |

Las 5 coinciden con lo que describe `demo/LEEME.md`, incluido el rechazo del validador en la imagen 5.

## Con el detector de Optuna (`modelos/detector_optuna.pt`, el que la demo carga por defecto)

| Imagen | Esperado (`demo/LEEME.md`) | Nivel obtenido | Origen del aviso | Segundos |
|---|---|---|---|---|
| 1_alto.jpg | ALTO | ALTO | LoRA | 2.95 |
| 2_medio.jpg | MEDIO | MEDIO | LoRA | 1.67 |
| 3_revisar.jpg | REVISAR | REVISAR | LoRA | 1.64 |
| 4_bajo.jpg | BAJO | **REVISAR** | LoRA | 1.68 |
| 5_respaldo.jpg | plantilla | MEDIO | plantilla | 0.87 |

En la imagen 4 (andamio), el detector de Optuna no pudo verificar el casco ni el chaleco de 1 de los 3 trabajadores, así que el sistema pide revisión humana en lugar de dar BAJO. No es un error de la cadena: las reglas hacen lo que deben con esas detecciones. Pero la tabla de `demo/LEEME.md` se armó con el detector del Avance 2 (las capturas de respaldo son del 5 de noviembre, antes de Optuna). Para que la imagen 4 muestre BAJO en la exposición, hay que correr la demo con `DETECTOR=modelos/detector_avance2.pt`; si no, hay que decir que con el detector de Optuna sale REVISAR.

## Tiempo por imagen

De 0.7 a 3 s por imagen en la RTX 4070 SUPER, en el mismo rango que reporta el reporte para la GTX 1660 SUPER (de 1.3 a 3 s). La mayor parte del tiempo es la generación del aviso, que avanza token por token y casi no aprovecha la GPU más grande; por eso el tiempo depende sobre todo de lo largo que sea el aviso.
