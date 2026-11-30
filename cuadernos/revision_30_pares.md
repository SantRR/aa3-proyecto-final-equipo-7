# Revisión manual de los 30 pares

Comprueba en cada par: trabajadores = `personas`; riesgos = `sin_casco` + `sin_chaleco`; gravedad según `nivel_riesgo` (ALTO: alta; MEDIO: media; REVISAR: revisión humana; BAJO: no se prevé multa); el cubrebocas se menciona aparte y no suma.

**1.** `{"personas": 2, "con_casco": 2, "maquinaria": 5, "vehiculos": 2, "conos": 10, "nivel_riesgo": "BAJO"}`

→ Hay 2 trabajadores sin riesgos de casco ni chaleco. No se prevé multa.

**2.** `{"personas": 5, "con_casco": 3, "casco_sin_verificar": 2, "con_chaleco": 1, "maquinaria": 5, "vehiculos": 4, "conos": 3, "nivel_riesgo": "REVISAR"}`

→ La revisión encontró 5 trabajadores sin riesgos confirmados, pero a 2 no se les pudo verificar el casco. Hace falta revisión humana antes de valorar una multa.

**3.** `{"personas": 6, "con_casco": 4, "sin_casco": 2, "con_chaleco": 1, "vehiculos": 1, "conos": 6, "nivel_riesgo": "ALTO"}`

→ Se detectaron 6 trabajadores con 2 riesgos: 2 sin casco, cerca de maquinaria o vehículos. Es posible una multa de gravedad alta.

**4.** `{"personas": 5, "con_casco": 1, "casco_sin_verificar": 4, "con_chaleco": 3, "conos": 1, "nivel_riesgo": "REVISAR"}`

→ Hay 5 trabajadores sin riesgos confirmados, pero a 4 no se les pudo verificar el casco. Debe haber revisión humana antes de valorar una multa.

**5.** `{"personas": 5, "con_casco": 5, "con_chaleco": 3, "conos": 3, "nivel_riesgo": "BAJO"}`

→ Se detectaron 5 trabajadores sin riesgos de casco ni chaleco. No se prevé multa.

**6.** `{"personas": 2, "con_casco": 1, "casco_sin_verificar": 1, "con_chaleco": 3, "sin_cubrebocas": 2, "vehiculos": 2, "nivel_riesgo": "REVISAR"}`

→ Se detectaron 2 trabajadores sin riesgos confirmados, pero a 1 no se le pudo verificar el casco. Se requiere revisión humana antes de valorar una multa. Además, 2 sin cubrebocas (no cuenta para la multa).

**7.** `{"personas": 6, "con_casco": 4, "sin_casco": 2, "con_chaleco": 3, "sin_cubrebocas": 1, "nivel_riesgo": "MEDIO"}`

→ La revisión encontró 6 trabajadores con 2 riesgos: 2 sin casco. Podría aplicar una multa de gravedad media. También hay 1 sin cubrebocas, que no cuenta para la multa.

**8.** `{"personas": 5, "con_casco": 2, "casco_sin_verificar": 3, "con_chaleco": 3, "sin_chaleco": 1, "vehiculos": 4, "conos": 1, "nivel_riesgo": "MEDIO"}`

→ La revisión encontró 5 trabajadores con 1 riesgo: 1 sin chaleco. Podría aplicar una multa de gravedad media.

**9.** `{"personas": 3, "con_casco": 3, "con_chaleco": 3, "maquinaria": 2, "vehiculos": 1, "conos": 6, "nivel_riesgo": "BAJO"}`

→ Se detectaron 3 trabajadores sin riesgos de casco ni chaleco. No se prevé multa.

**10.** `{"personas": 2, "con_casco": 5, "con_chaleco": 2, "maquinaria": 5, "conos": 1, "nivel_riesgo": "BAJO"}`

→ La revisión encontró 2 trabajadores sin riesgos de casco ni chaleco. No se prevé multa.

**11.** `{"personas": 7, "con_casco": 5, "casco_sin_verificar": 2, "con_chaleco": 6, "maquinaria": 2, "conos": 10, "nivel_riesgo": "REVISAR"}`

→ Se detectaron 7 trabajadores sin riesgos confirmados, pero a 2 no se les pudo verificar el casco. Se requiere revisión humana antes de valorar una multa.

**12.** `{"maquinaria": 1, "conos": 1, "nivel_riesgo": "BAJO"}`

→ No se detectaron trabajadores ni riesgos. No se prevé multa.

**13.** `{"personas": 13, "con_casco": 4, "sin_casco": 5, "casco_sin_verificar": 4, "con_chaleco": 2, "sin_chaleco": 6, "sin_cubrebocas": 7, "maquinaria": 1, "conos": 6, "nivel_riesgo": "ALTO"}`

→ Hay 13 trabajadores con 11 riesgos: 5 sin casco y 6 sin chaleco, cerca de maquinaria o vehículos. Existe la posibilidad de una multa de gravedad alta. Se observó a 7 sin cubrebocas, que no cuenta para la multa.

**14.** `{"personas": 4, "con_casco": 1, "casco_sin_verificar": 3, "con_chaleco": 4, "maquinaria": 3, "conos": 1, "nivel_riesgo": "REVISAR"}`

→ La revisión encontró 4 trabajadores sin riesgos confirmados, pero a 3 no se les pudo verificar el casco. Hace falta revisión humana antes de valorar una multa.

**15.** `{"personas": 10, "con_casco": 7, "sin_casco": 3, "con_chaleco": 4, "maquinaria": 1, "vehiculos": 1, "nivel_riesgo": "ALTO"}`

