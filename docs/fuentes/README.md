# Fuentes

## Archivos

- `8117064-ordenanza-n-542-mves-publicacion-en-el-peruano.pdf`: publicación en El Peruano, Normas Legales, domingo 10 de mayo de 2026 (5 páginas, con texto). **La tabla del art. 14 está en la página 4 del PDF (página impresa 47).**
- `8117064-ordenanza-n-542-mves.pdf`: original firmado y escaneado (7 páginas, solo imagen). La misma tabla está en la página 6.

Enlaces:
- El Peruano (HTML, sin la tabla): https://busquedas.elperuano.pe/dispositivo/NL/2513686-1
- gob.pe (descarga de los PDF): https://www.gob.pe/institucion/munivillaelsalvador/normas-legales/8117064-542-mves
- Reporta Residuos (OEFA): el enlace https://www.oefa.gob.pe/reportaresiduos/ redirige a https://www.gob.pe/oefa (verificado el 13 dic 2026). Canal vigente: Servicio Nacional de Denuncias Ambientales (SINADA), https://www.gob.pe/913-servicio-nacional-de-denuncias-ambientales; formulario en línea https://sistemas.oefa.gob.pe/sifa/frontend/mf-registro-denuncias/#/bienvenida. Permite denuncia anónima; línea gratuita 0800-10058. Las denuncias por inadecuada disposición de basura el OEFA las deriva a la entidad competente (la Municipalidad).

## Hallazgos (10 dic 2026)

- **El horario es igual en todo el distrito:** franja para sacar residuos de 17:00 a 20:00 y camión de 20:00 a 02:00, todos los días (arts. 14 y 15). Lo que cambia por sector es la lista de grupos y AA.HH. que cubre.
- **El sector XII no figura en la tabla** (pasa de XI a XIII). Para alguien de ese sector, la app muestra el horario general y avisa que su zona no está en la tabla.
- Art. 14: existe un servicio adicional en zonas donde la recolección regular no alcanza, según la disponibilidad de unidades. Puede explicar camiones fuera del horario de 20:00 a 02:00.
- Art. 18: prohíbe sacar residuos fuera del horario, con multa. Los códigos de infracción nuevos (03-149 a 03-152, página 5) **no** incluyen el de sacar fuera del horario. Ese código está en el cuadro de infracciones de la Ordenanza N.° 422-MVES, que falta consultar.
  - 03-149: romper bolsas de residuos en la vía pública, 10 % de la UIT.

## Datos

`backend/data/horarios.json` se generó a partir del texto de la página 4: 13 sectores y 193 zonas. Está en estado de borrador (`"revisado": false`). Para revisarlo, compara cada sector con la tabla del PDF y, si todo coincide, cambia `revisado` a `true`. Si una zona está mal partida, corrígela a mano.
