# Plazos procesales en España

CLI pequeña en Python para sumar días hábiles procesales con festivos
editables y agosto configurable. Pensada para comprobar, no para sustituir
el calendario oficial del órgano judicial.

```bash
python -m plazos_procesales sumar --desde 2026-12-29 --dias 10
python -m plazos_procesales sumar --desde 2026-07-30 --dias 3 --agosto habil
python -m plazos_procesales sumar --desde 2026-12-29 --dias 5 --festivos festivos.json
python -m plazos_procesales contar --desde 2026-12-29 --hasta 2027-01-15
```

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

Fuentes, texto consolidado consultado el 29-12-2026:
[LEC, art. 130](https://www.boe.es/buscar/act.php?id=BOE-A-2000-323#a130),
[LOPJ, arts. 182 y 183](https://www.boe.es/buscar/act.php?id=BOE-A-1985-12666) y
[LRJS, art. 43](https://www.boe.es/buscar/act.php?id=BOE-A-2011-15936#a43).

La herramienta solo cuenta días hábiles: no calcula plazos por meses ni el día de gracia
del art. 135.5 LEC.

Festivos: JSON `["2027-01-01"]`, CSV o texto, una fecha ISO por línea.
El día inicial no se cuenta al sumar; verifica siempre notificaciones,
orden jurisdiccional, actuaciones urgentes y calendario de la plaza.

Licencia Apache-2.0. No es asesoramiento jurídico.
