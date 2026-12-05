# Ejecutar GeoVerify

En la raíz de la rama `geoverify-plan-validacion`, prepara Geo-Sleuth y las dependencias:

```shell
git clone https://github.com/Oldcircle/geo-sleuth.git ../geo-sleuth-upstream
git -C ../geo-sleuth-upstream checkout 4f62919e0df45241148ccdd681bf51521a644534
python -m pip install -r requirements.txt
python app.py
```

Abre [GeoVerify local](http://127.0.0.1:5100). Carga un Polygon o MultiPolygon GeoJSON y una foto original, y pulsa **Verificar foto**. Si hay GPS, el visor muestra el punto y su relación con el polígono. Si el archivo carece de GPS, muestra ubicación indeterminada.

El visor también abre informes de revisión y resultados del comando `terrain.py fit` de Geo-Sleuth. Los errores RMS se muestran en píxeles y corresponden al ajuste de la silueta.

La aplicación se ejecuta localmente. Para usar un clon del motor en una ruta distinta, establece la variable de entorno `GEO_SLEUTH_DIR`.
