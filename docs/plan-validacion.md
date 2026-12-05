# DeltaX-GeoVerify

GeoVerify investiga la ubicación de fotografías de campo, registra las evidencias que sustentan cada resultado y las contrasta con los límites de una parcela. El piloto inicial corresponde a San Carlos Dos. El diseño visual sigue DeltaX FTW revisión 07.

## Etapas y criterios de cierre

1. **Alcance y fuentes.** Establecer qué fotos y polígonos están autorizados, el formato de coordenadas, la identificación de parcela y las fuentes cartográficas permitidas. Cierre con un conjunto de referencia inventariado y coordenadas de control conservadas por separado.
2. **Evaluación de Geo-Sleuth.** Fijar una revisión, inventariar sus componentes, dependencias, servicios y licencias. Probar metadatos y búsqueda visual con el GPS oculto. Cierre con resultados reproducibles que indiquen error en metros, casos resueltos y casos inconclusos. Comparar con una línea base de metadatos y decidir qué módulos reutilizar.
3. **Motor de GeoVerify.** Integrar la preparación de imágenes, las ubicaciones declaradas o estimadas, las evidencias y la comparación con el polígono. Registrar la fuente y el grado de incertidumbre de cada resultado. Cierre con pruebas de límites, coordenadas inválidas, GPS ausente y discrepancia entre fuentes.
4. **Aplicación y expediente.** Implementar carga, mapa, revisión de candidatos, decisión humana y exportación a CSV con trazabilidad. Aplicar DeltaX FTW 07 en escritorio y móvil. Cierre al verificar de extremo a extremo la carga, revisión y exportación.
5. **Validación del piloto.** Probar fotos autorizadas de San Carlos Dos con ubicaciones de referencia verificadas. Incluir ubicaciones dentro y fuera de la parcela, ausencia de GPS y escenas poco distintivas. Cierre al reportar por separado precisión, cobertura, falsos positivos y resultados inconclusos, y acordar el criterio operativo con DeltaX.
6. **Entrega y operación.** Documentar instalación, datos admitidos, dependencias y manejo de errores. Confirmar visibilidad y permisos antes de cargar datos del piloto. Cierre con una versión reproducible, instrucciones de operación y registro de limitaciones.

## Punto de partida

- Repositorio original: [Oldcircle/geo-sleuth](https://github.com/Oldcircle/geo-sleuth), revisión `4f62919e0df45241148ccdd681bf51521a644534`.
- `intake.py` y `exif.py` declaran Pillow y pillow-heif. La selección de una biblioteca adicional para parcelas depende de la evaluación de componentes.
- La primera ejecución de `exif.py` recuperó las coordenadas de una imagen de control sintética y detectó una segunda imagen sin coordenadas. La capacidad de ubicar una fotografía por su contenido sigue pendiente de validación.
- Los originales, las coordenadas de control y los polígonos del piloto deben tratarse localmente mientras se verifica el acceso al repositorio.