→ La revisión encontró 10 trabajadores con 3 riesgos: 3 sin casco, cerca de maquinaria o vehículos. Podría aplicar una multa de gravedad alta.

**16.** `{"personas": 2, "con_casco": 2, "con_chaleco": 1, "sin_cubrebocas": 2, "maquinaria": 2, "vehiculos": 2, "nivel_riesgo": "BAJO"}`

→ La revisión encontró 2 trabajadores sin riesgos de casco ni chaleco. No se prevé multa. También hay 2 sin cubrebocas, que no cuenta para la multa.

**17.** `{"personas": 3, "con_casco": 2, "casco_sin_verificar": 1, "con_chaleco": 1, "sin_chaleco": 2, "vehiculos": 2, "nivel_riesgo": "MEDIO"}`

→ La revisión encontró 3 trabajadores con 2 riesgos: 2 sin chaleco. Podría aplicar una multa de gravedad media.

**18.** `{"personas": 2, "con_casco": 2, "con_chaleco": 1, "conos": 6, "nivel_riesgo": "BAJO"}`

→ La revisión encontró 2 trabajadores sin riesgos de casco ni chaleco. No se prevé multa.

**19.** `{"personas": 4, "sin_casco": 3, "casco_sin_verificar": 1, "con_chaleco": 2, "sin_cubrebocas": 4, "vehiculos": 1, "nivel_riesgo": "ALTO"}`

→ La revisión encontró 4 trabajadores con 3 riesgos: 3 sin casco, cerca de maquinaria o vehículos. Podría aplicar una multa de gravedad alta. También hay 4 sin cubrebocas, que no cuenta para la multa.

**20.** `{"personas": 3, "sin_casco": 3, "sin_chaleco": 2, "maquinaria": 2, "vehiculos": 1, "conos": 3, "nivel_riesgo": "ALTO"}`

→ Hay 3 trabajadores con 5 riesgos: 3 sin casco y 2 sin chaleco, cerca de maquinaria o vehículos. Existe la posibilidad de una multa de gravedad alta.

**21.** `{"personas": 2, "con_casco": 2, "sin_chaleco": 2, "nivel_riesgo": "MEDIO"}`

→ Se detectaron 2 trabajadores con 2 riesgos: 2 sin chaleco. Es posible una multa de gravedad media.

**22.** `{"personas": 8, "casco_sin_verificar": 8, "con_chaleco": 1, "sin_chaleco": 1, "sin_cubrebocas": 4, "maquinaria": 2, "nivel_riesgo": "MEDIO"}`

→ La revisión encontró 8 trabajadores con 1 riesgo: 1 sin chaleco. Podría aplicar una multa de gravedad media. También hay 4 sin cubrebocas, que no cuenta para la multa.

**23.** `{"personas": 1, "con_casco": 1, "maquinaria": 1, "conos": 10, "nivel_riesgo": "BAJO"}`

→ Se detectó 1 trabajador sin riesgos de casco ni chaleco. No se prevé multa.

**24.** `{"personas": 11, "con_casco": 5, "casco_sin_verificar": 6, "con_chaleco": 9, "conos": 3, "nivel_riesgo": "REVISAR"}`

→ Hay 11 trabajadores sin riesgos confirmados, pero a 6 no se les pudo verificar el casco. Debe haber revisión humana antes de valorar una multa.

**25.** `{"personas": 15, "con_casco": 1, "casco_sin_verificar": 14, "con_chaleco": 2, "maquinaria": 5, "conos": 1, "nivel_riesgo": "REVISAR"}`

→ Hay 15 trabajadores sin riesgos confirmados, pero a 14 no se les pudo verificar el casco. Debe haber revisión humana antes de valorar una multa.

**26.** `{"personas": 3, "casco_sin_verificar": 3, "con_chaleco": 1, "sin_cubrebocas": 1, "vehiculos": 1, "nivel_riesgo": "REVISAR"}`

→ La revisión encontró 3 trabajadores sin riesgos confirmados, pero a 3 no se les pudo verificar el casco. Hace falta revisión humana antes de valorar una multa. También hay 1 sin cubrebocas, que no cuenta para la multa.

**27.** `{"personas": 4, "casco_sin_verificar": 4, "con_chaleco": 4, "sin_cubrebocas": 2, "vehiculos": 1, "nivel_riesgo": "REVISAR"}`

→ La revisión encontró 4 trabajadores sin riesgos confirmados, pero a 4 no se les pudo verificar el casco. Hace falta revisión humana antes de valorar una multa. También hay 2 sin cubrebocas, que no cuenta para la multa.

**28.** `{"personas": 12, "con_casco": 1, "casco_sin_verificar": 11, "con_chaleco": 2, "sin_chaleco": 1, "nivel_riesgo": "MEDIO"}`

→ Hay 12 trabajadores con 1 riesgo: 1 sin chaleco. Existe la posibilidad de una multa de gravedad media.

**29.** `{"personas": 1, "con_casco": 1, "vehiculos": 4, "nivel_riesgo": "BAJO"}`

→ La revisión encontró 1 trabajador sin riesgos de casco ni chaleco. No se prevé multa.

**30.** `{"personas": 2, "casco_sin_verificar": 2, "con_chaleco": 2, "maquinaria": 2, "nivel_riesgo": "REVISAR"}`

→ Hay 2 trabajadores sin riesgos confirmados, pero a 2 no se les pudo verificar el casco. Debe haber revisión humana antes de valorar una multa.
