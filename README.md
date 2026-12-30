# Spanish Procedural Deadlines

[![Tests](https://github.com/freadfer/plazos-procesales-espana/actions/workflows/tests.yml/badge.svg)](https://github.com/freadfer/plazos-procesales-espana/actions/workflows/tests.yml)

Calcula cuándo vence un plazo procesal, por días hábiles o por meses, con su día de gracia. Sirve
para comprobar un cómputo, no para sustituir el calendario oficial del órgano judicial.

## Sin instalar nada

Descarga [`calculadora.html`](https://github.com/freadfer/plazos-procesales-espana/raw/refs/heads/main/calculadora.html)
(clic derecho, «Guardar enlace como») y ábrela en el navegador. Funciona sin conexión y no envía ningún dato.

## Desde la terminal

Con Python 3.10 o posterior:

```bash
pip install git+https://github.com/freadfer/plazos-procesales-espana
plazos-procesales sumar --desde 2026-12-29 --dias 10
```

```text
Vence el miércoles 20 de enero de 2027
Día de gracia: jueves 21 de enero de 2027, hasta las 15:00 (art. 135.5 LEC)
```

Debajo aparecen los avisos: qué festivos faltan y si agosto o la Navidad han alargado el plazo.

```bash
plazos-procesales sumar --desde 2027-01-29 --meses 1
plazos-procesales sumar --desde 2026-07-30 --dias 3 --agosto habil
plazos-procesales sumar --desde 2026-12-29 --dias 5 --festivos festivos.json
plazos-procesales contar --desde 2026-12-29 --hasta 2027-01-15
```

Añade `--json` para usar el resultado en otro programa. Hasta la versión 0.1 era la salida por defecto.

## Reglas por defecto

Son inhábiles:

- sábados y domingos;
- del 24 de diciembre al 6 de enero, ambos inclusive (arts. 183 LOPJ y 130.2 LEC,
  redacción de la LO 14/2022);
- todo agosto;
- las fiestas nacionales que ninguna comunidad puede sustituir, incluido el Viernes Santo.

**Faltan siempre los festivos autonómicos y locales de la sede:** apórtalos con `--festivos`.

### Cuándo agosto y Navidad son hábiles

- En las actuaciones que las leyes procesales declaren urgentes (art. 183 LOPJ).
- En el orden social (art. 43.4 LRJS): despido, extinción del contrato (arts. 50, 51 y 52 ET),
  movilidad geográfica, modificación sustancial, suspensión y reducción de jornada, conciliación,
  impugnación de altas médicas, vacaciones, materia electoral, conflictos colectivos, impugnación
  de convenios y tutela de derechos fundamentales. También en actos preparatorios, medidas
  cautelares y acciones laborales derivadas de la LO 1/2004, de violencia de género.

En esos casos usa `--agosto habil` y `--navidad habil`: **el plazo vence antes**. Si alguno de
los dos periodos ha alargado el cómputo, el resultado lo avisa.

### Cómo se cuenta

- El plazo corre desde el día siguiente a la notificación (art. 133.1 LEC).
- Por días, se excluyen los inhábiles (art. 133.2). Por meses, se cuenta de fecha a fecha y, si no
  hay día equivalente, acaba el último del mes (art. 133.3).
- Si el último día es inhábil, pasa al siguiente hábil (art. 133.4).
- El escrito puede presentarse hasta las 15:00 del día hábil siguiente al vencimiento (art. 135.5).

Fuentes, texto consolidado consultado el 30-12-2026:
[LEC, arts. 130, 133 y 135](https://www.boe.es/buscar/act.php?id=BOE-A-2000-323#a130),
[LOPJ, arts. 182 y 183](https://www.boe.es/buscar/act.php?id=BOE-A-1985-12666) y
[LRJS, art. 43](https://www.boe.es/buscar/act.php?id=BOE-A-2011-15936#a43).

No determina qué plazo corresponde ni cuándo se entiende hecha una notificación electrónica no
abierta (art. 162.2 LEC): indica tú la fecha que cuenta.

Festivos: JSON `["2027-01-01"]`, CSV o texto, una fecha ISO por línea.
El día inicial no se cuenta al sumar; verifica siempre notificaciones,
orden jurisdiccional, actuaciones urgentes y calendario de la plaza.

Licencia Apache-2.0. No es asesoramiento jurídico.

## Contribuir / Contributing

**Good first issues:** busca la etiqueta `good first issue`. Titular en inglés y detalle en español. Sin datos reales ni de clientes: solo ejemplos sintéticos o anonimizados.

