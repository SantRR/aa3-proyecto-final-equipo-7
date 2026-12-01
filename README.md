# Detección automática de EPP en obras de construcción · Equipo 7

Proyecto integrador de IN1042 · Aprendizaje Automático III (Universidad Iberoamericana, Otoño 2026, grupo A7).

**Integrantes:** Edgar Ivan Galvez Ortega ([@0mudkip](https://github.com/0mudkip)) y Santiago Romo Rubio ([@SantRR](https://github.com/SantRR)).

## Qué hace el producto

A partir de una fotografía de una obra, el sistema:

1. **detecta** a las personas, su equipo de protección personal (casco, chaleco, cubrebocas), la ausencia de ese equipo, conos, maquinaria y vehículos con un **YOLOv8s** ajustado (10 clases);
2. **resume** las detecciones en un JSON con un **nivel de riesgo** (BAJO, REVISAR, MEDIO o ALTO) que deciden reglas explícitas;
3. **redacta** un aviso breve en español para el supervisor con **Qwen2.5-0.5B-Instruct + un adaptador LoRA**;
4. **valida** el aviso: solo se entrega si es idéntico a una redacción correcta para ese JSON; si no, se entrega una plantilla.

El aviso es una alerta para revisión humana, **no un dictamen**.

![Demo](demo/captura_demo.png)

## Resultados principales (82 imágenes de prueba, usadas una sola vez)

| Módulo | Resultado |
|---|---|
| Detector YOLOv8s (Avance 2, 100 épocas) | mAP@0.5 = 0.820 · mAP@0.5:0.95 = 0.524 · precisión 0.903 · recall 0.754 |
| Detector ajustado con Optuna (Tercer Parcial) | Empate: mAP@0.5 = 0.819 · mAP@0.5:0.95 = 0.5245 · precisión 0.907 · recall 0.767 (NO-Hardhat 0.634). El control con 10 épocas más y los hiperparámetros originales empeora a 0.510 |
| Avisos fieles al JSON (LoRA, salida directa) | 98 % en los 82 JSON reales · 80 % en 30 casos difíciles (solo *prompt*: 0-7 %) |
| Sistema completo | nivel de riesgo igual al de las etiquetas en 73 de 82 imágenes · 2.5 s por imagen en GTX 1660 SUPER |

Reporte técnico: [`reporte/AA3_Proyecto_Final_Equipo_7.pdf`](reporte/AA3_Proyecto_Final_Equipo_7.pdf) · Presentación: [`presentacion/AA3_Presentacion_Final_Equipo_7.pdf`](presentacion/AA3_Presentacion_Final_Equipo_7.pdf)

## Contenido

| Ruta | Qué es |
|---|---|
| `cuadernos/1_detector_y_lora.ipynb` | Avance 1 y 2, ejecutado: datos, entrenamiento y evaluación del detector, reglas, generador de pares, ajuste LoRA, línea base, validador y sistema completo |
| `cuadernos/2_optuna_detector.ipynb` | Tercer Parcial, ejecutado: búsqueda con Optuna, control, elección y prueba |
| `cuadernos/detecciones_epp_test.json` | Detecciones del detector sobre las 82 imágenes de prueba (entrada de la prueba A del módulo de lenguaje) |
| `cuadernos/revision_30_pares.md` | Revisión manual de 30 pares de entrenamiento |
| `modelos/detector_avance2.pt` | YOLOv8s del Avance 2 (22.5 MB) |
| `modelos/detector_optuna.pt` | YOLOv8s elegido por Optuna (22.5 MB) |
| `modelos/lora_qwen05/` | Adaptador LoRA (4.4 MB); el modelo base se descarga de Hugging Face |
| `resultados/` | Tablas de resultados en CSV |
| `demo/` | Aplicación de demostración con Gradio, ejemplos y captura |
| `reporte/` | Reporte en Markdown, figuras, estilo y el script que arma el PDF |
| `presentacion/` | Presentación en PDF |

## Cómo instalar

Python 3.11 y una GPU NVIDIA con 6 GB (se usó una GTX 1660 SUPER; también corre en CPU, más lento).

```bash
conda create -n epp python=3.11 -y && conda activate epp
pip install torch==2.5.1 torchvision==0.20.1 --index-url https://download.pytorch.org/whl/cu121
pip install ultralytics==8.4.155 transformers peft accelerate optuna kagglehub gradio pandas matplotlib jupyter nbconvert
```

Para descargar los datos con `kagglehub` hace falta una cuenta de Kaggle y su `kaggle.json` en `~/.kaggle/`.

## De dónde salen los datos

[Construction Site Safety Image Dataset](https://www.kaggle.com/datasets/snehilsanyal/construction-site-safety-image-dataset-roboflow) (Sanyal, 2023; exportado de Roboflow Universe, licencia CC BY 4.0): 2,801 imágenes y 38,352 cajas en 10 clases, con la partición original (2,605 entrenamiento, 114 validación, 82 prueba). Los cuadernos lo descargan solos con `kagglehub.dataset_download(...)`. Los pares JSON → aviso del módulo de lenguaje son sintéticos y los genera el cuaderno 1 (semilla 42).

## Cómo reproducir los resultados

Desde la carpeta `cuadernos/`, en este orden:

1. **`1_detector_y_lora.ipynb`** (Avance 1 y 2). Las celdas del Avance 1 corrieron en otra máquina; las del Avance 2 reentrenan el detector hasta 100 épocas (≈ 3.3 h en GTX 1660 SUPER) y el adaptador LoRA (≈ 3 h). Si `modelos/detector_avance2.pt` o el adaptador ya existen, se reutilizan. *Nota:* el cuaderno se escribió con la estructura de carpetas original (`modelos/ppe/best.pt`, `modelos/ppe/lora_qwen05`); para reentrenar desde cero, apunte `DIR_PPE` a `../modelos`.
2. **`2_optuna_detector.ipynb`** (Tercer Parcial). Continúa el ajuste del detector desde `modelos/detector_avance2.pt` con 10 intentos de Optuna de 10 épocas cada uno (≈ 4-5 h). La búsqueda se guarda en `runs/optuna_detector.db`: si se interrumpe, se retoma donde quedó. Al final evalúa una sola vez, en prueba, el detector del Avance 2, el control y el elegido, y guarda `modelos/detector_optuna.pt` y las tablas de `resultados/`.

Para reconstruir el reporte en PDF: `python reporte/construir.py` (requiere pandoc y Google Chrome).

## Aplicación de demostración

```bash
python demo/demo_epp.py
```

Abre `http://localhost:7860`, elija una de las cinco imágenes de ejemplo o suba una foto, y pulse **Analizar**. Usa `modelos/detector_optuna.pt` si existe (o el detector que indique la variable de entorno `DETECTOR`) y el adaptador LoRA. Muestra las detecciones, el JSON, el aviso y si el aviso salió de LoRA o de la plantilla. La primera vez descarga Qwen2.5-0.5B-Instruct (≈ 1 GB). Detalles de la exposición en [`demo/LEEME.md`](demo/LEEME.md).

**Probado en otra máquina.** Edgar corrió la cadena completa con las 5 imágenes de ejemplo en una RTX 4070 SUPER ([`resultados/reproduccion_rtx4070.md`](resultados/reproduccion_rtx4070.md)). Con el detector del Avance 2, las 5 dan lo que dice `demo/LEEME.md`. Con el de Optuna, que es el que se carga por defecto, la imagen 4 (andamio) da REVISAR en lugar de BAJO; para mostrar BAJO en la exposición, corra la demo con `DETECTOR=modelos/detector_avance2.pt`. Tarda de 0.7 a 3 s por imagen, casi igual que en la GTX 1660 SUPER, porque lo que más tarda es generar el aviso.

## Limitaciones

- El recall de la clase **NO-Hardhat** es de 0.61: cerca de 4 de cada 10 personas sin casco no se detectan. Un aviso BAJO no garantiza que no haya infracciones.
- Los datos no son de obras mexicanas y la prueba es pequeña (82 imágenes).
- El sistema cuenta por imagen, no por trabajador, y no mide distancias a la maquinaria.
- La gravedad de la multa es una escala propia del equipo, sin validez legal.
