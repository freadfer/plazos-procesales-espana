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

Agosto y Navidad son hábiles para algunas actuaciones, por ejemplo las urgentes o ciertas
modalidades del orden social (art. 43.4 LRJS). En esos casos usa `--agosto habil` y
`--navidad habil`.

La herramienta solo cuenta días hábiles: no calcula plazos por meses ni el día de gracia
del art. 135.5 LEC.

Festivos: JSON `["2027-01-01"]`, CSV o texto, una fecha ISO por línea.
El día inicial no se cuenta al sumar; verifica siempre notificaciones,
orden jurisdiccional, actuaciones urgentes y calendario de la plaza.

Licencia Apache-2.0. No es asesoramiento jurídico.
