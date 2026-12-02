"""Demostración en vivo del sistema: imagen -> YOLOv8s -> JSON -> LoRA -> validador -> aviso.

Toma el código de las celdas de cuadernos/1_detector_y_lora.ipynb para no duplicarlo. Solo lee el cuaderno: no lo modifica.
Uso: python demo/demo_epp.py  (detector: modelos/detector_optuna.pt si existe; si no, modelos/detector_avance2.pt)
"""
import gc, glob, json, os, random, re, shutil, sys, time

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
CUADERNOS = os.path.join(RAIZ, "cuadernos")
MODELOS = os.path.join(RAIZ, "modelos")
PUERTO = 7860

os.environ.update({"USE_TF": "0", "MPLBACKEND": "Agg", "TOKENIZERS_PARALLELISM": "false", "GRADIO_ANALYTICS_ENABLED": "False"})
sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)


def cargar():
    """Prepara detector, adaptador y funciones. Devuelve el espacio de nombres con analizar()."""
    import numpy as np, pandas as pd, matplotlib.pyplot as plt, torch, transformers
    from peft import PeftModel
    from ultralytics import YOLO

    os.chdir(CUADERNOS)
    celdas = {c["id"]: "".join(c["source"]) for c in json.load(open("1_detector_y_lora.ipynb", encoding="utf-8"))["cells"]}
    clases = ["Hardhat", "Mask", "NO-Hardhat", "NO-Mask", "NO-Safety Vest", "Person", "Safety Cone", "Safety Vest", "machinery", "vehicle"]
    g = dict(os=os, re=re, sys=sys, json=json, time=time, gc=gc, random=random, shutil=shutil, np=np, pd=pd, plt=plt, torch=torch,
             transformers=transformers, SEMILLA=42, GPU=torch.cuda.is_available(), DISPOSITIVO="cuda" if torch.cuda.is_available() else "cpu",
             DIR_PPE=MODELOS, RUTA_YAML=None, RUTA_JSON_TEST="detecciones_epp_test.json",
             DIR_LORA=os.path.join(MODELOS, "lora_qwen05"), CLASES=clases, CSS="", dir_test="", display=lambda x: None)

    salida = sys.stdout
    sys.stdout = open(os.devnull, "w", encoding="utf-8")
    try:
        for k in ["a2-resumen", "a2-plantilla", "a2-pruebas", "a2-generador"]:
            exec(celdas[k], g)
        carga = celdas["a2-llm-carga"].replace("llm_base = cargar_base()", "llm_base = None")
        exec(re.sub(r'^print\(f"\{NOMBRE_LLM\}.*$', "", carga, flags=re.M), g)
        exec(celdas["a2-validador"].split("filas_val = []")[0], g)
        exec(celdas["a2-sistema"].split("# Una imagen de prueba por nivel")[0], g)
    finally:
        sys.stdout = salida
    optuna_pt = os.path.join(MODELOS, "detector_optuna.pt")
    ruta = os.environ.get("DETECTOR") or (optuna_pt if os.path.exists(optuna_pt) else os.path.join(MODELOS, "detector_avance2.pt"))
    print("Detector:", os.path.relpath(ruta, RAIZ))
    g["detector"] = YOLO(ruta)
    g["modelo_final"] = PeftModel.from_pretrained(g["cargar_base"](), g["DIR_LORA"]).to(g["DISPOSITIVO"]).eval()
    return g


def interfaz(g):
    import gradio as gr
    analizar = g["analizar"]

    def analizar_gradio(imagen_rgb):
        if imagen_rgb is None:
            raise gr.Error("Primero elige una imagen.")
        t0 = time.time()
        anotada, s, aviso, origen = analizar(imagen_rgb[..., ::-1])   # Gradio entrega RGB; YOLO espera BGR
        print(f"{time.strftime('%H:%M:%S')} {time.time() - t0:.1f} s | {s['nivel_riesgo']} | {origen} | {aviso}")
        return anotada, s, aviso, origen

    ejemplos = sorted(glob.glob(os.path.join(AQUI, "ejemplos", "*.jpg")))
    return gr.Interface(fn=analizar_gradio, inputs=gr.Image(type="numpy", label="Foto de la obra"),
                        outputs=[gr.Image(label="Detecciones"), gr.JSON(label="JSON del detector"),
                                 gr.Textbox(label="Aviso para el supervisor"), gr.Textbox(label="Origen del aviso")],
                        examples=[[e] for e in ejemplos], cache_examples=False, flagging_mode="never",
                        title="Detección de EPP en obra", description="Alerta para revisión humana. No es un dictamen legal.",
                        submit_btn="Analizar", clear_btn="Limpiar", api_name="analizar_gradio")


if __name__ == "__main__":
    t0 = time.time()
    print("Cargando detector y LoRA...")
    g = cargar()
    prueba = sorted(glob.glob(os.path.join(AQUI, "ejemplos", "*.jpg")))
    if prueba:   # Calienta la GPU para que el primer clic del salón no sea lento
        _, s, aviso, origen = g["analizar"](prueba[0])
        print(f"Prueba inicial: {s['nivel_riesgo']} | {origen} | {aviso}")
    print(f"Listo en {time.time() - t0:.0f} s. Abrir http://localhost:{PUERTO}")
    interfaz(g).launch(server_name="127.0.0.1", server_port=PUERTO, inbrowser=False, quiet=False,
                       share=os.environ.get("COMPARTIR") == "1")  # link público de Gradio (72 h) para abrirla desde otra red
