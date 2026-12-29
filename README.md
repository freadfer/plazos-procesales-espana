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

    Reglas por defecto: sábados, domingos, 24 y 31 de diciembre inhábiles;
    agosto inhábil en modo civil (configurable con `--agosto habil`).
    Festivos: JSON `["2027-01-01"]`, CSV o texto, una fecha ISO por línea.
    El día inicial no se cuenta al sumar; verifica siempre notificaciones,
    orden jurisdiccional, actuaciones urgentes y calendario de la plaza.

    Licencia Apache-2.0. No es asesoramiento jurídico.
