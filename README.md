# DeltaX-GeoVerify
Verificación geoespacial de evidencias de campo. Contrasta fotografías georreferenciadas con los límites de las parcelas y documenta los resultados para el expediente ambiental de DeltaX. Piloto inicial en San Carlos Dos, El Salvador.

## Aplicación

Sirve este directorio con `python3 -m http.server 8150` y abre `http://localhost:8150`. Selecciona el país y sigue los requisitos de carga de la interfaz. El procesamiento se realiza en el navegador.

GeoVerify permite cruzar el CSV de DeltaX-Field con GeoJSON de DeltaX-MRV mediante `properties.parcel_id` o con GeoJSON de otras fuentes mediante `properties.parcela`. Estos códigos deben coincidir exactamente con los del CSV. Un punto situado en el límite se reporta por separado para permitir revisión de precisión.
