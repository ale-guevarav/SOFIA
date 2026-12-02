# cad/ — Diseño mecánico

Archivos para fabricar las piezas impresas del proyecto: **STL** listos para el slicer y **planos en PDF** con tres vistas, cotas generales, cantidad y cómo imprimir cada pieza. Todas las medidas están en mm.

| Carpeta | Pieza | Archivos |
| --- | --- | --- |
| `clip-hexagono-tabla/` | Clip en U invertida que abraza el hexágono y la tabla de soporte para que el módulo no se vaya hacia adelante ni hacia atrás (sin clavos ni tornillos) | `clip-hexagono-tabla.stl`, `plano_clip-hexagono-tabla.pdf` |
| `soportes-aruco/` | Soportes en armadura de los 4 marcadores ArUco: se pegan con su V a la punta del hexágono de la base de cada esquina y dejan el marcador en su lugar sin medir | `soporte_A_ID0_ID2.stl`, `soporte_B_ID1_ID3.stl`, `pin_5mm.stl`, `plano_soportes-aruco.pdf`, `soportes_aruco.py` (paramétrico) |

## Clip hexágono–tabla

- Abrazo interior de **70.3 mm** (70 mm medidos con vernier + 0.3 mm de holgura); hueco en V de **120°** con 1 mm de juego para la punta del hexágono.
- Imprimir **acostado de lado**, como viene el STL, sin soportes; 3 perímetros y 20 % de relleno (~8 cm³).
- Si queda flojo o duro, hay que cambiar la holgura del abrazo (0 mm o 0.5 mm).

## Soportes de los marcadores ArUco

| Pieza | Cantidad | Dónde va |
| --- | --- | --- |
| Soporte A (`soporte_A_ID0_ID2.stl`) | 2 | ID 0 e ID 2; en la esquina contraria va girado 180°. Marcador a 132.5 mm a lo largo de la fila y 126 mm hacia fuera del centro de la base |
| Soporte B (`soporte_B_ID1_ID3.stl`) | 2 | ID 1 e ID 3. Marcador a 65.5 mm a lo largo de la fila y 126 mm hacia fuera |
| Pin (`pin_5mm.stl`) | 4 (+ repuestos) | Entra por la ranura de la V al hoyo de 5 × 3 mm de la base |

- La cara del marcador queda a **75 mm** de la mesa. El marco tiene un escalón de 80.4 × 0.6 mm donde entra justo el cuadro de 80 mm de la hoja; pega el ArUco sobre cartulina, porque el marco es hueco.
- La V abraza la punta del hexágono con 0.4 mm de holgura. Sus dos paredes tienen una ranura ovalada de 6 mm (centro a 11 mm de la mesa) para que el pin entre donde caiga el hoyo de la base. El pin solo centra; lo que aguanta el peso es el pegamento de la V.
- Armadura con vigas desde un nodo central: unos 51 cm³ por soporte (la versión sólida eran 150). Se imprimen tal como vienen, **sin soportes**: las vigas van a más de 50° y los puentes del marco son de unos 20 mm. 3 paredes y relleno de 30 % o más. El A mide 20.3 cm de largo.
- `soportes_aruco.py` vuelve a generar las tres piezas (`pip install trimesh manifold3d numpy`, luego `python soportes_aruco.py`).
- Si un soporte se mueve o se rompe, hay que volver a medir los centros de las placas (`Alignment/results/centros_reales.json`).

## Otros archivos de diseño del proyecto

| Qué | Dónde |
| --- | --- |
| Unidad hexagonal (mallas STL del CAD, usadas en Webots) | `Webots/Sofia/protos/meshes/` |
| PCB de control (KiCad y modelos STEP) | `PCB/` |
