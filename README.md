# DeltaX-GeoVerify
Verificación geoespacial de evidencias de campo. Contrasta fotografías georreferenciadas con los límites de las parcelas y documenta los resultados para el expediente ambiental de DeltaX. Cobertura objetivo: El Salvador, República Dominicana y Perú.

## Aplicación

Sirve este directorio con `python3 -m http.server 8150` y abre `http://localhost:8150`. Selecciona el país y sigue los requisitos de carga de la interfaz. El procesamiento se realiza en el navegador.

GeoVerify permite cruzar el CSV de DeltaX-Field con GeoJSON de DeltaX-MRV mediante `properties.parcel_id` o con GeoJSON de otras fuentes mediante `properties.parcela`. Estos códigos deben coincidir exactamente con los del CSV. Un punto situado en el límite se reporta por separado para permitir revisión de precisión.

## Incertidumbre de ubicación

La columna opcional `precision_m` conserva la precisión declarada por Field. Se calcula la distancia aproximada al límite de parcelas pequeñas y se solicita revisión cuando el margen GPS alcanza el límite. Para extensiones grandes o configuraciones geográficas no compatibles, la distancia queda sin evaluar. No se certifica autenticidad de fotografías ni exactitud topográfica. Pruebas: `node --test tests/gps-uncertainty.test.mjs`.
